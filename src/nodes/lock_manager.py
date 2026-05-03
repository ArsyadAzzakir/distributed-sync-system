import logging
import time
import asyncio
from src.consensus.raft import RaftState

logger = logging.getLogger("LockManager")

class DistributedLockManager:
    def __init__(self, raft_node, redis_client):
        self.raft = raft_node
        self.redis = redis_client
        self.locks = {} # Format: { "resource_A": {"owner": "client_1", "expires_at": 169...} }
        
        # Jalankan background task untuk Deadlock Detection
        asyncio.create_task(self.deadlock_detector())

    async def acquire_lock(self, lock_name, client_id, ttl_seconds=10.0):
        if self.raft.state != RaftState.LEADER:
            return False, self.raft.leader_id

        now = time.time()
        # Jika lock ada, cek apakah sudah expired (Deadlock resolution)
        if lock_name in self.locks:
            lock_info = self.locks[lock_name]
            if now > lock_info["expires_at"]:
                logger.warning(f"🔓 Deadlock resolved! Forcibly releasing expired lock '{lock_name}' from {lock_info['owner']}")
                del self.locks[lock_name]
            elif lock_info["owner"] != client_id:
                return False, self.raft.leader_id
        
        # Berikan Lock dengan TTL
        self.locks[lock_name] = {
            "owner": client_id,
            "expires_at": now + ttl_seconds
        }
        logger.info(f"🔒 Granted lock '{lock_name}' to {client_id} (TTL: {ttl_seconds}s)")
        return True, self.raft.leader_id

    async def release_lock(self, lock_name, client_id):
        if self.raft.state == RaftState.LEADER:
            if lock_name in self.locks and self.locks[lock_name]["owner"] == client_id:
                del self.locks[lock_name]
                logger.info(f"🔓 Lock '{lock_name}' properly released by {client_id}")
                return True
        return False

    async def deadlock_detector(self):
        """Mengecek secara berkala jika ada lock yang menggantung (Expired)"""
        while True:
            if self.raft.state == RaftState.LEADER:
                now = time.time()
                expired_locks = [k for k, v in self.locks.items() if now > v["expires_at"]]
                for k in expired_locks:
                    logger.warning(f"🧹 Sweeper: Cleaning up abandoned lock '{k}'")
                    del self.locks[k]
            await asyncio.sleep(5)