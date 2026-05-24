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
    return {"status": "ok", "service": "payment-service"}

@app.post("/payment/{user_id}")
async def process_payment(user_id: int):
    logger.info(f"Processing payment for user {user_id}")
    
    if random.random() < 0.2:
        logger.error(f"Payment failed for user {user_id}")
        if producer:
            producer.send("service-events", {
                "service": "payment-service",
                "event": "payment_failed",
                "user_id": user_id,
                "error": "Payment gateway timeout"
            })
        return {"status": "failed", "user_id": user_id, "error": "Payment gateway timeout"}
    
    if producer:
        producer.send("service-events", {
            "service": "payment-service",
            "event": "payment_success",
            "user_id": user_id,
            "amount": 99.99
        })
    
    return {"status": "success", "user_id": user_id, "amount": 99.99}