
let audioCtx, source, processor, micStream;
let isRecording = false;
let websocket = null;
const recordButton = document.getElementById('record');
const micInstruction = document.getElementById('micInstruction');
const chats = document.querySelector('.chats');
const echoBotStartButton = document.getElementById('startBtn');
let sessionId = getSessionId();

function getSessionId() {
    const params = new URLSearchParams(window.location.search);
    let id = params.get("session");
    if (!id) {
        id = crypto.randomUUID();
        params.set("session", id);
        window.history.replaceState({}, "", `${location.pathname}?${params}`);
    }
    return id;
}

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
    try {
        micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (error) {
        console.error("Microphone access denied.", error);
        micInstruction.textContent = 'Microphone access denied';
        micInstruction.className = 'text-sm font-medium text-red-600';
        return;
    }

    websocket = new WebSocket("ws://localhost:5000/ws/audio");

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
        currentAIResponseDiv.textContent = fullText;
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

let echoBotStarted = false;
let audioChunks = [];
let audioContext = null;
let playheadTime = 0;
let isPlaying = false;
let wavHeaderSet = true;

echoBotStartButton.addEventListener('click', () => {
    if (!echoBotStarted) {
        echoBotStarted = true;
        echoBotStartButton.textContent = 'Stop Bot';
        sessionId = crypto.randomUUID();
        const params = new URLSearchParams(window.location.search);
        params.set("session", sessionId);
        window.history.replaceState({}, "", `${location.pathname}?${params}`);
        micInstruction.textContent = "Bot started. Ready to record.";
        chats.innerHTML = '';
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

function handleAudioChunk(audioBase64, chunkNumber) {
    // Print acknowledgement of audio data being received by the client
    console.log(`✅ Audio chunk #${chunkNumber} received by client. Length: ${audioBase64.length}`);
    // Accumulate base64 chunks in an array
    audioChunks[chunkNumber - 1] = audioBase64;
    
    // Only initialize audio context on first chunk, but don't play yet
    if (chunkNumber === 1) {
        // Reset WAV header flag for new audio session
        wavHeaderSet = true;
        initializeAudioContext();
        console.log('🎵 First chunk received, waiting for all chunks before playback...');
    }
}

// Audio playback functions based on Web Audio API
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
        const offset = wavHeaderSet ? 44 : 0; // Skip WAV header if present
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

        // Resume audio context if suspended
        if (audioContext.state === 'suspended') {
            audioContext.resume();
        }

        // Create audio buffer
        const buffer = audioContext.createBuffer(1, float32Array.length, 44100);
        buffer.copyToChannel(float32Array, 0);

        // Create buffer source
        const source = audioContext.createBufferSource();
        source.buffer = buffer;
        source.connect(audioContext.destination);

        // Schedule playback
        const now = audioContext.currentTime;
        if (playheadTime < now) {
            playheadTime = now + 0.05; // Add small delay to prevent glitches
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
    // Filter out any empty/undefined chunks and play them in sequence
    const validChunks = audioChunks.filter(chunk => chunk);
    if (validChunks.length === 0) {
        console.warn('⚠️ No valid audio chunks to play');
        return;
    }
    
    console.log(`🎵 Playing ${validChunks.length} audio chunks in sequence`);
    
    // Reset the WAV header flag for the new playback session
    wavHeaderSet = true;
    
    // Play each chunk with a small delay to ensure proper sequencing
    validChunks.forEach((chunk, index) => {
        if (chunk) {
            // Small delay between chunks to ensure proper scheduling
            setTimeout(() => {
                console.log(`🎵 Playing chunk ${index + 1}/${validChunks.length}`);
                playAudioChunk(chunk);
            }, index * 10); // 10ms delay between chunks
        }
    });
}

function createWAVHeader(dataLength) {
    const sampleRate = 44100;
    const numChannels = 1;
    const bitsPerSample = 16;
    const byteRate = sampleRate * numChannels * bitsPerSample / 8;
    const blockAlign = numChannels * bitsPerSample / 8;
    
    const header = new ArrayBuffer(44);
    const view = new DataView(header);
    
    // RIFF chunk descriptor
    view.setUint32(0, 0x46464952, false); // "RIFF" in big-endian
    view.setUint32(4, dataLength + 36, true); // File size - 8
    view.setUint32(8, 0x45564157, false); // "WAVE" in big-endian
    
    // fmt sub-chunk
    view.setUint32(12, 0x20746d66, false); // "fmt " in big-endian
    view.setUint32(16, 16, true); // Sub-chunk size (16 for PCM)
    view.setUint16(20, 1, true); // Audio format (1 for PCM)
    view.setUint16(22, numChannels, true); // Number of channels
    view.setUint32(24, sampleRate, true); // Sample rate
    view.setUint32(28, byteRate, true); // Byte rate
    view.setUint16(32, blockAlign, true); // Block align
    view.setUint16(34, bitsPerSample, true); // Bits per sample
    
    // data sub-chunk
    view.setUint32(36, 0x61746164, false); // "data" in big-endian
    view.setUint32(40, dataLength, true); // Data length
    
    return new Uint8Array(header);
}

function finalizeAudioPlayback(totalChunks) {
    console.log(`🎵 Audio playback complete. Total chunks: ${totalChunks}`);
    console.log('🎵 Starting playback of all accumulated chunks...');
    
    // Play all accumulated chunks in sequence
    playAllAudioChunks();
    
    // Reset for next audio session
    setTimeout(() => {
        audioChunks = [];
        isPlaying = false;
        wavHeaderSet = true;
    }, 2000); // Wait 2 seconds before cleanup
}