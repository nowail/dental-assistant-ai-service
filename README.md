# Sensei Travel App - AI Service

Python FastAPI service providing AI-powered chat, itinerary generation, OCR extraction, and local recommendations.

## 🌐 Overview

This is the **AI service repository** for the Sensei Travel App. Built with FastAPI and Python, providing intelligent responses using multiple AI providers (OpenAI, Gemini, OpenRouter).

## 🏗️ Architecture

```
┌─────────────────┐
│  Backend API    │──────▶ AI Service (This Repo)
└─────────────────┘              │
                                 ▼
                        ┌─────────────────┐
                        │  AI Providers   │
                        │  • OpenAI       │
                        │  • Gemini       │
                        │  • OpenRouter   │
                        │  • Mock (Dev)   │
                        └─────────────────┘
```

### Tech Stack

- **FastAPI** - Modern, high-performance web framework
- **Python 3.8+** - Core language
- **Pydantic** - Data validation
- **OpenAI API** - GPT models
- **Google Gemini** - Gemini models
- **OpenRouter** - Multiple model access
- **uvicorn** - ASGI server

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip or poetry

### Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your AI provider keys
```

### Development

```bash
# Start development server
python app.py

# Or using uvicorn directly
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

## 📋 Environment Variables

Create a `.env` file:

```env
# Server
PORT=8000
HOST=0.0.0.0

# AI Provider (choose one: openai, gemini, openrouter, mock)
AI_PROVIDER=mock

# OpenAI Configuration (if using openai)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_MAX_TOKENS=500

# Gemini Configuration (if using gemini)
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-pro

# OpenRouter Configuration (if using openrouter)
OPENROUTER_API_KEY=sk-or-...
OPENROUTER_MODEL=openai/gpt-3.5-turbo
```

### Production Configuration

```env
PORT=8000
HOST=0.0.0.0
AI_PROVIDER=openai
OPENAI_API_KEY=<your-production-key>
OPENAI_MODEL=gpt-4
OPENAI_MAX_TOKENS=1000
```

## 📁 Project Structure

```
ai-service/
├── app.py                 # FastAPI application
├── ai_providers.py        # AI provider implementations
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
└── README.md
```

## 📡 API Endpoints

### Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "provider": "openai",
  "timestamp": "2026-02-19T10:30:00Z"
}
```

### Generate AI Response

```http
POST /generate
Content-Type: application/json

{
  "messages": [
    {"role": "system", "content": "You are a helpful dental assistant."},
    {"role": "user", "content": "What should I do about tooth pain?"}
  ],
  "context": {
    "patientName": "John Doe",
    "medicalNotes": "No known allergies"
  }
}
```

**Response:**
```json
{
  "response": "For tooth pain, I recommend...",
  "provider": "openai",
  "model": "gpt-3.5-turbo"
}
```

## 🤖 AI Providers

### Mock Provider (Development)

Perfect for testing without API costs:

```python
provider = MockProvider()
response = provider.generate(messages)
# Returns: "This is a mock response from the AI assistant."
```

### OpenAI Provider

Uses GPT models:

```python
provider = OpenAIProvider(
    api_key=os.getenv("OPENAI_API_KEY"),
    model="gpt-3.5-turbo",
    max_tokens=500
)
```

**Supported Models:**
- `gpt-3.5-turbo` - Fast, cost-effective
- `gpt-4` - More capable, higher quality
- `gpt-4-turbo` - Latest, best performance

### Gemini Provider

Uses Google's Gemini models:

```python
provider = GeminiProvider(
    api_key=os.getenv("GEMINI_API_KEY"),
    model="gemini-pro"
)
```

**Supported Models:**
- `gemini-pro` - Text generation
- `gemini-pro-vision` - Multimodal (images + text)

### OpenRouter Provider

Access to multiple AI models through one API:

```python
provider = OpenRouterProvider(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    model="openai/gpt-3.5-turbo"
)
```

**Supported Models:**
- `openai/gpt-3.5-turbo`
- `openai/gpt-4`
- `anthropic/claude-2`
- `google/palm-2`
- And many more...

## 🌐 Deployment

### Railway (Recommended)

1. **Create New Service**
2. **Connect GitHub repository**
3. **Set Root Directory:** `.` (or ai-service folder if in monorepo)
4. **Add Environment Variables**
5. **Deploy**
6. **Test:** Visit `https://your-ai-service.railway.app/health`

### Render

1. **Create Web Service**
2. **Connect repository**
3. **Configure:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
4. **Add Environment Variables**
5. **Deploy**

### Docker

```bash
# Build image
docker build -t sensei-ai-service .

# Run container
docker run -p 8000:8000 \
  -e AI_PROVIDER=openai \
  -e OPENAI_API_KEY=sk-... \
  sensei-ai-service
```

### Fly.io

```bash
# Install Fly CLI
curl -L https://fly.io/install.sh | sh

# Launch app
fly launch

# Set secrets
fly secrets set OPENAI_API_KEY=sk-...

# Deploy
fly deploy
```

## 🔒 Security Features

- **API Key Protection:** All AI keys in environment variables
- **Request Validation:** Pydantic models for input validation
- **Rate Limiting:** (Recommended to add middleware)
- **CORS:** Configurable for production
- **Error Handling:** No sensitive data in error responses

## 🧪 Testing

### Manual Testing

```bash
# Health check
curl http://localhost:8000/health

# Generate response
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Hello, AI!"}
    ]
  }'
```

### Python Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

## 📊 Performance Optimization

### Async Processing

The service uses async/await for non-blocking I/O:

```python
@app.post("/generate")
async def generate_response(request: GenerateRequest):
    response = await provider.generate_async(request.messages)
    return {"response": response}
```

### Caching (Optional)

Add Redis caching for common queries:

```python
# requirements.txt
redis==4.5.4
aioredis==2.0.1

# Implementation
import aioredis

redis = await aioredis.create_redis_pool('redis://localhost')
cached = await redis.get(cache_key)
```

## 🐛 Common Issues

### Issue: "Invalid API key"
**Solution:** 
- Verify API key is correct
- Check environment variables are loaded
- Ensure no extra spaces in .env file

### Issue: Rate limit errors
**Solution:**
- Add retry logic with exponential backoff
- Implement request queuing
- Use mock provider for development

### Issue: Slow responses
**Solution:**
- Reduce max_tokens
- Use faster models (gpt-3.5-turbo instead of gpt-4)
- Implement caching for common queries

## 💰 Cost Optimization

### Development
- Use **mock provider** (free)
- Use **OpenRouter** with free models
- Use **Gemini** (generous free tier)

### Production
- Cache frequent queries
- Optimize prompts to reduce tokens
- Use gpt-3.5-turbo for simple tasks
- Monitor usage with API provider dashboards

## 🔗 Related Repositories

- **Frontend:** [sensei-frontend-repo](../sensei-frontend-repo)
- **Backend:** [sensei-backend-repo](../sensei-backend-repo)


