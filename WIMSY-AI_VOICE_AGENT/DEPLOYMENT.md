# WIMSY Voice Agent - Deployment Guide

## Docker Deployment

### Local Development

1. **Build and run with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

2. **Or build and run manually:**
   ```bash
   docker build -t wimsy-voice-agent .
   docker run -p 8000:8000 wimsy-voice-agent
   ```

3. **Access the application:**
   - Main app: http://localhost:8000
   - API docs: http://localhost:8000/docs
   - Health check: http://localhost:8000/health

### Render Deployment

1. **Connect your GitHub repository to Render**
2. **Create a new Web Service**
3. **Use the following settings:**
   - **Environment:** Docker
   - **Build Command:** (leave empty - handled by Dockerfile)
   - **Start Command:** (leave empty - handled by Dockerfile)
   - **Port:** 8000
   - **Health Check Path:** /health

4. **The deployment will use render.yaml configuration automatically**

### Environment Variables

The application will work without environment variables as users provide API keys through the UI. However, for fallback purposes, you can set:

- `PORT` - Server port (default: 8000)
- `PYTHONPATH` - Python path (default: /app)

### Health Monitoring

- Health check endpoint: `GET /health`
- Returns: `{"status": "healthy", "service": "WIMSY Voice Agent"}`

### Production Considerations

1. **Security:**
   - The app runs as non-root user
   - API keys are provided by users, not stored in environment

2. **Performance:**
   - Single worker configuration for WebSocket support
   - Optimized Docker layers for faster builds

3. **Monitoring:**
   - Built-in health checks
   - Structured logging

### Troubleshooting

1. **Build Issues:**
   - Ensure all files are included (check .dockerignore)
   - Verify Python dependencies in requirements.txt

2. **Runtime Issues:**
   - Check health endpoint: `curl http://localhost:8000/health`
   - Verify WebSocket connections work
   - Check API key submission flow

3. **Deployment Issues on Render:**
   - Ensure Dockerfile is in root directory
   - Check build logs for missing dependencies
   - Verify port configuration (8000)

### API Key Configuration

Users must provide the following API keys through the UI:
- Google Gemini API Key
- Murf.ai API Key
- AssemblyAI API Key
- Tavily API Key
- OpenWeather API Key

The application validates these keys before activation.
