let audioCtx, source, processor, micStream;
let isRecording = false;
let websocket = null;
let sessionId;

function getSessionId() {
    const params = new URLSearchParams(window.location.search);
    let id = params.get("session");
    if (!id) {
        id = ([1e7]+-1e3+-4e3+-8e3+-1e11).replace(/[018]/g, c =>
          (c ^ crypto.getRandomValues(new Uint8Array(1))[0] & 15 >> c / 4).toString(16)
        );
        params.set("session", id);
        window.history.replaceState({}, "", `${location.pathname}?${params}`);
    }
    return id;
}

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    const recordButton = document.getElementById('record');
    const micInstruction = document.getElementById('micInstruction');
    const chats = document.querySelector('.chats');
    const echoBotStartButton = document.getElementById('startBtn');
    const getKeys = document.querySelector('.getKeys');
    const submitKeys = document.getElementById('submitKeys');
    const mainBody = document.querySelector('.mainBody');
    const getKeyForm = document.getElementById('KeyForm');
    
    // Use only button click handler instead of form submission
    if (submitKeys) {
        console.log("Submit button found, adding click event listener...");
        
        submitKeys.addEventListener('click', async () => {
            console.log("Submit button clicked directly!");
            console.log("Gathering form data manually...");
            
            try {
                // Get input values directly
                const geminiKey = document.querySelector('input[name="gemini_api_key"]').value.trim();
                const murfKey = document.querySelector('input[name="murf_api_key"]').value.trim();
                const assemblyKey = document.querySelector('input[name="assembly"]').value.trim();
                const tavilyKey = document.querySelector('input[name="tavily_api_key"]').value.trim();
                const openWeatherKey = document.querySelector('input[name="openweather_api_key"]').value.trim();
                
                // Validate all fields are filled
                if (!geminiKey || !murfKey || !assemblyKey || !tavilyKey || !openWeatherKey) {
                    console.error("All fields are required");
                    submitKeys.textContent = "All fields required";
                    submitKeys.classList.remove("bg-orange-400");
                    submitKeys.classList.add("bg-red-500");
                    setTimeout(() => {
                        submitKeys.textContent = "Submit";
                        submitKeys.classList.remove("bg-red-500");
                        submitKeys.classList.add("bg-orange-400");
                    }, 2000);
                    return;
                }
                
                console.log("Input values extracted:", {
                    geminiKey,
                    murfKey,
                    assemblyKey,
                    tavilyKey,
                    openWeatherKey
                });
                
                const keys = {
                    GeminiKey: geminiKey,
                    MurfKey: murfKey,
                    AssemblyKey: assemblyKey,
                    TavilyKey: tavilyKey,
                    OpenWeatherKey: openWeatherKey,
                };
                
                console.log("Keys to be sent:", keys);
                console.log("Sending fetch request to /keys...");
                
                // Use full URL to avoid any path issues
                const baseUrl = window.location.origin; 
                // console.log("Base URL:", baseUrl);
                
                // Show loading state
                submitKeys.textContent = "Processing...";
                submitKeys.disabled = true;

                const response = await fetch(`${baseUrl}/keys`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(keys)
                });
                
                console.log('Response status:', response.status);
                
                if(response.status === 200) {
                    const data = await response.json();
                    console.log("API keys submitted successfully:", data);
                    if(data.accept) {
                        submitKeys.textContent = "Success!";
                        submitKeys.classList.remove("bg-orange-400");
                        submitKeys.classList.add("bg-green-500");
                        
                        setTimeout(() => {
                            getKeys.classList.add('hidden');
                            mainBody.classList.remove('opacity-20');
                        }, 1000);
                    } else {
                        submitKeys.textContent = "Invalid Keys";
                        submitKeys.classList.remove("bg-orange-400");
                        submitKeys.classList.add("bg-red-500");
                        setTimeout(() => {
                            submitKeys.textContent = "Submit";
                            submitKeys.classList.remove("bg-red-500");
                            submitKeys.classList.add("bg-orange-400");
                            submitKeys.disabled = false;
                        }, 2000);
                    }
                } else {
                    // Handle non-200 responses
                    console.error("Error response:", response.status);
                    const errorText = await response.text();
                    console.error("Error details:", errorText);
                    
                    submitKeys.textContent = `Error: ${response.status}`;
                    submitKeys.classList.remove("bg-orange-400");
                    submitKeys.classList.add("bg-red-500");
                    setTimeout(() => {
                        submitKeys.textContent = "Submit";
                        submitKeys.classList.remove("bg-red-500");
                        submitKeys.classList.add("bg-orange-400");
                        submitKeys.disabled = false;
                    }, 2000);
                }
            } catch (error) {
                console.error("Error in form submission:", error);
                
                submitKeys.textContent = "Error!";
                submitKeys.classList.remove("bg-orange-400");
                submitKeys.classList.add("bg-red-500");
                
                setTimeout(() => {
                    submitKeys.textContent = "Submit";
                    submitKeys.classList.remove("bg-red-500");
                    submitKeys.classList.add("bg-orange-400");
                    submitKeys.disabled = false;
                }, 2000);
            }
        });
    }

    // Initialize session
    sessionId = getSessionId();

function floatTo16BitPCM(float32Array) {
    const buffer = new ArrayBuffer(float32Array.length * 2);
    const view = new DataView(buffer);
    let offset = 0;
    for (let i = 0; i < float32Array.length; i++, offset += 2) {
        let s = Math.max(-1, Math.min(1, float32Array[i]));
        view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    }
    return buffer;
}

async function startRecording() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        micInstruction.textContent = 'Microphone not supported in this browser';
        micInstruction.className = 'text-sm font-medium text-red-600';
        console.error("navigator.mediaDevices.getUserMedia is not available.");
        return;
    }
    try {
        micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (error) {
        console.error("Microphone access denied.", error);
        micInstruction.textContent = 'Microphone access denied';
        micInstruction.className = 'text-sm font-medium text-red-600';
        return;
    }

    websocket = new WebSocket(wsUrl);

    websocket.onopen = () => {
        micInstruction.textContent = 'Connected. Recording...';
        audioCtx = new AudioContext({ sampleRate: 16000 });
        source = audioCtx.createMediaStreamSource(micStream);
        processor = audioCtx.createScriptProcessor(4096, 1, 1);

        source.connect(processor);
        processor.connect(audioCtx.destination);

        processor.onaudioprocess = (e) => {
            const inputData = e.inputBuffer.getChannelData(0);
            const pcm16 = floatTo16BitPCM(inputData);
            if (websocket && websocket.readyState === WebSocket.OPEN) {
                websocket.send(pcm16);
            }
        };
        isRecording = true;
    };

    websocket.onerror = (error) => {
        console.error("WebSocket Error:", error);
        micInstruction.textContent = "Connection failed. Is the server running?";
        websocket = null;
    };

    websocket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            console.log('WebSocket message received:', data);
            
            if (data.type === 'transcription' && data.transcript) {
                displayRealtimeTranscription(data.transcript, data.end_of_turn || false);
            }
            
            if (data.type === 'ai_thinking') {
                displayAIThinking();
            }
            
            if (data.type === 'ai_response_chunk' && data.text) {
                displayAIResponseChunk(data.text);
            }
            
            if (data.type === 'ai_response_complete') {
                finalizeAIResponse(data.full_text);
            }
            
            if (data.type === 'ai_error') {
                displayAIError(data.message);
            }
            
            if (data.type === 'audio_chunk' && data.audio) {
                handleAudioChunk(data.audio, data.chunk_number);
            }
            
            if (data.type === 'audio_complete') {
                finalizeAudioPlayback(data.total_chunks);
            }
            
            if (data.type === 'audio_error') {
                console.error('❌ Audio generation error:', data.message);
                displayAIError(data.message);
            }
            
        } catch (e) {
            console.log('Non-JSON WebSocket message:', event.data);
        }
    };

    websocket.onclose = () => {
        console.log("WebSocket connection closed.");
        cleanupAudio();
        websocket = null;
    };
}

function stopRecording() {
    if (processor) {
        processor.disconnect();
        processor.onaudioprocess = null;
    }
    if (source) source.disconnect();
    if (audioCtx && audioCtx.state !== 'closed') audioCtx.close();
    if (micStream) {
        micStream.getTracks().forEach(track => track.stop());
    }
    if (websocket && websocket.readyState === WebSocket.OPEN) {
        websocket.close();
        websocket = null;
    }
    isRecording = false;
    micInstruction.textContent = "Recording stopped.";
}

function cleanupAudio() {
    if (processor) {
        processor.disconnect();
        processor.onaudioprocess = null;
        processor = null;
    }
    if (source) {
        source.disconnect();
        source = null;
    }
    if (audioCtx && audioCtx.state !== 'closed') {
        audioCtx.close();
        audioCtx = null;
    }
    if (micStream) {
        micStream.getTracks().forEach(track => track.stop());
        micStream = null;
    }
}

function addAudioMessage(audioUrl, type) {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', type);

    const audioPlayer = document.createElement('audio');
    audioPlayer.controls = true;
    audioPlayer.src = audioUrl;

    messageDiv.appendChild(audioPlayer);
    chats.appendChild(messageDiv);

    if (type === 'received') {
        audioPlayer.play();
    }
    chats.scrollTop = chats.scrollHeight;
}

function displayRealtimeTranscription(transcript, endOfTurn) {
    let transcriptionDiv = document.getElementById('liveTranscription');
    
    if (endOfTurn) {
        if (transcript.trim()) {
            if (transcriptionDiv) {
                transcriptionDiv.classList.remove('text-gray-400');
                transcriptionDiv.classList.add('fromUser', 'text-xs');
                transcriptionDiv.style.backgroundColor = '#fff';
                transcriptionDiv.style.color = '';
                transcriptionDiv.textContent = transcript;
                transcriptionDiv.id = ''; 
                
                chats.scrollTop = chats.scrollHeight;
            } else {
                const userResponseDiv = document.createElement('div');
                userResponseDiv.classList.add('message', 'fromUser', 'text-xs');
                userResponseDiv.textContent = transcript;
                chats.appendChild(userResponseDiv);
                chats.scrollTop = chats.scrollHeight;
            }
        }
        
        transcriptionDiv = null;
    } else {
        if (!transcriptionDiv) {
            transcriptionDiv = document.createElement('div');
            transcriptionDiv.id = 'liveTranscription';
            transcriptionDiv.classList.add('message', 'fromUser', 'text-xs');
            transcriptionDiv.style.backgroundColor = '#f3f4f6';
            transcriptionDiv.style.color = '#9ca3af';
            chats.appendChild(transcriptionDiv);
        }
        
        transcriptionDiv.textContent = transcript;
        
        chats.scrollTop = chats.scrollHeight;
    }
}

let currentAIResponseDiv = null;

function displayAIThinking() {
    currentAIResponseDiv = document.createElement('div');
    currentAIResponseDiv.classList.add('message', 'fromWimsy', 'text-xs');
    currentAIResponseDiv.textContent = 'Thinking...';
    currentAIResponseDiv.style.backgroundColor = '#f3f4f6';
    currentAIResponseDiv.style.color = '#9ca3af';
    chats.appendChild(currentAIResponseDiv);
    chats.scrollTop = chats.scrollHeight;
}

function displayAIResponseChunk(chunk) {
    if (currentAIResponseDiv) {
        if (currentAIResponseDiv.textContent === 'Thinking...') {
            currentAIResponseDiv.textContent = '';
            currentAIResponseDiv.style.backgroundColor = '';
            currentAIResponseDiv.style.color = '';
        }
        
        currentAIResponseDiv.textContent += chunk;
        chats.scrollTop = chats.scrollHeight;
    }
}

function finalizeAIResponse(fullText) {
    if (currentAIResponseDiv) {
        // Render Markdown as HTML for bot bubble
        currentAIResponseDiv.innerHTML = marked.parse(fullText);
        currentAIResponseDiv = null;
        chats.scrollTop = chats.scrollHeight;
    }
}

function displayAIError(errorMessage) {
    if (currentAIResponseDiv) {
        currentAIResponseDiv.textContent = errorMessage;
        currentAIResponseDiv.style.color = '#ef4444';
        currentAIResponseDiv.style.backgroundColor = '';
        currentAIResponseDiv = null;
        chats.scrollTop = chats.scrollHeight;
    } else {
        const errorDiv = document.createElement('div');
        errorDiv.classList.add('message', 'fromWimsy', 'text-xs');
        errorDiv.textContent = errorMessage;
        errorDiv.style.color = '#ef4444';
        chats.appendChild(errorDiv);
        chats.scrollTop = chats.scrollHeight;
    }
}

if (recordButton) {
    recordButton.addEventListener('click', () => {
        if (!isRecording) {
            startRecording();
            recordButton.textContent = "Stop Recording";
            micInstruction.textContent = "Recording...";
        } else {
            stopRecording();
            recordButton.textContent = "Start Recording";
            micInstruction.textContent = "Stopped.";
        }
    });
}

let echoBotStarted = false;
let audioChunks = [];
let audioContext = null;
let playheadTime = 0;
let isPlaying = false;
let wavHeaderSet = true;

if (echoBotStartButton) {
    echoBotStartButton.addEventListener('click', () => {
    if (!echoBotStarted) {
        echoBotStarted = true;
        echoBotStartButton.textContent = 'Stop Bot';
                // Fallback UUID generator for compatibility
                sessionId = 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
                    var r = Math.random() * 16 | 0, v = c === 'x' ? r : (r & 0x3 | 0x8);
                    return v.toString(16);
                });
        const params = new URLSearchParams(window.location.search);
        params.set("session", sessionId);
        window.history.replaceState({}, "", `${location.pathname}?${params}`);
        micInstruction.textContent = "Bot started. Ready to record.";
        // chats.innerHTML = '';
        let transcriptionDiv = document.getElementById('liveTranscription');
        if (transcriptionDiv) transcriptionDiv.textContent = '';
        audioChunks = [];
    } else {
        echoBotStarted = false;
        echoBotStartButton.textContent = 'Start Bot';
        micInstruction.textContent = "Bot stopped.";
        stopRecording();
        cleanupAudio();
        audioChunks = [];
        isPlaying = false;
        wavHeaderSet = true;
        if (audioContext) {
            audioContext.close();
            audioContext = null;
        }
    }
    });
}

function handleAudioChunk(audioBase64, chunkNumber) {
    console.log(`✅ Audio chunk #${chunkNumber} received by client. Length: ${audioBase64.length}`);
    audioChunks[chunkNumber - 1] = audioBase64;
    
    if (chunkNumber === 1) {
        wavHeaderSet = true;
        initializeAudioContext();
        console.log('🎵 First chunk received, waiting for all chunks before playback...');
    }
}

function initializeAudioContext() {
    if (!audioContext) {
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
        playheadTime = audioContext.currentTime;
        wavHeaderSet = true;
        isPlaying = false;
        console.log('🎵 Audio context initialized');
    }
}

function base64ToPCMFloat32(base64) {
    try {
        let binary = atob(base64);
        const offset = wavHeaderSet ? 44 : 0;
        if (wavHeaderSet) {
            console.log('🎵 WAV header detected in first chunk');
        }
        wavHeaderSet = false;
        const length = binary.length - offset;

        const buffer = new ArrayBuffer(length);
        const byteArray = new Uint8Array(buffer);
        for (let i = 0; i < byteArray.length; i++) {
            byteArray[i] = binary.charCodeAt(i + offset);
        }

        const view = new DataView(byteArray.buffer);
        const sampleCount = byteArray.length / 2;
        const float32Array = new Float32Array(sampleCount);

        for (let i = 0; i < sampleCount; i++) {
            const int16 = view.getInt16(i * 2, true);
            float32Array[i] = int16 / 32768;
        }

        return float32Array;
    } catch (error) {
        console.error('❌ Error converting base64 to PCM:', error);
        return null;
    }
}

function playAudioChunk(base64Audio) {
    try {
        if (!audioContext) {
            initializeAudioContext();
        }

        const float32Array = base64ToPCMFloat32(base64Audio);
        if (!float32Array || float32Array.length === 0) {
            console.warn('⚠️ Empty or invalid audio chunk');
            return;
        }

        console.log(`🎵 Playing audio chunk with ${float32Array.length} samples`);

        if (audioContext.state === 'suspended') {
            audioContext.resume();
        }

        const buffer = audioContext.createBuffer(1, float32Array.length, 44100);
        buffer.copyToChannel(float32Array, 0);

        const source = audioContext.createBufferSource();
        source.buffer = buffer;
        source.connect(audioContext.destination);

        const now = audioContext.currentTime;
        if (playheadTime < now) {
            playheadTime = now + 0.05;
        }

        source.start(playheadTime);
        playheadTime += buffer.duration;

        console.log(`🎵 Audio chunk scheduled at ${playheadTime.toFixed(3)}s`);
        isPlaying = true;

    } catch (error) {
        console.error('❌ Error playing audio chunk:', error);
    }
}

function playAllAudioChunks() {
    const validChunks = audioChunks.filter(chunk => chunk);
    if (validChunks.length === 0) {
        console.warn('⚠️ No valid audio chunks to play');
        return;
    }
    
    console.log(`🎵 Playing ${validChunks.length} audio chunks in sequence`);
    
    wavHeaderSet = true;
    
    validChunks.forEach((chunk, index) => {
        if (chunk) {
            setTimeout(() => {
                console.log(`🎵 Playing chunk ${index + 1}/${validChunks.length}`);
                playAudioChunk(chunk);
            }, index * 10);
        }
    });
}

function finalizeAudioPlayback(totalChunks) {
    console.log(`🎵 Audio playback complete. Total chunks: ${totalChunks}`);
    console.log('🎵 Starting playback of all accumulated chunks...');
    
    playAllAudioChunks();
    
    setTimeout(() => {
        audioChunks = [];
        isPlaying = false;
        wavHeaderSet = true;
    }, 2000);
}

}); // End of DOMContentLoaded

const wsProtocol = window.location.protocol === "https:" ? "wss:" : "ws:";
const wsUrl = wsProtocol + "//" + window.location.host + "/ws/audio";
