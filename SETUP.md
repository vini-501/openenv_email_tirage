# Local Testing Setup Guide

## Quick Setup for Local Testing

### 1. Set Up OpenAI API Key

Edit the `.env` file and replace `YOUR_API_KEY_HERE` with your actual OpenAI API key:

```bash
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 2. Test OpenAI Integration

```bash
# Test if OpenAI is working
python test_openai.py
```

If successful, you should see:
```
Testing OpenAI API Integration
========================================
OpenAI Model: gpt-4o-mini
Temperature: 0.1

Testing with 5 emails...

Test Email:
  Subject: Q4 Financial Report Due Friday
  From: finance@company.com
  Body: Hi team, Please submit your quarterly...

Classification: important
True Label: important
Correct: True

Running full episode with OpenAI...
  Email 1: important (score: 0.800)
  Email 2: spam (score: 0.800)
  ...

Episode Results:
  Total Score: 0.800
  Steps: 5
  OpenAI Integration: SUCCESS
```

### 3. Run Full Baseline Tests

```bash
# Run baseline with OpenAI (if API key is set)
python baseline.py

# Expected output with OpenAI:
Email Triage Environment - Baseline Agent
==================================================
Using OpenAI API for classification

Running baseline tests...

EASY DIFFICULTY:
------------------------------
Episode 1: 0.800
Episode 2: 0.750
Episode 3: 0.820
Average Score: 0.790 ± 0.035

# Expected output without OpenAI:
Using rule-based classification
Average Score: 0.642 ± 0.000
```

### 4. Test Streamlit App (Optional)

```bash
# Run the web interface
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

### 5. Validate Environment

```bash
# Run comprehensive validation
python validate.py

# Expected output:
==================================================
Email Triage Environment Validation
==================================================
Testing Pydantic models...
All models: OK
...
All tests passed! Environment is ready for deployment.
```

## Environment Variables

You can configure the following in your `.env` file:

```bash
# Required for OpenAI features
OPENAI_API_KEY=sk-your-api-key-here

# Optional: Configure OpenAI model
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.1
```

## Troubleshooting

### OpenAI API Issues

**Error**: `Incorrect API key provided`
- **Solution**: Check your API key in `.env` file
- **Get key**: https://platform.openai.com/api-keys

**Error**: `Insufficient credits`
- **Solution**: Add credits to your OpenAI account
- **Check**: https://platform.openai.com/account/usage

### Dependency Issues

**Error**: `ModuleNotFoundError: No module named 'openai'`
- **Solution**: `pip install openai`

**Error**: `ModuleNotFoundError: No module named 'dotenv'`
- **Solution**: `pip install python-dotenv`

### Performance Issues

**Low scores with OpenAI**:
- Check temperature setting (lower = more consistent)
- Verify model is appropriate for task
- Review prompt engineering in baseline.py

**High API costs**:
- Use `gpt-4o-mini` (cheaper than `gpt-4`)
- Set `OPENAI_TEMPERATURE=0.0` for fewer tokens
- Monitor usage at https://platform.openai.com/account/usage

## Expected Performance

With OpenAI API:
- **Easy**: 0.75-0.85 (75-85% success rate)
- **Medium**: 0.60-0.70 (60-70% success rate)
- **Hard**: 0.55-0.65 (55-65% success rate)

Without OpenAI (rule-based):
- **Easy**: 0.64 ± 0.05
- **Medium**: 0.59 ± 0.08
- **Hard**: 0.64 ± 0.10

## Next Steps

Once local testing is complete:

1. **Commit changes** (excluding `.env` file)
2. **Push to Hugging Face Spaces**
3. **Set HF Space secrets** (`OPENAI_API_KEY`)
4. **Test deployment**

The environment is ready for production deployment!
