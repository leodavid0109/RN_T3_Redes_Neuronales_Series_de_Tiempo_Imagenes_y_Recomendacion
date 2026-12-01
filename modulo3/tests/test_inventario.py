"""Casos pequeños artificiales de verificación; no son datos del proyecto."""
import importlib.util
import unittest
from pathlib import Path

RUTA = Path(__file__).absolute().parents[1] / 'tools' / 'inventario.py'
SPEC = importlib.util.spec_from_file_location('inventario_m3', RUTA)
inv = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inv)


class InventarioTest(unittest.TestCase):
    def test_registro_duplicado_no_equivale_a_par_repetido(self):
        filas = [
            {'u': '1', 'd': '2', 'r': '5'},
            {'u': '1', 'd': '2', 'r': '5'},
            {'u': '1', 'd': '2', 'r': '1'},
        ]
        self.assertEqual(inv.duplicados(filas, ['u', 'd', 'r'])['filas_excedentes'], 1)
        self.assertEqual(inv.duplicados(filas, ['u', 'd'])['filas_excedentes'], 2)

    def test_densidad_union_unica_catalogos_completos_y_huerfanos(self):
        tablas = {
            'usuarios': [{'UserID': 'u1'}, {'UserID': 'u2'}],
            'destinos': [{'DestinationID': 'd1'}, {'DestinationID': 'd2'}],
            'resenas': [{'u': 'u1', 'd': 'd1'}, {'u': 'u1', 'd': 'd1'}, {'u': 'fuera', 'd': 'd1'}],
            'historial': [{'u': 'u1', 'd': 'd1'}, {'u': '', 'd': 'd2'}],
        }
        specs = [{'rol': r, 'usuario': 'u', 'destino': 'd'} for r in ['resenas', 'historial']]
        r = inv.relaciones(tablas, specs)
        self.assertEqual(r['densidad']['numerador'], 1)
        self.assertEqual(r['densidad']['denominador'], 4)
        self.assertEqual(r['densidad']['valor'], 0.25)
        self.assertEqual(r['pares_compartidos_resenas_historial'], 1)
        self.assertEqual(r['fuentes']['resenas']['filas_usuario_sin_correspondencia'], 1)
        self.assertEqual(r['fuentes']['historial']['filas_con_claves_vacias'], 1)

    def test_vacios_marcadores_y_fecha_invalida_no_se_imputan(self):
        spec = {'archivo': 'solo_prueba.csv', 'rol': 'prueba', 'id': 'ID',
                'columnas': ['ID', 'campo', 'fecha'], 'fechas': ['fecha']}
        data = b'ID,campo,fecha\n001, ,2024-02-30\n002,NA,2024-02-29\n'
        r, filas = inv.resumen_tabla(data, spec)
        self.assertEqual(filas[0]['ID'], '001')
        self.assertEqual(filas[0]['campo'], ' ')
        self.assertEqual(r['perfil_columnas']['campo']['vacios_o_solo_espacios'], 1)
        self.assertEqual(r['perfil_columnas']['campo']['marcadores_textuales_a_revisar'], {'NA': 1})
        self.assertEqual(r['fechas_observadas']['fecha']['invalidas_no_vacias'], 1)

    def test_ruta_no_puede_salir_del_modulo(self):
        with self.assertRaises(ValueError):
            inv.ruta_local('../modulo2/README.md')
        with self.assertRaises(ValueError):
            inv.ruta_local(str(RUTA))


if __name__ == '__main__':
    unittest.main()
