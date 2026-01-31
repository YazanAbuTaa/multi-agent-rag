# Google Gemini Integration

This project uses **Google Gemini 2.0 Flash** as the LLM provider instead of OpenAI.

## Why Gemini?

- ✅ **Cost-effective**: Gemini 2.0 Flash is highly cost-efficient
- ✅ **Fast**: Optimized for low-latency responses
- ✅ **Capable**: Strong performance on multi-agent routing and text generation
- ✅ **Google Cloud integration**: Easy integration with Google Cloud services
- ✅ **Multimodal ready**: Support for text, images, and more

## Getting Your API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated key

## Configuration

Add your API key to `.env`:

```env
GOOGLE_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.0-flash-exp
```

### Available Models

You can use any of these Gemini models:

```env
# Fast and cost-effective (recommended)
GEMINI_MODEL=gemini-2.0-flash-exp

# More capable, slower
GEMINI_MODEL=gemini-1.5-pro

# Previous generation
GEMINI_MODEL=gemini-1.5-flash
```

## Code Changes Made

The following files were updated to use Gemini:

1. **requirements.txt**: Changed from `langchain-openai` to `langchain-google-genai`
2. **src/config/settings.py**: Updated to use `google_api_key` and `gemini_model`
3. **src/agents/base.py**: Changed from `ChatOpenAI` to `ChatGoogleGenerativeAI`
4. **src/agents/supervisor.py**: Updated supervisor LLM initialization
5. **.env.example & .env**: Updated environment variable names
6. **README.md**: Updated documentation

## Switching Back to OpenAI (if needed)

If you want to switch back to OpenAI:

1. **requirements.txt**: Replace `langchain-google-genai` with `langchain-openai`
2. **.env**: Change `GOOGLE_API_KEY` to `OPENAI_API_KEY` and `GEMINI_MODEL` to `OPENAI_MODEL`
3. **Code**: Replace all `ChatGoogleGenerativeAI` imports with `ChatOpenAI`

## Performance Comparison

| Feature | Gemini 2.0 Flash | GPT-4 Turbo |
|---------|------------------|-------------|
| **Speed** | ⚡ Very Fast (~1-2s) | Fast (~2-3s) |
| **Cost** | 💰 Very Low | Higher |
| **Context** | 1M tokens | 128K tokens |
| **Quality** | Excellent | Excellent |
| **Multimodal** | ✅ Yes | ✅ Yes |

## Pricing (as of 2026)

**Gemini 2.0 Flash:**
- Input: $0.075 per 1M tokens
- Output: $0.30 per 1M tokens

Significantly more cost-effective for high-volume applications!

## Testing

After configuration, test the integration:

```bash
# Start the system
docker-compose up -d

# Test the API
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how can you help me?", "user_id": "test"}'
```

## Troubleshooting

### Error: "Invalid API Key"
- Verify your API key is correct in `.env`
- Check that API key is enabled in Google AI Studio
- Ensure no extra spaces or quotes around the key

### Error: "Model not found"
- Verify the model name is correct
- Some models may require API access approval
- Try using `gemini-2.0-flash-exp` which is generally available

### Error: "Rate limit exceeded"
- Free tier has rate limits
- Consider upgrading to paid tier for production use
- Implement rate limiting in your application

## Benefits for This Project

1. **Cost Savings**: Up to 90% cheaper than GPT-4 for similar quality
2. **Speed**: Faster response times for better UX
3. **Long Context**: 1M token context window for extensive RAG
4. **Multimodal**: Ready for future image/video widget integration
5. **Google Ecosystem**: Easy integration with Google Cloud services

## Next Steps

- Monitor token usage via LangSmith
- Optimize prompts for Gemini's response style
- Consider using Gemini Pro for complex reasoning tasks
- Explore multimodal capabilities for enhanced widgets

---

**Note**: This migration maintains full compatibility with the existing architecture. All agents, widgets, and features work identically with Gemini as they did with OpenAI.
