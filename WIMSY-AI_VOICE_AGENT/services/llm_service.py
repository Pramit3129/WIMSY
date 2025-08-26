import os
from google import genai
from google.genai import types
from typing import List, Dict, Any

def get_current_temperature(location: str) -> dict:
    """Gets the current temperature for a given location.

    Args:
        location: The city and state, e.g. San Francisco, CA

    Returns:
        A dictionary containing the temperature and unit.
    """
    # ... (implementation) ...
    return {"temperature": 25, "unit": "Celsius"}

class LLMService:
    def __init__(self):
        self.api_key = os.getenv('GOOGLE_GENAI_API_KEY')
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None
        self.default_model = "gemini-1.5-flash"
        self.system_instruction = "You are an helpful cat-themed AI Assistant and your name is wimsy."

    def create_chat_with_history(self, history: List[Dict[str, str]], model: str = None, system_instruction: str = None):
        """Create a chat session with history"""
        if not self.client:
            raise ValueError("GOOGLE_GENAI_API_KEY not found")

        model = model or self.default_model
        system_instruction = system_instruction or self.system_instruction

        history_for_gemini = []
        for msg in history:
            if msg["role"] == "user":
                history_for_gemini.append(types.Content(role="user", parts=[types.Part(text=msg["content"])]))
            elif msg["role"] == "model":
                history_for_gemini.append(types.Content(role="model", parts=[types.Part(text=msg["content"])]))

        chat = self.client.chats.create(
            model=model,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            ),
            tools=[get_current_temperature],
            history=history_for_gemini
        )

        return chat

    def send_message(self, chat, query: str):
        """Send a message to the chat and get response"""
        response = chat.send_message(query)
        return response.text

    def send_message_stream(self, chat, query: str):
        """Send a message to the chat and get streaming response"""
        response = chat.send_message_stream(query)
        return response
