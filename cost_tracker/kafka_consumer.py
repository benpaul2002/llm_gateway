import asyncio
import logging
from aiokafka import AIOKafkaConsumer
from pydantic import BaseModel

class Event(BaseModel):
    user_id: str
    model: str
    tokens: int
    cost_usd: float
    latency_ms: int
    success: bool

class KafkaConsumer:
    def __init__(self, bootstrap_servers: list[str], topic: str):
        self.consumer = AIOKafkaConsumer(topic, bootstrap_servers=bootstrap_servers, group_id="cost-tracker")
        self.topic = topic

    async def start(self, retries: int = 10, delay: float = 3.0):
        for attempt in range(1, retries + 1):
            try:
                await self.consumer.start()
                return
            except Exception as e:
                if attempt == retries:
                    raise
                logging.warning("Kafka not ready (attempt %d/%d): %s. Retrying in %.0fs...", attempt, retries, e, delay)
                await asyncio.sleep(delay)

    async def stop(self):
        await self.consumer.stop()

    async def consume(self):
        async for message in self.consumer:
            event = Event.model_validate_json(message.value)
            yield event