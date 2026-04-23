from redis.asyncio import Redis
import time
import uuid

class RateLimiter:
    def __init__(self, redis_client: Redis, limit: int, window: int):
        self.redis_client = redis_client
        self.limit = limit
        self.window = window

    async def is_allowed(self, user_id: str) -> bool:
        key = f"rate_limit:{user_id}"
        current_time = time.time()
        await self.redis_client.zremrangebyscore(key, 0, current_time - self.window)
        allowed = await self.redis_client.zcard(key) < self.limit
        if allowed:
            await self.redis_client.zadd(key, {str(uuid.uuid4()): current_time})
            await self.redis_client.expire(key, self.window)
        return allowed