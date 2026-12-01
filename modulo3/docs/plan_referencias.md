# Plan previo a la evaluación de referencias

Registrado antes de ejecutar métricas de esta fase. Solo historial agrupado, presencia, 552 pares train y warm-dev del protocolo congelado. Sin reincorporar etiquetas dev a train; sin métricas warm-test/cold-test ni sensibilidad.

Popularidad: una configuración, usuarios distintos de train por grupo. kNN item-item: producto cartesiano de k=1,2,3,4 y λ=0,5,10, doce configuraciones, sin búsqueda de semillas. Matriz X de usuarios de entrenamiento por grupos, binaria. Coseno de columnas, diagonal cero. Contracción: coseno × n_ij/(n_ij+λ), cero si n_ij=0 (también con λ=0). Vecinos por candidato: similitud descendente y grupo ascendente, solo aristas positivas. El truncamiento por fila puede hacer asimétrico el grafo, aunque la similitud original sea simétrica.

Score de candidato: suma de sus similitudes con vecinos presentes en el contexto permitido. Sin dividir por suma de pesos de positivos. Si el usuario carece de contexto, usar popularidad; si todos sus candidatos tienen score colaborativo cero, usar popularidad para toda su lista. Si solo algunos tienen cero, conservarlos con cero. Contabilizar cada motivo y no añadir popularidad como desempate secundario oculto.

Selección colaborativa: máximo NDCG@1 warm-dev; en empate, **menos vecinos y luego menor contracción**. No usar NDCG@2, cobertura ni prueba para romper empates. Ranking final siempre mediante el evaluador existente: score descendente, ID ascendente. Se conservarán todos los intentos y sus errores; cualquier corrección metodológica se documentará, sin ampliar presupuesto por conveniencia.

[Configuración declarada](../configs/referencias.json). Las funciones de ajuste solo recibirán train y catálogo, y las de puntuación consultas sin etiquetas. El CLI solo expondrá evaluación warm-dev. Los tests de respaldo frío serán sintéticos; no evalúan cold-test.
