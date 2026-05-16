import random
import time
from fastapi import FastAPI
from prometheus_client import Histogram, Counter
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="movie-recsys")

PREDICTIONS = Counter(
    "recsys_predictions_total",
    "Total prediction requests"
)
LATENCY = Histogram(
    "recsys_request_latency_seconds",
    "Recommendation latency in seconds",
    buckets=(0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0, 5.0)
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/predict")
def predict(user_id: int = 1, top_k: int = 10):
    start = time.time()
    time.sleep(random.uniform(0.05, 0.4))
    movies = [random.randint(1, 10000) for _ in range(top_k)]
    LATENCY.observe(time.time() - start)
    PREDICTIONS.inc()
    return {"user_id": user_id, "recommendations": movies}

Instrumentator().instrument(app).expose(app)