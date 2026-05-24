from fastapi import FastAPI
import logging
import random
import json
from kafka import KafkaProducer
import time

app = FastAPI()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_producer():
    for i in range(10):
        try:
            producer = KafkaProducer(
                bootstrap_servers='kafka:9092',
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            return producer
        except Exception as e:
            logger.warning(f"Kafka not ready, retrying ({i+1}/10)...")
            time.sleep(3)
    return None

producer = None

@app.on_event("startup")
async def startup():
    global producer
    producer = get_producer()
    if producer:
        logger.info("Connected to Kafka!")
    else:
        logger.warning("Could not connect to Kafka")

@app.get("/health")
def health():
    return {"status": "ok", "service": "inventory-service"}

@app.get("/inventory/{user_id}")
async def get_inventory(user_id: int):
    logger.info(f"Fetching inventory for user {user_id}")
    
    if random.random() < 0.1:
        logger.error(f"Inventory lookup failed for user {user_id}")
        if producer:
            producer.send("service-events", {
                "service": "inventory-service",
                "event": "inventory_failed",
                "user_id": user_id,
                "error": "Database connection lost"
            })
        return {"status": "failed", "user_id": user_id, "error": "Database connection lost"}
    
    if producer:
        producer.send("service-events", {
            "service": "inventory-service",
            "event": "inventory_fetched",
            "user_id": user_id,
            "items": ["sneakers", "t-shirt", "hat"]
        })

    return {
        "user_id": user_id,
        "items": ["sneakers", "t-shirt", "hat"],
        "in_stock": True
    }