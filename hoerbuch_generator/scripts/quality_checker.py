from faster_whisper import WhisperModel
from jiwer import wer
import os


class QualityChecker:
    def __init__(self, model_size="base", max_retries=2, enable_logging=True):
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
        self.max_retries = max_retries
        self.enable_logging = enable_logging

    def _log(self, msg):
        if self.enable_logging:
            print(f"[QualityChecker] {msg}")

    def transcribe(self, audio_path: str) -> str:
        segments, _ = self.model.transcribe(audio_path)
        text = " ".join([seg.text.strip() for seg in segments])
        return text.strip()

    def normalize_text(self, text: str) -> str:
        return (
            text.lower()
            .replace(".", "")
            .replace(",", "")
            .replace("ä", "a")
            .replace("ö", "o")
            .replace("ü", "u")
        )

    def compute_score(self, original: str, transcript: str) -> float:
        original_norm = self.normalize_text(original)
        transcript_norm = self.normalize_text(transcript)
        return wer(original_norm, transcript_norm)

    def check(self, original_text: str, audio_path: str) -> dict:
        transcript = self.transcribe(audio_path)
        score = self.compute_score(original_text, transcript)

        self._log(f"Original:   {original_text}")
        self._log(f"Transcript: {transcript}")
        self._log(f"WER Score:  {score:.3f}")

        if score < 0.1:
            status = "OK"
        elif score < 0.25:
            status = "CHECK"
        else:
            status = "REGENERATE"

        return {
            "status": status,
            "score": score,
            "transcript": transcript
        }

    def process_with_retry(self, text, tts_function, output_path):
        for attempt in range(self.max_retries + 1):
            self._log(f"Attempt {attempt + 1}")

            audio_path = tts_function(text, output_path)

            result = self.check(text, audio_path)

            if result["status"] == "OK":
                self._log("✔ Accepted")
                return audio_path

            if attempt == self.max_retries:
                self._log("⚠ Max retries reached, accepting anyway")
                return audio_path

            self._log("↻ Regenerating...")

        return None