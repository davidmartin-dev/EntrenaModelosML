# ADR 0020: algoritmo para micro:bit V2

- Estado: propuesta (2026-12-26), pendiente de que David la valide. David pidió valorar un algoritmo propio
  con controles y avisos para no superar la capacidad de la placa. El modo de hacerlo son decisiones propias.

## Un módulo aparte

- `numeros_microbit` es un .zip experimental, como los de la ADR 0014. Lo que comparte con el registro y con el
  futuro exportador (columnas, rangos, código y tamaño) está en la plataforma, en `entrenamodelosml/microbit`.

## Números enteros

- La placa mide en enteros. Con enteros, «x <= 4,5» y «x <= 4» separan igual, así que los umbrales se redondean
  hacia abajo sin cambiar ninguna decisión. Las filas no se normalizan.
- Cada hoja reparte 100 votos enteros entre las clases y gana la suma mayor. Así el bosque puede dar una
  seguridad y responder «no lo sé» más adelante. Los aciertos se miden con el modelo ya redondeado.
- Los umbrales y los votos se escriben en el propio árbol de scikit-learn, para que los demás exportadores
  lleven el mismo modelo.

## Límites en bytes, no en preguntas

- El plan proponía avisar a partir de 300 preguntas y parar en 1500. Al compilar siete modelos se vio que el
  tamaño depende también de cuántas clases quedan mezcladas en las hojas: con 188 preguntas y 6 clases ocupa
  43 KB, y con 194 y 3 clases, 22 KB. Se estima 16 bytes por árbol, 26 por pregunta y 42 por voto, con un
  error menor que 50 bytes en esos modelos. Avisa con más de 45 KB y para con más de 100 KB.

## Avisos traducidos

- El módulo guarda la clave y los datos de cada aviso, y la web los muestra en el idioma de quien mira. Los
  errores que paran el entrenamiento siguen en castellano, como los de los demás módulos.
