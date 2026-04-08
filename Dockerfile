FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# Copy packaging files and package source first for better layer caching
COPY requirements.txt setup.py pyproject.toml README.md ./
COPY env ./env
COPY server ./server

# Install Python dependencies and the local package
RUN python -m pip install --no-cache-dir --upgrade pip setuptools wheel
RUN python -m pip install --no-cache-dir -r requirements.txt
RUN python -m pip install --no-cache-dir --no-build-isolation .

# Copy the rest of the application
COPY . .

# Set environment variables
ENV PYTHONPATH=/app
ENV OPENAI_API_KEY=${OPENAI_API_KEY}
ENV OPENROUTER_API_KEY=${OPENROUTER_API_KEY}

# Expose port for HF Spaces
EXPOSE 7860

# Verify imports during build and at runtime
RUN python -c "from env.environment import EmailEnv; print('Environment OK')"
HEALTHCHECK CMD python -c "from env.environment import EmailEnv; print('Environment OK')" || exit 1

# HF Spaces startup command
CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0"]
