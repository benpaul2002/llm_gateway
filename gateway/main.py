import json
import logging
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram
from starlette.responses import StreamingResponse
from providers.base import ChatRequest
from router import Router
from dotenv import load_dotenv
import uvicorn
import os
from rate_limiter import RateLimiter
from redis.asyncio import Redis
from kafka_producer import KafkaProducer, Event
import time
from contextlib import asynccontextmanager
from prometheus_fastapi_instrumentator import Instrumentator

load_dotenv()

llm_requests = Counter("llm_requests_total", "Total requests per model", ["model"])
llm_tokens = Counter("llm_tokens_total", "Total tokens per model", ["model"])
llm_latency = Histogram("llm_request_duration_seconds", "Request latency per model", ["model"])

redis_client = Redis.from_url(os.getenv("REDIS_URL"))
rate_limiter = RateLimiter(redis_client, limit=10, window=60)

router = Router("model.pkl", ollama_model_easy=os.getenv("OLLAMA_MODEL_EASY"), ollama_model_medium=os.getenv("OLLAMA_MODEL_MEDIUM"), ollama_model_hard=os.getenv("OLLAMA_MODEL_HARD"))
kafka_producer = KafkaProducer(bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS"), topic=os.getenv("KAFKA_TOPIC"))

model_costs = {
    os.getenv("OLLAMA_MODEL_EASY", "llama3.1:8b"): 0.0,
    os.getenv("OLLAMA_MODEL_MEDIUM", "llama3.1:8b"): 0.0,
    os.getenv("OLLAMA_MODEL_HARD", "llama3.1:8b"): 0.0,
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    await kafka_producer.start()
    yield
    await kafka_producer.stop()

app = FastAPI(lifespan=lifespan)

Instrumentator().instrument(app).expose(app)

@app.post("/chat")
async def chat(request: ChatRequest):
    if not await rate_limiter.is_allowed(request.user_id):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    async def event_stream():
        router_provider = router.route(request)
        model_name = router_provider.resolve_model(request)
        llm_requests.labels(model=model_name).inc()
        start_time = time.time()
        event = Event(user_id=request.user_id, model=model_name, tokens=0, cost_usd=0.0, latency_ms=0, success=False)
        async for chunk in router_provider.chat(request):
            if chunk.usage:
                input_tokens = chunk.usage.input_tokens or 0
                output_tokens = chunk.usage.output_tokens or 0
                event.tokens += input_tokens + output_tokens
                event.cost_usd += (input_tokens + output_tokens) * model_costs.get(model_name, 0.0)
            yield f"data: {json.dumps(chunk.model_dump())}\n\n"
        latency = time.time() - start_time
        event.latency_ms = int(latency * 1000)
        event.success = True
        llm_tokens.labels(model=model_name).inc(event.tokens)
        llm_latency.labels(model=model_name).observe(latency)
        try:
            await kafka_producer.produce(event)
        except Exception as e:
            logging.error("Failed to produce Kafka event for user %s: %s", request.user_id, e)

    return StreamingResponse(event_stream(), media_type="text/event-stream")

@app.get("/usage/{user_id}")
async def get_usage(user_id: str):
    cost_usd = await redis_client.hget(f"usage:{user_id}", "cost_usd")
    tokens = await redis_client.hget(f"usage:{user_id}", "tokens")
    request_count = await redis_client.hget(f"usage:{user_id}", "request_count")
    return {
        "cost_usd": float(cost_usd.decode()) if cost_usd else 0,
        "tokens": int(tokens.decode()) if tokens else 0,
        "request_count": int(request_count.decode()) if request_count else 0,
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)