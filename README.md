
# Proyecto de Sistemas Expertos — Tercer Parcial
## Extensión del Motor de Inferencia

### 1. Descripción general

Este proyecto es la continuación del analizador lógico desarrollado durante el segundo parcial de la materia de Sistemas Expertos. Consiste en una aplicación de escritorio desarrollada en Python, utilizando CustomTkinter para la interfaz gráfica y SQLite para la persistencia de información.

El objetivo es construir y consultar una base de conocimiento mediante reglas y hechos, permitiendo realizar inferencias lógicas y obtener conclusiones de manera automatizada.

La extensión del tercer parcial incorpora tres funcionalidades principales:

- **Encadenamiento hacia adelante (Forward Chaining):** parte de los hechos conocidos, identifica las reglas cuyos antecedentes se cumplen y genera nuevas conclusiones. El procedimiento continúa hasta que no existen más reglas que puedan activarse.
- **Encadenamiento hacia atrás (Backward Chaining):** parte de una meta establecida por el usuario, busca las reglas que permiten demostrarla y comprueba recursivamente sus antecedentes y submetas.
- **Interfaz de voz:** permite introducir hechos, reglas y consultas mediante un micrófono, convertir el audio en texto y proporcionar respuestas habladas.

También se conservan las funcionalidades desarrolladas en el segundo parcial, entre ellas:

- Análisis de textos en lenguaje natural.
- Identificación y formalización de proposiciones.
- Detección de conectores lógicos.
- Construcción de tablas de verdad.
- Generación de tableaux y árboles semánticos.
- Modo de introducción manual de proposiciones.
- Control de duplicidad.
- Persistencia mediante SQLite.
- Historial de análisis y exportación de resultados.

---

### 2. Estructura del proyecto

La extensión del tercer parcial se encuentra dentro de una carpeta independiente para conservar el código original de la segunda evaluación.

```text
analizador_logico/
│
├── Archivos originales del segundo parcial
│
└── 3er-parcial/
    ├── .vscode/
    │   ├── launch.json
    │   └── tasks.json
    │
    ├── docs/
    │   └── guion_video_tercer_parcial.md
    │
    ├── examples/
    │   └── caso_trabajo.txt
    │
    ├── tests/
    │
    ├── app.py
    ├── logic_engine.py
    ├── inference_engine.py
    ├── storage.py
    ├── tableau_visualizer.py
    ├── voice_assistant.py
    ├── requirements.txt
    ├── CHANGELOG.md
    └── README.md
```

**Importante:** los archivos del tercer parcial constituyen una versión de trabajo extendida. No se deben reemplazar ni eliminar los archivos originales del segundo parcial.

---

### 3. Requisitos de instalación

Para ejecutar correctamente el proyecto se requiere:

- Windows 10 u 11 (entorno recomendado).
- Python 3.10 o posterior.
- Visual Studio Code.
- Extensión oficial Python de Microsoft para Visual Studio Code.
- Micrófono y dispositivo de salida de audio para utilizar las funciones de voz.
- Conexión a Internet para la instalación inicial de dependencias y el reconocimiento de voz.

Las dependencias externas se encuentran declaradas en `requirements.txt`.

**Tecnologías y bibliotecas utilizadas:**

| Tecnología | Función |
|---|---|
| Python | Lenguaje principal de programación. |
| CustomTkinter | Desarrollo de la interfaz gráfica. |
| SQLite | Almacenamiento y persistencia de información. |
| Pillow | Procesamiento y soporte de imágenes. |
| SpeechRecognition | Reconocimiento de voz y conversión de audio a texto. |
| PyAudioWPatch / PyAudio | Captura de audio desde el micrófono. |
| pyttsx3 | Conversión de texto a voz. |

---

### 4. Descarga del proyecto

Existen dos formas de obtener los archivos necesarios.

#### Opción A. Descargar el repositorio desde GitHub

1. Acceder al repositorio de GitHub.
2. Seleccionar el botón **Code**.
3. Elegir **Download ZIP**.
4. Descargar y descomprimir el repositorio en una ubicación local.
5. Localizar la carpeta `3er-parcial`, que contiene la extensión del proyecto.

#### Opción B. Descargar únicamente la carpeta del tercer parcial

Si se proporciona el proyecto mediante una carpeta o un archivo ZIP independiente:

1. Descargar la carpeta o el archivo ZIP correspondiente.
2. Si se recibió un ZIP, descomprimirlo.
3. Copiar la carpeta completa `3er-parcial`.
4. Colocarla dentro de la carpeta raíz del repositorio del segundo parcial.

La estructura final debe mantener los archivos originales y agregar la nueva carpeta `3er-parcial`.

---

### 5. Instalación y configuración en Visual Studio Code

#### 5.1. Abrir el proyecto

1. Iniciar Visual Studio Code.
2. Seleccionar **File → Open Folder...**.
3. Buscar y seleccionar específicamente la carpeta `3er-parcial`.
4. Confirmar que el explorador de archivos muestra directamente `app.py`, `inference_engine.py`, `logic_engine.py` y la carpeta `.vscode`.

Es importante abrir la carpeta `3er-parcial` como espacio de trabajo, ya que contiene su propia configuración de ejecución.

#### 5.2. Seleccionar el intérprete de Python

1. Presionar `Ctrl + Shift + P`.
2. Buscar `Python: Select Interpreter`.
3. Seleccionar una instalación de Python 3.10 o posterior.

Se recomienda utilizar un entorno virtual para mantener aisladas las dependencias del proyecto.

Para crearlo, abrir la terminal integrada de VS Code y ejecutar:

```powershell
py -m venv .venv
```

Después, seleccionar el intérprete correspondiente a:

```text
.venv\Scripts\python.exe
```

Si el comando `py` no está disponible, se puede utilizar `python -m venv .venv`, siempre que Python esté correctamente instalado.

#### 5.3. Instalar las dependencias

La instalación puede realizarse mediante las tareas configuradas en el proyecto:

1. Abrir **Terminal → Run Task...**.
2. Seleccionar `3er parcial: instalar dependencias`.
3. Esperar a que finalice el proceso.

También es posible realizar la instalación manualmente desde la terminal integrada:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Este procedimiento instala automáticamente las bibliotecas necesarias para la interfaz gráfica, los motores de inferencia y las funciones de reconocimiento y síntesis de voz.

La instalación inicial requiere conexión a Internet.

---

### 6. Ejecución del programa

Una vez configurado el intérprete e instaladas las dependencias, la aplicación puede iniciarse directamente desde Visual Studio Code.

**Método recomendado: mediante tareas configuradas.**

1. Abrir **Terminal → Run Task...**.
2. Seleccionar `3er parcial: iniciar aplicación`.
3. Esperar a que se abra la interfaz gráfica de CustomTkinter.

**Método alternativo: mediante depuración.**

1. Abrir el apartado **Run and Debug**.
2. Seleccionar `Analizador lógico - 3er parcial`.
3. Presionar `F5`.

La aplicación se ejecutará en una ventana de escritorio independiente.

---

### 7. Funcionamiento general del sistema

La aplicación permite construir una base de conocimiento a partir de reglas y hechos, procesarlos mediante los motores de inferencia y consultar las conclusiones obtenidas.

#### 7.1. Analizar texto

Permite introducir un texto completo que contenga reglas y hechos.

El programa realiza la tokenización, identifica las proposiciones, reconoce los conectores lógicos y genera su representación formal.

A partir del contenido introducido, también puede ejecutar el encadenamiento hacia adelante y, cuando se proporciona una meta, el encadenamiento hacia atrás.

#### 7.2. Modo manual

Permite introducir reglas y hechos individualmente para construir una base de conocimiento.

La información se almacena y se analiza considerando el conjunto completo de proposiciones y reglas disponibles.

#### 7.3. Encadenamiento hacia adelante

El sistema comienza con los hechos conocidos y busca las reglas cuyos antecedentes se cumplen.

Cuando una regla se activa, genera nuevas conclusiones que pueden utilizarse para activar otras reglas.

El proceso continúa hasta alcanzar un estado en el que no sea posible obtener nuevos hechos.

Los resultados incluyen el orden de activación de las reglas, los antecedentes comprobados y las conclusiones derivadas.

#### 7.4. Encadenamiento hacia atrás

El usuario establece una meta que desea demostrar.

El motor busca reglas cuyo consecuente permita justificarla y comprueba recursivamente las condiciones necesarias.

El resultado muestra si la meta pudo demostrarse, las reglas utilizadas, las submetas y las condiciones que no pudieron comprobarse.

#### 7.5. Interfaz de voz

Permite interactuar con el motor de inferencia mediante comandos hablados.

Incluye dos modalidades:

- **Registrar hechos o reglas:** permite dictar información para incorporarla a la base de conocimiento.
- **Consultar una meta:** permite formular preguntas y obtener una respuesta basada en el encadenamiento hacia atrás.

La transcripción utiliza SpeechRecognition con el servicio de reconocimiento de Google y configuración de idioma español mexicano (`es-MX`), por lo que requiere conexión a Internet.

La síntesis de voz utiliza pyttsx3 y las voces disponibles en el sistema operativo.

Antes de utilizar esta función es necesario permitir el acceso al micrófono en la configuración de privacidad de Windows.

---

### 8. Ejemplo de funcionamiento

El archivo `examples/caso_trabajo.txt` contiene una base de conocimiento preparada para comprobar el funcionamiento de ambos mecanismos de razonamiento.

```text
Regla 1: Si es lunes entonces inicio turno.
Regla 2: Si inicio turno y estoy programado entonces voy a trabajar.
Regla 3: Si voy a trabajar entonces registro asistencia.
Es lunes.
Estoy programado.
```

**Encadenamiento hacia adelante:**

A partir de los hechos iniciales, el sistema activa sucesivamente las reglas R1, R2 y R3, obteniendo las siguientes conclusiones:

1. Inicio turno.
2. Voy a trabajar.
3. Registro asistencia.

**Encadenamiento hacia atrás:**

Al establecer la meta `registro asistencia`, el programa busca las reglas que permiten demostrarla y reconstruye la cadena de razonamiento hasta comprobar los hechos iniciales.

---

### 9. Pruebas automatizadas

El proyecto incluye pruebas para verificar el funcionamiento de los motores lógicos, los mecanismos de encadenamiento, el visualizador semántico y los componentes de voz.

Para ejecutar las pruebas desde Visual Studio Code:

1. Abrir **Terminal → Run Task...**.
2. Seleccionar `3er parcial: ejecutar pruebas`.
3. Consultar los resultados en la terminal integrada.

También se pueden ejecutar mediante el siguiente comando:

```powershell
python -m unittest discover -s tests -v
```

Las pruebas de voz utilizan componentes simulados para comprobar el procesamiento sin requerir un micrófono físico durante la ejecución de la suite. La grabación y reproducción reales deben comprobarse en el equipo donde se ejecutará la aplicación.

---

### 10. Persistencia de la información

El sistema utiliza SQLite para conservar los datos entre ejecuciones.

La base de datos local `analizador_logico.db` se crea automáticamente en la carpeta `3er-parcial` cuando se inicializa el almacenamiento.

Se utiliza para conservar la información de las proposiciones, reglas, análisis y registros correspondientes a esta versión del proyecto.

Los archivos de base de datos y las exportaciones locales se encuentran excluidos del control de versiones mediante `.gitignore`.

Se recomienda realizar copias de seguridad periódicas de la base de datos, especialmente antes de actualizar el proyecto o utilizar la función de limpieza completa.

---

### 11. Consideraciones y limitaciones

- El motor utiliza lógica proposicional clásica y razonamiento basado en reglas.
- La interpretación de textos en lenguaje natural depende de los patrones y conectores reconocidos por el parser. Es necesario revisar las fórmulas generadas y las advertencias de interpretación.
- El encadenamiento depende de la existencia de hechos y reglas suficientes para justificar las conclusiones.
- Una meta no demostrada no significa necesariamente que sea falsa; significa que no existe una justificación suficiente con la base de conocimiento disponible.
- El reconocimiento de voz requiere conexión a Internet. La síntesis de voz se realiza localmente mediante las voces instaladas en el sistema.
- Las conclusiones del motor dependen de la consistencia y exactitud de los hechos y reglas proporcionados.

---

**Desarrollado para la materia de Sistemas Expertos — Proyecto de extensión del tercer parcial.**
