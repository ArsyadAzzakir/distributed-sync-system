import time
import asyncio
from src.nodes.cache_node import LRUCache

def test_lru_cache_throughput():
    """Performance test: Mengukur seberapa cepat LRU Cache bisa menangani jutaan operasi"""
    cache = LRUCache(capacity=1000)
    
    start_time = time.time()
    operations = 100_000
    
    for i in range(operations):
        cache.put(f"key_{i}", i)
        if i % 2 == 0:
            cache.get(f"key_{i//2}")
            
    end_time = time.time()
    throughput = operations / (end_time - start_time)
    
    print(f"\nThroughput LRU Cache: {throughput:,.2f} operations/second")
    assert throughput > 10000 # Sistem harus bisa menangani setidaknya 10k ops/detik