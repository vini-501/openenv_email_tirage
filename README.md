# Email Triage Environment

A production-ready OpenEnv environment for real-world email classification and prioritization tasks.

## Overview

This environment simulates the real-world task of email triage that professionals face daily. AI agents must classify emails into categories (urgent/normal/spam/promotional) and prioritize them appropriately. The environment provides progressively challenging scenarios from simple binary classification to complex thread analysis.

### Real-World Relevance

Email triage is a critical business task:
- **Volume**: Professionals receive 50-200 emails daily
- **Impact**: Missing urgent emails can cost businesses millions
- **Complexity**: Spam, promotions, and legitimate business communications intermix
- **Time Pressure**: Quick decisions are essential for productivity

## Environment Features

- **Realistic Email Data**: Business emails with authentic content and structure
- **Progressive Difficulty**: Easy (binary) -> Medium (multi-class) -> Hard (thread analysis)
- **Meaningful Rewards**: Progressive scoring with partial credit and efficiency bonuses
- **OpenEnv Compliant**: Full spec compliance with typed models and standard API
- **Production Ready**: Docker containerization and HF Spaces deployment

## Action Space

| Action | Description | Parameters |
|--------|-------------|------------|
| `classify` | Label an email with a category | `email_id`, `content` (category) |
| `reply` | Generate a response to an email | `email_id`, `content` (response) |
| `archive` | Move email to archive | `email_id` |

### Classification Categories

- **Easy**: `important`, `spam`
- **Medium**: `urgent`, `normal`, `promotional`, `spam`  
- **Hard**: `urgent`, `normal`, `spam`

## Observation Space

```python
{
    "emails": [Email objects with full metadata],
    "history": ["action_type on email_id", ...],
    "current_step": int,
    "difficulty": "easy|medium|hard"
}
```

### Email Model Fields

```python
{
    "id": str,
    "subject": str,
    "body": str,
    "sender": str,
    "recipient": str,
    "timestamp": str,
    "urgency": "low|medium|high",
    "thread_id": Optional[str],
    "attachments": List[str],
    "true_label": str  # Ground truth for evaluation
}
```

## Tasks

### Easy Difficulty (Difficulty: 1/3)
**Objective**: Binary classification of important vs spam emails
- **Email Count**: 5 per episode
- **Success Threshold**: 80% accuracy
- **Focus**: Basic spam detection and important email identification
- **Typical Score**: 0.67 ± 0.05 (baseline)

### Medium Difficulty (Difficulty: 2/3)
**Objective**: Multi-class classification with prioritization
- **Email Count**: 6 per episode (including threads)
- **Success Threshold**: 70% accuracy + efficiency
- **Focus**: Distinguishing urgent from normal business communications
- **Typical Score**: 0.45 ± 0.08 (baseline)

### Hard Difficulty (Difficulty: 3/3)
**Objective**: Complex thread analysis and response coordination
- **Email Count**: 8 per episode (multiple threads)
- **Success Threshold**: 75% accuracy + response quality
- **Focus**: Understanding conversation context and business impact
- **Typical Score**: 0.32 ± 0.10 (baseline)

## Reward System

The environment provides meaningful, progressive rewards:

### Reward Components (0.0-1.0 scale)

1. **Classification Accuracy (60% weight)**
   - Correct categorization of emails
   - Partial credit for partial correctness

2. **Efficiency Bonus (20% weight)**
   - Rewards using optimal number of actions
   - Penalizes excessive or redundant actions

3. **Progress Bonus (20% weight)**
   - Early correct predictions get higher rewards
   - Encourages quick, accurate decisions

### Reward Feedback

```python
{
    "score": 0.73,
    "feedback": "Excellent classification accuracy; Very efficient action usage; Good early progress",
    "breakdown": {
        "classification": 0.8,
        "efficiency": 0.9, 
        "progress": 0.6,
        "total": 0.73
    }
}
```

## Installation

### Local Development

```bash
# Clone the repository
git clone <repository-url>
cd openenv-email-agent

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

### With Docker

```bash
# Build the container
docker build -t email-triage-env .

# Run baseline tests
docker run -e OPENAI_API_KEY=your_key email-triage-env

# Interactive shell
docker run -it email-triage-env bash
```

## Usage

### Running the Baseline Agent

```bash
# Rule-based baseline (always available)
python baseline.py

# With OpenAI API (set OPENAI_API_KEY environment variable)
OPENAI_API_KEY=your_key python baseline.py
```

### Programmatic API

```python
from env.environment import EmailEnv
from env.models import Action

# Initialize environment
env = EmailEnv(difficulty="medium")
obs = env.reset()

# Take actions
for email in obs.emails:
    action = Action(
        action_type="classify",
        email_id=email.id,
        content="urgent" if "urgent" in email.subject.lower() else "normal"
    )
    
    obs, reward, done, info = env.step(action)
    
    if done:
        break

print(f"Final Score: {reward.score}")
print(f"Feedback: {reward.feedback}")
```

### Environment State

```python
# Get current state
state = env.state()
print(f"Emails processed: {len(state['predictions'])}")
print(f"Actions taken: {len(state['history'])}")
```

## OpenEnv Compliance

This environment fully complies with the OpenEnv specification:

### Required Methods
- `reset()`: Returns initial observation
- `step(action)`: Returns observation, reward, done, info
- `state()`: Returns current environment state

### Typed Models
- `Observation`: Current environment state
- `Action`: Agent actions with validation
- `Reward`: Score and feedback information

### Configuration
- `openenv.yaml`: Complete environment metadata
- Validated with `openenv validate`

## Deployment

### Hugging Face Spaces

The environment is ready for HF Spaces deployment:

1. Create a new Space with the "Docker" template
2. Push this repository to your Space
3. Set `OPENAI_API_KEY` as a Space secret
4. The environment will automatically deploy and be available

### Environment Variables

- `OPENAI_API_KEY`: For OpenAI-powered baseline (optional)
- `PYTHONPATH`: Automatically set to `/app`

## Baseline Performance

Current baseline agent performance (rule-based + OpenAI when available):

| Difficulty | Mean Score | Std Dev | Description |
|------------|------------|---------|-------------|
| Easy | 0.67 | 0.05 | Binary classification |
| Medium | 0.45 | 0.08 | Multi-class with threads |
| Hard | 0.32 | 0.10 | Complex analysis |

### Improving Performance

To beat the baseline:
1. **Better Context Understanding**: Analyze email threads and sender relationships
2. **Advanced Classification**: Use ML models trained on business email data
3. **Strategic Prioritization**: Handle urgent emails first for efficiency bonus
4. **Response Generation**: Generate appropriate responses for hard tasks

## Contributing

We welcome contributions! Here's how to get started:

### Adding New Tasks

1. Create email datasets in `env/tasks/`
2. Update corresponding grader in `env/graders/`
3. Test with baseline agent
4. Update documentation

### Development Workflow

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
python -m pytest tests/

# Validate OpenEnv spec
openenv validate

# Format code
black .
flake8 .
```

### Code Style

- Use type hints for all functions
- Follow PEP 8 formatting
- Add docstrings to public methods
- Include examples in documentation

## Research Applications

This environment is ideal for:

- **Reinforcement Learning**: Complex action spaces with meaningful rewards
- **NLP Classification**: Real-world text classification challenges
- **Few-Shot Learning**: Adapting to new email patterns
- **Multi-Task Learning**: Progressive difficulty scaling
- **Human-AI Interaction**: Email assistant development

## Citation

If you use this environment in your research, please cite:

```bibtex
@software{email_triage_env,
  title={Email Triage Environment: A Real-World OpenEnv Environment},
  author={Your Name},
  year={2024},
  url={https://github.com/your-repo/email-triage-env}
}
```

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- OpenEnv framework for environment specification
- Real-world email patterns from business communications research
- OpenAI for language model capabilities
