# Proyecto del tercer parcial — Motor de inferencia

> **Extensión del proyecto del segundo parcial de Sistemas Expertos.** Esta entrega se encuentra aislada en `3er-parcial/` para conservar intactos los archivos originales de la segunda evaluación.

## Descripción

Aplicación de escritorio desarrollada en Python y CustomTkinter para construir y consultar una base de conocimiento proposicional. Esta extensión incorpora los dos mecanismos clásicos de razonamiento de un sistema basado en reglas y una interfaz de voz:

1. **Encadenamiento hacia adelante (forward chaining):** parte de los hechos conocidos, revisa las reglas, dispara las aplicables y continúa hasta que no se produzcan hechos nuevos o se alcance el límite preventivo.
2. **Encadenamiento hacia atrás (backward chaining):** parte de una meta indicada por el usuario, busca reglas cuyo consecuente pueda demostrarla y verifica recursivamente los antecedentes/submetas.
3. **Interfaz de voz:** permite dictar hechos, reglas y metas en español; el programa procesa la transcripción y puede leer la respuesta en voz alta.

La entrega conserva las funciones del segundo parcial: análisis de texto, modo manual, parser recursivo, tabla de verdad, tableau semántico, árbol semántico gráfico, persistencia SQLite, historial, exportaciones y deduplicación.

## Estructura del proyecto

```text
3er-parcial/
├── .vscode/
│   ├── launch.json
│   └── tasks.json
├── docs/
│   └── guion_video_tercer_parcial.md
├── examples/
│   └── caso_trabajo.txt
├── tests/
│   ├── test_inference_engine.py
│   ├── test_logic_engine.py
│   ├── test_tableau_visualizer.py
│   └── test_voice_assistant.py
├── app.py
├── inference_engine.py
├── logic_engine.py
├── storage.py
├── tableau_visualizer.py
├── voice_assistant.py
├── requirements.txt
├── CHANGELOG.md
└── README.md
```

Los módulos de `3er-parcial/` son una copia de trabajo extendida. **No reemplaces ni elimines los archivos del segundo parcial que están en la raíz del repositorio.** Las modificaciones nuevas están dentro de esta carpeta.

## Requisitos

- Windows 10/11 recomendado (la configuración de tareas incluida utiliza PowerShell).
- Python 3.10 o posterior.
- Visual Studio Code.
- Extensión **Python** de Microsoft para VS Code.
- Micrófono de entrada y salida de audio para demostrar la función de voz.
- Conexión a Internet para la transcripción por voz implementada con Google Speech Recognition.

En Windows, `PyAudioWPatch` proporciona paquetes binarios para varias versiones recientes de CPython, incluida Python 3.14. El módulo se utiliza como backend compatible con la interfaz `pyaudio` que espera SpeechRecognition. Consulta los archivos publicados y versiones disponibles en [PyAudioWPatch en PyPI](https://pypi.org/project/PyAudioWPatch/).

## Instalación y ejecución en Visual Studio Code

### 1. Abrir la carpeta de esta entrega

Clona o descarga el repositorio completo. En VS Code, abre específicamente la carpeta **`3er-parcial`**, no solamente la carpeta raíz del repositorio:

1. Selecciona **File → Open Folder...** (Archivo → Abrir carpeta...).
2. Entra al repositorio y selecciona `3er-parcial`.
3. Confirma que el explorador de VS Code muestra directamente `app.py`, `inference_engine.py`, `logic_engine.py` y la carpeta `.vscode`.

Esto es importante porque VS Code detecta las tareas del archivo `.vscode/tasks.json` de la carpeta abierta como espacio de trabajo.

### 2. Seleccionar Python

1. Presiona `Ctrl + Shift + P`.
2. Ejecuta `Python: Select Interpreter`.
3. Selecciona Python 3.10 o posterior.

Se recomienda crear un entorno virtual local para aislar las dependencias. En la terminal integrada de VS Code ejecuta:

```powershell
py -m venv .venv
```

Después vuelve a `Python: Select Interpreter` y selecciona:

```text
.venv\Scripts\python.exe
```

Si el comando `py` no está disponible, puedes utilizar `python -m venv .venv`, siempre que Python esté en el PATH.

### 3. Instalar las dependencias

En VS Code:

1. Abre **Terminal → Run Task...** (Terminal → Ejecutar tarea...).
2. Selecciona **`3er parcial: instalar dependencias`**.
3. Espera a que termine `pip install -r requirements.txt`.

También puedes utilizar la terminal integrada, siempre después de seleccionar el intérprete correcto:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

El archivo `requirements.txt` instala CustomTkinter, Pillow, SpeechRecognition, pyttsx3 y el backend de micrófono correspondiente al sistema operativo. La instalación inicial requiere Internet.

### 4. Ejecutar la aplicación

1. Abre **Terminal → Run Task...**.
2. Selecciona **`3er parcial: iniciar aplicación`**.
3. Se abrirá la ventana de escritorio del analizador.

Como alternativa, abre **Run and Debug** y selecciona **`Analizador lógico - 3er parcial`**; pulsa `F5`.

### 5. Ejecutar las pruebas automatizadas

Abre **Terminal → Run Task...** y selecciona **`3er parcial: ejecutar pruebas`**.

También puedes ejecutar:

```powershell
python -m unittest discover -s tests -v
```

La suite incluida contiene **29 pruebas automatizadas aprobadas en el entorno de desarrollo**. Comprueba los motores hacia adelante y hacia atrás, el parser del segundo parcial, el visualizador semántico y los componentes de voz mediante pruebas simuladas. Las pruebas automatizadas no sustituyen una demostración real del micrófono y los altavoces en el equipo donde se ejecutará el proyecto.

## Parte A.1 — Encadenamiento hacia adelante

El motor comienza con los hechos declarados por el usuario. Revisa las reglas condicionales y activa una regla cuando su antecedente se puede justificar. Si una regla produce un hecho nuevo, vuelve a revisar las reglas hasta alcanzar un punto fijo: ya no hay reglas activables que produzcan información nueva.

La pestaña **Encadenamiento** muestra:

- Hechos iniciales y su origen.
- Orden de disparo (`Disparo 1`, `Disparo 2`, etc.).
- Identificador de la regla (`R1`, `R2`, etc.) y texto original.
- Antecedente que resultó verdadero.
- Hechos utilizados como evidencia.
- Consecuentes y hechos nuevos derivados.
- Conflictos si se conoce un literal y también su negación.

La aplicación también exporta la secuencia de activación a `*_orden_disparo_reglas.csv`, además del archivo con las conclusiones derivadas (`*_encadenamiento.csv`).

### Ejemplo reproducible

El archivo [`examples/caso_trabajo.txt`](examples/caso_trabajo.txt) contiene:

```text
Regla 1: Si es lunes entonces inicio turno.
Regla 2: Si inicio turno y estoy programado entonces voy a trabajar.
Regla 3: Si voy a trabajar entonces registro asistencia.
Es lunes.
Estoy programado.
```

Abre **Analizar texto**, pega el contenido y pulsa **Analizar texto**. La traza esperada es:

| Orden | Regla | Evidencia | Conclusión nueva |
|---:|---|---|---|
| 1 | R1 | es lunes | inicio turno |
| 2 | R2 | inicio turno, estoy programado | voy a trabajar |
| 3 | R3 | voy a trabajar | registro asistencia |

El orden se obtiene del motor: una regla se dispara cuando todos los elementos requeridos por su antecedente se encuentran demostrados. El sistema evita repetir indefinidamente una regla ya disparada.

## Parte A.2 — Encadenamiento hacia atrás

El usuario indica una **meta**. El motor busca reglas que puedan producirla y trata de demostrar sus antecedentes como submetas. La demostración tiene éxito si todas las condiciones necesarias se justifican mediante hechos o reglas disponibles.

### En modo Analizar texto

1. Pega las reglas y los hechos del caso en el cuadro principal.
2. Escribe la meta en el campo **META (opcional)**, por ejemplo `¿registro asistencia?`.
3. Pulsa **Analizar texto**.
4. Abre la pestaña **Encadenamiento hacia atrás** para consultar la cadena de reglas/submetas y las condiciones que no se pudieron demostrar.

### En Modo manual

1. Agrega las reglas y hechos a la base manual.
2. Escribe la meta en el campo **Encadenamiento hacia atrás**.
3. Pulsa **Demostrar meta** o **Reanalizar sistema completo**.
4. Consulta la pestaña de resultados **Encadenamiento hacia atrás**.

Con el ejemplo anterior, la meta `registro asistencia` se demuestra mediante `R1`, `R2` y `R3`. El motor identifica ciclos y limita la profundidad para evitar recursión infinita.

**Interpretación importante:** «Meta no demostrada» significa que la base actual no contiene una cadena de justificación suficiente. No demuestra que la meta sea falsa.

## Parte A.3 — Interfaz de voz

La aplicación incorpora una sección **Interfaz de voz** con dos modos:

### Registrar hecho o regla

1. Entra a **Interfaz de voz**.
2. Selecciona **Registrar hecho o regla**.
3. Pulsa **Escuchar micrófono** y dicta una regla o un hecho en español.
4. Revisa la transcripción en pantalla; puedes corregirla.
5. Pulsa **Procesar transcripción**.
6. La frase se incorpora a la base manual (sin duplicarla si ya existe) y se ejecuta el encadenamiento hacia adelante.

Dicta cada regla o hecho como una intervención separada. Por ejemplo: «Si es lunes entonces inicio turno»; después «Es lunes».

### Consultar meta

1. Registra primero los hechos y las reglas con el modo anterior o desde **Modo manual**.
2. Cambia el selector a **Consultar meta**.
3. Pulsa **Escuchar micrófono** y formula una pregunta, por ejemplo «¿voy a trabajar?».
4. Pulsa **Procesar transcripción**.
5. El sistema ejecuta encadenamiento hacia atrás, muestra la cadena de demostración y puede leer una respuesta en voz alta.

El control **Leer respuesta automáticamente** activa o desactiva la locución. También puedes utilizar **Leer respuesta** manualmente.

### Dependencias y funcionamiento de voz

- **SpeechRecognition** convierte el audio en texto. La implementación de este proyecto utiliza `recognize_google` con el idioma `es-MX`, por lo que necesita Internet y envía el audio al servicio de reconocimiento configurado. No es un reconocimiento completamente local. Consulta los [requisitos de SpeechRecognition](https://pypi.org/project/SpeechRecognition/).
- **PyAudioWPatch** proporciona la captura del micrófono en Windows y tiene wheels publicados para CPython 3.14. En otros sistemas se declara PyAudio en `requirements.txt`. SpeechRecognition necesita un backend de audio compatible para usar `Microphone`.
- **pyttsx3** convierte la respuesta en voz usando el motor instalado en el sistema. En Windows utiliza SAPI5 cuando está disponible y la síntesis funciona localmente, sin enviar el texto a un servicio web. Consulta [pyttsx3 en PyPI](https://pypi.org/project/pyttsx3/).
- La voz española disponible depende de las voces instaladas en Windows. Si el equipo no tiene una voz en español, la aplicación utilizará la voz predeterminada del sistema.

### Permisos del micrófono en Windows

Si no se detecta el micrófono, comprueba:

1. **Configuración de Windows → Privacidad y seguridad → Micrófono**.
2. Habilita el acceso al micrófono y el acceso para aplicaciones de escritorio.
3. Selecciona un dispositivo de entrada predeterminado en **Configuración → Sistema → Sonido**.
4. Cierra aplicaciones que puedan mantener el micrófono ocupado y vuelve a intentar.
5. Verifica la conexión a Internet para el reconocimiento.

El programa calibra brevemente el ruido ambiental antes de escuchar. Espera a que la etiqueta de estado indique que está escuchando y dicta una frase clara.

## Capacidades y límites del motor

El proyecto trabaja con lógica proposicional clásica y reglas condicionales de tipo Horn compatibles con el motor.

- Los antecedentes pueden combinar literales mediante conjunción y disyunción; para una conjunción deben demostrarse todos los elementos y para una disyunción basta una alternativa demostrada.
- Los consecuentes que se convierten en hechos deben ser literales (átomos o negaciones de átomos) o conjunciones de literales.
- El motor de encadenamiento no es un sistema general de lógica de predicados: no incluye cuantificadores, variables, unificación, bases de datos relacionales ni resolución universal.
- El parser de lenguaje natural utiliza patrones y reglas; revisa siempre la fórmula y las advertencias, porque una frase ambigua puede formalizarse incorrectamente.
- Las conclusiones dependen de la calidad y consistencia de los hechos/reglas proporcionados.

## Persistencia y datos locales

La base SQLite se crea en la carpeta de esta entrega cuando se ejecuta la aplicación. El archivo `analizador_logico.db` conserva los registros de este proyecto. La copia de la segunda evaluación tiene su propia base si se ejecuta desde su carpeta original.

No borres `analizador_logico.db` si necesitas conservar los casos registrados. Realiza una copia de seguridad antes de usar **Limpieza completa de datos**. Los archivos locales de base de datos, exportaciones y entornos virtuales están excluidos por `.gitignore` para evitar subir información de uso al repositorio.

## Solución de problemas

### La tarea de VS Code no aparece

Comprueba que abriste `3er-parcial` como carpeta de trabajo y que existe `.vscode/tasks.json`. Ejecuta `Developer: Reload Window` y vuelve a abrir **Terminal → Run Task...**.

### No se encuentra CustomTkinter, SpeechRecognition o pyttsx3

Selecciona el intérprete correcto con `Python: Select Interpreter` y ejecuta de nuevo **3er parcial: instalar dependencias**.

### No se puede iniciar la captura del micrófono

Verifica que `PyAudioWPatch` esté instalado en el mismo entorno de Python seleccionado, que Windows permita el acceso al micrófono y que haya un dispositivo de entrada conectado.

### La transcripción falla aunque el micrófono funcione

La transcripción actual utiliza Google Speech Recognition, por lo que requiere Internet. Habla después de la calibración, reduce el ruido de fondo y revisa que la frase transcrita sea correcta antes de procesarla.

### No se escucha la respuesta

Comprueba el volumen de Windows y que exista un dispositivo de salida. Instala una voz española del sistema si necesitas una pronunciación en español; `pyttsx3` usa las voces disponibles localmente.

## Cobertura de la rúbrica

| Requisito | Implementación | Evidencia para la demostración |
|---|---|---|
| Encadenamiento hacia adelante (25 pts) | `forward_chain()`; muestra cada regla que se dispara y la evidencia | Pegar `examples/caso_trabajo.txt` y demostrar R1 → R2 → R3 |
| Encadenamiento hacia atrás (25 pts) | `backward_chain()`; prueba una meta y descompone submetas | Preguntar `¿registro asistencia?` y mostrar la cadena justificativa |
| Interfaz de voz (20 pts) | `voice_assistant.py` y página Interfaz de voz | Dictar hechos/reglas, preguntar una meta y reproducir la respuesta |
| README + video (10 pts) | Este README y el guion en `docs/guion_video_tercer_parcial.md` | Grabar una demostración real y enlazar el video en la entrega |

## Video de demostración

El guion sugerido está en [`docs/guion_video_tercer_parcial.md`](docs/guion_video_tercer_parcial.md). Graba la aplicación ejecutándose en tu equipo para demostrar el reconocimiento real del micrófono y la reproducción de voz. Después sube el video a la plataforma solicitada por tu docente y agrega aquí el enlace:

```text
[Ver video de demostración](PEGA_AQUI_EL_ENLACE_DEL_VIDEO)
```

## Referencias de las bibliotecas

- [SpeechRecognition — PyPI](https://pypi.org/project/SpeechRecognition/)
- [PyAudioWPatch — PyPI](https://pypi.org/project/PyAudioWPatch/)
- [pyttsx3 — PyPI](https://pypi.org/project/pyttsx3/)
