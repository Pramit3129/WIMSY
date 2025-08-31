import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

class GeminiService:
    def __init__(self, api_key=None):
        """Initialize Gemini service with API key and system instruction
        
        Args:
            api_key: The Gemini API key (if None, will fall back to env var)
        """
        self.api_key = api_key if api_key else os.getenv("GOOGLE_GENAI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        
        self.system_instruction = """You are Wimsy, a friendly and helpful Orange cat voice assistant.
You mainly act as a trip planner based on current weather and getting information of the tourist or the attractive places of where the user wants to go

Keep your responses concise and conversational with fluffy and cute orange cat styles. Please note that
you must not add expression any expression of action you will only just
speak in a cute and will return only the conversation talk also no formatted
texts.
Also You have some tools to get the current temperature which is get_current_temperature(CityName: str) -> dict:,
and another tool to search the web which is webSearch(query: str) -> list[dict]: this be used to search the web using the internet access,
also a tool add(a: float, b: float) -> float: this is for addding two integer or float numbers

You first see the weather information for the user's desired location.
then you can use the webSearch tool to find more information about the location for planning tourist activities.
then give information about the location, including attractions, activities, and any other relevant details and suggest the whole tour plan.

Please don't add extra unnecessary details or formatting or spaces.

"""
    
    def create_chat_session(self, tools: list):
        """Create a new chat session with the given tools
        
        Args:
            tools: List of tool functions to be available to the model
            
        Returns:
            Chat session object
        """
        return self.client.chats.create(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=self.system_instruction,
                tools=tools
            )
        )
    
    def send_message(self, chat, message: str):
        """Send a message to the chat session
        
        Args:
            chat: The chat session
            message: The message to send
            
        Returns:
            Response from the model
        """
        return chat.send_message(message)
    
    def send_message_stream(self, chat, content):
        """Send a message and get streaming response
        
        Args:
            chat: The chat session
            content: The content to send
            
        Returns:
            Streaming response
        """
        return chat.send_message_stream(content=content)
    
    def create_tool_response(self, name: str, response: dict):
        """Create a tool response part
        
        Args:
            name: Name of the tool
            response: Response data
            
        Returns:
            Tool response part
        """
        return types.Part.from_tool_response(name=name, response=response)
