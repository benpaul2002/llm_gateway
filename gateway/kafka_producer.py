import asyncio
import json
import logging
from aiokafka import AIOKafkaProducer
from pydantic import BaseModel

class Event(BaseModel):
    user_id: str
    model: str
    tokens: int
    cost_usd: float
    latency_ms: int
    success: bool

class KafkaProducer:
    def __init__(self, bootstrap_servers: list[str], topic: str):
        self.producer = AIOKafkaProducer(bootstrap_servers=bootstrap_servers)
        self.topic = topic

    async def start(self, retries: int = 10, delay: float = 3.0):
        for attempt in range(1, retries + 1):
            try:
                await self.producer.start()
                return
            except Exception as e:
                if attempt == retries:
                    raise
                logging.warning("Kafka not ready (attempt %d/%d): %s. Retrying in %.0fs...", attempt, retries, e, delay)
                await asyncio.sleep(delay)

    async def stop(self):
        await self.producer.stop()

    async def produce(self, event: Event):
        await self.producer.send_and_wait(self.topic, json.dumps(event.model_dump()).encode("utf-8"))