from locust import HttpUser, task, between
import uuid
import os

EASY_PROMPTS = [
    "What is 2 + 2?",
    "What color is the sky?",
    "How many days are in a week?",
]

MEDIUM_PROMPTS = [
    "Explain what a REST API is in a few sentences.",
    "What is the difference between TCP and UDP?",
    "Summarize how garbage collection works in Python.",
]

HARD_PROMPTS = [
    "Design a distributed rate limiter that works across multiple data centers.",
    "Write a detailed analysis of the causes and consequences of the 2008 financial crisis.",
    "Design a fault-tolerant message queue with at-least-once delivery guarantees.",
]


class GatewayUser(HttpUser):
    host = os.environ.get("GATEWAY_URL", "http://localhost:80")
    wait_time = between(10, 30)

    def on_start(self):
        self.user_id = str(uuid.uuid4())

    def _chat(self, prompt: str):
        self.client.post(
            "/chat",
            json={
                "user_id": self.user_id,
                "messages": [{"role": "user", "content": prompt}],
            },
            name="/chat",
        )

    @task(3)
    def easy_prompt(self):
        import random
        self._chat(random.choice(EASY_PROMPTS))

    @task(2)
    def medium_prompt(self):
        import random
        self._chat(random.choice(MEDIUM_PROMPTS))

    @task(1)
    def hard_prompt(self):
        import random
        self._chat(random.choice(HARD_PROMPTS))
