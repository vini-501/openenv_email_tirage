# HF Spaces Deployment Checklist

## Pre-Deployment Checklist

### [ ] Repository Status
- [ ] All files are committed to git
- [ ] `.gitignore` excludes `.env` files
- [ ] `requirements.txt` includes all dependencies
- [ ] `Dockerfile` is production-ready
- [ ] `app.py` runs without errors locally

### [ ] API Configuration
- [ ] OpenRouter API key is ready
- [ ] Environment variables are documented
- [ ] Fallback mechanisms work
- [ ] Error handling is implemented

### [ ] Testing
- [ ] `python validate.py` passes all tests
- [ ] `python test_openrouter.py` works
- [ ] `python baseline_openrouter.py` runs successfully
- [ ] Streamlit app loads locally: `streamlit run app.py`

## Quick Deployment Commands

### Step 1: Initialize Git
```bash
cd C:\Users\Vinay Kumar S\OneDrive\Desktop\openenv_email
git init
git add .
git commit -m "Deploy Email Triage Environment with OpenRouter support"
```

### Step 2: Create HF Space
1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Name: `email-triage-env`
4. SDK: Docker
5. Template: Docker

### Step 3: Push to HF Spaces
```bash
# Add HF remote (replace with your username)
git remote add hf https://huggingface.co/spaces/your-username/email-triage-env

# Push to HF Spaces
git push hf main
```

### Step 4: Configure Secrets
1. Go to your Space settings
2. Add secrets:
   - `OPENROUTER_API_KEY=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`
   - `OPENROUTER_MODEL=openai/gpt-oss-120b:free`

### Step 5: Test Deployment
- Visit: https://huggingface.co/spaces/your-username/email-triage-env
- Test the web interface
- Verify API integration

## Expected Timeline

- **Git Setup**: 2 minutes
- **HF Space Creation**: 1 minute
- **Code Push**: 1 minute
- **Build Process**: 5-10 minutes
- **Testing**: 2 minutes

**Total Time**: ~15 minutes

## Success Verification

Your deployment is successful when:
- [x] Space builds without errors
- [x] Streamlit interface loads at your URL
- [x] Environment tests run successfully
- [x] OpenRouter API integration works
- [x] Scores are displayed correctly

## Troubleshooting Quick Fixes

### Build Fails
```bash
# Check Dockerfile
docker build -t test .

# Check requirements
pip install -r requirements.txt
```

### API Not Working
```bash
# Test API locally
python test_openrouter.py

# Check environment variables
echo $OPENROUTER_API_KEY
```

### Streamlit Issues
```bash
# Test locally
streamlit run app.py

# Check port
netstat -an | findstr 7860
```

## Ready to Deploy?

If you've completed the pre-deployment checklist, run this command to start:

```bash
cd C:\Users\Vinay Kumar S\OneDrive\Desktop\openenv_email
git init
git add .
git commit -m "Ready for HF Spaces deployment"
```

Then follow the HF Spaces setup steps above!
