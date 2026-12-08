"""Interfaz de voz para el Analizador Lógico (STT y TTS).

STT: SpeechRecognition + Google Speech Recognition (requiere Internet).
Captura: PyAudioWPatch en Windows (incluye wheel para CPython 3.14) o PyAudio.
TTS: pyttsx3 (funciona localmente/offline con las voces instaladas en el sistema).

Las dependencias se importan de forma diferida para que el resto de la aplicación
siga funcionando aunque el equipo no tenga micrófono o paquetes de audio.
"""
from __future__ import annotations

import importlib
import sys
from typing import Any


class VoiceDependencyError(RuntimeError):
    """Dependencia de voz ausente o backend de audio no disponible."""


class VoiceRecognitionError(RuntimeError):
    """Error controlado durante la captura o reconocimiento de voz."""


class VoiceSynthesisError(RuntimeError):
    """Error controlado durante la generación de voz."""


def _prepare_audio_backend() -> None:
    """Hace disponible un módulo compatible con el nombre `pyaudio`."""
    if "pyaudio" in sys.modules:
        return
    if sys.platform == "win32":
        try:
            module = importlib.import_module("pyaudiowpatch")
            sys.modules["pyaudio"] = module
            return
        except ImportError:
            pass
    try:
        module = importlib.import_module("pyaudio")
        sys.modules["pyaudio"] = module
    except ImportError as exc:
        raise VoiceDependencyError(
            "No se encontró un backend de micrófono. En Windows instala "
            "PyAudioWPatch desde requirements.txt; en otros sistemas, PyAudio."
        ) from exc


class VoiceAssistant:
    """Captura una frase del micrófono y lee respuestas en español."""

    def __init__(self, language: str = "es-MX", rate: int = 165, volume: float = 1.0) -> None:
        self.language = language
        self.rate = max(100, min(220, int(rate)))
        self.volume = max(0.0, min(1.0, float(volume)))

    def listen_once(
        self,
        *,
        timeout: int = 7,
        phrase_time_limit: int = 20,
        ambient_duration: float = 0.6,
    ) -> str:
        """Escucha una intervención y devuelve su transcripción en español.

        La captura se realiza localmente, pero recognize_google envía el audio al
        servicio de reconocimiento y por tanto necesita conexión a Internet.
        """
        _prepare_audio_backend()
        try:
            sr = importlib.import_module("speech_recognition")
        except ImportError as exc:
            raise VoiceDependencyError(
                "No está instalado SpeechRecognition. Ejecuta la tarea "
                "'3er parcial: instalar dependencias'."
            ) from exc

        recognizer = sr.Recognizer()
        recognizer.dynamic_energy_threshold = True
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=ambient_duration)
                audio = recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit,
                )
            transcript = recognizer.recognize_google(audio, language=self.language)
            transcript = str(transcript).strip()
            if not transcript:
                raise VoiceRecognitionError("No se reconoció contenido de voz. Intenta nuevamente.")
            return transcript
        except sr.WaitTimeoutError as exc:
            raise VoiceRecognitionError("No se detectó voz dentro del tiempo de espera.") from exc
        except sr.UnknownValueError as exc:
            raise VoiceRecognitionError("No fue posible comprender el audio. Habla más claro y vuelve a intentarlo.") from exc
        except sr.RequestError as exc:
            raise VoiceRecognitionError(
                f"Falló el servicio de reconocimiento de voz. Comprueba Internet. Detalle: {exc}"
            ) from exc
        except (OSError, AttributeError) as exc:
            raise VoiceRecognitionError(
                f"No se pudo acceder al micrófono. Comprueba que esté conectado y habilitado en Windows. Detalle: {exc}"
            ) from exc

    def speak(self, text: str) -> None:
        """Lee el texto utilizando la voz instalada del sistema operativo."""
        message = str(text or "").strip()
        if not message:
            return
        try:
            pyttsx3 = importlib.import_module("pyttsx3")
        except ImportError as exc:
            raise VoiceDependencyError(
                "No está instalado pyttsx3. Ejecuta la tarea de instalación de voz."
            ) from exc
        engine: Any | None = None
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", self.rate)
            engine.setProperty("volume", self.volume)
            voices = engine.getProperty("voices") or []
            spanish_voice = None
            for voice in voices:
                languages = []
                for item in getattr(voice, "languages", []) or []:
                    languages.append(item.decode("utf-8", errors="ignore") if isinstance(item, bytes) else str(item))
                voice_data = " ".join([
                    str(getattr(voice, "id", "")),
                    str(getattr(voice, "name", "")),
                    " ".join(languages),
                ]).casefold()
                if any(tag in voice_data for tag in ("spanish", "es-mx", "es_es", "español", "espanol")):
                    spanish_voice = voice
                    break
            if spanish_voice is not None:
                engine.setProperty("voice", spanish_voice.id)
            engine.say(message)
            engine.runAndWait()
        except Exception as exc:  # SAPI5 y los motores del SO exponen excepciones distintas.
            raise VoiceSynthesisError(f"No se pudo generar la respuesta de voz: {exc}") from exc
        finally:
            if engine is not None:
                try:
                    engine.stop()
                except Exception:
                    pass


def spoken_backward_response(result: dict[str, Any]) -> str:
    """Prepara una respuesta breve para TTS a partir de un resultado de prueba."""
    goal = str(result.get("goal", "la meta consultada"))
    if result.get("proved"):
        count = len(result.get("trace", []))
        if count:
            return f"Sí. Se puede demostrar: {goal}. Se utilizaron {count} reglas. Revisa la cadena de justificación en pantalla."
        return f"Sí. Se puede demostrar: {goal}. La meta aparece directamente entre los hechos conocidos."
    missing = result.get("unproved_subgoals", [])
    if missing:
        detail = str(missing[0])
        return f"No se pudo demostrar: {goal}. {detail}"
    return f"No se pudo demostrar: {goal}. No se encontró una cadena completa de reglas y hechos."
