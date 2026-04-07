import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import requests
from openai import OpenAI

from client import SupportOpsEnv
from models import SupportTicketAction


ROOT = Path(__file__).resolve().parent


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for_server(base_url: str, timeout_seconds: int = 25) -> None:
    deadline = time.time() + timeout_seconds
    health_url = f"{base_url.rstrip('/')}/health"
    while time.time() < deadline:
        try:
            response = requests.get(health_url, timeout=2)
            if response.status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(1)
    raise RuntimeError(f"Server at {base_url} did not become healthy in time.")


def _extract_json_object(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        parts = text.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("{") and part.endswith("}"):
                text = part
                break
            if "\n" in part:
                maybe = part.split("\n", 1)[1].strip()
                if maybe.startswith("{") and maybe.endswith("}"):
                    text = maybe
                    break
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"Model output did not contain a JSON object: {text}")
    return json.loads(text[start : end + 1])


def _build_client() -> OpenAI:
    api_key = os.getenv("HF_TOKEN") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set HF_TOKEN or OPENAI_API_KEY before running inference.py.")
    base_url = os.getenv("API_BASE_URL")
    if not base_url:
        raise RuntimeError("Set API_BASE_URL before running inference.py.")
    kwargs = {"api_key": api_key}
    kwargs["base_url"] = base_url
    return OpenAI(**kwargs)


def _model_name() -> str:
    model_name = os.getenv("MODEL_NAME")
    if not model_name:
        raise RuntimeError("Set MODEL_NAME before running inference.py.")
    return model_name


def _next_action(model_client: OpenAI, model_name: str, observation: dict) -> dict:
    system_prompt = (
        "You are operating a customer support queue. "
        "Return exactly one JSON object with keys operation, ticket_id, value, text. "
        "Only choose from operations view_ticket, set_priority, assign_team, add_tag, "
        "draft_reply, resolve_ticket, finish. Use null for unused fields."
    )
    user_prompt = (
        "Solve the task using careful ticket triage.\n"
        f"Observation:\n{json.dumps(observation, indent=2)}\n"
        "Reply with one JSON object only."
    )
    completion = model_client.chat.completions.create(
        model=model_name,
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    content = completion.choices[0].message.content or "{}"
    return _extract_json_object(content)


def main() -> None:
    port = _pick_free_port()
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server.app:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=ROOT,
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        _wait_for_server(base_url)
        llm_client = _build_client()
        model_name = _model_name()
        env = SupportOpsEnv(base_url=base_url).sync()

        task_ids = [
            "easy_password_reset",
            "medium_billing_refund",
            "hard_account_takeover",
        ]
        scores: dict[str, float] = {}

        with env:
            for task_id in task_ids:
                result = env.reset(task_id=task_id)
                observation = result.observation.model_dump()
                while not result.done:
                    action_payload = _next_action(llm_client, model_name, observation)
                    action = SupportTicketAction.model_validate(action_payload)
                    result = env.step(action)
                    observation = result.observation.model_dump()
                final_score = result.observation.score_so_far
                scores[task_id] = round(float(final_score or 0.0), 4)

        average_score = round(sum(scores.values()) / len(scores), 4)
        print(json.dumps({"scores": scores, "average_score": average_score}, indent=2))
    finally:
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()


if __name__ == "__main__":
    main()
