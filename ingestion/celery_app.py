from celery import Celery
from dotenv import load_dotenv
import os

load_dotenv()

redis_link = os.getenv("REDIS_URL", "redis://localhost:6379/0")
if redis_link.startswith("rediss://"):
    redis_link += "?ssl_cert_reqs=CERT_REQUIRED"

app = Celery('grant-rag-worker', 
             broker=redis_link,
             backend=redis_link,
             include=['ingestion.injest'])

# Keep an idle worker from burning Upstash's command quota.
# BRPOP still returns the moment a task is queued, so this does not slow
# tasks down; it only stops the worker re-issuing BRPOP every 1s when idle.
app.conf.broker_transport_options = {"polling_interval": 60}
# Remote control (celery inspect/control) isn't used; it keeps an extra
# pub/sub channel open that gets health-checked.
app.conf.worker_enable_remote_control = False