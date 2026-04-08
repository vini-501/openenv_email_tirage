FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# Copy and install requirements first
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all source files
COPY . .

# Install the package
RUN pip install -e .

# Set environment variables
ENV PYTHONPATH=/app
ENV OPENAI_API_KEY=${OPENAI_API_KEY}
ENV OPENROUTER_API_KEY=${OPENROUTER_API_KEY}

# Expose port for HF Spaces
EXPOSE 7860

# Health check
HEALTHCHECK CMD python -c "import sys; sys.path.append('.'); from env.environment import EmailEnv; print('Environment OK')" || exit 1

# HF Spaces startup command
CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0"]
