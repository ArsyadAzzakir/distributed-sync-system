import asyncio
import random
import logging
from enum import Enum
from src.utils.config import Config

class RaftState(Enum):
    FOLLOWER = 1
    CANDIDATE = 2
    LEADER = 3

class RaftNode:
    # MENERIMA DUA ARGUMEN
    def __init__(self, node_id, redis_client):
        self.node_id = node_id
        self.redis = redis_client
        self.state = RaftState.FOLLOWER
        self.term = 0
        self.logger = logging.getLogger(f"Raft-{node_id}")

    async def start(self):
        self.logger.info(f"Raft Node {self.node_id} initialized.")
        asyncio.create_task(self.run_election_timer())

    async def run_election_timer(self):
        while True:
            # Gunakan timeout dari config (dalam detik)
            timeout = random.uniform(Config.ELECTION_TIMEOUT_MIN, Config.ELECTION_TIMEOUT_MAX)
            await asyncio.sleep(timeout)
            if self.state != RaftState.LEADER:
                await self.start_election()

    async def start_election(self):
        self.term += 1
        self.state = RaftState.CANDIDATE
        self.logger.info(f"Starting election for Term {self.term}")
        
        # Simulasi menang election (sederhana untuk demo)
        await asyncio.sleep(random.uniform(0.5, 1.0))
        if self.state == RaftState.CANDIDATE:
            await self.become_leader()

    async def become_leader(self):
        self.state = RaftState.LEADER
        self.logger.info(f"🏆 Won election! Node {self.node_id} is now LEADER for Term {self.term}")
        while self.state == RaftState.LEADER:
            self.logger.info(f"💓 Leader {self.node_id} sending Heartbeat...")
            await asyncio.sleep(Config.HEARTBEAT_INTERVAL)