from kafka_consumer import KafkaConsumer
from redis.asyncio import Redis
from dotenv import load_dotenv
import os

load_dotenv()

redis_client = Redis.from_url(os.getenv("REDIS_URL"))

async def main():
    kafka_consumer = KafkaConsumer(bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS"), topic=os.getenv("KAFKA_TOPIC"))
    await kafka_consumer.start()
    try:
        async for event in kafka_consumer.consume():
            await redis_client.hincrbyfloat(f"usage:{event.user_id}", "cost_usd", event.cost_usd)
            await redis_client.hincrby(f"usage:{event.user_id}", "tokens", event.tokens)
            await redis_client.hincrby(f"usage:{event.user_id}", "request_count", 1)
    except Exception as e:
        print(e)
        raise
    finally:
        await kafka_consumer.stop()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())