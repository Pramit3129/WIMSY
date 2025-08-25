import asyncio
import json
import os
import time
from dotenv import load_dotenv
import assemblyai as aai
import google.generativeai as genai
from assemblyai.streaming.v3 import (
    StreamingClient, StreamingClientOptions,
    StreamingParameters, StreamingSessionParameters,
    StreamingEvents, BeginEvent, TurnEvent,
    TerminationEvent, StreamingError
)
from fastapi import WebSocket

load_dotenv()

assemblyAiAPIKEY = os.getenv("ASSEMBLY_AI_API_KEY")
GeminiAPIKEY = os.getenv("GOOGLE_GENAI_API_KEY")

aai.settings.api_key = assemblyAiAPIKEY
genai.configure(api_key=GeminiAPIKEY)

system_instruction = "You are Wimsy, a friendly and helpful Orange cat voice assistant. Keep your responses concise and conversational with fluffy and cute orange cat styles. Please note that you must not add expression any expression of action you will only just speak in a cute and will return only the conversation talk also no formatted texts."
gemini_model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=system_instruction
)


class AssemblyAIStreamingTranscriber:
    def __init__(self, websocket: WebSocket, loop, sample_rate=16000):
        self.websocket = websocket
        self.loop = loop
        self.murf_ws = None
        self.audio_listener_task = None
        self.murf_context_id = f"wimsy-voice-agent-{int(time.time())}"
        self.chat = gemini_model.start_chat(history=[])

        self.client = StreamingClient(
            StreamingClientOptions(
                api_key=aai.settings.api_key,
                api_host="streaming.assemblyai.com"
            )
        )
        self.client.on(StreamingEvents.Begin, self.on_begin)
        self.client.on(StreamingEvents.Turn, self.on_turn)
        self.client.on(StreamingEvents.Termination, self.on_termination)
        self.client.on(StreamingEvents.Error, self.on_error)

        self.client.connect(
            StreamingParameters(sample_rate=sample_rate, format_turns=False)
        )

    def on_begin(self, client, event: BeginEvent):
        pass

    def on_turn(self, client, event: TurnEvent):
        try:
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({
                    "type": "transcription",
                    "transcript": event.transcript,
                    "end_of_turn": event.end_of_turn
                }),
                self.loop
            )
        except Exception:
            pass

        if event.end_of_turn and event.transcript.strip():
            try:
                self.start_ai_response(event.transcript)
            except Exception:
                pass

            if not event.turn_is_formatted:
                client.set_params(
                    StreamingSessionParameters(format_turns=True)
                )

    def start_ai_response(self, user_text: str):
        try:
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({
                    "type": "ai_thinking",
                    "message": "Thinking..."
                }),
                self.loop
            )

            self.murf_context_id = f"wimsy-voice-agent-{int(time.time() * 1000)}"

            try:
                audio_task = asyncio.run_coroutine_threadsafe(
                    self.start_murf_audio_stream(),
                    self.loop
                )
                connection_successful = audio_task.result(timeout=10.0)
                
                if connection_successful:
                    audio_listener_task = asyncio.run_coroutine_threadsafe(
                        self.listen_for_murf_audio_realtime(),
                        self.loop
                    )
                    self.audio_listener_task = audio_listener_task
                    time.sleep(0.1)
                else:
                    self.audio_listener_task = None
            except Exception:
                self.audio_listener_task = None

            response = self.chat.send_message(user_text, stream=True)

            full_response = ""
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text

                    asyncio.run_coroutine_threadsafe(
                        self.websocket.send_json({
                            "type": "ai_response_chunk",
                            "text": chunk.text
                        }),
                        self.loop
                    )
                    
                    asyncio.run_coroutine_threadsafe(
                        self.send_text_chunk_to_murf(chunk.text),
                        self.loop
                    )
            
            asyncio.run_coroutine_threadsafe(
                self.end_murf_audio_stream(),
                self.loop
            )
            
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({
                    "type": "ai_response_complete",
                    "full_text": full_response
                }),
                self.loop
            )

        except Exception:
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({
                    "type": "ai_error",
                    "message": "Sorry, I'm having trouble responding right now."
                }),
                self.loop
            )

    def on_termination(self, client, event: TerminationEvent):
        pass

    def on_error(self, client, error: StreamingError):
        pass

    def stream_audio(self, audio_chunk: bytes):
        self.client.stream(audio_chunk)

    def close(self):
        self.client.disconnect(terminate=True)
        if self.murf_ws:
            asyncio.run_coroutine_threadsafe(
                self.cleanup_murf_resources(),
                self.loop
            )


    async def start_murf_audio_stream(self):
        import websockets

        if self.murf_ws:
            try:
                await self.murf_ws.close()
            except:
                pass
            self.murf_ws = None

        try:
            API_KEY = os.getenv("MURF_AI_API_KEY") 
            WS_URL = "wss://api.murf.ai/v1/speech/stream-input"

            self.murf_ws = await websockets.connect(
                f"{WS_URL}?api-key={API_KEY}&sample_rate=44100&channel_type=MONO&format=WAV"
            )

            voice_config_msg = {
                "voice_config": {
                    "voiceId": "en-US-amara",
                    "style": "Conversational",
                    "rate": 0,
                    "pitch": 0,
                    "variation": 1
                },
                "context_id": self.murf_context_id
            }
            await self.murf_ws.send(json.dumps(voice_config_msg))
            return True

        except Exception as e:
            if "context" in str(e).lower():
                self.murf_context_id = f"wimsy-voice-agent-{int(time.time() * 1000)}-retry"
                try:
                    self.murf_ws = await websockets.connect(
                        f"{WS_URL}?api-key={API_KEY}&sample_rate=44100&channel_type=MONO&format=WAV"
                    )
                    voice_config_msg["context_id"] = self.murf_context_id
                    await self.murf_ws.send(json.dumps(voice_config_msg))
                    return True
                except Exception:
                    return False
            return False

    async def send_text_chunk_to_murf(self, text_chunk: str):
        if not self.murf_ws or not text_chunk.strip():
            return
            
        try:
            from websockets.protocol import State
            if self.murf_ws.state != State.OPEN:
                return
        except Exception:
            pass
        
        try:
            text_msg = {
                "text": text_chunk,
                "end": False,
                "context_id": self.murf_context_id
            }
            await self.murf_ws.send(json.dumps(text_msg))
        except Exception:
            pass

    async def end_murf_audio_stream(self):
        if self.murf_ws:
            try:
                end_msg = {
                    "text": "",
                    "end": True,
                    "context_id": self.murf_context_id
                }
                await self.murf_ws.send(json.dumps(end_msg))
                await asyncio.sleep(2.0)
            except Exception:
                pass

    async def listen_for_murf_audio_realtime(self):
        """Listen for audio responses in real-time as they arrive from Murf"""
        import base64
        
        if not self.murf_ws:
            return
        
        try:
            from websockets.protocol import State
            if self.murf_ws.state != State.OPEN:
                return
        except Exception:
            pass
        
        audio_chunks_received = 0
        
        try:
            while True:
                try:
                    response = await asyncio.wait_for(self.murf_ws.recv(), timeout=15.0)
                    data = json.loads(response)
                    
                    if "audio" in data:
                        audio_chunks_received += 1
                        audio_base64 = data["audio"]
                        
                        try:
                            asyncio.run_coroutine_threadsafe(
                                self.websocket.send_json({
                                    "type": "audio_chunk",
                                    "audio": audio_base64,
                                    "chunk_number": audio_chunks_received
                                }),
                                self.loop
                            )
                        except Exception:
                            pass
                    
                    if "error" in data:
                        error_msg = data["error"]
                        if "context limit" in error_msg.lower():
                            try:
                                asyncio.run_coroutine_threadsafe(
                                    self.websocket.send_json({
                                        "type": "audio_error",
                                        "message": "Audio generation temporarily unavailable. Please try again."
                                    }),
                                    self.loop
                                )
                            except:
                                pass
                        break
                    
                    if data.get("final"):
                        try:
                            asyncio.run_coroutine_threadsafe(
                                self.websocket.send_json({
                                    "type": "audio_complete",
                                    "total_chunks": audio_chunks_received
                                }),
                                self.loop
                            )
                        except Exception:
                            pass
                        
                        await self.cleanup_murf_resources()
                        break
                        
                except asyncio.TimeoutError:
                    if audio_chunks_received > 0:
                        try:
                            asyncio.run_coroutine_threadsafe(
                                self.websocket.send_json({
                                    "type": "audio_complete",
                                    "total_chunks": audio_chunks_received
                                }),
                                self.loop
                            )
                        except:
                            pass
                    await self.cleanup_murf_resources()
                    break
                except Exception as recv_error:
                    error_msg = str(recv_error)
                    if "cannot call recv" in error_msg or "connection closed" in error_msg.lower():
                        if audio_chunks_received > 0:
                            try:
                                asyncio.run_coroutine_threadsafe(
                                    self.websocket.send_json({
                                        "type": "audio_complete",
                                        "total_chunks": audio_chunks_received
                                    }),
                                    self.loop
                                )
                            except:
                                pass
                        await self.cleanup_murf_resources()
                        break
                    else:
                        continue
                        
        except Exception:
            pass

    async def cleanup_murf_resources(self):
        try:
            if self.murf_ws:
                try:
                    cleanup_msg = {
                        "text": "",
                        "end": True,
                        "context_id": self.murf_context_id,
                        "close_context": True
                    }
                    await self.murf_ws.send(json.dumps(cleanup_msg))
                    await asyncio.sleep(0.5)
                except:
                    pass
                
                try:
                    await self.murf_ws.close()
                except:
                    pass
                self.murf_ws = None
        except Exception:
            pass