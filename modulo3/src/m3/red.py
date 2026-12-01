"""Red pequeña con Type; objetivo implícito exhaustivo, CPU y sin etiquetas de prueba."""
from collections import Counter
import math
import random

import torch
from torch import nn

from .referencias import matriz_binaria


def fijar_semilla(semilla, threads=1):
    random.seed(semilla)
    torch.manual_seed(semilla)
    torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True, warn_only=False)


def codificar_type(valor, categorias):
    return [float(valor == c) for c in categorias]  # Desconocido: vector cero.


def preparar_entradas(train, catalogo):
    """Solo train y definiciones del catálogo; no acepta etiquetas dev/test."""
    grupos = [r['GrupoDescriptivoID'] for r in catalogo]
    usuarios, X = matriz_binaria(train, grupos)
    P = sum(map(sum, X)); N = len(usuarios) * len(grupos) - P
    if P != len(train) or not N:
        raise ValueError('Train repetido o sin pares no observados.')
    categorias = sorted({r['Type'] for r in catalogo})
    if not categorias or any(not c for c in categorias):
        raise ValueError('Type vacío en catálogo.')
    return {'formato': 'm3-entradas-neuronales-v1', 'usuarios': usuarios, 'grupos': grupos,
            'categorias_type': categorias, 'columnas_contenido': ['Type=' + c for c in categorias],
            'contenido': [codificar_type(r['Type'], categorias) for r in catalogo],
            'type_desconocido': {'representacion': 'vector_cero', 'indice': None},
            'usuario_desconocido': 'sin_fila_embedding; respaldo_popularidad_train',
            'grupo_desconocido': 'rechazar_fuera_catalogo',
            'contexto_train': {u: [g for j, g in enumerate(grupos) if X[i][j]] for i, u in enumerate(usuarios)},
            'frecuencias': [sum(row[j] for row in X) for j in range(len(grupos))],
            'loss': {'presencias': P, 'no_observados': N, 'peso_presencia': 1.0,
                     'peso_no_observado': P / N, 'denominador_train_teorico': float(2 * P)}}


def tensores_train(entradas):
    U, I = len(entradas['usuarios']), len(entradas['grupos'])
    us = torch.arange(U, dtype=torch.long).repeat_interleave(I)
    gs = torch.arange(I, dtype=torch.long).repeat(U)
    y = torch.tensor([float(g in entradas['contexto_train'][u]) for u in entradas['usuarios'] for g in entradas['grupos']], dtype=torch.float32)
    cont = torch.tensor(entradas['contenido'], dtype=torch.float32)[gs]
    return us, gs, cont, y


def perdida_bce(logits, etiquetas, peso_no_observado):
    if logits.shape != etiquetas.shape or logits.ndim != 1:
        raise ValueError('Logits/etiquetas deben ser vectores de igual dimensión.')
    if not math.isfinite(peso_no_observado) or peso_no_observado <= 0:
        raise ValueError('Peso de no observados inválido.')
    if not torch.all((etiquetas == 0) | (etiquetas == 1)):
        raise ValueError('Etiquetas operativas deben ser binarias.')
    pesos = torch.where(etiquetas == 1, torch.ones_like(etiquetas), torch.full_like(etiquetas, peso_no_observado))
    individuales = nn.BCEWithLogitsLoss(reduction='none')(logits, etiquetas)
    return (individuales * pesos).sum() / pesos.sum()


class RedContenido(nn.Module):
    def __init__(self, usuarios, grupos, contenido, config, usar_contenido=True, init_std=.05):
        super().__init__()
        d, h = config['embedding'], config['oculta']
        self.usuario = nn.Embedding(usuarios, d)
        self.grupo = nn.Embedding(grupos, d)
        nn.init.normal_(self.usuario.weight, std=init_std)
        nn.init.normal_(self.grupo.weight, std=init_std)
        self.oculta = nn.Linear(2 * d + contenido, h)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(config['dropout'])
        self.salida = nn.Linear(h, 1)
        self.usar_contenido = usar_contenido

    def forward(self, usuario, grupo, contenido):
        if contenido.ndim != 2 or contenido.shape[0] != usuario.numel():
            raise ValueError('Contenido no corresponde al lote de pares.')
        c = contenido if self.usar_contenido else torch.zeros_like(contenido)
        x = torch.cat([self.usuario(usuario), self.grupo(grupo), c], dim=1)
        return self.salida(self.dropout(self.relu(self.oculta(x)))).squeeze(1)


def construir_red(entradas, config, usar_contenido=True, init_std=.05):
    return RedContenido(len(entradas['usuarios']), len(entradas['grupos']),
                        len(entradas['columnas_contenido']), config, usar_contenido, init_std).cpu()


def numero_parametros(entradas, config):
    U, I, F = len(entradas['usuarios']), len(entradas['grupos']), len(entradas['columnas_contenido'])
    d, h = config['embedding'], config['oculta']
    return (U + I) * d + (2 * d + F) * h + h + h + 1


def puntuar_red(red, entradas, consultas):
    """Consultas sin etiquetas; desconocidos nunca usan embeddings aleatorios."""
    if not consultas: raise ValueError('Consultas vacías.')
    ui = {u: i for i, u in enumerate(entradas['usuarios'])}
    gi = {g: i for i, g in enumerate(entradas['grupos'])}
    contenido = torch.tensor(entradas['contenido'], dtype=torch.float32)
    scores = {}; motivos = {}; posiciones = []; usuarios = []; grupos = []
    for u in sorted(consultas):
        q = consultas[u]
        if set(q) != {'contexto', 'candidatos'}: raise ValueError('No se aceptan etiquetas como entrada.')
        h, cs = q['contexto'], q['candidatos']
        if not cs or len(cs) != len(set(cs)) or len(h) != len(set(h)):
            raise ValueError('Contexto/candidatos vacíos o repetidos.')
        if not (set(h) | set(cs)) <= set(gi) or set(h) & set(cs):
            raise ValueError('Grupo desconocido o candidato visto.')
        if u in ui and set(h) != set(entradas['contexto_train'][u]) and h:
            raise ValueError('Contexto no coincide con entrenamiento permitido.')
        motivo = 'usuario_sin_embedding' if u not in ui else 'sin_contexto' if not h else 'neuronal'
        motivos[u] = motivo
        if motivo != 'neuronal':
            scores[u] = {g: entradas['frecuencias'][gi[g]] for g in cs}
        else:
            scores[u] = {}
            for g in cs:
                posiciones.append((u, g)); usuarios.append(ui[u]); grupos.append(gi[g])
    if posiciones:
        red.eval()
        with torch.inference_mode():
            gs = torch.tensor(grupos, dtype=torch.long)
            valores = red(torch.tensor(usuarios, dtype=torch.long), gs, contenido[gs])
        if not torch.isfinite(valores).all(): raise RuntimeError('Scores no finitos.')
        for (u, g), valor in zip(posiciones, valores.tolist()): scores[u][g] = valor
    cuentas = Counter(motivos.values()); respaldo = sum(v for k, v in cuentas.items() if k != 'neuronal')
    return {'scores': scores, 'motivos_por_usuario': motivos,
            'respaldo': {'usuarios_respaldo': respaldo, 'usuarios_totales': len(consultas),
                         'tasa': respaldo / len(consultas), 'motivos': dict(sorted(cuentas.items()))}}


def perdida_dev(scores, contrato, alpha):
    e = contrato['cohortes']['warm_dev']; zs = []; ys = []
    for u in e['usuarios']:
        for g in e['candidatos'][u]:
            zs.append(scores[u][g]); ys.append(float(g in e['relevantes'][u]))
    z = torch.tensor(zs, dtype=torch.float32); y = torch.tensor(ys, dtype=torch.float32)
    return float(perdida_bce(z, y, alpha)), {'pares': len(ys), 'presencias': int(sum(ys)),
                'no_observados': len(ys)-int(sum(ys)),
                'denominador_teorico': sum(ys)+alpha*(len(ys)-sum(ys))}
