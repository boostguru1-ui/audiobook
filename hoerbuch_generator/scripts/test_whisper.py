from faster_whisper import WhisperModel

print("Lade Modell...")

model = WhisperModel("base")

print("Starte Transcription...")

segments, info = model.transcribe("test.wav")

for segment in segments:
    print(segment.text)