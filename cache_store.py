from typing import Optional
import os
import logging
import redis
import time

USE_REDIS=False

try:
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
    redis_client = redis.Redis.from_url(REDIS_URL)
    redis_client.ping()
    USE_REDIS = True 
    logging.info("Connected to Redis successfully and will be used for caching.")
except Exception as e:
    logging.warning(f"Could not connect to Redis: {e}. Falling back to in-memory cache.")
    USE_REDIS = False
    _client={}


logging.info(f"cache Backend:{'Redis' if USE_REDIS else 'In-Memory' }")


def _key(key:str)->str:
    """Generate a cache key"""
    return f"genai cache:{key}"


def get(key:str)->Optional[str]:
    """Get a value from the cache"""
    if USE_REDIS:
        try:
            value = redis_client.get(_key(key))
            return value.decode('utf-8') if value else None
        except Exception as e:
            logging.error(f"Error getting key '{key}' from Redis: {e}")
            return None
    else:
        value,expiry = _client.get(_key(key), (None, None))
        if time.time() < expiry:
            return value
        return None

def set(key:str, value:str, ttl:int=3600)->None:
    """Set a value in the cache with an optional TTL (in seconds)"""
    if USE_REDIS:
        try:
            redis_client.setex(_key(key), ttl, value)
        except Exception as e:
            logging.error(f"Error setting key '{key}' in Redis: {e}")
    else:
        _client[key] = (value, time.time() + ttl)