from fastapi import WebSocket
from controllers.voice_agent_controller import VoiceAgentController
from services.assembly_ai_service import AssemblyAIService
import config

class AssemblyAIStreamingTranscriber:
    def __init__(self, websocket: WebSocket, loop, sample_rate=16000):
        """Initialize the streaming transcriber with refactored architecture
        
        Args:
            websocket: WebSocket connection for communication
            loop: Event loop
            sample_rate: Audio sample rate
        """
        self.websocket = websocket
        self.loop = loop
        
        # Initialize the voice agent controller with API keys
        self.voice_agent_controller = VoiceAgentController(
            websocket, 
            loop,
            api_keys=config.API_KEYS
        )
        
        # Get the AssemblyAI client from controller
        self.client = self.voice_agent_controller.client
        
        # Override the on_turn handler to integrate with our controller
        self._setup_transcription_handler()
        
    def _setup_transcription_handler(self):
        """Setup custom transcription handler that integrates with the controller"""
        from assemblyai.streaming.v3 import StreamingEvents
        
        def custom_on_turn(client, event):
            # Send transcription to frontend (only once)
            try:
                import asyncio
                asyncio.run_coroutine_threadsafe(
                    self.websocket.send_json({
                        "type": "transcription",
                        "transcript": event.transcript,
                        "end_of_turn": event.end_of_turn
                    }),
                    self.loop
                )
            except Exception as e:
                print(f"Error sending transcription: {e}")
            
            # Then, if it's end of turn, process with our controller
            if event.end_of_turn and event.transcript.strip():
                try:
                    self.voice_agent_controller.process_transcription(event.transcript)
                except Exception as e:
                    print(f"Error processing transcription: {e}")

                if not event.turn_is_formatted:
                    from assemblyai.streaming.v3 import StreamingSessionParameters
                    client.set_params(
                        StreamingSessionParameters(format_turns=True)
                    )
        
        # Replace the handler
        self.client.on(StreamingEvents.Turn, custom_on_turn)

    def stream_audio(self, audio_chunk: bytes):
        """Stream audio chunk to AssemblyAI
        
        Args:
            audio_chunk: Audio data to stream
        """
        self.voice_agent_controller.stream_audio(audio_chunk)

    def close(self):
        """Close all connections and cleanup resources"""
        self.voice_agent_controller.close()