import os

class Config:
    NODE_ID = os.getenv("NODE_ID", "unknown")
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    
    # Raft Settings (Gunakan nilai yang lebih lambat agar stabil di terminal)
    ELECTION_TIMEOUT_MIN = 2.0  # 2 detik
    ELECTION_TIMEOUT_MAX = 5.0  # 5 detik
    HEARTBEAT_INTERVAL = 1.0    # 1 detik
    
    PEERS = ["node1", "node2", "node3"]