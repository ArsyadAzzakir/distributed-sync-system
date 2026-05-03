import asyncio
import logging
import redis.asyncio as redis
from src.utils.config import Config
from src.consensus.raft import RaftNode

class IntegratedNode:
    def __init__(self, node_id):
        self.node_id = node_id
        self.redis_client = None
        self.raft = None
        self.logger = logging.getLogger(node_id)

    async def start(self):
        self.logger.info(f"Starting Integrated Node: {self.node_id}")
        
        # Inisialisasi Redis
        self.redis_client = redis.Redis(
            host=Config.REDIS_HOST, 
            port=Config.REDIS_PORT, 
            decode_responses=True
        )
        
        # PASTIKAN DUA ARGUMEN DI SINI: node_id dan redis_client
        self.raft = RaftNode(self.node_id, self.redis_client)
        
        # Jalankan protokol Raft
        await self.raft.start()
        
        # Loop utama agar container tetap hidup
        while True:
            await asyncio.sleep(10)

if __name__ == "__main__":
    import os
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s')
    node_id = os.getenv("NODE_ID", "unknown_node")
    app = IntegratedNode(node_id)
    asyncio.run(app.start())