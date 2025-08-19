import os
from dotenv import load_dotenv
import assemblyai as aai
from assemblyai.streaming.v3 import (
    StreamingClient, StreamingClientOptions,
    StreamingParameters, StreamingSessionParameters,
    StreamingEvents, BeginEvent, TurnEvent,
    TerminationEvent, StreamingError
)

load_dotenv()

apiKey = os.getenv('ASSEMBLY_AI_API_KEY')

aai.settings.api_key = apiKey

class AssemblyAIStreamingTranscriber:
    def __init__(self, sample_rate=16000, transcript_callback=None):
        print(apiKey)
        self.transcript_callback = transcript_callback
        self.client = StreamingClient(
            StreamingClientOptions(
                api_key=aai.settings.api_key, api_host="streaming.assemblyai.com")
        )
        
        # Bind event handlers to this instance
        self.client.on(StreamingEvents.Begin, lambda client, event: self.on_begin(event))
        self.client.on(StreamingEvents.Turn, lambda client, event: self.on_turn(event))
        self.client.on(StreamingEvents.Termination, lambda client, event: self.on_termination(event))
        self.client.on(StreamingEvents.Error, lambda client, error: self.on_error(error))

        self.client.connect(StreamingParameters(
            sample_rate=sample_rate, format_turns=False))
    
    def on_begin(self, event: BeginEvent):
        print(f"Session started: {event.id}")

    def on_turn(self, event: TurnEvent):
        print(f"{event.transcript} (end_of_turn={event.end_of_turn})")
        
        # Call the callback function if it exists
        if self.transcript_callback:
            self.transcript_callback(event.transcript, event.end_of_turn)
        
        if event.end_of_turn and not event.turn_is_formatted:
            params = StreamingSessionParameters(format_turns=True)
            self.client.set_params(params)

    def on_termination(self, event: TerminationEvent):
        print(f"Session terminated after {event.audio_duration_seconds} s")

    def on_error(self, error: StreamingError):
        print("Error:", error)

    def stream_audio(self, audio_chunk: bytes):
        self.client.stream(audio_chunk)

    def close(self):
        self.client.disconnect(terminate=True)