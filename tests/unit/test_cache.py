import pytest
from src.nodes.cache_node import LRUCache

def test_lru_cache_eviction():
    cache = LRUCache(capacity=3)
    
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    
    # Akses 'a' agar menjadi most recently used
    assert cache.get("a") == 1
    
    # Tambah elemen baru, ini harus mengusir 'b' (karena least recently used)
    cache.put("d", 4)
    
    assert cache.get("b") is None
    assert cache.get("c") == 3
    assert cache.get("d") == 4
    assert cache.get("a") == 1

def test_cache_invalidation():
    cache = LRUCache(capacity=3)
    cache.put("x", 100)
    cache.invalidate("x")
    assert cache.get("x") is None