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

    async def start(self):
        await self.consumer.start()

    async def stop(self):
        await self.consumer.stop()

    async def consume(self):
        async for message in self.consumer:
            event = Event.model_validate_json(message.value)
            yield event