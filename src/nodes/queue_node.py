import hashlib
import bisect
import json
import time
import logging
import asyncio
from src.utils.config import Config
from src.utils.metrics import PerformanceMonitor

logger = logging.getLogger(f"Queue-{Config.NODE_ID}")

class ConsistentHashRing:
    def __init__(self, nodes, virtual_nodes=100):
        self.nodes = nodes
        self.virtual_nodes = virtual_nodes
        self.ring = {}
        self.sorted_keys = []
        self._build_ring()

    def _hash(self, key):
        return int(hashlib.md5(key.encode('utf-8')).hexdigest(), 16)

    def _build_ring(self):
        for node in self.nodes:
            for i in range(self.virtual_nodes):
                self.ring[self._hash(f"{node}:vnode:{i}")] = node
                self.sorted_keys.append(self._hash(f"{node}:vnode:{i}"))
        self.sorted_keys.sort()

    def get_node(self, key):
        if not self.ring: return None
        h = self._hash(key)
        idx = bisect.bisect(self.sorted_keys, h)
        if idx == len(self.sorted_keys): idx = 0
        return self.ring[self.sorted_keys[idx]]

class DistributedQueue:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.node_id = Config.NODE_ID
        self.hash_ring = ConsistentHashRing(Config.PEERS)
        self.monitor = PerformanceMonitor() # <-- Integrasi ML Monitor
        
    async def produce(self, queue_name, message):
        target_node = self.hash_ring.get_node(queue_name)
        data = json.dumps({"payload": message, "producer": self.node_id})
        await self.redis.lpush(f"queue:{queue_name}", data)
        logger.info(f"Produced msg to '{queue_name}' 🎯 (Hashed to: {target_node})")
        return target_node

    async def consume(self, queue_name):
        target_node = self.hash_ring.get_node(queue_name)
        if target_node != self.node_id: return None
            
        main_queue = f"queue:{queue_name}"
        processing_queue = f"processing:{queue_name}:{self.node_id}"
        
        try:
            msg = await self.redis.brpoplpush(main_queue, processing_queue, timeout=1)
            if msg:
                start_time = time.time() # Mulai timer
                data = json.loads(msg)
                logger.info(f"📥 Consuming task from '{queue_name}': {data['payload']}")
                
                # Simulasi waktu pemrosesan (kadang cepat, kadang sangat lambat untuk memicu Anomaly)
                import random
                processing_delay = 0.5 if random.random() > 0.1 else 2.5
                await asyncio.sleep(processing_delay)
                
                # Hitung performa dan deteksi anomali
                time_taken = time.time() - start_time
                self.monitor.detect_anomaly(time_taken)
                self.monitor.record_processing_time(time_taken)
                
                await self.redis.lrem(processing_queue, 1, msg)
                logger.info(f"✅ Task completed in {time_taken:.2f}s")
                return data
                
        except asyncio.TimeoutError: pass
        except Exception as e: logger.error(f"Error: {e}")
        return None