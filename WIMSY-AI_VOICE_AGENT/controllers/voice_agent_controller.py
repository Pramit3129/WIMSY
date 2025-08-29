import asyncio
import time
from fastapi import WebSocket
from services.assembly_ai_service import AssemblyAIService
from services.gemini_service import GeminiService
from services.murf_service import MurfService
from tools.weather_tool import get_current_temperature
from tools.web_search_tool import webSearch
from tools.math_tool import add

class VoiceAgentController:
    def __init__(self, websocket: WebSocket, loop, api_keys=None):
        """Initialize the voice agent controller
        
        Args:
            websocket: WebSocket connection for communication
            loop: Event loop
            api_keys: Dictionary containing API keys for services
        """
        self.websocket = websocket
        self.loop = loop
        self.murf_context_id = f"wimsy-voice-agent-{int(time.time())}"
        self.audio_listener_task = None
        self.api_keys = api_keys or {}
        
        # Initialize services with API keys if provided
        self.assembly_ai_service = AssemblyAIService(api_key=self.api_keys.get("assembly"))
        self.gemini_service = GeminiService(api_key=self.api_keys.get("gemini"))
        self.murf_service = MurfService(api_key=self.api_keys.get("murf"))
        
        # Create chat session with tools
        self.chat = self.gemini_service.create_chat_session([
            webSearch,
            add,
            get_current_temperature
        ])
        
        # Create streaming client
        self.client = self.assembly_ai_service.create_streaming_client(
            websocket, loop, sample_rate=16000
        )
        
    def process_transcription(self, transcript: str):
        """Process transcription and generate AI response
        
        Args:
            transcript: The transcribed text from user
        """
        try:
            self.start_ai_response(transcript)
        except Exception as e:
            print(f"Error starting AI response: {e}")

    def start_ai_response(self, user_text: str):
        """Start AI response generation process
        
        Args:
            user_text: User's input text
        """
        try:
            # Send "Thinking..." status to the client
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({"type": "ai_thinking", "message": "Thinking..."}),
                self.loop
            )

            # STEP 1: Send the user message and get the model's full response
            initial_response = self.gemini_service.send_message(self.chat, user_text)
            
            # Check if the model's response contains a function call request
            function_call = getattr(initial_response.candidates[0].content.parts[0], 'function_call', None)
            
            final_response_stream = None

            if function_call:
                # STEP 2: The model wants to use a tool
                tool_name = function_call.name
                tool_args = {key: value for key, value in function_call.args.items()}

                if tool_name == "get_current_temperature":
                    # STEP 3: Execute our local Python function
                    tool_result = get_current_temperature(**tool_args)
                    
                    # STEP 4: Send the function's result back to the model.
                    final_response_stream = self.gemini_service.send_message_stream(
                        self.chat,
                        self.gemini_service.create_tool_response(
                            name=tool_name,
                            response={"result": tool_result}
                        )
                    )
                elif tool_name == "webSearch":
                    # STEP 3: Execute our webSearch function
                    tool_result = webSearch(**tool_args)
                    
                    # STEP 4: Send the function's result back to the model.
                    final_response_stream = self.gemini_service.send_message_stream(
                        self.chat,
                        self.gemini_service.create_tool_response(
                            name=tool_name,
                            response={"result": tool_result}
                        )
                    )
                elif tool_name == "add":
                    # STEP 3: Execute our add function
                    tool_result = add(**tool_args)
                    
                    # STEP 4: Send the function's result back to the model.
                    final_response_stream = self.gemini_service.send_message_stream(
                        self.chat,
                        self.gemini_service.create_tool_response(
                            name=tool_name,
                            response={"result": tool_result}
                        )
                    )
                else:
                    # Handle cases where the model might request a tool that doesn't exist
                    final_response_stream = self.gemini_service.send_message_stream(
                        self.chat,
                        "Sorry, I can't use that tool, meow."
                    )
            else:
                # No tool call was made. The 'initial_response' we already have
                # contains the full text. We wrap it in a list to make it
                # iterable, so the 'for' loop below works for both cases.
                final_response_stream = [initial_response]

            # This section now processes the FINAL response stream
            self.murf_context_id = f"wimsy-voice-agent-{int(time.time() * 1000)}"
            
            # Connect to Murf.ai to get ready for Text-to-Speech
            try:
                audio_task = asyncio.run_coroutine_threadsafe(
                    self.murf_service.start_audio_stream(self.murf_context_id), self.loop
                )
                if audio_task.result(timeout=10.0):
                    self.audio_listener_task = asyncio.run_coroutine_threadsafe(
                        self.murf_service.listen_for_audio(self.websocket, self.loop), self.loop
                    )
                else:
                    self.audio_listener_task = None
            except Exception as e:
                print(f"Failed to start Murf audio stream: {e}")
                self.audio_listener_task = None

            # Stream the final text response to the client and Murf.ai
            full_response = ""
            for chunk in final_response_stream:
                if chunk.text:
                    full_response += chunk.text
                    # Send text chunk to the frontend
                    asyncio.run_coroutine_threadsafe(
                        self.websocket.send_json({"type": "ai_response_chunk", "text": chunk.text}),
                        self.loop
                    )
                    # Send text chunk to Murf for audio generation
                    asyncio.run_coroutine_threadsafe(
                        self.murf_service.send_text_chunk(chunk.text),
                        self.loop
                    )
            
            # Finalize the streams
            asyncio.run_coroutine_threadsafe(self.murf_service.end_audio_stream(), self.loop)
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({"type": "ai_response_complete", "full_text": full_response}),
                self.loop
            )

        except Exception as e:
            print(f"An error occurred in start_ai_response: {e}")
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({"type": "ai_error", "message": "Sorry, I'm having trouble responding right now."}),
                self.loop
            )
    
    def stream_audio(self, audio_chunk: bytes):
        """Stream audio chunk to AssemblyAI
        
        Args:
            audio_chunk: Audio data to stream
        """
        self.assembly_ai_service.stream_audio(self.client, audio_chunk)

    def close(self):
        """Close all connections and cleanup resources"""
        self.assembly_ai_service.close_connection(self.client)
        if self.murf_service:
            asyncio.run_coroutine_threadsafe(
                self.murf_service.cleanup_resources(),
                self.loop
            )
