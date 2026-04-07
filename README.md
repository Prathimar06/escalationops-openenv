# EscalationOps Env

`support_ops_env` is a real-world OpenEnv environment for evaluating whether an agent can operate a high-stakes support and escalation queue the way an operations specialist would.

The environment models a realistic workflow:

- inspect incoming tickets
- decide urgency
- route work to the correct internal team
- tag the issue correctly
- draft a customer-facing reply
- resolve the ticket only after the right setup is complete

This environment is intentionally framed as `escalation operations`, not generic chatbot support. It focuses on the kind of queue work companies actually care about in production: account recovery, billing disputes, and security incidents.

## One-line project pitch

EscalationOps Env is a reproducible OpenEnv benchmark for training and evaluating agents on high-stakes support workflows where safe routing, prioritization, and resolution matter more than just generating fluent text.

## What makes this different

Many products already offer support automation. This project is different because it is not a support bot product; it is a `benchmark environment` for evaluating agent competence.

It is designed around:

- typed actions and observations instead of plain chat
- deterministic graders with scores in `[0.0, 1.0]`
- dense reward shaping over the full trajectory
- distractor tickets and unsafe-action penalties
- realistic operations domains: account recovery, billing disputes, security escalation

That makes it useful for RL, agent training, and reproducible evaluation.

## Why this environment is useful

Customer support operations are common across SaaS, fintech, consumer apps, and marketplaces. Teams routinely need agents that can:

- prioritize queues under SLA pressure
- distinguish billing, account access, and security issues
- avoid unsafe or destructive actions
- communicate clearly with customers

That makes this environment useful for both RL training and benchmark-style evaluation.

## Why the domain is strong for this hackathon

- It is clearly a real-world task, not a toy or game.
- It supports multi-step reasoning with partial progress and penalties.
- It has a natural difficulty ladder from routine recovery to security-critical escalation.
- It is straightforward to grade programmatically and reproducibly.

## Action space

The agent sends a typed `SupportTicketAction` with one of these operations:

- `view_ticket`
- `set_priority`
- `assign_team`
- `add_tag`
- `draft_reply`
- `resolve_ticket`
- `finish`

Important fields:

- `ticket_id`: target ticket for all non-`finish` actions
- `value`: priority, team, or resolution label
- `text`: customer reply text for `draft_reply`

## Observation space

Each step returns a typed `SupportTicketObservation` containing:

- task instructions
- inbox summary
- currently selected ticket details
- completed rubric requirements
- action history
- remaining steps
- current deterministic score in `[0.0, 1.0]`

The environment is intentionally partially observable: full ticket contents are only shown after `view_ticket`.

## Tasks

There are three built-in tasks with deterministic graders and increasing difficulty.

1. `easy_password_reset`
   A straightforward account recovery request. The agent must tag, route, reply, and resolve a simple password reset case.

2. `medium_billing_refund`
   A billing dispute with real financial consequences. The agent must recognize urgency, add multiple tags, route to billing, draft an appropriate reply, and resolve.

3. `hard_account_takeover`
   A noisy operations inbox with distractor tickets. The agent must identify the security-critical case first, prioritize it correctly, avoid destructive distractor actions, and resolve safely.

## Reward design

The environment uses dense reward shaping:

- positive reward for newly satisfying rubric items
- small negative reward for invalid or redundant actions
- larger penalties for clearly bad behavior such as resolving the wrong ticket or touching distractor tickets in the hard task
- bonus for finishing only after the task is actually complete

This gives a meaningful reward trajectory instead of only a binary terminal signal.

## Project structure

```text
.
├── __init__.py
├── client.py
├── inference.py
├── models.py
├── openenv.yaml
├── pyproject.toml
├── Dockerfile
├── README.md
├── tests/
│   └── test_graders.py
└── server/
    ├── __init__.py
    ├── app.py
    ├── grader.py
    ├── support_ops_environment.py
    └── tasks.py
```

## Local setup

1. Create a Python 3.10+ virtual environment.
2. Install dependencies:

```bash
pip install -e .
```

3. Run the server locally:

```bash
python -m uvicorn server.app:app --host 0.0.0.0 --port 8000
```

4. In another terminal, run the baseline:

```bash
python inference.py
```

For quick local verification without an LLM, you can also run:

```bash
python demo_run.py
python demo_all_tasks.py
```

## Required environment variables

The baseline uses the OpenAI Python client as requested by the hackathon. Set:

- `HF_TOKEN` or `OPENAI_API_KEY`
- `API_BASE_URL`
- `MODEL_NAME`

If `API_BASE_URL` points at a Hugging Face-compatible OpenAI endpoint, the script still works because it uses the standard OpenAI client.

## Docker

Build and run locally:

```bash
docker build -t support-ops-env .
docker run -p 8000:8000 support-ops-env
```

## Hugging Face Space deployment

Recommended path:

1. Create a new Docker Space.
2. Push this repository to the Space.
3. Add the `openenv` tag in Space metadata.
4. Set any optional runtime env vars.
5. Verify the deployed URL responds and that `/reset` works through the OpenEnv validator.

## Validation checklist

Before submission:

```bash
openenv validate --verbose
python -m pytest
python inference.py
docker build -t support-ops-env .
```

## Baseline expectations

The baseline in `inference.py` is intentionally simple and deterministic. It prompts a model to emit one JSON action at a time. Stronger models should improve especially on the hard inbox triage task.

Fill in the baseline scores in this README after running locally against your chosen model and API endpoint.

## Submission checklist

- `openenv validate --verbose` passes
- `python -m pytest -q` passes
- `python demo_all_tasks.py` solves all 3 tasks
- `python inference.py` runs with your configured API endpoint
- Docker builds successfully on a machine with Docker installed
- The same repo is deployed to a Hugging Face Docker Space
