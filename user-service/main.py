from fastapi import FastAPI
import httpx
import logging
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
    return {"status": "ok", "service": "user-service"}

@app.get("/user/{user_id}")
async def get_user(user_id: int):
    logger.info(f"Fetching user {user_id}")
    
    async with httpx.AsyncClient() as client:
        inventory = await client.get(f"http://inventory-service:8002/inventory/{user_id}")
    
    inventory_data = inventory.json()
    
    if producer:
        producer.send("service-events", {
            "service": "user-service",
            "event": "user_fetched",
            "user_id": user_id,
            "inventory_status": inventory_data.get("status", "success")
        })

    return {
        "user_id": user_id,
        "name": f"User {user_id}",
        "inventory": inventory_data
    }