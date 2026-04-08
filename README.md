---
title: Email Triage Env
emoji: 📬
colorFrom: green
colorTo: blue
sdk: docker
pinned: false
license: mit
short_description: OpenEnv email triage benchmark with inbox actions
tags:
  - openenv
  - docker
  - streamlit
---

# Email Triage OpenEnv

This repository implements a complete, real-world OpenEnv environment for inbox triage. Agents interact through the standard `reset()`, `step()`, and `state()` API while learning to classify business email, acknowledge urgent threads, and archive low-value messages.

## Environment description and motivation

Email triage is a realistic workplace task that combines classification, prioritization, concise communication, and safe operational behavior. A strong agent must:

- distinguish real work from spam or promotions
- prioritize urgent incidents over routine updates
- send short acknowledgements when a thread needs human-visible follow-up
- avoid wasting actions or archiving the wrong messages

The environment is deterministic so benchmark scores are reproducible and suitable for regression testing.

## OpenEnv interface

Entrypoint: `env.environment:EmailEnv`

### Observation space

`reset()` and `step()` return a typed `Observation` with:

- `emails`: list of inbox messages with sender, recipient, subject, body, urgency, and optional thread id
- `history`: prior action history in the episode
- `current_step`: current action count
- `difficulty`: `easy`, `medium`, or `hard`
- `task_goal`: natural-language objective for the current task
- `allowed_labels`: valid classification labels for the active task

### Action space

Agents submit a typed `Action` with:

- `action_type`: `classify`, `reply`, or `archive`
- `email_id`: message id being acted on
- `content`: required for `classify` and `reply`, unused for `archive`

### Reward space

`step()` returns a typed `Reward` with:

- `score`: normalized score in `[0.0, 1.0]`
- `feedback`: short human-readable summary
- `breakdown`: deterministic component scores for task grading, classification, progress, completion, and penalties

### API methods

- `reset() -> Observation`
- `step(action: Action) -> tuple[Observation, Reward, bool, dict]`
- `state() -> dict`

## Tasks

### Easy

Objective: classify 5 inbound emails as `important` or `spam`.

Expected difficulty:

- binary label space
- no reply requirement
- no archive requirement

### Medium

Objective: classify 6 emails, send a short acknowledgement to the urgent account-suspension thread, and archive the promotional or spam messages.

Expected difficulty:

- 4-way label space: `urgent`, `normal`, `promotional`, `spam`
- one required reply
- archive decisions affect the final score

### Hard

Objective: triage an executive inbox with investor-prep and security-incident threads, respond to the lead messages in both urgent threads, and archive the scam email.

Expected difficulty:

- long-thread business context
- multiple urgent threads
- reply quality checked deterministically with keywords
- action efficiency matters

## Reward function

The reward provides signal over the full trajectory instead of only at the end:

- `task`: difficulty-specific grader output
- `classification`: partial credit for correct labels so far
- `progress`: earlier correct classifications are worth more
- `completion`: fraction of required actions completed
- `penalty`: deductions for invalid or repeated actions

This gives agents dense feedback while still penalizing undesirable behavior.

## Baseline inference

`inference.py` is the submission-ready benchmark agent. `baseline.py` remains as a simpler local reference.

- uses the OpenAI Python client with `API_BASE_URL`, `MODEL_NAME`, and `HF_TOKEN`
- emits strict `[START]`, `[STEP]`, and `[END]` stdout logs for evaluation
- falls back to deterministic heuristics locally when `HF_TOKEN` is not set
- exercises `classify`, `reply`, and `archive` when the task requires them

Current deterministic baseline scores:

- easy: `0.985 +/- 0.000`
- medium: `0.872 +/- 0.000`
- hard: `0.946 +/- 0.000`

OpenAI-backed runs may vary slightly depending on model behavior, but the fallback baseline is reproducible.

## Setup and usage

Install dependencies:

```bash
pip install -r requirements.txt
pip install -e .
```

Required submission environment variables:

```bash
API_BASE_URL=https://router.huggingface.co/v1
MODEL_NAME=openai/gpt-oss-20b
HF_TOKEN=hf_your_token_here
```

Run validation:

```bash
python validate.py
openenv validate
```

Run the submission inference script:

```bash
python inference.py
```

Run the local reference baseline:

```bash
python baseline.py
```

Run the Streamlit app:

```bash
streamlit run app.py
```

## Docker and Hugging Face Spaces

Build locally:

```bash
docker build -t email-triage-openenv .
docker run --rm -p 7860:7860 email-triage-openenv
```

The repo is configured for a Docker-based Hugging Face Space:

- `README.md` front matter sets `sdk: docker`
- `Dockerfile` starts the OpenEnv HTTP server on port `7860`
- add `API_BASE_URL`, `MODEL_NAME`, and `HF_TOKEN` in the Space secrets for API-backed inference
- keep the Space tagged with `openenv`

## Project structure

- `env/environment.py`: environment implementation
- `env/models.py`: typed Pydantic models
- `env/tasks/`: deterministic task fixtures
- `env/graders/`: deterministic task graders
- `openenv.yaml`: environment metadata and spaces
- `inference.py`: submission inference script with structured logs
- `baseline.py`: reproducible benchmark agent
- `validate.py`: local validation plus `openenv validate`
- `Dockerfile`: deployment container
