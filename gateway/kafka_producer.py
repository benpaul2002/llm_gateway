import json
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

    async def start(self):
        await self.producer.start()

    async def stop(self):
        await self.producer.stop()

    async def produce(self, event: Event):
        await self.producer.send_and_wait(self.topic, json.dumps(event.model_dump()).encode("utf-8"))