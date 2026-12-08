# Changelog — 3er parcial

## Extensión del tercer parcial

- Conservación de los módulos heredados del segundo parcial dentro de esta carpeta de trabajo, dejando intactos los archivos originales ubicados en la raíz del repositorio.
- Registro del orden de disparo de las reglas en el encadenamiento hacia adelante, con evidencia del antecedente, regla utilizada y nuevos hechos.
- Nuevo encadenamiento hacia atrás con metas, búsqueda de reglas productoras, demostración recursiva de submetas, detección de ciclos y límites de profundidad.
- Nueva interfaz de voz: captura de micrófono, transcripción en español `es-MX`, revisión del texto, registro de hechos/reglas, consulta de metas y síntesis de voz.
- Compatibilidad con PyAudioWPatch en Windows para los entornos CPython recientes; el módulo se expone bajo el nombre `pyaudio` esperado por SpeechRecognition.
- Nuevas pruebas unitarias de inferencia hacia delante/atrás y respuesta textual para TTS.
- Tareas y configuración de depuración específicas de la carpeta `3er-parcial`.
- README, ejemplo reproducible de trabajo y guion para grabar la demostración en video.

## Alcance y límites

El razonamiento está diseñado para reglas proposicionales del subconjunto documentado. La transcripción por Google necesita Internet; la locución pyttsx3 utiliza la voz instalada localmente. La suite automatizada no sustituye una prueba física de micrófono/altavoces.
