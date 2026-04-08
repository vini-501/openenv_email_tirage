# Hugging Face Spaces Deployment Guide

## Prerequisites

1. **Hugging Face Account**: Create one at https://huggingface.co/join
2. **Git Installed**: Ensure Git is available on your system
3. **Repository Ready**: Your current code is production-ready

## Step 1: Prepare Your Repository

### 1.1 Initialize Git Repository
```bash
# Navigate to your project directory
cd C:\Users\Vinay Kumar S\OneDrive\Desktop\openenv_email

# Initialize git repository
git init

# Add all files
git add .

# Commit changes
git commit -m "Initial commit: Email Triage Environment with OpenRouter support"
```

### 1.2 Check Your Files
Your repository should contain:
```
openenv-email-agent/
|
|-- .gitignore                 # Excludes .env files
|-- .env                       # Your API keys (will be excluded)
|-- .env.openrouter            # Template file
|-- app.py                     # Streamlit web interface
|-- baseline.py                # OpenAI baseline
|-- baseline_openrouter.py     # OpenRouter baseline
|-- test_openrouter.py         # API testing
|-- validate.py                # Environment validation
|-- openenv.yaml               # OpenEnv specification
|-- Dockerfile                 # Container configuration
|-- requirements.txt           # Dependencies
|-- README.md                  # Documentation
|-- DEPLOYMENT_GUIDE.md        # Deployment guide
|-- HF_SPACES_DEPLOYMENT.md   # This file
|
|-- env/                       # Environment code
|   |-- environment.py
|   |-- models.py
|   |-- tasks/
|   |-- graders/
```

## Step 2: Create Hugging Face Space

### 2.1 Create New Space
1. Go to https://huggingface.co/spaces
2. Click **"Create new Space"**
3. Fill in the details:
   - **Space Name**: `email-triage-env` (or your preferred name)
   - **Owner**: Your username
   - **Visibility**: Public or Private
   - **SDK**: Docker
   - **Hardware**: CPU basic (free tier is fine)
   - **Space Template**: Docker

### 2.3 Clone Your Space Repository
```bash
# Clone your new space (replace with your username and space name)
git clone https://huggingface.co/spaces/your-username/email-triage-env
cd email-triage-env

# Copy your files (or push directly)
# Option A: Copy files manually
# Option B: Push directly (recommended)
```

## Step 3: Push Your Code

### 3.1 Add Remote Repository
```bash
# Add your HF space as remote
git remote add hf https://huggingface.co/spaces/your-username/email-triage-env

# Push to HF Spaces
git push hf main
```

### 3.2 Alternative: Direct Push
If you haven't initialized locally:
```bash
# Clone the space first
git clone https://huggingface.co/spaces/your-username/email-triage-env
cd email-triage-env

# Copy all your files from the original directory
# Then:
git add .
git commit -m "Deploy Email Triage Environment"
git push
```

## Step 4: Configure Environment Variables

### 4.1 Set Space Secrets
1. Go to your Space settings: https://huggingface.co/spaces/your-username/email-triage-env/settings
2. Click **"Variables and secrets"**
3. Add the following secrets:

**For OpenRouter (Recommended):**
```
Name: OPENROUTER_API_KEY
Value: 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
```

**Optional OpenRouter Settings:**
```
Name: OPENROUTER_MODEL
Value: openai/gpt-oss-120b:free

Name: OPENROUTER_TEMPERATURE
Value: 0.1
```

**For OpenAI (Alternative):**
```
Name: OPENAI_API_KEY
Value: your-openai-key-here
```

### 4.2 Verify Secrets
- Make sure secrets are marked as "Secret" (not "Variable")
- Check that API keys are correct
- Save the settings

## Step 5: Build and Deploy

### 5.1 Automatic Build
Once you push your code, HF Spaces will automatically:
1. **Build Docker container** using your Dockerfile
2. **Install dependencies** from requirements.txt
3. **Start Streamlit app** on port 7860
4. **Load environment variables** from secrets

### 5.2 Monitor Build Progress
- Go to your Space page
- Watch the build logs
- Wait for "Running" status

### 5.3 Troubleshooting Build Issues
If build fails:
1. **Check Dockerfile**: Ensure all paths are correct
2. **Check requirements.txt**: Verify all dependencies
3. **Check app.py**: Ensure Streamlit runs without errors
4. **View logs**: Click "Logs" tab in your Space

## Step 6: Test Your Deployment

### 6.1 Access Your Space
Visit: https://huggingface.co/spaces/your-username/email-triage-env

### 6.2 Test the Interface
1. **Select Difficulty**: Choose easy/medium/hard
2. **Run Environment**: Click "Run Environment"
3. **Check Results**: Verify scores and classifications
4. **Test API Integration**: Ensure OpenRouter works

### 6.3 Expected Behavior
- **Streamlit Interface**: Should load without errors
- **Environment Tests**: Should run successfully
- **API Integration**: Should use OpenRouter if configured
- **Fallback**: Should work with rule-based if API fails

## Step 7: Advanced Configuration

### 7.1 Custom Domain (Optional)
```bash
# In your Space settings, you can set a custom domain
# This requires a paid HF account
```

### 7.2 Hardware Upgrade (Optional)
- **CPU Basic**: Free, good for testing
- **CPU Upgrade**: Better performance, paid
- **GPU**: Not needed for this environment

### 7.3 Private Space (Optional)
- **Public**: Anyone can access
- **Private**: Only you can access
- **Organization**: Team access

## Step 8: Maintenance

### 8.1 Update Your Space
```bash
# Make changes locally
git add .
git commit -m "Update environment"
git push hf main
```

### 8.2 Monitor Usage
- **Analytics**: Check usage statistics
- **Logs**: Monitor for errors
- **API Usage**: Track OpenRouter/OpenAI costs

### 8.3 Backup
```bash
# Clone your space as backup
git clone https://huggingface.co/spaces/your-username/email-triage-env backup
```

## Common Issues and Solutions

### Issue 1: Build Fails
**Problem**: Docker build fails
**Solution**: 
- Check Dockerfile syntax
- Verify requirements.txt
- Check file paths

### Issue 2: API Keys Not Working
**Problem**: OpenRouter/OpenAI not working
**Solution**:
- Verify secret names (case-sensitive)
- Check API key format
- Ensure secrets are marked as "Secret"

### Issue 3: Streamlit Not Loading
**Problem**: Web interface doesn't load
**Solution**:
- Check app.py for errors
- Verify port 7860 is exposed
- Check Dockerfile CMD

### Issue 4: Rate Limiting
**Problem**: API rate limits
**Solution**:
- Use paid OpenRouter plan
- Add delays between requests
- Use different models

## Success Indicators

Your deployment is successful when:
- [x] Space builds without errors
- [x] Streamlit interface loads
- [x] Environment tests run
- [x] API integration works
- [x] Scores are displayed
- [x] No error messages

## Next Steps

After successful deployment:
1. **Share your Space**: Send the URL to others
2. **Monitor performance**: Track usage and costs
3. **Iterate**: Make improvements based on feedback
4. **Document**: Update README with deployment info

## Support Resources

- **HF Spaces Docs**: https://huggingface.co/docs/hub/spaces
- **OpenRouter Docs**: https://openrouter.ai/docs
- **Community**: HF Discord for help
- **Issues**: Create GitHub issues for bugs

---

**Your Email Triage Environment is ready for Hugging Face Spaces deployment!** 

The deployment process typically takes 5-10 minutes. Once complete, you'll have a fully functional web interface for testing your email classification environment.
