# Submission Notes

## Short explanation

EscalationOps Env is an OpenEnv benchmark for high-stakes support operations. An agent must triage a queue, pick the correct ticket, set priority, route it to the right team, add tags, draft a reply, and resolve the case safely.

## Why this is not just another support bot

- This is not a product chatbot or helpdesk plugin.
- It is a reproducible training and evaluation environment for agents.
- It uses typed actions, typed observations, deterministic graders, and trajectory rewards.
- It tests operational correctness, not just language quality.

## Real-world tasks included

- Account recovery operations
- Duplicate charge / billing dispute triage
- Security escalation for account takeover

## What makes it useful

- Measures whether an agent can work through a real queue workflow
- Penalizes bad actions on distractor tickets
- Provides partial progress rewards throughout the episode
- Produces deterministic scores in `[0.0, 1.0]`

## What to say if someone asks “what is unique here?”

The novelty is not that support exists. The novelty is that realistic escalation workflows are converted into a clean OpenEnv benchmark with reproducible grading, safe-action penalties, and multi-step decision-making. It is an agent evaluation environment, not a support automation demo.

## Final pre-submit checks

```bash
openenv validate --verbose
python -m pytest -q
python demo_all_tasks.py
python inference.py
docker build -t support-ops-env .
```

## Links to submit

- GitHub repository URL
- Hugging Face Space URL
