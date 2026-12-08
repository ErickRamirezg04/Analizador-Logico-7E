# Guion de video — Proyecto del tercer parcial

**Duración sugerida:** 4 a 6 minutos.  
**Objetivo:** demostrar los tres requisitos funcionales de la rúbrica en la aplicación ejecutándose localmente.

> Recomendación: graba la pantalla completa de VS Code y la ventana del analizador. Antes de grabar, instala las dependencias, verifica que el micrófono y los altavoces funcionan, y deja el caso de trabajo preparado. No simules la captura de voz: muestra una transcripción capturada realmente del micrófono.

## Preparación antes de grabar

1. Abre en VS Code la carpeta `3er-parcial`.
2. Ejecuta `3er parcial: iniciar aplicación`.
3. Comprueba que la interfaz abre correctamente.
4. Verifica los permisos de micrófono y que el audio de salida esté habilitado.
5. Ten abierto el archivo `examples/caso_trabajo.txt` para copiar el ejemplo si lo necesitas.

## Escena 1 — Presentación (20–30 s)

**Mostrar:** ventana principal del Analizador Lógico, navegación y título de la sección.

**Decir:**

“Este proyecto es la extensión del motor de inferencia del segundo parcial. Se conserva el analizador lógico y se añaden encadenamiento hacia adelante, encadenamiento hacia atrás e interacción por voz.”

## Escena 2 — Encadenamiento hacia adelante (60–90 s)

**Mostrar:** página `Analizar texto`.

Pega el contenido de `examples/caso_trabajo.txt` y pulsa `Analizar texto`. Abre la pestaña `Encadenamiento`.

**Decir:**

“El encadenamiento hacia adelante parte de los hechos disponibles. La regla R1 se dispara porque `es lunes` es verdadero y deriva `inicio turno`. Después, R2 se activa porque se conocen `inicio turno` y `estoy programado`, y deriva `voy a trabajar`. Finalmente, R3 se dispara y deriva `registro asistencia`. La tabla muestra el orden, la regla utilizada, la evidencia y los nuevos hechos.”

**Mostrar en pantalla:** R1, R2 y R3 en orden, junto con las tres conclusiones.

## Escena 3 — Encadenamiento hacia atrás (60–90 s)

Vuelve a `Analizar texto`. Conserva el mismo conjunto de reglas y hechos. En el campo `META (opcional)` escribe:

```text
¿registro asistencia?
```

Pulsa `Analizar texto` y abre `Encadenamiento hacia atrás`.

**Decir:**

“En el encadenamiento hacia atrás el razonamiento comienza con una meta. El sistema busca una regla que pueda producir `registro asistencia`. Encuentra R3, por lo que necesita demostrar `voy a trabajar`. Para ello usa R2 y necesita demostrar sus antecedentes. Finalmente R1 permite demostrar `inicio turno` a partir del hecho `es lunes`. Como también está el hecho `estoy programado`, todas las submetas se satisfacen y la meta queda demostrada.”

**Mostrar en pantalla:** orden de reglas y submetas en el reporte.

Como demostración opcional de fallo, cambia la meta a una proposición sin hecho ni regla que la produzca. Explica que “no demostrada” no significa necesariamente “falsa”.

## Escena 4 — Interfaz de voz: dictar conocimiento (60–90 s)

Entra a `Interfaz de voz`. Selecciona `Registrar hecho o regla`. Dicta y procesa estas cinco entradas, una por una (cada frase requiere pulsar `Escuchar micrófono`, revisar la transcripción y pulsar `Procesar transcripción`):

- “Si es lunes entonces inicio turno”.
- “Si inicio turno y estoy programado entonces voy a trabajar”.
- “Si voy a trabajar entonces registro asistencia”.
- “Es lunes”.
- “Estoy programado”.

**Decir:**

“La interfaz utiliza SpeechRecognition para convertir la voz en texto. La transcripción se muestra antes de procesarse para que pueda revisarse. Al confirmarla, cada regla o hecho se registra en la base de conocimiento y el motor vuelve a ejecutar el encadenamiento hacia adelante.”

## Escena 5 — Interfaz de voz: consultar y escuchar una meta (45–60 s)

Cambia a `Consultar meta`. Pulsa `Escuchar micrófono` y pregunta:

“¿Registro asistencia?”

Procesa la transcripción. Muestra el resultado y deja activada `Leer respuesta automáticamente` para que se escuche la respuesta.

**Decir:**

“El sistema utiliza encadenamiento hacia atrás para demostrar la meta dictada y pyttsx3 para leer la respuesta usando una voz instalada en el sistema operativo.”

## Escena 6 — Cierre y pruebas (20–30 s)

**Mostrar:** VS Code y la tarea `3er parcial: ejecutar pruebas`, si se cuenta con tiempo.

**Decir:**

“Las pruebas automatizadas verifican las reglas de inferencia hacia adelante y hacia atrás, la lógica del segundo parcial, el tableau y las funciones de voz. La entrega conserva el código original del segundo parcial y mantiene esta extensión dentro de la carpeta `3er-parcial`.”

## Consejos de grabación

- Usa una resolución legible y aumenta el tamaño de fuente si el texto se ve pequeño.
- Evita que aparezcan notificaciones personales.
- Habla cerca del micrófono y espera la calibración de ruido.
- No cortes la grabación durante la respuesta de voz; el evaluador debe escucharla.
- Deja visible la traza de reglas cuando expliques cada mecanismo.
- Si el video se sube a una plataforma externa, pega el enlace compartible en la sección `Video de demostración` del README.
