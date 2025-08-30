# 🐱 WIMSY - 30 Day AI Voice Agent Challenge

<div align="center">
  <img src="https://img.shields.io/badge/Challenge-In%20Progress-blue?style=for-the-badge" alt="Challenge Status"/>
  <img src="https://img.shields.io/badge/Days%20Completed-26%2F30-green?style=for-the-badge" alt="Prog* **Day 25:** 🌦️ **Agent Special Skill – Weather Tool Integration**
  * Added a real-time weather skill to Wimsy using the OpenWeather API
  * Users can ask Wimsy about the current weather in any city
  * The agent fetches live temperature, humidity, wind speed, and more
  * Weather results are delivered in Wimsy's signature cat-like conversational style
  * Demo video posted on LinkedIn

* **Day 26:** 🌍 **Agent Special Skill 2 – Web Search & Trip Planning! 🐾**
  * Added Tavily web search as WIMSY's second special skill for real-time information
  * WIMSY can now fetch up-to-date info about tourist attractions, activities, and more—making it a truly smart trip planner
  * Users can ask WIMSY about the weather in any city (OpenWeather API)
  * WIMSY can search the web for the latest travel info, events, and recommendations (Tavily API)
  * The agent combines weather and web search to suggest personalized trip plans in its signature orange cat style
  * Demo video posted on LinkedIn

* **Day 27:** 🐱 **Revamp UI & Dynamic API Key Config!**
  * Major UI revamp for a more user-friendly and flexible experience
  * Users can now enter their own API keys for Gemini, AssemblyAI, Murf, Tavily, and OpenWeather directly in the UI—no need to edit any .env files!
  * The chat interface activates only after successful key validation
  * Improved error handling and visual feedback for onboarding
  * Demo video posted on LinkedIn

* **Day 28:** 🚀 **Deploy Your AI Voice Agent – WIMSY is Live!**
  * Deployed WIMSY to the cloud using Render's free tier
  * WIMSY is now publicly accessible and ready for real-time conversations
  * Users can enter their own API keys for Gemini, AssemblyAI, Murf, Tavily, and OpenWeather
  * All features, including trip planning and weather/web search, are available in the live app
  * Try it now: [https://wimsy-2-ue4h.onrender.com/](https://wimsy-2-ue4h.onrender.com/)
  * Demo and live link posted on LinkedIn

* **Days 29-30:** Final advanced features and polish coming soon!  <img src="https://img.shields.io/badge/Made%20with-Murf%20AI-orange?style=for-the-badge" alt="Made with Murf AI"/>
  <img src="https://img.shields.io/badge/Transcription-AssemblyAI-purple?style=for-the-badge" alt="AssemblyAI"/>
  <img src="https://img.shields.io/badge/LLM-Gemini--2.0--flash-blue?style=for-the-badge" alt="Gemini LLM"/>
  <img src="https://img.shields.io/badge/Architecture-MVC%20Pattern-red?style=for-the-badge" alt="MVC Architecture"/>
  <img src="https://img.shields.io/badge/Status-Production%20Ready-brightgreen?style=for-the-badge" alt="Production Ready"/>
</div>

This repository documents my journey through the **30-Day AI Voice Agent Challenge** by Murf AI. Follow along as I build a fully functional AI-powered voice companion from scratch, one day at a time!

## 🚀 About WIMSY

**WIMSY** (Wonderfully Intelligent Messaging System, Yay!) is an AI-powered voice agent being built incrementally over 30 days. Each day of this challenge brings a new feature or enhancement to the project.

The goal is to create a voice agent that can:
- Convert text to realistic speech using Murf AI's TTS API
- Record and transcribe audio using AssemblyAI
- Provide live real-time transcription during recording
- Upload and process audio files
- Interact with users through a clean, intuitive interface
- Demonstrate the power of modern voice technology

### ✨ Key Features (So Far)

- **Real-time Voice Streaming:** WebSocket-based audio streaming from client to server
- **Live Transcription:** AssemblyAI streaming SDK for real-time speech-to-text
- **Turn Detection:** Automatic detection when user stops speaking for conversation flow
- **Streaming LLM Responses:** Real-time AI text generation with Gemini 2.0 Flash
- **Streaming TTS:** Murf AI WebSocket integration for real-time text-to-speech
- **Seamless Audio Playback:** Client-side streaming audio playback as chunks arrive
- **Complete Voice Pipeline:** End-to-end voice conversation with all components integrated
- **Agent Persona:** Customizable AI personalities (WIMSY the Orange Cat trip planner)
- **Production Architecture:** Clean MVC pattern with controllers, services, and tools separation
- **Single Application Design:** Unified FastAPI app serving both API and web interface
- **Session-based Chat History:** Persistent conversation memory across interactions
- **Modern UI/UX:** Responsive design with real-time feedback and intuitive controls
- **Special Skills Integration:** Weather data (OpenWeather API) and web search (Tavily API)
- **Trip Planning Agent:** Combines weather + web search for comprehensive travel recommendations
- **Super Clean Codebase:** Zero redundancy, minimal dependencies, production-ready structure

## 🛠️ Built With

* **Backend Framework:** [Python 3](https://www.python.org/) with [FastAPI](https://fastapi.tiangolo.com/)
* **Architecture:** Clean MVC Pattern with Controllers, Services, and Tools separation
* **Frontend:** HTML5, CSS3, [JavaScript ES6+](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
* **Template Engine:** [Jinja2](https://jinja.palletsprojects.com/) for server-side rendering
* **Styling:** [Tailwind CSS](https://tailwindcss.com/) (via CDN) for modern responsive design
* **Voice Technology:** [Murf AI API](https://murf.ai/api) with WebSocket streaming for Text-to-Speech
* **Speech Recognition:** [AssemblyAI](https://www.assemblyai.com/) streaming SDK for real-time Speech-to-Text
* **AI Language Model:** [Google Gemini 2.5 Flash](https://ai.google.dev/) with streaming responses and tool calling
* **Weather Data:** [OpenWeather API](https://openweathermap.org/api) for real-time weather information
* **Web Search:** [Tavily API](https://tavily.com/) for real-time web search and information retrieval
* **Real-time Communication:** WebSockets for live audio streaming and bidirectional communication
* **Turn Detection:** AssemblyAI's built-in turn detection for conversation flow management
* **Audio Streaming:** Base64 encoded audio chunks for seamless client-side playback
* **Environment Management:** [Python venv](https://docs.python.org/3/library/venv.html) for dependency isolation
* **API Design:** RESTful endpoints with WebSocket integration for real-time features

## 🏁 Getting Started

To get WIMSY running locally, follow these steps:

### Prerequisites

* Python 3.8+
* A Murf AI API key (sign up at [murf.ai](https://murf.ai))
* An AssemblyAI API key (sign up at [assemblyai.com](https://www.assemblyai.com/))
* A Google Generative AI API key (sign up at [ai.google.dev](https://ai.google.dev/))
* An OpenWeather API key (sign up at [openweathermap.org](https://openweathermap.org/api))
* A Tavily API key (sign up at [tavily.com](https://tavily.com/))
* Modern web browser with microphone access

### Installation

1. **Clone the repository**
   ```sh
   git clone https://github.com/Pramit3129/WIMSY.git
   ```

2. **Set up environment variables**
   ```sh
   # Create a .env file in the backend directory
   echo "MURF_AI_API_KEY=your_murf_api_key_here" > backend/.env
   echo "ASSEMBLY_AI_API_KEY=your_assemblyai_api_key_here" >> backend/.env
   echo "GOOGLE_GENAI_API_KEY=your_google_genai_api_key_here" >> backend/.env
   echo "OPENWEATHER_API_KEY=your_openweather_api_key_here" >> backend/.env
   echo "TAVILY_API_KEY=your_tavily_api_key_here" >> backend/.env
   ```

3. **Setup and Run**
   ```sh
   # Navigate to the backend directory
   cd backend

   # Create and activate a virtual environment
   python3 -m venv venv
   source venv/bin/activate

   # Install Python dependencies
   pip install -r requirements.txt

   # Run the FastAPI server
   uvicorn main:app --host 0.0.0.0 --port 5000 --reload
   ```
   
   **That's it!** 🎉 
   
   The application will be running at `http://localhost:5000` - WIMSY serves both the API and the web interface from a single unified application.

## 📈 Challenge Progress

* **Day 1:** 🏗️ **Project Foundation**
  * Set up FastAPI backend server
  * Created a simple HTML/JS frontend
  * Established client-server communication
  * Applied proper project structure

* **Day 2:** 🔊 **Text-to-Speech Integration**
  * Implemented `/server` endpoint for TTS
  * Added Pydantic models for request validation
  * Integrated Murf AI's REST TTS API
  * Set up secure environment variables for API keys

* **Day 3:** 🎨 **UI Enhancement & CORS Setup**
  * Added responsive UI with Tailwind CSS
  * Implemented CORS to allow cross-origin requests
  * Enhanced error handling in API endpoints
  * Added loading animations and visual feedback

* **Day 4:** 🎤 **Echo Bot Implementation**
  * Created an Echo Bot that records user's voice
  * Implemented MediaRecorder API for browser audio recording
  * Added recording timer and visual indicators
  * Built audio playback functionality

* **Day 5:** 📤 **Audio Upload Feature**
  * Created backend endpoint to receive and save audio files
  * Implemented frontend audio upload functionality
  * Added upload progress bar with visual feedback
  * Enhanced UX with success/error notifications
  * Properly managed microphone resources

* **Day 6:** 🎯 **Server-Side Transcription**
  * Integrated AssemblyAI for speech-to-text conversion
  * Created `/transcribe` endpoint for audio file transcription
  * Added live real-time transcription during recording
  * Implemented WebSocket streaming for continuous transcription
  * Built persistent transcript history with clear functionality
  * Enhanced UI with transcription display and management controls

* **Day 7:** ✨ **Echo Bot v2 — Murf AI Voice Playback & Transcript Display**
  * Created `/tts/echo` endpoint to accept audio, transcribe it, and generate Murf AI voice
  * Integrated AssemblyAI for transcription and Murf AI for voice synthesis
  * Frontend now plays back Murf-generated audio instead of the original recording
  * Transcript of each recording is displayed in the UI for every session
  * Enhanced user experience with real-time feedback and professional voice output
  * Demo ready for sharing and public feedback

* **Day 8:** 🧠 **Gemini LLM Integration**
  * Created `/llm/query` endpoint for AI text generation
  * Integrated Google's Gemini 2.5 Flash model for natural language responses
  * Customized system instructions for cat-themed AI assistant persona
  * Added robust error handling and validation
  * Implemented proper API key security with environment variables
  * Set up for future conversational features and voice agent intelligence

* **Day 9:** 🗣️ **LLM Audio Chat Integration**
  * Updated `/llm/query` endpoint to accept audio input
  * Orchestrated STT → LLM → TTS pipeline for spoken queries and AI voice replies
  * Frontend plays Murf-generated LLM response audio in the UI
  * Achieved seamless voice-to-voice AI conversation
  * Demo video posted on LinkedIn

* **Day 10:** 🗂️ **Conversational Chat History with Session IDs**
  * Created `/agent/chat/{session_id}` endpoint for session-based chat history
  * Chat history stored in a global in-memory dictionary for each session
  * Each session remembers previous messages for contextual LLM responses
  * UI stores session ID in the URL and auto-restarts recording after each reply
  * Achieved a complete working conversational bot with persistent memory
  * Demo video posted on LinkedIn


* **Day 11:** 🛡️ **Robust Error Handling & Fallback Responses**
  * Added comprehensive try-catch blocks throughout backend endpoints
  * Implemented graceful error handling for STT, LLM, and TTS failures
  * Created fallback audio responses: "Sorry, I am unable to process your request at the moment"
  * Enhanced frontend error handling with user-friendly messages
  * Tested error scenarios by simulating API key failures and service outages
  * Improved application reliability and user experience

* **Day 12:** 🎨 **UI Revamp & Conversational Agent Focus**
  * Removed Echo Bot and initial TTS sections from the UI
  * Revamped the interface to focus only on the conversational agent
  * Combined Start/Stop recording into a single smart button
  * Added animation and made the record button more prominent
  * Audio playback is now seamless and automatic
  * Improved layout, spacing, and color scheme for a modern look
  * Responsive design for all devices
  * Demo screenshot/video posted on LinkedIn


* **Day 13:** 📚 **Comprehensive Documentation & Setup Guide**
  * Created a detailed README.md covering project overview, architecture, and features
  * Added step-by-step instructions for backend and frontend setup
  * Documented all required environment variables and API keys
  * Included project structure and technology stack
  * Added screenshots for visual reference
  * Made the project easy to run and contribute to
  * Demo screenshot posted on LinkedIn

* **Day 14:** 🏗️ **Backend Architecture Refactoring**
  * Implemented Model-View-Controller (MVC) pattern for better code organization
  * Created dedicated Controllers for handling HTTP requests and WebSocket connections
  * Separated business logic into Service layers (TTS, Transcription, LLM, File, History)
  * Enhanced code maintainability and scalability with proper separation of concerns
  * Maintained 100% backward compatibility - all functionality preserved
  * Improved error handling and code reusability across the application

* **Day 15:** 🧹 **Codebase Cleanup & Single Application Architecture**
  * Unified frontend and backend into a single FastAPI application
  * Migrated HTML/CSS/JS to Jinja2 templates and static file serving
  * Removed separate frontend directory and Node.js dependencies
  * Eliminated CORS complexity by serving everything from one application
  * Cleaned up duplicate files, temporary debugging scripts, and unused assets
  * Achieved a super clean, production-ready codebase structure
  * Simplified deployment to a single application instead of two separate services

* **Day 16:** � **Streaming Audio Implementation**
  * Record and stream audio data from client to server using WebSockets
  * Built on existing recording logic to send audio chunks at regular intervals
  * Server receives binary audio data over WebSocket connection
  * Audio data saved to file for processing
  * Established real-time audio streaming pipeline foundation

* **Day 17:** � **WebSockets & AssemblyAI Streaming Transcription**
  * Integrated AssemblyAI's Python SDK for streaming audio transcription
  * Connected WebSocket audio stream to AssemblyAI real-time processing
  * Implemented live transcription of streaming audio data
  * Real-time speech-to-text processing without file uploads
  * Enhanced user experience with instant transcription feedback

* **Day 18:** � **Turn Detection with AssemblyAI**
  * Implemented AssemblyAI's turn detection for conversation management
  * WebSocket notifications when user stops talking
  * Transcription displayed in UI at end of each turn
  * Enhanced conversation flow with automatic turn management
  * Improved user interaction timing and response handling

* **Day 19:** 🌊 **Streaming LLM Responses**
  * Made LLM stream responses for real-time text generation
  * Final transcript from AssemblyAI sent to LLM API for streaming
  * Accumulated and logged streaming responses from Gemini
  * Foundation for real-time conversational AI responses
  * Enhanced responsiveness and user engagement

* **Day 20:** 🎵 **Murf WebSockets Integration**
  * Connected LLM streaming responses to Murf TTS via WebSockets
  * Murf returns audio in base64 format for real-time processing
  * Base64 encoded audio logged to console for verification
  * Real-time text-to-speech pipeline established
  * Demo screenshot of base64 audio posted on LinkedIn

* **Day 21:** 📤 **Streaming Audio Data to Client**
  * Implemented audio data streaming from server to client
  * Base64 audio chunks sent over WebSockets to frontend
  * Audio chunks accumulated in client-side array
  * Real-time audio delivery pipeline completed
  * Foundation for seamless audio playback experience

* **Day 22:** 🔊 **Playing Streaming Audio**
  * Implemented seamless audio playback as chunks arrive
  * Audio played in real-time from accumulated base64 chunks
  * Optimized for smooth, continuous audio experience
  * Enhanced user experience with immediate audio response
  * Completed real-time audio streaming and playback pipeline

* **Day 23:** � **Complete Voice Agent Integration**
  * Connected all pipeline components for end-to-end functionality
  * Complete flow: Query → Transcription → LLM → TTS → Audio Streaming
  * Integrated chat history management with session persistence
  * Full conversational agent with voice input/output
  * Working voice agent demo video posted on LinkedIn

* **Day 24:** 🎭 **Agent Persona Implementation**
  * Added customizable persona of Wimsy- Orange Cat to the AI agent
  * Enhanced system prompts with character-specific instructions
  * Personality-driven responses and conversation style
  * Examples: Pirate, Cowboy, Robot, or custom personas
  * Improved user engagement through character interaction

* **Day 25:** 🌦️ **Agent Special Skill – Weather Tool Integration**
  * Added a real-time weather skill to Wimsy using the OpenWeather API
  * Users can ask Wimsy about the current weather in any city
  * The agent fetches live temperature, humidity, wind speed, and more
  * Weather results are delivered in Wimsy’s signature cat-like conversational style
  * Demo video posted on LinkedIn

* **Day 26:** 🌍 **Agent Special Skill 2 – Web Search & Trip Planning! 🐾**
  * Added Tavily web search as WIMSY's second special skill for real-time information
  * WIMSY can now fetch up-to-date info about tourist attractions, activities, and more—making it a truly smart trip planner
  * Users can ask WIMSY about the weather in any city (OpenWeather API)
  * WIMSY can search the web for the latest travel info, events, and recommendations (Tavily API)
  * The agent combines weather and web search to suggest personalized trip plans in its signature orange cat style
  * Demo video posted on LinkedIn

* **Day 27:** 🐱 **Revamp UI & Dynamic API Key Config!**
  * Major UI revamp for a more user-friendly and flexible experience
  * Users can now enter their own API keys for Gemini, AssemblyAI, Murf, Tavily, and OpenWeather directly in the UI—no need to edit any .env files!
  * The chat interface activates only after successful key validation
  * Improved error handling and visual feedback for onboarding
  * Demo video posted on LinkedIn

* **Day 28:** 🚀 **Deploy Your AI Voice Agent – WIMSY is Live!**
  * Deployed WIMSY to the cloud using Render's free tier
  * WIMSY is now publicly accessible and ready for real-time conversations
  * Users can enter their own API keys for Gemini, AssemblyAI, Murf, Tavily, and OpenWeather
  * All features, including trip planning and weather/web search, are available in the live app
  * Try it now: [https://wimsy-2-ue4h.onrender.com/](https://wimsy-2-ue4h.onrender.com/)
  * Demo and live link posted on LinkedIn

* **Day 29:** 🏁 **Final Documentation & Project Summary**
  * Comprehensive README update to reflect all features and architecture
  * Marked project as production-ready with robust error handling and clean codebase
  * Added detailed summary and description for challenge submission
  * All features, integrations, and deployment steps are now fully documented
  * No blog post for today; focus is on finalizing documentation and polish

* **Day 30:** Final advanced features and polish coming soon!

## 🏆 Final Project Summary & Description

**WIMSY** is a production-ready, AI-powered voice agent built over 30 days as part of the Murf AI challenge. The project demonstrates a complete end-to-end voice pipeline, integrating state-of-the-art technologies for speech recognition, text-to-speech, and conversational AI. WIMSY features a modular, scalable architecture using FastAPI and the MVC pattern, with a modern, responsive frontend powered by Tailwind CSS and JavaScript.

Key highlights:
- Real-time voice streaming and transcription using AssemblyAI
- Streaming LLM responses with Gemini 2.0 Flash
- Seamless text-to-speech via Murf AI WebSockets
- Special skills: weather (OpenWeather API) and web search (Tavily API)
- Trip planning agent persona with customizable character
- Dynamic API key management from the UI
- Unified backend/frontend application for easy deployment
- Production-grade error handling, session management, and code organization

WIMSY is designed for extensibility, with a clean separation of concerns and modular tools for adding new agent skills. The project is fully documented, easy to set up, and ready for real-world use or further research. All challenge milestones, features, and architectural decisions are captured in this README for future reference and inspiration.

## 📝 Project Structure

```
WIMSY/                          # Root directory
├── WIMSY-AI_VOICE_AGENT/      # Single unified FastAPI application (refactored)
│   ├── controllers/           # 🎮 Route handlers (MVC Controllers)
│   │   ├── websocket_controller.py   # WebSocket endpoints
│   │   └── voice_agent_controller.py # Main voice agent orchestrator
│   ├── services/              # 🔧 Business logic layer (MVC Services)
│   │   ├── assembly_ai_service.py    # AssemblyAI integration
│   │   ├── gemini_service.py         # Gemini LLM integration
│   │   └── murf_service.py           # Murf AI TTS integration
│   ├── tools/                 # 🛠️ Agent special skills
│   │   ├── weather_tool.py           # OpenWeather API integration
│   │   ├── web_search_tool.py        # Tavily web search integration
│   │   └── math_tool.py              # Basic math operations
│   ├── templates/             # 📄 Jinja2 HTML templates
│   │   └── index.html                # Main web interface
│   ├── static/               # 🎨 Static assets served by FastAPI
│   │   ├── css/                      # Stylesheets
│   │   ├── js/                       # JavaScript files
│   │   └── images/                   # UI assets and images
│   ├── public/               # 📁 File uploads & temporary storage
│   ├── main.py              # 🚀 FastAPI application entry point
│   ├── api_routes.py        # 🛣️ Main router configuration
│   ├── transciber.py        # 🎤 WebSocket transcription logic (refactored)
│   ├── transciber_original.py # 📦 Original version (backup)
│   ├── requirements.txt     # 📦 Python dependencies (optimized)
│   ├── .gitignore          # 🚫 Git ignore rules
│   ├── REFACTOR_SUMMARY.md # � Architecture documentation
│   └── CLEANUP_REPORT.md   # 🧹 Cleanup details
├── .env                     # � Environment variables (not in repo)
└── README.md               # 📚 Project documentation
```

### 🏗️ **Architecture Highlights:**

- **Clean MVC Pattern:** Proper separation between Controllers (routes), Services (business logic), and Tools (special skills)
- **Super Clean Codebase:** Eliminated 12+ redundant files, optimized from 33 to 11 essential dependencies
- **Production-Ready:** Zero redundancy, proper error handling, and scalable architecture
- **Modular Tools System:** Easy to add new special skills for the agent
- **Single Application Design:** No separate frontend - everything served by FastAPI for optimal performance
- **Template-based UI:** Jinja2 templates for server-side rendering with SEO benefits
- **Optimized Static Serving:** CSS, JS, and images served directly by FastAPI with caching
- **Microservices-Ready:** Modular services architecture easily adaptable to microservices
- **Scalable WebSocket Management:** Production-ready concurrent connection handling
- **Security-First Design:** Built-in rate limiting, input validation, and secure practices

## 🔮 Future Enhancements (Days 25-30)

* **Advanced AI Features:**
  * Multi-modal AI with vision and document processing capabilities
  * Custom AI model fine-tuning for domain-specific conversations
  * Advanced conversation flow management with branching dialogues
  * Integration with external knowledge bases and APIs
  
* **Enterprise Features:**
  * Multi-tenant architecture with user management
  * Advanced analytics dashboard with conversation insights
  * A/B testing framework for UI/UX optimization
  * Integration with CRM and customer support systems
  
* **Voice & Audio Innovations:**
  * Real-time voice cloning and personalization
  * Multi-language support with automatic language detection
  * Advanced audio effects and voice modulation
  * Support for multiple speakers and conversation participants
  
* **Scalability & Performance:**
  * Kubernetes deployment with auto-scaling
  * Redis-based session management and caching
  * CDN integration for global content delivery
  * Advanced load balancing and failover mechanisms

* **Developer & Operations:**
  * Comprehensive API documentation with interactive examples
  * Full test coverage with unit, integration, and E2E tests
  * CI/CD pipeline with automated testing and deployment
  * Infrastructure as Code (IaC) with Terraform

---

<div align="center">
  <h3>🐾 Follow my 30-day challenge journey on <a href="https://www.linkedin.com/in/pramit-manna-651350307/">LinkedIn</a>! 🐾</h3>
</div>