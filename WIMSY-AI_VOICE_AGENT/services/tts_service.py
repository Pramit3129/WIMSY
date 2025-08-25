import os
import json
import requests
from fastapi.responses import JSONResponse


class TTSService:
    def __init__(self):
        self.api_key = os.getenv('MURF_AI_API_KEY')
        self.endpoint = "https://api.murf.ai/v1/speech/generate"
        self.default_voice_id = "en-UK-ruby"
        self.default_style = "Conversational"
        self.default_text = "Hello, I am WIMSY, your AI-powered voice agent. How can I assist you today?"

    def generate_speech(self, text=None, voice_id=None, style=None):
        """Generate speech using Murf AI API"""
        if not self.api_key:
            raise ValueError("MURF_AI_API_KEY not found")

        headers = {
            "api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        text_to_say = text or self.default_text
        voice_id = voice_id or self.default_voice_id
        style = style or self.default_style

        data = {
            "text": text_to_say,
            "voice_id": voice_id,
            "style": style,
            "multiNativeLocale": "en-IN" if voice_id.startswith("en-IN") else "en-US"
        }

        try:
            response = requests.post(self.endpoint, headers=headers, data=json.dumps(data))

            if response.status_code != 200:
                raise Exception(f"Murf API error: {response.text}")

            response_data = response.json()
            print(f"Murf API response JSON: {response_data.get('audioFile', 'No audioFile key')}")

            # Check for different possible keys in the response
            audio_url = None
            for key in ['audioFile', 'audioUrl', 'audio_url', 'url']:
                if key in response_data:
                    audio_url = response_data[key]
                    break

            if not audio_url:
                raise Exception(f"Audio URL not found in response. Available keys: {list(response_data.keys())}")

            return audio_url

        except requests.exceptions.RequestException as e:
            raise Exception(f"Request error: {str(e)}")
        except json.JSONDecodeError:
            raise Exception("Failed to decode JSON response")
        except KeyError as e:
            raise Exception(f"Key error: {str(e)}")
