# Prompt cache: the same prompt is answered from Redis instead of calling Gemini again
import redis
from langchain_core.globals import set_llm_cache
from langchain_redis import RedisCache

from productreviewsentimentandsummary import config

# If anything about Redis fails, the app still works, just without a cache
try:
    # Connect to Redis
    client = redis.from_url(config.REDIS_URL, socket_connect_timeout=3)
    # Test the connection
    client.execute_command("JSON.GET", "check")  # needs Redis with JSON (Redis 8 has it)
    # Turn on the cache
    set_llm_cache(RedisCache(redis_client=client, ttl=config.CACHE_SECONDS))
    print("Redis cache is ON")
except (redis.RedisError, ValueError) as error:  # ValueError: badly written URL
    print("Redis cache is OFF:", error)
