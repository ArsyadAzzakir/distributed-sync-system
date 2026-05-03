import time
import json
from locust import User, task, between, events
import redis

class RedisClient:
    """Custom Locust client to benchmark Redis operations mimicking our Distributed Queue."""
    def __init__(self, host='localhost', port=6379):
        # Gunakan koneksi sinkron untuk Locust load testing
        self.rc = redis.Redis(host=host, port=port, decode_responses=True)

    def produce(self, queue_name, payload):
        start_time = time.time()
        try:
            data = json.dumps({"payload": payload, "producer": "locust_benchmark"})
            self.rc.lpush(f"queue:{queue_name}", data)
            total_time = int((time.time() - start_time) * 1000)
            events.request.fire(request_type="REDIS", name="produce_queue", response_time=total_time, response_length=len(data))
        except Exception as e:
            events.request.fire(request_type="REDIS", name="produce_queue", response_time=0, response_length=0, exception=e)

class DistributedSystemUser(User):
    wait_time = between(0.1, 0.5) # Stress test dengan request cepat

    def on_start(self):
        # Sesuaikan dengan IP Redis di lokal jika tidak pakai Docker untuk benchmark
        self.client = RedisClient(host='127.0.0.1')

    @task(3)
    def benchmark_queue_produce(self):
        self.client.produce("image_processing", "benchmark_payload_data")