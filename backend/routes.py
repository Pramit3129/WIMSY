from fastapi import APIRouter, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, HTMLResponse
import os
import requests
import json
import asyncio
from models import TextToSpeechRequest, LLMQuery
import assemblyai as aai
import httpx
from google import genai
from google.genai import types
from pydantic import BaseModel
import logging
import uuid
from datetime import datetime
import traceback
from transciber import AssemblyAIStreamingTranscriber

class ChatRequest(BaseModel):
    userRes: str

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("WebSocket connection established")
    try:
        while True:
            data = await websocket.receive_text()
            logger.info(f"Received message: {data}")
            response_message = f"Echo: {data}"
            await websocket.send_text(response_message)
            logger.info(f"Sent response: {response_message}")
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await websocket.close()

@router.websocket("/ws/audio")
async def websocket_audio_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("🎤 Client connected")

    loop = asyncio.get_running_loop()
    transcriber = AssemblyAIStreamingTranscriber(
        websocket, loop, sample_rate=16000)

    try:
        while True:
            data = await websocket.receive_bytes()
            transcriber.stream_audio(data)

    except Exception as e:
        print(f"⚠️ WebSocket connection closed: {e}")

    finally:
        transcriber.close()

@router.get("/health")
async def health_check():
    return HTMLResponse(content="<h1>Service is running fully fit 📈 </h1>", status_code=200)

@router.get("/")
async def serve_index():
    message = {"message": "Welcome to the FastAPI AI-Powered Voice Agent application!"}
    return JSONResponse(content=message, status_code=200)

@router.post('/server')
async def server(request: TextToSpeechRequest):
    MURF_API_KEY = os.getenv('MURF_AI_API_KEY')
    if not MURF_API_KEY:
        return JSONResponse(content={"error": "MURF_AI_API_KEY not found"}, status_code=500)
    endpoint = "https://api.murf.ai/v1/speech/generate"
    headers = {
        "api-key" : MURF_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    textToSay = "Hello, I am WIMSY, your AI-powered voice agent. How can I assist you today?"
    voice_id = "en-UK-ruby"
    style = "Conversational"

    if request.text:
        textToSay = request.text

    if request.voice_id:   
        voice_id = request.voice_id
    
    if request.style:
        style = request.style

    data = {
        "text": textToSay,
        "voice_id": voice_id,
        "style": style,
        "multiNativeLocale": "en-IN" if voice_id.startswith("en-IN") else "en-US"
    }
    
    try:
        response = requests.post(endpoint, headers=headers, data=json.dumps(data))
        # print(f"Murf API response status: {response.status_code}")
        # print(f"Murf API response: {response.text}")
        
        if response.status_code != 200:
            return JSONResponse(content={"error": f"Murf API error: {response.text}"}, status_code=500)
            
        response_data = response.json()
        print(f"Murf API response JSON: {response_data['audioFile']}")
        
        # Check for different possible keys in the response
        audio_url = None
        if 'audioFile' in response_data:
            audio_url = response_data['audioFile']
        elif 'audioUrl' in response_data:
            audio_url = response_data['audioUrl']
        elif 'audio_url' in response_data:
            audio_url = response_data['audio_url']
        elif 'url' in response_data:
            audio_url = response_data['url']
        else:
            return JSONResponse(content={"error": f"Audio URL not found in response. Available keys: {list(response_data.keys())}"}, status_code=500)
            
        return JSONResponse(content={"audioUrl": audio_url}, status_code=200)
    except requests.exceptions.RequestException as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)
    except json.JSONDecodeError:
        return JSONResponse(content={"error": "Failed to decode JSON response"}, status_code=500)
    except KeyError as e:
        return JSONResponse(content={"error": f"Key error: {str(e)}"}, status_code=500)



@router.post('/upload')
async def upload_audio(audio: UploadFile = File(...)):
    print(f"Received file: {audio.filename}")
    try:
        temp_file_path = f"public/{audio.filename}"
        with open(temp_file_path, "wb") as f:
            f.write(await audio.read())
        return JSONResponse(content={"message": "File uploaded successfully", "filename": audio.filename}, status_code=200)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.post('/transcribe')
async def transcribe_audio(audio: UploadFile = File(...)):
    # print("HIT SERVER")
    ASSEMBLY_AI_API_KEY = os.getenv('ASSEMBLY_AI_API_KEY')
    if not ASSEMBLY_AI_API_KEY:
        return JSONResponse(content={"error": "ASSEMBLY_AI_API_KEY not found"}, status_code=500)  
    aai.settings.api_key = ASSEMBLY_AI_API_KEY
    audioFile = await audio.read()
    print("Transcribing audio file...")
    config = aai.TranscriptionConfig()
    transcript = aai.Transcriber().transcribe(audioFile, config=config)

    if(transcript.status == aai.TranscriptStatus.error):
        return JSONResponse(content={"error": "Transcription failed"}, status_code=500)

    return JSONResponse(content={"text": transcript.text}, status_code=200)  


@router.post('/tts/echo')
async def tts_echo(audio: UploadFile = File(...)):
    try:
        print(f"TTS/Echo endpoint hit - Received file: {audio.filename}")
        print(f"File content type: {audio.content_type}")
        print(f"File size: {audio.size}")
        
        transribeEndpoint = "http://localhost:5000/transcribe"
        ttsEndpoint = "http://localhost:5000/server"
        
        file_content = await audio.read()
        print(f"File content length: {len(file_content)}")
        
        files = {'audio': (audio.filename, file_content, audio.content_type)}
        
        print(f"Calling transcribe endpoint with files: {files.keys()}")
        
        async with httpx.AsyncClient() as client:
            transcribeResponse = await client.post(transribeEndpoint, files=files)
            print(f"Transcribe response status: {transcribeResponse.status_code}")
            print(f"Transcribe response: {transcribeResponse.text}")
            
            if transcribeResponse.status_code != 200:
                return JSONResponse(content={"error": f"Transcription failed: {transcribeResponse.text}"}, status_code=500)
            
            transcribe_data = transcribeResponse.json()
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
            
            ttsResponse = await client.post(ttsEndpoint, json=tts_data)
            print(f"TTS response status: {ttsResponse.status_code}")
            print(f"TTS response: {ttsResponse.text}")
            
            if ttsResponse.status_code != 200:
                return JSONResponse(content={"error": f"TTS generation failed: {ttsResponse.text}"}, status_code=500)
            
            tts_response_data = ttsResponse.json()
            audioUrl = tts_response_data.get("audioUrl", "")
            if not audioUrl:
                return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)
                
            return JSONResponse(content={"audioUrl": audioUrl, "transcribedText": text}, status_code=200)
            
    except Exception as e:
        print(f"Exception in tts_echo: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500) 


    # {"voice_id":"en-UK-ruby","style":"Promo","multiNativeLocale":"en-US"}
    # {"voice_id":"en-IN-arohi","style":"Conversational"}


histories = {}
@router.post('/llm/query')
async def llm_query(audio: UploadFile = File(...)):
    try:
        print(f"llm/query endpoint hit - Received file: {audio.filename}")
        print(f"File content type: {audio.content_type}")
        print(f"File size: {audio.size}")
        
        transribeEndpoint = "http://localhost:5000/transcribe"
        ttsEndpoint = "http://localhost:5000/server"
        
        file_content = await audio.read()
        print(f"File content length: {len(file_content)}")
        
        files = {'audio': (audio.filename, file_content, audio.content_type)}
        
        print(f"Calling transcribe endpoint with files: {files.keys()}")
        
        async with httpx.AsyncClient() as client:
            transcribeResponse = await client.post(transribeEndpoint, files=files)
            # print(f"Transcribe response status: {transcribeResponse.status_code}")
            print(f"Transcribe response: {transcribeResponse.text}")
            
            if transcribeResponse.status_code != 200:
                return JSONResponse(content={"error": f"Transcription failed: {transcribeResponse.text}"}, status_code=500)
            
            transcribe_data = transcribeResponse.json()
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
                llm = genai.Client(api_key=os.getenv('GOOGLE_GENAI_API_KEY'))
                
                history_for_gemini = []
                for msg in histories:
                    if msg["role"] == "user":
                        history_for_gemini.append(types.Content(role="user", parts=[types.Part(text=msg["content"])]))
                    elif msg["role"] == "model":
                        history_for_gemini.append(types.Content(role="model", parts=[types.Part(text=msg["content"])]))
                
                chat = llm.chats.create(
                    model="gemini-1.5-flash",
                    config=types.GenerateContentConfig(
                        system_instruction="You are an helpful cat-themed AI Assistant and your name is wimsy."
                    ),
                    history=history_for_gemini
                )

                response = chat.send_message(query)
                response = response.text
                # Store history in our format
                histories.append({"role": "user", "content": query})
                histories.append({"role": "model", "content": response})
                # print(histories)  
                print(f"LLM response: {response}")
                
            except Exception as e:
                print(f"Exception in llm_query: {str(e)}")
                import traceback
                traceback.print_exc()
                return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500)

            tts_data = {
                "text": response,
                "voice_id": "en-IN-arohi",
                "style": "Conversational"
            }
            print(f"Calling TTS endpoint with LLM Response data: {tts_data}")
            
            ttsResponse = await client.post(ttsEndpoint, json=tts_data)
            print(f"TTS response status: {ttsResponse.status_code}")
            print(f"TTS response: {ttsResponse.text}")
            
            if ttsResponse.status_code != 200:
                return JSONResponse(content={"error": f"TTS generation failed: {ttsResponse.text}"}, status_code=500)
            
            tts_response_data = ttsResponse.json()
            audioUrl = tts_response_data.get("audioUrl", "")
            if not audioUrl:
                return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)
                
            return JSONResponse(content={"audioUrl": audioUrl, "LLM_Response": response}, status_code=200)
            
    except Exception as e:
        print(f"Exception in tts_echo: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500) 

@router.post('/agent/chat/{session_id}')
async def agent_chat(session_id: str, request: ChatRequest):
    ttsEndpoint = "http://localhost:5000/server"

    try:
                query = request.userRes if request.userRes else ""
                if not query:
                    return JSONResponse(content={"error": "Query cannot be empty"}, status_code=400)


                print(f"LLM query received: {query}")
                if not query:
                    return JSONResponse(content={"error": "Query cannot be empty"}, status_code=400)
                try:
                    llm = genai.Client(api_key=os.getenv('GOOGLE_GENAI_API_KEY'))
                    
                    history_for_gemini = []
                    if(session_id in histories):
                        for msg in histories[session_id]:
                            if msg["role"] == "user":
                                history_for_gemini.append(types.Content(role="user", parts=[types.Part(text=msg["content"])]))
                            elif msg["role"] == "model":
                                history_for_gemini.append(types.Content(role="model", parts=[types.Part(text=msg["content"])]))
                    else:
                        histories[session_id] = []
                    
                    chat = llm.chats.create(
                        model="gemini-2.0-flash",
                        config=types.GenerateContentConfig(
                            system_instruction="You are an helpful cat-themed AI Assistant and your name is wimsy. Ensure that every response you generate is not more than 3000 characters."
                        ),
                        history=history_for_gemini
                    )

                    response = chat.send_message(query)
                    response = response.text
                    # Store history in our format
                    histories[session_id].append({"role": "user", "content": query})
                    histories[session_id].append({"role": "model", "content": response})
                    # print(histories)  
                    print(f"LLM response: {response}")
                    
                except Exception as e:
                    print(f"Exception in llm_query: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    fallbackMsg = "Sorry, I am unable to process your request at the moment. Please try again later."
                    async with httpx.AsyncClient() as client:
                        errorAudioUrl = await client.post(ttsEndpoint, json={"text": fallbackMsg, "voice_id": "en-IN-arohi", "style": "Conversational"})
                        audioUrl = errorAudioUrl.json().get("audioUrl", "")
                        if not audioUrl:
                            return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)

                        return JSONResponse(content={"error": f"Unexpected error: {str(e)}", "audioUrl": audioUrl}, status_code=200)

                tts_data = {
                    "text": response,
                    "voice_id": "en-IN-arohi",
                    "style": "Conversational"
                }
                print(f"Calling TTS endpoint with LLM Response data: {tts_data}")
                
                async with httpx.AsyncClient() as client:
                    ttsResponse = await client.post(ttsEndpoint, json=tts_data)
                    print(f"TTS response status: {ttsResponse.status_code}")
                    print(f"TTS response: {ttsResponse.text}")
                    
                    if ttsResponse.status_code != 200:
                        return JSONResponse(content={"error": f"TTS generation failed: {ttsResponse.text}"}, status_code=500)
                    
                    tts_response_data = ttsResponse.json()
                    audioUrl = tts_response_data.get("audioUrl", "")
                    if not audioUrl:
                        return JSONResponse(content={"error": "No audio URL found in TTS response"}, status_code=400)
                        
                    return JSONResponse(content={"audioUrl": audioUrl, "LLM_Response": response}, status_code=200)
                
    except Exception as e:
        print(f"Exception in tts_echo: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(content={"error": f"Unexpected error: {str(e)}"}, status_code=500) 


@router.post('/llmStream')
async def llmStream(request: dict):
    from fastapi.responses import StreamingResponse
    
    try:
        query = request.get('query', '')
        session = request.get('session', '')
        
        if not query:
            return JSONResponse(content={"error": "No query provided"}, status_code=400)
            
        print(f"LLM Stream Query: {query}")
        print(f"Session: {session}")
        
        llm = genai.Client(api_key=os.getenv('GOOGLE_GENAI_API_KEY'))
        chat = llm.chats.create(
            model="gemini-2.0-flash",
            config=types.GenerateContentConfig(
                system_instruction="You are a helpful cat-themed AI Assistant named Wimsy. Keep responses concise and friendly."
            )
        )
        
        async def generate_stream():
            try:
                response = chat.send_message_stream(query)
                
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