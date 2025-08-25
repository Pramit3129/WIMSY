import os
import assemblyai as aai
from fastapi import UploadFile


class TranscriptionService:
    def __init__(self):
        self.api_key = os.getenv('ASSEMBLY_AI_API_KEY')
        if self.api_key:
            aai.settings.api_key = self.api_key

    def transcribe_audio(self, audio_file: bytes):
        """Transcribe audio using AssemblyAI"""
        if not self.api_key:
            raise ValueError("ASSEMBLY_AI_API_KEY not found")

        print("Transcribing audio file...")
        config = aai.TranscriptionConfig()
        transcript = aai.Transcriber().transcribe(audio_file, config=config)

        if transcript.status == aai.TranscriptStatus.error:
            raise Exception("Transcription failed")

        return transcript.text
