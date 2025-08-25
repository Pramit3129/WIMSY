from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse, StreamingResponse
import httpx
import json
import traceback
from pydantic import BaseModel
from services.llm_service import LLMService
from services.history_service import HistoryService
from services.transcription_service import TranscriptionService
from services.tts_service import TTSService

router = APIRouter()


class ChatRequest(BaseModel):
    userRes: str


class LLMController:
    def __init__(self):
        self.llm_service = LLMService()
        self.history_service = HistoryService()
        self.transcription_service = TranscriptionService()
        self.tts_service = TTSService()

    @router.post('/tts/echo')
    async def tts_echo(self, audio: UploadFile = File(...)):
        try:
            print(f"TTS/Echo endpoint hit - Received file: {audio.filename}")
            print(f"File content type: {audio.content_type}")
            print(f"File size: {audio.size}")
            
            transcribe_endpoint = "http://localhost:5000/transcribe"
            tts_endpoint = "http://localhost:5000/server"
            
            file_content = await audio.read()
            print(f"File content length: {len(file_content)}")
            
            files = {'audio': (audio.filename, file_content, audio.content_type)}
            
            print(f"Calling transcribe endpoint with files: {files.keys()}")
            
            async with httpx.AsyncClient() as client:
                transcribe_response = await client.post(transcribe_endpoint, files=files)
                print(f"Transcribe response status: {transcribe_response.status_code}")
                print(f"Transcribe response: {transcribe_response.text}")
                
                if transcribe_response.status_code != 200:
                    return JSONResponse(content={"error": f"Transcription failed: {transcribe_response.text}"}, status_code=500)
                
                transcribe_data = transcribe_response.json()
                text = transcribe_data.get("text", "")
                if not text:
                    return JSONResponse(content={"error": "No text found in transcription"}, status_code=400)
                print(f"Transcribed text: {text}")
                if not text.strip():
                    return JSONResponse(content={"error": "Transcribed text is empty"}, status_code=400)
                
                tts_data = {
                    "text": text,
                    "voice_id": "en-IN-arohi",
                    "style": "Conversational"
                }
                print(f"Calling TTS endpoint with data: {tts_data}")
                
                tts_response = await client.post(tts_endpoint, json=tts_data)
                print(f"TTS response status: {tts_response.status_code}")
                print(f"TTS response: {tts_response.text}")
                
                if tts_response.status_code != 200:
                    return JSONResponse(content={"error": f"TTS generation failed: {tts_response.text}"}, status_code=500)
                
                tts_response_data = tts_response.json()
                audio_url = tts_response_data.get("audioUrl", "")
                if not audio_url:
                    return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)
                    
                return JSONResponse(content={"audioUrl": audio_url, "transcribedText": text}, status_code=200)
                
        except Exception as e:
            print(f"Exception in tts_echo: {str(e)}")
            traceback.print_exc()
            return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500)

    @router.post('/llm/query')
    async def llm_query(self, audio: UploadFile = File(...)):
        try:
            print(f"llm/query endpoint hit - Received file: {audio.filename}")
            print(f"File content type: {audio.content_type}")
            print(f"File size: {audio.size}")
            
            transcribe_endpoint = "http://localhost:5000/transcribe"
            tts_endpoint = "http://localhost:5000/server"
            
            file_content = await audio.read()
            print(f"File content length: {len(file_content)}")
            
            files = {'audio': (audio.filename, file_content, audio.content_type)}
            
            print(f"Calling transcribe endpoint with files: {files.keys()}")
            
            async with httpx.AsyncClient() as client:
                transcribe_response = await client.post(transcribe_endpoint, files=files)
                print(f"Transcribe response: {transcribe_response.text}")
                
                if transcribe_response.status_code != 200:
                    return JSONResponse(content={"error": f"Transcription failed: {transcribe_response.text}"}, status_code=500)
                
                transcribe_data = transcribe_response.json()
                text = transcribe_data.get("text", "")
                if not text:
                    return JSONResponse(content={"error": "No text found in transcription"}, status_code=400)
                print(f"Transcribed text: {text}")
                if not text.strip():
                    return JSONResponse(content={"error": "Transcribed text is empty"}, status_code=400)
                
                query = text
                print(f"LLM query received: {query}")
                if not query:
                    return JSONResponse(content={"error": "Query cannot be empty"}, status_code=400)

                try:
                    # Use global history for this endpoint (maintaining backward compatibility)
                    global_history = self.history_service.get_history("global")
                    chat = self.llm_service.create_chat_with_history(
                        history=global_history,
                        model="gemini-1.5-flash",
                        system_instruction="You are an helpful cat-themed AI Assistant and your name is wimsy."
                    )

                    response = self.llm_service.send_message(chat, query)
                    
                    # Store history
                    self.history_service.add_user_message("global", query)
                    self.history_service.add_model_message("global", response)
                    
                    print(f"LLM response: {response}")
                    
                except Exception as e:
                    print(f"Exception in llm_query: {str(e)}")
                    traceback.print_exc()
                    return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500)

                tts_data = {
                    "text": response,
                    "voice_id": "en-IN-arohi",
                    "style": "Conversational"
                }
                print(f"Calling TTS endpoint with LLM Response data: {tts_data}")
                
                tts_response = await client.post(tts_endpoint, json=tts_data)
                print(f"TTS response status: {tts_response.status_code}")
                print(f"TTS response: {tts_response.text}")
                
                if tts_response.status_code != 200:
                    return JSONResponse(content={"error": f"TTS generation failed: {tts_response.text}"}, status_code=500)
                
                tts_response_data = tts_response.json()
                audio_url = tts_response_data.get("audioUrl", "")
                if not audio_url:
                    return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)
                    
                return JSONResponse(content={"audioUrl": audio_url, "LLM_Response": response}, status_code=200)
                
        except Exception as e:
            print(f"Exception in llm_query: {str(e)}")
            traceback.print_exc()
            return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500)

    @router.post('/agent/chat/{session_id}')
    async def agent_chat(self, session_id: str, request: ChatRequest):
        tts_endpoint = "http://localhost:5000/server"

        try:
            query = request.userRes if request.userRes else ""
            if not query:
                return JSONResponse(content={"error": "Query cannot be empty"}, status_code=400)

            print(f"LLM query received: {query}")
            
            try:
                history = self.history_service.get_history(session_id)
                chat = self.llm_service.create_chat_with_history(
                    history=history,
                    model="gemini-2.0-flash",
                    system_instruction="You are an helpful cat-themed AI Assistant and your name is wimsy. Ensure that every response you generate is not more than 3000 characters."
                )

                response = self.llm_service.send_message(chat, query)
                
                # Store history
                self.history_service.add_user_message(session_id, query)
                self.history_service.add_model_message(session_id, response)
                
                print(f"LLM response: {response}")
                
            except Exception as e:
                print(f"Exception in agent_chat: {str(e)}")
                traceback.print_exc()
                fallback_msg = "Sorry, I am unable to process your request at the moment. Please try again later."
                async with httpx.AsyncClient() as client:
                    error_audio_response = await client.post(tts_endpoint, json={
                        "text": fallback_msg, 
                        "voice_id": "en-IN-arohi", 
                        "style": "Conversational"
                    })
                    audio_url = error_audio_response.json().get("audioUrl", "")
                    if not audio_url:
                        return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)

                    return JSONResponse(content={"error": f"Unexpected error: {str(e)}", "audioUrl": audio_url}, status_code=200)

            tts_data = {
                "text": response,
                "voice_id": "en-IN-arohi",
                "style": "Conversational"
            }
            print(f"Calling TTS endpoint with LLM Response data: {tts_data}")
            
            async with httpx.AsyncClient() as client:
                tts_response = await client.post(tts_endpoint, json=tts_data)
                print(f"TTS response status: {tts_response.status_code}")
                print(f"TTS response: {tts_response.text}")
                
                if tts_response.status_code != 200:
                    return JSONResponse(content={"error": f"TTS generation failed: {tts_response.text}"}, status_code=500)
                
                tts_response_data = tts_response.json()
                audio_url = tts_response_data.get("audioUrl", "")
                if not audio_url:
                    return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)
                    
                return JSONResponse(content={"audioUrl": audio_url, "LLM_Response": response}, status_code=200)
            
        except Exception as e:
            print(f"Exception in agent_chat: {str(e)}")
            traceback.print_exc()
            return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500)

    @router.post('/llmStream')
    async def llm_stream(self, request: dict):
        try:
            query = request.get('query', '')
            session = request.get('session', '')
            
            if not query:
                return JSONResponse(content={"error": "No query provided"}, status_code=400)
                
            print(f"LLM Stream Query: {query}")
            print(f"Session: {session}")
            
            chat = self.llm_service.create_chat_with_history(
                history=[],
                model="gemini-2.0-flash",
                system_instruction="You are a helpful cat-themed AI Assistant named Wimsy. Keep responses concise and friendly."
            )
            
            async def generate_stream():
                try:
                    response = self.llm_service.send_message_stream(chat, query)
                    
                    full_response = ""
                    for chunk in response:
                        if chunk.text:
                            full_response += chunk.text
                            chunk_data = {
                                "type": "chunk",
                                "content": chunk.text,
                                "session": session
                            }
                            yield f"data: {json.dumps(chunk_data)}\n\n"
                    
                    completion_data = {
                        "type": "complete",
                        "content": full_response,
                        "session": session
                    }
                    yield f"data: {json.dumps(completion_data)}\n\n"
                    
                    print(f"Complete LLM Response: {full_response}")
                    
                except Exception as e:
                    error_data = {
                        "type": "error",
                        "error": str(e),
                        "session": session
                    }
                    yield f"data: {json.dumps(error_data)}\n\n"
            
            return StreamingResponse(
                generate_stream(),
                media_type="text/plain",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "Content-Type": "text/plain; charset=utf-8"
                }
            )
            
        except Exception as e:
            print(f"LLM Stream Error: {str(e)}")
            traceback.print_exc()
            return JSONResponse(content={"error": f"LLM error: {str(e)}"}, status_code=500)


# Create instance to register routes
llm_controller = LLMController()
