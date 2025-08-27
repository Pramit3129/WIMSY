import asyncio
import json
import os
import time
import requests
from dotenv import load_dotenv
import assemblyai as aai
from google import genai
from google.genai import types
from assemblyai.streaming.v3 import (
    StreamingClient, StreamingClientOptions,
    StreamingParameters, StreamingSessionParameters,
    StreamingEvents, BeginEvent, TurnEvent,
    TerminationEvent, StreamingError
)
from fastapi import WebSocket
from tavily import TavilyClient

load_dotenv()

assemblyAiAPIKEY = os.getenv("ASSEMBLY_AI_API_KEY")
GeminiAPIKEY = os.getenv("GOOGLE_GENAI_API_KEY")
OpenWeatherAPIKEY = os.getenv("OPENWEATHER_API_KEY")

aai.settings.api_key = assemblyAiAPIKEY

system_instruction = """You are Wimsy, a friendly and helpful Orange cat voice assistant.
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

"""
# Initialize Gemini client
gemini_client = genai.Client(api_key=GeminiAPIKEY)


grounding_tool = types.Tool(
    google_search=types.GoogleSearch()
)


def get_current_temperature(CityName: str) -> dict:
    """Gets the current real-time temperature for a specific city
    Use this tool whenever a user asks about the weather or temperature in a particular place.

    Args:
        CityName (str): The city for the weather lookup.
                         For example: "Kolkata" or "Mumbai".

    Returns:
        A dictionary containing the temperature and unit, e.g., {"temperature": 32, "unit": "Celsius"}.
    """
    try:
        if not OpenWeatherAPIKEY:
            print("OpenWeather API key not found. Using mock data.")
            return {"temperature": 25, "unit": "Celsius", "description": "Clear sky", "humidity": 60}

        print(f"--- Tool Executed: get_current_temperature(CityName='{CityName}') ---")

        # OpenWeather API endpoint
        base_url = "http://api.openweathermap.org/data/2.5/weather"
        
        # Parameters for the API request
        params = {
            'q': CityName,
            'appid': OpenWeatherAPIKEY,
            'units': 'metric'  # Get temperature in Celsius
        }
        
        # Make the API request
        response = requests.get(base_url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            temperature = round(data['main']['temp'])
            description = data['weather'][0]['description'].title()
            humidity = data['main']['humidity']
            feels_like = round(data['main']['feels_like'])
            pressure = data['main']['pressure']
            wind_speed = data['wind'].get('speed', 0)
            
            result = {
                "temperature": temperature,
                "unit": "Celsius",
                "description": description,
                "humidity": humidity,
                "feels_like": feels_like,
                "pressure": pressure,
                "wind_speed": wind_speed,
                "location": data['name'] + ", " + data['sys']['country']
            }
            
            print(f"Weather data retrieved for {result['location']}: {temperature}°C, {description}")
            return result
            
        elif response.status_code == 404:
            print(f"Location '{CityName}' not found. Using default data.")
            return {
                "temperature": 25, 
                "unit": "Celsius", 
                "description": "Location not found", 
                "error": f"Could not find weather data for '{CityName}'"
            }
        elif response.status_code == 401:
            print(f"OpenWeather API authentication failed. Please check your API key.")
            return {
                "temperature": 25, 
                "unit": "Celsius", 
                "description": "API key error", 
                "error": "Invalid or missing OpenWeather API key"
            }
        else:
            print(f"OpenWeather API error: {response.status_code}. Using mock data.")
            return {"temperature": 25, "unit": "Celsius", "description": "API Error", "humidity": 60}
            
    except requests.exceptions.Timeout:
        print("OpenWeather API request timed out. Using mock data.")
        return {"temperature": 25, "unit": "Celsius", "description": "Request timeout", "humidity": 60}
    except requests.exceptions.RequestException as e:
        print(f"OpenWeather API request failed: {e}. Using mock data.")
        return {"temperature": 25, "unit": "Celsius", "description": "Request failed", "humidity": 60}
    except Exception as e:
        print(f"Unexpected error in get_current_temperature: {e}. Using mock data.")
        return {"temperature": 25, "unit": "Celsius", "description": "Unknown error", "humidity": 60}

def webSearch(query: str) -> list[dict]:
    """Search the web for information using Tavily API
    
    Args:
        query (str): The search query
        
    Returns:
        list[dict]: A list of search results with title, content, and url
    """
    import os
    TavilyAPIKey = os.getenv('TAVILY_API_KEY')
    if not TavilyAPIKey:
        print("Tavily API key not found")
        return [{"error": "Tavily API key not found"}]
    
    print(f"--- Tool Executed: webSearch(query='{query}') ---")
    
    try:
        client = TavilyClient(TavilyAPIKey)
        # TavilyClient.search is synchronous, not async
        response = client.search(query=query, max_results=5)
        
        searchResults = []
        for result in response.get('results', []):
            searchResults.append({
                "title": result.get('title', 'No title'),
                "content": result.get('content', 'No content'),
                "url": result.get('url', 'No URL')
            })
        
        print(f"Web search completed. Found {len(searchResults)} results for query: {query}")
        return searchResults
        
    except Exception as e:
        print(f"Error in webSearch: {e}")
        return [{"error": f"Search failed: {str(e)}"}]

def add(a:float , b:float) -> float:
    print(f"ADD TOOL CALLED WITH a={a}, b={b}")
    return a + b

class AssemblyAIStreamingTranscriber:
    def __init__(self, websocket: WebSocket, loop, sample_rate=16000):
        self.websocket = websocket
        self.loop = loop
        self.murf_ws = None
        self.audio_listener_task = None
        self.murf_context_id = f"wimsy-voice-agent-{int(time.time())}"
        
        # Create a new chat session for each transcriber instance
        self.chat = gemini_client.chats.create(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                tools=[
                    webSearch,
                    add,
                    get_current_temperature
                ]
            )
        )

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
        except Exception as e:
            print(f"Error sending transcription: {e}")

        if event.end_of_turn and event.transcript.strip():
            try:
                self.start_ai_response(event.transcript)
            except Exception as e:
                print(f"Error starting AI response: {e}")

            if not event.turn_is_formatted:
                client.set_params(
                    StreamingSessionParameters(format_turns=True)
                )

    def start_ai_response(self, user_text: str):
        try:
            # Send "Thinking..." status to the client
            asyncio.run_coroutine_threadsafe(
                self.websocket.send_json({"type": "ai_thinking", "message": "Thinking..."}),
                self.loop
            )

            # STEP 1: Send the user message and get the model's full response
            initial_response = self.chat.send_message(user_text)
            
            # Check if the model's response contains a function call request
            function_call = initial_response.candidates[0].content.parts[0].function_call
            
            final_response_stream = None

            if function_call:
                # STEP 2: The model wants to use a tool
                tool_name = function_call.name
                tool_args = {key: value for key, value in function_call.args.items()}

                if tool_name == "get_current_temperature":
                    # STEP 3: Execute our local Python function
                    tool_result = get_current_temperature(**tool_args)
                    
                    # STEP 4: Send the function's result back to the model.
                    # This call will return the final text response as a stream.
                    final_response_stream = self.chat.send_message_stream(
                        content=types.Part.from_tool_response(
                            name=tool_name,
                            response={"result": tool_result}
                        )
                    )
                elif tool_name == "webSearch":
                    # STEP 3: Execute our webSearch function (now synchronous)
                    tool_result = webSearch(**tool_args)
                    
                    # STEP 4: Send the function's result back to the model.
                    final_response_stream = self.chat.send_message_stream(
                        content=types.Part.from_tool_response(
                            name=tool_name,
                            response={"result": tool_result}
                        )
                    )
                elif tool_name == "add":
                    # STEP 3: Execute our add function
                    tool_result = add(**tool_args)
                    
                    # STEP 4: Send the function's result back to the model.
                    final_response_stream = self.chat.send_message_stream(
                        content=types.Part.from_tool_response(
                            name=tool_name,
                            response={"result": tool_result}
                        )
                    )
                else:
                    # Handle cases where the model might request a tool that doesn't exist
                    final_response_stream = self.chat.send_message_stream(
                        content="Sorry, I can't use that tool, meow."
                    )
            else:
                # --- THIS IS THE FIX ---
                # No tool call was made. The 'initial_response' we already have
                # contains the full text. We wrap it in a list to make it
                # iterable, so the 'for' loop below works for both cases.
                final_response_stream = [initial_response]

            # --- This section now processes the FINAL response stream ---
            
            self.murf_context_id = f"wimsy-voice-agent-{int(time.time() * 1000)}"
            
            # Connect to Murf.ai to get ready for Text-to-Speech
            try:
                audio_task = asyncio.run_coroutine_threadsafe(self.start_murf_audio_stream(), self.loop)
                if audio_task.result(timeout=10.0):
                    self.audio_listener_task = asyncio.run_coroutine_threadsafe(self.listen_for_murf_audio_realtime(), self.loop)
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
                        self.send_text_chunk_to_murf(chunk.text),
                        self.loop
                    )
            
            # Finalize the streams
            asyncio.run_coroutine_threadsafe(self.end_murf_audio_stream(), self.loop)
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