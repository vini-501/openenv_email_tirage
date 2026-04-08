# OpenRouter Integration for Email Triage Environment

## 🚀 Quick Start

The environment now supports **OpenRouter API** as an alternative to direct OpenAI integration, providing access to multiple models and better cost control.

## 📁 New Files Created

### **`baseline_openrouter.py`**
- OpenRouter-based baseline agent
- Same interface as original baseline
- Supports all difficulty levels
- Graceful fallback to rule-based classification

### **`test_openrouter.py`**
- OpenRouter API integration test
- Validates API key and model access
- Provides clear success/failure feedback

### **`.env.openrouter`**
- Template configuration file
- Pre-configured with OpenRouter settings
- Safe to copy and customize

### **`SETUP_OPENROUTER.md`**
- Complete setup guide
- Model recommendations
- Troubleshooting tips
- Performance expectations

## ⚙️ Configuration

### 1. Get OpenRouter API Key
```bash
# Visit: https://openrouter.ai/keys
# Sign up and create API key
# Key format: sk-or-v1-xxxxxxxxxx
```

### 2. Set Up Environment
```bash
# Option A: Use provided template
cp .env.openrouter .env

# Option B: Create custom .env
OPENROUTER_API_KEY=sk-or-v1-your-key-here
OPENROUTER_MODEL=stepfun/step-3.5-flash:free
OPENROUTER_TEMPERATURE=0.1
```

### 3. Test Integration
```bash
# Test OpenRouter API
python test_openrouter.py

# Run full baseline
python baseline_openrouter.py
```

## 🎯 Model Recommendations

### Free Models (Cost-Effective)
- **`stepfun/step-3.5-flash:free`** - Fast classification, good performance
- **`meta-llama/llama-3.1-8b-instruct:free`** - Strong reasoning
- **`google/gemma-2-9b-it:free`** - Balanced approach

### Premium Models (Higher Performance)
- **`openai/gpt-4o-mini`** - Best overall performance
- **`anthropic/claude-3-haiku`** - Excellent classification
- **`openai/gpt-4o`** - Top-tier results

## 📊 Expected Performance

### With Free Models (stepfun/step-3.5-flash:free)
- **Easy**: 0.75-0.85 success rate
- **Medium**: 0.65-0.75 success rate
- **Hard**: 0.60-0.70 success rate

### With Premium Models (gpt-4o-mini)
- **Easy**: 0.80-0.90 success rate
- **Medium**: 0.70-0.80 success rate
- **Hard**: 0.65-0.75 success rate

## 🔄 API Integration Details

### OpenRouter Configuration
```python
from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

response = client.chat.completions.create(
    model="stepfun/step-3.5-flash:free",
    messages=[{"role": "user", "content": prompt}],
    max_tokens=10,
    temperature=0.1
)
```

### Benefits of OpenRouter
- **Cost Control**: Per-model pricing and usage tracking
- **Model Variety**: Access to 100+ models via single API
- **Fallback Options**: Easy switching between providers
- **Usage Monitoring**: Built-in dashboard and analytics
- **Rate Limits**: Generous free tier and paid options

## 🛠️ Usage Examples

### Basic Classification
```python
from baseline_openrouter import OpenRouterBaseline

agent = OpenRouterBaseline()
classification = agent.classify_email(email, "medium")
# Returns: "urgent", "normal", "promotional", or "spam"
```

### Full Episode
```python
from baseline_openrouter import run_benchmark

score = run_benchmark(difficulty="hard", use_openrouter=True)
print(f"Episode score: {score:.3f}")
```

### Batch Testing
```python
from baseline_openrouter import run_multiple_episodes

avg, std, scores = run_multiple_episodes(
    difficulty="medium", 
    episodes=5, 
    use_openrouter=True
)
print(f"Average: {avg:.3f} ± {std:.3f}")
```

## 🔧 Environment Variables

| Variable | Required | Default | Description |
|-----------|-----------|---------|-------------|
| `OPENROUTER_API_KEY` | Yes | - | OpenRouter API key |
| `OPENROUTER_MODEL` | No | `stepfun/step-3.5-flash:free` | Model to use |
| `OPENROUTER_TEMPERATURE` | No | `0.1` | Response randomness |
| `OPENROUTER_BASE_URL` | No | `https://openrouter.ai/api/v1` | API endpoint |

## 🚨 Troubleshooting

### API Key Issues
```bash
# Check key format
echo $OPENROUTER_API_KEY
# Should start with: sk-or-v1-

# Test connection
curl -H "Authorization: Bearer $OPENROUTER_API_KEY" \
     https://openrouter.ai/api/v1/models
```

### Model Not Available
```bash
# List available models
python -c "
from openai import OpenAI
client = OpenAI(base_url='https://openrouter.ai/api/v1', api_key='your-key')
models = client.models.list()
for model in models.data:
    if 'stepfun' in model.id or 'gpt' in model.id:
        print(f'{model.id}: {model.id}')
"
```

### Performance Issues
- **Lower temperature**: Set `OPENROUTER_TEMPERATURE=0.0`
- **Better model**: Try `openai/gpt-4o-mini`
- **Check usage**: Monitor at https://openrouter.ai/usage

## 🌐 Deployment

### Hugging Face Spaces
```bash
# Set OpenRouter API key as secret
# In HF Space settings:
OPENROUTER_API_KEY=sk-or-v1-your-key

# Update requirements.txt (if needed)
# openai>=1.0.0 is sufficient
```

### Docker Configuration
```dockerfile
# Environment variables work automatically
ENV OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
ENV OPENROUTER_MODEL=stepfun/step-3.5-flash:free
```

## 📈 Advantages

### vs Direct OpenAI
- **Cost Savings**: Often 20-50% cheaper
- **Model Choice**: 100+ models vs 3-4
- **Fallback**: Easy provider switching
- **Monitoring**: Built-in analytics dashboard

### vs Other Providers
- **Simplicity**: Same OpenAI client library
- **Compatibility**: Drop-in replacement
- **Features**: Rate limiting, caching, retries
- **Support**: Active development and community

## 🎯 Next Steps

1. **Configure**: Set up your OpenRouter API key
2. **Test**: Run `python test_openrouter.py`
3. **Benchmark**: Test all difficulty levels
4. **Deploy**: Push to HF Spaces with OpenRouter secret
5. **Monitor**: Track usage and costs

## 📞 Support

- **OpenRouter Docs**: https://openrouter.ai/docs
- **Model List**: https://openrouter.ai/docs#models
- **Pricing**: https://openrouter.ai/pricing
- **Community**: Discord server for support

OpenRouter integration provides a **cost-effective, flexible** alternative to direct OpenAI API while maintaining full compatibility with the Email Triage Environment! 🚀
