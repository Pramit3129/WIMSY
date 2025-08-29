# 🚀 Render Deployment Guide for WIMSY Voice Agent

## Repository Structure
Your repository has this structure:
```
30DayOfAgents/                    ← Repository root
├── render.yaml                   ← Render configuration (auto-deploy)
└── WIMSY-AI_VOICE_AGENT/        ← Your app directory
    ├── Dockerfile
    ├── main.py
    ├── requirements.txt
    └── ... (all your app files)
```

## Deployment Options

### Option 1: Auto-Deploy with render.yaml (Recommended)

1. **Push the render.yaml to your repository root:**
   ```bash
   cd /home/pramit/30DayOfAgents
   git add render.yaml
   git add WIMSY-AI_VOICE_AGENT/
   git commit -m "Add WIMSY Voice Agent with Render configuration"
   git push origin main
   ```

2. **Deploy on Render:**
   - Go to [render.com](https://render.com)
   - Click "New +" → "Blueprint"
   - Connect your repository
   - Select the `render.yaml` file
   - Click "Apply" - it will automatically deploy!

### Option 2: Manual Configuration

If you prefer manual setup:

1. **Create New Web Service on Render**
2. **Fill in these values:**

   **Root Directory:**
   ```
   WIMSY-AI_VOICE_AGENT
   ```

   **Dockerfile Path:**
   ```
   ./Dockerfile
   ```

   **Environment:**
   ```
   Docker
   ```

   **Build Command:**
   ```
   (leave empty)
   ```

   **Start Command:**
   ```
   (leave empty)
   ```

   **Port:**
   ```
   8000
   ```

   **Health Check Path:**
   ```
   /health
   ```

3. **Environment Variables (optional):**
   - `PORT`: 8000 (usually auto-configured)

## ✅ What This Configuration Does

- **Root Directory**: Tells Render to work from the `WIMSY-AI_VOICE_AGENT` subdirectory
- **Dockerfile Path**: Points to the Dockerfile within that subdirectory
- **Auto-Deploy**: Only triggers rebuilds when files in `WIMSY-AI_VOICE_AGENT/` change
- **Health Monitoring**: Uses `/health` endpoint for uptime checks

## 🔧 Repository Setup Commands

Run these commands to prepare your repository:

```bash
# Navigate to repository root
cd /home/pramit/30DayOfAgents

# Add all changes
git add .

# Commit with descriptive message
git commit -m "Add WIMSY Voice Agent with Docker and Render deployment configuration"

# Push to GitHub
git push origin main
```

## 🌐 After Deployment

Your app will be available at: `https://your-service-name.onrender.com`

Users can:
1. Enter their 5 API keys through the clean UI
2. Start voice conversations with WIMSY
3. Get trip planning assistance with real-time data

## 🛠️ Troubleshooting

**If deployment fails:**

1. **Check Root Directory**: Ensure it's set to `WIMSY-AI_VOICE_AGENT`
2. **Verify Dockerfile Path**: Should be `./Dockerfile` (relative to root directory)
3. **Check Build Logs**: Look for missing dependencies or file path issues
4. **Health Check**: Ensure `/health` endpoint is accessible

**Common Issues:**

- **"No such file or directory"**: Wrong root directory or Dockerfile path
- **"Port already in use"**: Render should handle this automatically
- **"Module not found"**: Check requirements.txt includes all dependencies

## 📋 Quick Checklist

- ✅ `render.yaml` in repository root
- ✅ All WIMSY files in `WIMSY-AI_VOICE_AGENT/` directory
- ✅ `Dockerfile` present and valid
- ✅ `requirements.txt` includes all dependencies
- ✅ Repository pushed to GitHub
- ✅ Render service configured with correct paths

Your WIMSY Voice Agent is ready for deployment! 🎉
