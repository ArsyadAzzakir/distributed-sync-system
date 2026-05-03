import json
import logging
import asyncio

logger = logging.getLogger("MessageBroker")

class MessageBroker:
    """A wrapper for network communication abstracting the underlying transport (Redis Pub/Sub)."""
    def __init__(self, redis_client):
        self.redis = redis_client

    async def broadcast(self, channel: str, message: dict):
        """Send message to all nodes subscribed to the channel."""
        try:
            payload = json.dumps(message)
            await self.redis.publish(channel, payload)
        except Exception as e:
            logger.error(f"Broadcast failed on channel {channel}: {e}")

    async def send_direct(self, target_node: str, channel: str, message: dict):
        """Simulate point-to-point communication by wrapping target node ID."""
        message["_target"] = target_node
        await self.broadcast(channel, message)