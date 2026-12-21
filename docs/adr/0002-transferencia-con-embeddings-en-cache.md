# ADR 0002: Imagen y audio por transferencia de aprendizaje con embeddings en caché

- Estado: aceptada (propuesta en la fase 0, implementada en la fase 4)
- Fecha: 2026-12-20

## Contexto
El servidor del colegio no tiene GPU (16 GB de RAM) y puede recibir 30 entrenamientos a la vez.

## Decisión
El algoritmo por defecto de imagen es MobileNetV2 alfa 0,35 preentrenada y congelada, más una capa densa. El vector de cada muestra (embedding) se calcula al subirla o en el primer entrenamiento, y se guarda. Entrenar solo la capa final tarda segundos.

- 224 px para TurboWarp y App Inventor: misma red base que Teachable Machine (pesos idénticos a Keras), así que la extensión solo necesita la capa final del proyecto.
- 96 px cuantizada a int8 para ESP32-S3/P4 (631 KB, exactitud 87,8 % frente a 88,9 % en float).
- La CNN pequeña desde cero solo dio 51 % con 300 imágenes: queda como opción avanzada, no por defecto.

## Consecuencias
Con 150 imágenes por proyecto se estiman 5 s por proyecto y 1,3 minutos para 30 proyectos con 2 trabajadores en 4 núcleos. Para audio se aplicará la misma idea (fase 4).
