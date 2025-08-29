import os
import asyncio
from dotenv import load_dotenv
import assemblyai as aai
from assemblyai.streaming.v3 import (
    StreamingClient, StreamingClientOptions,
    StreamingParameters, StreamingSessionParameters,
    StreamingEvents, BeginEvent, TurnEvent,
    TerminationEvent, StreamingError
)

load_dotenv()

class AssemblyAIService:
    def __init__(self, api_key=None):
        """Initialize AssemblyAI service with API key
        
        Args:
            api_key: The AssemblyAI API key (if None, will fall back to env var)
        """
        self.api_key = api_key if api_key else os.getenv("ASSEMBLY_AI_API_KEY")
        aai.settings.api_key = self.api_key
        
    def create_streaming_client(self, websocket, loop, sample_rate=16000):
        """Create a streaming client for real-time transcription
        
        Args:
            websocket: WebSocket connection for communication
            loop: Event loop
            sample_rate: Audio sample rate
            
        Returns:
            StreamingClient instance
        """
        client = StreamingClient(
            StreamingClientOptions(
                api_key=self.api_key,
                api_host="streaming.assemblyai.com"
            )
        )
        
        # Set up basic event handlers (transcription handling will be done in transcriber)
        client.on(StreamingEvents.Begin, lambda client, event: self.on_begin(client, event))
        client.on(StreamingEvents.Termination, lambda client, event: self.on_termination(client, event))
        client.on(StreamingEvents.Error, lambda client, error: self.on_error(client, error))

        client.connect(
            StreamingParameters(sample_rate=sample_rate, format_turns=False)
        )
        
        return client
    
    def on_begin(self, client, event: BeginEvent):
        """Handle begin event"""
        pass

    def on_turn(self, client, event: TurnEvent, websocket, loop):
        """Handle turn event - when transcription is received
        
        Args:
            client: AssemblyAI client
            event: Turn event with transcription data
            websocket: WebSocket connection
            loop: Event loop
        """
        try:
            asyncio.run_coroutine_threadsafe(
                websocket.send_json({
                    "type": "transcription",
                    "transcript": event.transcript,
                    "end_of_turn": event.end_of_turn
                }),
                loop
            )
        except Exception as e:
            print(f"Error sending transcription: {e}")

        # This will be handled by the controller
        if event.end_of_turn and event.transcript.strip():
            if not event.turn_is_formatted:
                client.set_params(
                    StreamingSessionParameters(format_turns=True)
                )

    def on_termination(self, client, event: TerminationEvent):
        """Handle termination event"""
        pass

    def on_error(self, client, error: StreamingError):
        """Handle error event"""
        print(f"AssemblyAI streaming error: {error}")

    def stream_audio(self, client, audio_chunk: bytes):
        """Stream audio chunk to AssemblyAI
        
        Args:
            client: StreamingClient instance
            audio_chunk: Audio data to stream
        """
        client.stream(audio_chunk)

    def close_connection(self, client):
        """Close the streaming connection
        
        Args:
            client: StreamingClient instance
        """
        client.disconnect(terminate=True)
