import json
import subprocess
import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from openenv.core.env_server import create_app

from models import SupportTicketAction, SupportTicketObservation

from .grader import grade_task
from .support_ops_environment import SupportOpsEnvironment
from .tasks import task_summaries


app: FastAPI = create_app(
    SupportOpsEnvironment,
    SupportTicketAction,
    SupportTicketObservation,
    env_name="support_ops_env",
)


ROOT = Path(__file__).resolve().parent.parent


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tasks")
def tasks() -> dict:
    return {
        "tasks": task_summaries(),
        "action_schema": SupportTicketAction.model_json_schema(),
    }


@app.post("/grader")
def grader(payload: dict) -> dict:
    task_id = payload.get("task_id")
    action_payloads = payload.get("actions", [])
    env = SupportOpsEnvironment()
    env.reset(task_id=task_id)
    for action_payload in action_payloads:
        action = SupportTicketAction.model_validate(action_payload)
        env.step(action)

    result = grade_task(env.runtime)
    result["state"] = env.state.model_dump()
    return result


@app.post("/baseline")
def baseline() -> dict:
    result = subprocess.run(
        [sys.executable, "inference.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=1200,
    )
    if result.returncode != 0:
        return {
            "ok": False,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }

    try:
        parsed = json.loads(result.stdout.strip())
    except json.JSONDecodeError:
        parsed = {"raw_output": result.stdout.strip()}
    return {"ok": True, "result": parsed}


def main() -> None:
    uvicorn.run("server.app:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
