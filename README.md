# Laboratorio
Branch &amp; Bound
Este proyecto implementa el algoritmo Branch & Bound para resolver el TSP (Problema del Viajante) con 5 ciudades llamadas A, B, C, D y E. La idea es encontrar la ruta más corta que pase por todas las ciudades una sola vez y vuelva al inicio, sin probar todas las combinaciones posibles sino descartando caminos que ya se sabe que van a ser malos.
 
El algoritmo funciona construyendo un árbol de búsqueda donde cada nodo representa una ruta parcial. En cada nodo se calcula una cota inferior usando reducción de matrices (se resta el mínimo de cada fila y columna) y si esa cota ya supera la mejor solución encontrada, se poda toda esa rama sin seguir explorando.
 
Se implementaron dos estrategias principales: LIFO que explora en profundidad como una pila, y Best-First que siempre expande el nodo con menor cota. También se hizo una versión con cota ingenua (sin reducción matricial completa) para comparar, y se modificó un arco de la matriz (C hacia E se subió a 99) para ver cómo cambia el árbol.
 
La solución óptima que encontró el algoritmo fue A -> E -> D -> C -> B -> A con costo 30. Best-First lo resolvió con solo 21 nodos mientras que LIFO necesitó 30. Con la cota ingenua se llegaron a instanciar 31 nodos porque sin una buena función de acotación se podan menos ramas y se explora de más.
 
El código exporta el árbol completo en JSON y en formato Graphviz DOT para poder visualizarlo. Para correrlo solo se necesita Python 3, sin instalar nada extra.