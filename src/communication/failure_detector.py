import time

class FailureDetector:
    """Tracks heartbeats to dynamically detect node failures."""
    def __init__(self, timeout_threshold=2.0):
        self.timeout_threshold = timeout_threshold
        self.last_seen = {}

    def heartbeat_received(self, node_id: str):
        self.last_seen[node_id] = time.time()

    def is_node_dead(self, node_id: str) -> bool:
        if node_id not in self.last_seen:
            return True # Never seen
        return (time.time() - self.last_seen[node_id]) > self.timeout_threshold
    
    def get_active_nodes(self) -> list:
        now = time.time()
        return [node for node, last_time in self.last_seen.items() 
                if (now - last_time) <= self.timeout_threshold]