from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from kafka import KafkaConsumer
import threading
import json
from collections import defaultdict
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store
events = []
incident_reports = []
failure_counts = defaultdict(int)
success_counts = defaultdict(int)

def consume_kafka():
    try:
        consumer = KafkaConsumer(
            "service-events",
            bootstrap_servers="kafka:9092",
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            auto_offset_reset="earliest",
            consumer_timeout_ms=-1
        )
        for message in consumer:
            event = message.value
            event["timestamp"] = datetime.utcnow().isoformat()
            events.append(event)
            if len(events) > 200:
                events.pop(0)
            service = event.get("service", "unknown")
            if "failed" in event.get("event", ""):
                failure_counts[service] += 1
            else:
                success_counts[service] += 1
    except Exception as e:
        print(f"Kafka consumer error: {e}")

@app.on_event("startup")
def startup():
    thread = threading.Thread(target=consume_kafka, daemon=True)
    thread.start()

@app.get("/events")
def get_events():
    return list(reversed(events[-50:]))

@app.get("/stats")
def get_stats():
    services = ["user-service", "payment-service", "inventory-service"]
    return [
        {
            "service": s,
            "failures": failure_counts[s],
            "successes": success_counts[s],
            "status": "degraded" if failure_counts[s] > 0 else "healthy"
        }
        for s in services
    ]

@app.post("/incident")
def add_incident(report: dict):
    report["timestamp"] = datetime.utcnow().isoformat()
    incident_reports.append(report)
    return {"ok": True}

@app.get("/incidents")
def get_incidents():
    return list(reversed(incident_reports))