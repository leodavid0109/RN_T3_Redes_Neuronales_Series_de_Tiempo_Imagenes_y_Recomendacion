## 5. Modelos

Todos los modelos usan las mismas 16 series, los mismos 11 orígenes de validación, el mismo horizonte de 30 días y la **misma muestra común** de evaluación: 5.256 pares (ruta, fecha) con valor real observado y pronóstico de todos los modelos. Ningún hiperparámetro se eligió con la prueba.

### 5.1 Baselines (Etapa 4, `src/m1/baselines.py`)

- **A. Naive estacional:** $\hat y_{t}=y_{t-7k}$ con $k=\lceil h/7\rceil$, el último mismo día de la semana conocido en el origen. Si falta, se usa la semana anterior.
- **B. Promedio de 4 semanas:** media de $y_{t-7(k+m)}$, m = 0..3.
- **C. Ridge directo:** una regresión por ruta, horizonte y origen sobre log1p(y). Las variables son A y B en log, los niveles de 28 y 7 días medidos en el origen, 6 indicadoras de día de la semana y 11 de calendario (23 coeficientes). La penalización es α = 1, sin búsqueda. Solo se compararon 2 inicios de entrenamiento y se eligió 2021-07 en validación.
- **Tope del Ridge:** $\hat y \le \max$ observado en el entrenamiento de la ruta, conocido en el origen. Se decidió en validación porque en escala log los efectos de calendario se multiplican, y con solo 1 o 2 Semanas Santas el modelo sin tope produjo errores enormes. En validación, el RMSE baja de 617,5 a 484,8 (`resultados/baselines/07_regresion_sin_tope.csv`).
  - **Ventaja:** evita explosiones.
  - **Limitación:** impide pronosticar un récord, como un diciembre por encima de todo lo visto. Por eso se reportan las dos versiones también en la prueba.

### 5.2 MLP global (Etapa 5, `src/m1/mlp.py`)

- **Forma:** una red para las 16 rutas con embedding de ruta y salida directa de 30 días. Las entradas y las ecuaciones están en §9.2.
- **Pérdida:** Poisson enmascarada.
- **Entrenamiento:** Adam (lr = 10⁻³), lotes de 256, L2 = 10⁻⁴ y parada temprana con paciencia de 15 sobre una validación interna temporal. La red se reentrena en cada origen.
- **Configuración final:** cfg5 (128-64, dropout 0,1, Poisson), con **94.494 parámetros**.

### 5.3 GRU global (Etapa 6, `src/m1/gru.py`, nueva)

- **Qué se reutiliza:** la preparación del MLP sin cambios (ventanas, nivel, máscara, filtros, validación interna, orígenes y muestra común).
- **Qué cambia:**
  - la historia entra como secuencia de 56 pasos con 20 variables por paso, lo que incluye el calendario de cada día pasado;
  - la memoria de esa secuencia la resume una capa GRU, cuyo último estado se combina con el calendario futuro;
  - la paciencia es de 10 y el máximo de épocas, 100, para que quepa en CPU (el MLP usa 15 y 200). Es una diferencia declarada.
- **Pérdida:** Poisson, heredada de la búsqueda del MLP (donde Poisson ganó a mse_log en la misma muestra).

### 5.4 Búsqueda de hiperparámetros y presupuesto

| Familia | Configuraciones | Entrenamientos | Cómputo (CPU) | Método |
|---|---|---|---|---|
| Naive, promedio | 0 | 0 | < 1 s | — |
| Ridge | 2 (inicio 2021-01 o 2021-07) | 2 × 16 rutas × 30 h × 11 orígenes (cerrado) | ~15 s | Comparación en validación |
| MLP | 8 = {[64], [128, 64]} × dropout {0,1; 0,3} × pérdida {mse_log, Poisson} | 48 de búsqueda + 55 finales + 11 P90 = 114 | 3.709 s | Rejilla completa, 6 orígenes de búsqueda, 1 semilla, criterio MASE |
| GRU | ⟨GRU_BUSQ⟩ | ⟨GRU_ENT⟩ | ⟨GRU_SEG⟩ | Rejilla mínima, mismos 6 orígenes y criterio |

- **Por qué una rejilla pequeña:** cada entrenamiento cuesta entre 30 s y 2,5 min en CPU. Con 11 orígenes de reentrenamiento, una búsqueda aleatoria o bayesiana amplia no cabía en el tiempo disponible.
- **Por qué los 6 primeros orígenes:** la selección se hace solo con ellos. Los 5 orígenes restantes funcionan como control de sobreajuste a la búsqueda.
- **Por qué un modelo global:** con unas 850 ventanas por ruta, una red por ruta tendría pocos datos. El modelo global comparte los patrones semanales y de puentes entre rutas (patrón en espejo, EDA §4) y distingue cada ruta con el embedding.
