# OpenRouter Setup Guide

## Quick Setup for OpenRouter API

### 1. Get OpenRouter API Key

1. Go to https://openrouter.ai/keys
2. Sign up or log in
3. Create a new API key
4. Copy the key (starts with "sk-or-v1-")

### 2. Configure Environment

**Option A: Use the provided OpenRouter env file**
```bash
# Copy the OpenRouter configuration
cp .env.openrouter .env
```

**Option B: Create your own .env file**
```bash
# Create .env file with your OpenRouter key
OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
OPENROUTER_MODEL=stepfun/step-3.5-flash:free
OPENROUTER_TEMPERATURE=0.1
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

### 3. Test OpenRouter Integration

```bash
# Test if OpenRouter is working
python test_openrouter.py
```

Expected successful output:
```
Testing OpenRouter API Integration
========================================
OpenRouter Model: stepfun/step-3.5-flash:free
Temperature: 0.1
Base URL: https://openrouter.ai/api/v1

Testing with 5 emails...

Test Email:
  Subject: Q4 Financial Report Due Friday
  From: finance@company.com
  Body: Hi team, Please submit your quarterly...

Classification: important
True Label: important
Correct: True

Running full episode with OpenRouter...
  Email 1: important (score: 0.800)
  Email 2: spam (score: 0.800)
  ...

Episode Results:
  Total Score: 0.800
  Steps: 5
  OpenRouter Integration: SUCCESS
```

### 4. Run Full Baseline with OpenRouter

```bash
# Run baseline with OpenRouter
python baseline_openrouter.py
```

Expected output:
```
Email Triage Environment - OpenRouter Baseline Agent
==================================================
Using OpenRouter API for classification
Model: stepfun/step-3.5-flash:free

Running baseline tests...

EASY DIFFICULTY:
------------------------------
Episode 1: 0.850
Episode 2: 0.800
Episode 3: 0.820
Average Score: 0.823 ± 0.025

MEDIUM DIFFICULTY:
------------------------------
Episode 1: 0.750
Episode 2: 0.780
Episode 3: 0.760
Average Score: 0.763 ± 0.015

HARD DIFFICULTY:
------------------------------
Episode 1: 0.700
Episode 2: 0.720
Episode 3: 0.680
Average Score: 0.700 ± 0.020

SUMMARY:
EASY: 0.823 ± 0.025
MEDIUM: 0.763 ± 0.015
HARD: 0.700 ± 0.020

Baseline complete!
```

## OpenRouter Configuration Options

### Available Models

OpenRouter supports many models. Recommended for this environment:

**Free Models:**
- `stepfun/step-3.5-flash:free` - Fast, good for classification
- `meta-llama/llama-3.1-8b-instruct:free` - Good reasoning
- `google/gemma-2-9b-it:free` - Balanced performance

**Paid Models:**
- `openai/gpt-4o-mini` - Best performance, cost-effective
- `anthropic/claude-3-haiku` - Excellent classification
- `openai/gpt-4o` - Top-tier performance

### Model Selection

Edit your `.env` file to change models:

```bash
# Use a different model
OPENROUTER_MODEL=anthropic/claude-3-haiku

# Adjust temperature (0.0-1.0)
OPENROUTER_TEMPERATURE=0.2
```

## Environment Variables

| Variable | Required | Default | Description |
|-----------|-----------|---------|-------------|
| `OPENROUTER_API_KEY` | Yes | - | Your OpenRouter API key |
| `OPENROUTER_MODEL` | No | `stepfun/step-3.5-flash:free` | Model to use |
| `OPENROUTER_TEMPERATURE` | No | `0.1` | Response randomness |
| `OPENROUTER_BASE_URL` | No | `https://openrouter.ai/api/v1` | API endpoint |

## Troubleshooting

### Common Issues

**Error**: `Invalid API key`
- **Solution**: Check your OpenRouter API key format
- **Format**: Should start with `sk-or-v1-`

**Error**: `Model not found`
- **Solution**: Verify model name in OpenRouter model list
- **Check**: https://openrouter.ai/docs#models

**Error**: `Insufficient credits`
- **Solution**: Add credits to your OpenRouter account
- **Check**: https://openrouter.ai/usage

**Error**: `Rate limit exceeded`
- **Solution**: Wait and retry, or upgrade plan
- **Free tier**: Usually 20 requests/minute

### Performance Tips

**For better scores:**
1. **Use better models**: `claude-3-haiku` or `gpt-4o-mini`
2. **Lower temperature**: `0.0-0.2` for more consistent results
3. **Monitor usage**: Check OpenRouter dashboard regularly

**Cost optimization:**
1. **Use free models**: `stepfun/step-3.5-flash:free` works well
2. **Set low temperature**: Reduces token usage
3. **Cache results**: Avoid repeated API calls

## Expected Performance with OpenRouter

**Using stepfun/step-3.5-flash:free:**
- **Easy**: 0.75-0.85 (75-85% success rate)
- **Medium**: 0.65-0.75 (65-75% success rate)
- **Hard**: 0.60-0.70 (60-70% success rate)

**Using premium models (gpt-4o-mini, claude-3-haiku):**
- **Easy**: 0.80-0.90 (80-90% success rate)
- **Medium**: 0.70-0.80 (70-80% success rate)
- **Hard**: 0.65-0.75 (65-75% success rate)

## Next Steps

Once OpenRouter is working:

1. **Test all difficulties**: Run full baseline tests
2. **Validate environment**: `python validate.py`
3. **Deploy to HF Spaces**: Set `OPENROUTER_API_KEY` as secret
4. **Monitor performance**: Track scores and costs

OpenRouter provides a cost-effective alternative to direct OpenAI API with excellent model selection! 🚀
