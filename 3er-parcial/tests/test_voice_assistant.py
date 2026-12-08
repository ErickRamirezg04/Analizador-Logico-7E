import unittest
from types import SimpleNamespace
from unittest.mock import patch

import voice_assistant
from voice_assistant import VoiceAssistant, spoken_backward_response


class VoiceResponseTests(unittest.TestCase):
    def test_success_response_includes_goal_and_rule_count(self):
        text = spoken_backward_response({
            "goal": "voy a trabajar",
            "proved": True,
            "trace": [{"Paso": 1}, {"Paso": 2}],
        })
        self.assertIn("Sí", text)
        self.assertIn("voy a trabajar", text)
        self.assertIn("2 reglas", text)

    def test_fact_response_does_not_claim_rule_was_used(self):
        text = spoken_backward_response({"goal": "llueve", "proved": True, "trace": []})
        self.assertIn("hechos conocidos", text)

    def test_failed_response_mentions_unproved_requirement(self):
        text = spoken_backward_response({
            "goal": "voy a trabajar",
            "proved": False,
            "trace": [],
            "unproved_subgoals": ["No existe una regla para p"],
        })
        self.assertIn("No se pudo demostrar", text)
        self.assertIn("No existe una regla para p", text)

    def test_listen_once_requests_mexican_spanish_and_returns_transcript(self):
        class FakeMicrophone:
            def __enter__(self):
                return object()

            def __exit__(self, *_args):
                return False

        class FakeRecognizer:
            def __init__(self):
                self.language = None

            def adjust_for_ambient_noise(self, _source, duration):
                self.duration = duration

            def listen(self, _source, timeout, phrase_time_limit):
                self.timeout = timeout
                self.phrase_time_limit = phrase_time_limit
                return "audio"

            def recognize_google(self, _audio, language):
                self.language = language
                return "es lunes"

        fake_recognizer = FakeRecognizer()
        fake_sr = SimpleNamespace(
            Recognizer=lambda: fake_recognizer,
            Microphone=FakeMicrophone,
            WaitTimeoutError=type("WaitTimeoutError", (Exception,), {}),
            UnknownValueError=type("UnknownValueError", (Exception,), {}),
            RequestError=type("RequestError", (Exception,), {}),
        )
        assistant = VoiceAssistant(language="es-MX")
        with patch.object(voice_assistant, "_prepare_audio_backend"), patch.object(
            voice_assistant.importlib, "import_module", return_value=fake_sr
        ):
            transcript = assistant.listen_once()
        self.assertEqual(transcript, "es lunes")
        self.assertEqual(fake_recognizer.language, "es-MX")

    def test_speak_uses_installed_spanish_voice(self):
        class FakeEngine:
            def __init__(self):
                self.properties = {}
                self.messages = []
                self.ran = False
                self.stopped = False

            def setProperty(self, name, value):
                self.properties[name] = value

            def getProperty(self, name):
                if name == "voices":
                    return [SimpleNamespace(id="voice-es", name="Spanish Voice", languages=[]) ]
                return None

            def say(self, message):
                self.messages.append(message)

            def runAndWait(self):
                self.ran = True

            def stop(self):
                self.stopped = True

        fake_engine = FakeEngine()
        fake_tts = SimpleNamespace(init=lambda: fake_engine)
        assistant = VoiceAssistant()
        with patch.object(voice_assistant.importlib, "import_module", return_value=fake_tts):
            assistant.speak("La meta fue demostrada")
        self.assertEqual(fake_engine.properties.get("voice"), "voice-es")
        self.assertEqual(fake_engine.messages, ["La meta fue demostrada"])
        self.assertTrue(fake_engine.ran)
        self.assertTrue(fake_engine.stopped)


if __name__ == "__main__":
    unittest.main(verbosity=2)
