import logging
import json
import asyncio
from collections import OrderedDict
from src.utils.config import Config

logger = logging.getLogger(f"Cache-{Config.NODE_ID}")

class LRUCache:
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache:
            return None
        self.cache.move_to_end(key) # Mark as recently used
        return self.cache[key]

    def put(self, key, value):
        self.cache[key] = value
        self.cache.move_to_end(key)
        if len(self.cache) > self.capacity:
            # Pop the first item (Least Recently Used)
            evicted_key, _ = self.cache.popitem(last=False)
            logger.info(f"🗑️ LRU Evicted key: {evicted_key}")

    def invalidate(self, key):
        if key in self.cache:
            del self.cache[key]
            logger.info(f"💥 Cache invalidated for key: {key}")

class DistributedCache:
    def __init__(self, redis_client):
        self.node_id = Config.NODE_ID
        self.redis = redis_client
        self.local_cache = LRUCache(capacity=5) # Kapasitas kecil agar LRU terlihat
        
    async def start_listening(self):
        """Mendengarkan broadcast invalidasi dari node lain"""
        pubsub = self.redis.pubsub()
        await pubsub.subscribe("cache_coherence")
        
        async for msg in pubsub.listen():
            if msg["type"] == "message":
                data = json.loads(msg["data"])
                sender = data.get("sender")
                
                # Jika pesan dari node lain, lakukan invalidasi
                if sender != self.node_id and data["action"] == "INVALIDATE":
                    key_to_invalidate = data["key"]
                    self.local_cache.invalidate(key_to_invalidate)

    async def get_data(self, key):
        """Ambil data dari local cache, jika tidak ada, ambil dari database (Redis)"""
        val = self.local_cache.get(key)
        if val is not None:
            logger.info(f"⚡ Cache HIT for '{key}': {val}")
            return val
            
        logger.info(f"🐌 Cache MISS for '{key}'. Fetching from Source...")
        val = await self.redis.get(f"db:{key}")
        if val:
            self.local_cache.put(key, val)
        return val

    async def update_data(self, key, value):
        """Update data di database dan broadcast invalidasi ke node lain"""
        # 1. Update ke Source of Truth
        await self.redis.set(f"db:{key}", value)
        
        # 2. Update local cache
        self.local_cache.put(key, value)
        logger.info(f"💾 Updated '{key}' to '{value}'")
        
        # 3. Broadcast Invalidate ke cluster
        msg = {"sender": self.node_id, "action": "INVALIDATE", "key": key}
        await self.redis.publish("cache_coherence", json.dumps(msg))