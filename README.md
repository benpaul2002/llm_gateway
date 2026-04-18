# LLM Gateway

A self-hosted gateway that sits in front of your Ollama instance and adds smart routing, rate limiting, cost tracking, and monitoring.

Instead of always sending every request to the same model, the gateway looks at your prompt and decides which model is the right fit:

- **Easy prompts** (e.g. "what's 2+2?") → `tinyllama` (~600MB) — fastest
- **Medium prompts** (e.g. "summarise this article") → `llama3.2:1b` — balanced
- **Hard prompts** (e.g. "explain how transformers work") → `llama3.2:3b` — most capable

This keeps responses fast for simple questions while reserving the bigger model for complex ones.

## What's included

| Component | What it does |
|---|---|
| **Gateway** | Accepts chat requests, routes them to the right model, streams responses back |
| **Classifier** | Small ML model (trained at Docker build time) that labels prompts as easy/medium/hard |
| **Cost Tracker** | Background service that reads usage events from Kafka and stores per-user totals in Redis |
| **Prometheus + Grafana** | Metrics and dashboard showing request rate, latency, and error rate |

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Minikube](https://minikube.sigs.k8s.io/docs/start/) — runs a local Kubernetes cluster on your machine so you can test the full setup without needing cloud infrastructure
- [kubectl](https://kubernetes.io/docs/tasks/tools/) — the command line tool for interacting with your Kubernetes cluster

## Getting started

```bash
# 1. Start minikube with enough resources for the models
minikube start --memory=12000 --cpus=6

# 2. Point Docker at minikube's internal registry
#    (so images you build are available inside the cluster)
eval $(minikube docker-env)

# 3. Build the images
docker build -t llm-gateway:latest -f gateway/Dockerfile .
docker build -t llm-cost-tracker:latest -f cost_tracker/Dockerfile .

# 4. Deploy everything
kubectl apply -f k8s/

# 5. Open a tunnel so the gateway gets an accessible IP
minikube tunnel
```

> **Note:** On first startup Ollama will pull all three models (~8GB total). This takes a few minutes. The gateway won't accept traffic until Ollama is ready — Kubernetes handles this automatically.

Once running:

| Service | URL |
|---|---|
| Gateway API | http://localhost:80 |
| Grafana dashboard | http://$(minikube ip):30300 |

## Sending a request

```bash
curl -X POST http://localhost:80/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "alice",
    "messages": [{"role": "user", "content": "What is the capital of France?"}]
  }'
```

Responses are streamed back in real time.

## Checking usage

```bash
curl http://localhost:80/usage/alice
```

Returns total tokens used and cost (in USD) for that user.

## Load testing

[Locust](https://locust.io/) is included for load testing.

```bash
pip install locust
locust -f load_tests/locustfile.py --host http://localhost:80
```

Then open http://localhost:8089 to configure and run the test.

## Project structure

```
gateway/        — FastAPI app (routing, rate limiting, streaming)
cost_tracker/   — Kafka consumer that tracks per-user usage in Redis
classifier/     — Trains the easy/medium/hard prompt classifier
monitoring/     — Prometheus and Grafana config
k8s/            — Kubernetes manifests
load_tests/     — Locust load test
```
