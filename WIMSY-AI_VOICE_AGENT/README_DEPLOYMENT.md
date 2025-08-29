# 🐱 WIMSY - AI Voice Agent

A friendly Orange cat voice assistant that helps with trip planning using real-time weather data and web search capabilities.

## 🚀 Features

- **Voice Interaction**: Real-time voice input and audio responses
- **Trip Planning**: AI-powered travel recommendations with weather integration
- **Multi-Service Integration**: Uses Gemini, AssemblyAI, Murf.ai, Tavily, and OpenWeather APIs
- **Dynamic API Configuration**: Users provide their own API keys through the UI
- **WebSocket Support**: Real-time bidirectional communication
- **Responsive UI**: Clean, modern interface optimized for voice interaction

## 🏗️ Architecture

- **Backend**: FastAPI with WebSocket support
- **AI Services**: Google Gemini for conversation, AssemblyAI for speech-to-text, Murf.ai for text-to-speech
- **Data Sources**: Tavily for web search, OpenWeather for weather data
- **Frontend**: Vanilla JavaScript with WebSocket client
- **Deployment**: Docker containerized, ready for cloud deployment

## 🛠️ Quick Start

### Prerequisites

- Python 3.11+
- Docker (for containerized deployment)
- API keys for: Gemini, AssemblyAI, Murf.ai, Tavily, OpenWeather

### Local Development

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd WIMSY-AI_VOICE_AGENT
   ```

2. **Install dependencies:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   uvicorn main:app --reload --port 8000
   ```

4. **Access the application:**
   - Open http://localhost:8000
   - Enter your API keys when prompted
   - Start chatting with WIMSY!

### Docker Deployment

1. **Build the image:**
   ```bash
   docker build -t wimsy-voice-agent .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8000:8000 wimsy-voice-agent
   ```

3. **Or use Docker Compose:**
   ```bash
   docker-compose up --build
   ```

### Deploy to Render

1. **Fork this repository to your GitHub account**

2. **Connect to Render:**
   - Go to [Render Dashboard](https://dashboard.render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

3. **Configure the service:**
   - **Environment**: Docker
   - **Region**: Choose your preferred region
   - **Branch**: main
   - **Root Directory**: (leave empty)
   - **Build Command**: (leave empty - handled by Dockerfile)
   - **Start Command**: (leave empty - handled by Dockerfile)

4. **Set environment variables (optional):**
   - `PORT`: 8000 (usually auto-configured by Render)

5. **Deploy:**
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Your app will be available at the provided Render URL

## 🔧 Configuration

### API Keys Required

Users must provide these API keys through the web interface:

- **Google Gemini API**: For AI conversation and tool integration
- **AssemblyAI API**: For real-time speech-to-text
- **Murf.ai API**: For text-to-speech conversion
- **Tavily API**: For web search functionality  
- **OpenWeather API**: For weather data

### Getting API Keys

1. **Gemini**: [Google AI Studio](https://makersuite.google.com/app/apikey)
2. **AssemblyAI**: [AssemblyAI Dashboard](https://www.assemblyai.com/dashboard/)
3. **Murf.ai**: [Murf.ai API](https://murf.ai/api)
4. **Tavily**: [Tavily API](https://tavily.com)
5. **OpenWeather**: [OpenWeatherMap](https://openweathermap.org/api)

## 📁 Project Structure

```
WIMSY-AI_VOICE_AGENT/
├── main.py                 # FastAPI application entry point
├── api_routes.py          # API endpoints and key management
├── config.py              # Global configuration and key storage
├── requirements.txt       # Python dependencies
├── Dockerfile            # Container configuration
├── docker-compose.yml    # Local development setup
├── render.yaml          # Render deployment configuration
├── start.sh            # Startup script
├── controllers/        # WebSocket and voice agent controllers
├── services/          # AI service integrations
├── tools/            # AI tools (weather, search, math)
├── templates/        # HTML templates
├── static/          # CSS, JS, and image assets
└── validate_deployment.py # Pre-deployment validation
```

## 🔍 Health Monitoring

- **Health Check**: `GET /health`
- **API Documentation**: `/docs` (Swagger UI)
- **WebSocket Status**: Monitor connection at `/ws/audio`

## 🧪 Testing

Run the validation script before deployment:

```bash
python validate_deployment.py
```

This checks:
- Python version compatibility
- Required dependencies
- File structure integrity
- Application import functionality

## 🌐 API Endpoints

- `GET /` - Main application interface
- `POST /keys` - API key validation and storage
- `GET /health` - Health check endpoint
- `WebSocket /ws/audio` - Real-time audio streaming
- `GET /docs` - API documentation

## 🔒 Security Features

- Non-root container user
- API keys provided by users (not stored in environment)
- CORS configuration for production
- Input validation on all endpoints

## 🚨 Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   - Check if port 8000 is accessible
   - Verify WebSocket URL in frontend matches your domain

2. **API Key Validation Failed**
   - Ensure all 5 API keys are provided
   - Verify keys are active and have proper permissions

3. **Audio Issues**
   - Check browser microphone permissions
   - Verify HTTPS for production deployment (required for audio)

### Logs

Check application logs for detailed error information:
```bash
docker logs <container-id>
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
- Check the troubleshooting section above
- Review logs for error details
- Create an issue in the GitHub repository

---

Built with ❤️ for the #30DaysOfVoiceAgents challenge
