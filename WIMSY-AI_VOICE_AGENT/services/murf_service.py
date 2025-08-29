import asyncio
import json
import os
import websockets
from dotenv import load_dotenv

load_dotenv()

class MurfService:
    def __init__(self, api_key=None):
        """Initialize Murf service with API configuration
        
        Args:
            api_key: The Murf API key (if None, will fall back to env var)
        """
        self.api_key = api_key if api_key else os.getenv("MURF_AI_API_KEY")
        self.ws_url = "wss://api.murf.ai/v1/speech/stream-input"
        self.websocket = None
        self.context_id = None
        
    async def start_audio_stream(self, context_id: str) -> bool:
        """Start a new Murf audio stream
        
        Args:
            context_id: Unique context identifier
            
        Returns:
            bool: True if successful, False otherwise
        """
        if self.websocket:
            try:
                await self.websocket.close()
            except:
                pass
            self.websocket = None

        try:
            self.websocket = await websockets.connect(
                f"{self.ws_url}?api-key={self.api_key}&sample_rate=44100&channel_type=MONO&format=WAV"
            )

            voice_config_msg = {
                "voice_config": {
                    "voiceId": "en-US-amara",
                    "style": "Conversational",
                    "rate": 0,
                    "pitch": 0,
                    "variation": 1
                },
                "context_id": context_id
            }
            await self.websocket.send(json.dumps(voice_config_msg))
            self.context_id = context_id
            return True

        except Exception as e:
            if "context" in str(e).lower():
                retry_context_id = f"{context_id}-retry"
                try:
                    self.websocket = await websockets.connect(
                        f"{self.ws_url}?api-key={self.api_key}&sample_rate=44100&channel_type=MONO&format=WAV"
                    )
                    voice_config_msg["context_id"] = retry_context_id
                    await self.websocket.send(json.dumps(voice_config_msg))
                    self.context_id = retry_context_id
                    return True
                except Exception:
                    return False
            return False

    async def send_text_chunk(self, text_chunk: str):
        """Send text chunk to Murf for audio generation
        
        Args:
            text_chunk: Text to convert to speech
        """
        if not self.websocket or not text_chunk.strip():
            return
            
        try:
            from websockets.protocol import State
            if self.websocket.state != State.OPEN:
                return
        except Exception:
            pass
        
        try:
            text_msg = {
                "text": text_chunk,
                "end": False,
                "context_id": self.context_id
            }
            await self.websocket.send(json.dumps(text_msg))
        except Exception:
            pass

    async def end_audio_stream(self):
        """End the current audio stream"""
        if self.websocket:
            try:
                end_msg = {
                    "text": "",
                    "end": True,
                    "context_id": self.context_id
                }
                await self.websocket.send(json.dumps(end_msg))
                await asyncio.sleep(2.0)
            except Exception:
                pass

    async def listen_for_audio(self, websocket_client, loop):
        """Listen for audio responses from Murf
        
        Args:
            websocket_client: Client websocket to send audio to
            loop: Event loop
        """
        if not self.websocket:
            return
        
        try:
            from websockets.protocol import State
            if self.websocket.state != State.OPEN:
                return
        except Exception:
            pass
        
        audio_chunks_received = 0
        
        try:
            while True:
                try:
                    response = await asyncio.wait_for(self.websocket.recv(), timeout=15.0)
                    data = json.loads(response)
                    
                    if "audio" in data:
                        audio_chunks_received += 1
                        audio_base64 = data["audio"]
                        
                        try:
                            asyncio.run_coroutine_threadsafe(
                                websocket_client.send_json({
                                    "type": "audio_chunk",
                                    "audio": audio_base64,
                                    "chunk_number": audio_chunks_received
                                }),
                                loop
                            )
                        except Exception:
                            pass
                    
                    if "error" in data:
                        break
                    
                    if data.get("final"):
                        try:
                            asyncio.run_coroutine_threadsafe(
                                websocket_client.send_json({
                                    "type": "audio_complete",
                                    "total_chunks": audio_chunks_received
                                }),
                                loop
                            )
                        except Exception:
                            pass
                        
                        await self.cleanup_resources()
                        break
                        
                except asyncio.TimeoutError:
                    if audio_chunks_received > 0:
                        try:
                            asyncio.run_coroutine_threadsafe(
                                websocket_client.send_json({
                                    "type": "audio_complete",
                                    "total_chunks": audio_chunks_received
                                }),
                                loop
                            )
                        except:
                            pass
                    await self.cleanup_resources()
                    break
                except Exception as recv_error:
                    error_msg = str(recv_error)
                    if "cannot call recv" in error_msg or "connection closed" in error_msg.lower():
                        if audio_chunks_received > 0:
                            try:
                                asyncio.run_coroutine_threadsafe(
                                    websocket_client.send_json({
                                        "type": "audio_complete",
                                        "total_chunks": audio_chunks_received
                                    }),
                                    loop
                                )
                            except:
                                pass
                        await self.cleanup_resources()
                        break
                    else:
                        continue
                        
        except Exception:
            pass

    async def cleanup_resources(self):
        """Clean up Murf resources"""
        try:
            if self.websocket:
                try:
                    cleanup_msg = {
                        "text": "",
                        "end": True,
                        "context_id": self.context_id,
                        "close_context": True
                    }
                    await self.websocket.send(json.dumps(cleanup_msg))
                    await asyncio.sleep(0.5)
                except:
                    pass
                
                try:
                    await self.websocket.close()
                except:
                    pass
                self.websocket = None
        except Exception:
            pass
