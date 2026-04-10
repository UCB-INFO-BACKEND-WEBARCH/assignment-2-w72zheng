import os
from redis import Redis
from rq import Worker, Queue
from urllib.parse import urlparse

redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379")
url = urlparse(redis_url)
conn = Redis(host=url.hostname, port=url.port)

if __name__ == "__main__":
    q = Queue(connection=conn)
    worker = Worker([q], connection=conn)
    worker.work()