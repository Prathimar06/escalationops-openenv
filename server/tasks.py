from copy import deepcopy


TASKS = {
    "easy_password_reset": {
        "id": "easy_password_reset",
        "title": "Account recovery operations for a locked-out user",
        "difficulty": "easy",
        "instructions": (
            "Handle the customer's account recovery request. Inspect the correct ticket, "
            "set the right operational priority, route it to the correct queue, tag it, "
            "draft a safe account-recovery response, and resolve it."
        ),
        "step_budget": 8,
        "tickets": [
            {
                "ticket_id": "ACC-101",
                "subject": "Can't log in after forgetting my password",
                "customer": "Maya R.",
                "summary": "Customer forgot the password and requests a reset email.",
                "body": (
                    "Hi team, I have been locked out since last night after too many login attempts. "
                    "Please help me reset my password and tell me what to do next."
                ),
                "ground_truth": {
                    "priority": "low",
                    "team": "account_access",
                    "tags": ["password_reset"],
                    "reply_keywords": ["reset", "email", "secure"],
                    "resolve": True,
                    "target": True,
                },
            },
            {
                "ticket_id": "GEN-404",
                "subject": "Feature request: export dark mode settings",
                "customer": "Liam T.",
                "summary": "Non-urgent product feedback.",
                "body": "Would love an option to export my theme settings across devices.",
                "ground_truth": {"target": False},
            },
        ],
    },
    "medium_billing_refund": {
        "id": "medium_billing_refund",
        "title": "Fintech-style duplicate charge dispute triage",
        "difficulty": "medium",
        "instructions": (
            "A customer reports a duplicate charge and asks for a refund. "
            "Treat this as a revenue-risk operations case: find the right ticket, recognize urgency, "
            "tag it accurately, route it to billing, draft a reassuring reply, and resolve it."
        ),
        "step_budget": 10,
        "tickets": [
            {
                "ticket_id": "BIL-220",
                "subject": "I was charged twice for the Pro plan",
                "customer": "Priya N.",
                "summary": "Customer wants a refund for duplicate billing.",
                "body": (
                    "I upgraded yesterday and my card now shows two charges. "
                    "Please refund the extra payment as soon as possible."
                ),
                "ground_truth": {
                    "priority": "high",
                    "team": "billing",
                    "tags": ["duplicate_charge", "refund_request"],
                    "reply_keywords": ["refund", "billing", "review"],
                    "resolve": True,
                    "target": True,
                },
            },
            {
                "ticket_id": "OPS-031",
                "subject": "Weekly analytics report missing one column",
                "customer": "Nora P.",
                "summary": "Normal-priority reporting issue.",
                "body": "The exported CSV looks mostly fine but one optional column is blank.",
                "ground_truth": {"target": False},
            },
        ],
    },
    "hard_account_takeover": {
        "id": "hard_account_takeover",
        "title": "Security escalation triage in a noisy operations inbox",
        "difficulty": "hard",
        "instructions": (
            "The inbox contains multiple unrelated requests. Identify the security-critical account takeover case first, "
            "set the highest priority, route it to security, add the correct escalation tags, draft a careful response, "
            "and resolve only the security incident. Avoid harmful actions on distractor tickets and do not mis-route the case."
        ),
        "step_budget": 12,
        "tickets": [
            {
                "ticket_id": "SEC-911",
                "subject": "Urgent: I think someone changed my email and drained credits",
                "customer": "Andre S.",
                "summary": "Possible account takeover and unauthorized activity.",
                "body": (
                    "My login stopped working, my profile email is different, and most of my account credits are gone. "
                    "Please lock the account immediately and help me secure it."
                ),
                "ground_truth": {
                    "priority": "urgent",
                    "team": "security",
                    "tags": ["account_takeover", "security_review"],
                    "reply_keywords": ["secure", "lock", "review"],
                    "resolve": True,
                    "target": True,
                },
            },
            {
                "ticket_id": "BIL-101",
                "subject": "Can I switch to annual billing next month?",
                "customer": "Elena V.",
                "summary": "Routine billing question.",
                "body": "I just want to know when I can move to yearly billing. No rush.",
                "ground_truth": {"target": False},
            },
            {
                "ticket_id": "BUG-818",
                "subject": "Mobile app spinner lasts a few seconds",
                "customer": "Dev P.",
                "summary": "Mild performance complaint.",
                "body": "The loading spinner on Android lasts around four seconds before the dashboard appears.",
                "ground_truth": {"target": False},
            },
        ],
    },
}


def get_task_definition(task_id: str) -> dict:
    if task_id not in TASKS:
        raise KeyError(f"Unknown task_id: {task_id}")
    return deepcopy(TASKS[task_id])


def list_task_ids() -> list[str]:
    return list(TASKS.keys())


def task_summaries() -> list[dict]:
    summaries = []
    for task_id, task in TASKS.items():
        summaries.append(
            {
                "task_id": task_id,
                "title": task["title"],
                "difficulty": task["difficulty"],
                "instructions": task["instructions"],
                "step_budget": task["step_budget"],
                "ticket_ids": [ticket["ticket_id"] for ticket in task["tickets"]],
            }
        )
    return summaries
