from fastapi import FastAPI, HTTPException, Header
from prometheus_client import Counter, REGISTRY
from prometheus_fastapi_instrumentator import Instrumentator
from typing import Dict, Optional
import uvicorn
import jsonschema
import json
import requests
import os
import random
import datetime
import asyncio
import nats
import logging
from nats.errors import ConnectionClosedError, TimeoutError, NoServersError


app = FastAPI(title="CheckoutService", description="Service de gestion de la validation d'un panier", version="1.0.0", openapi_tags=[{"name": "Service API"}])

# Métrics
try:
    REQUEST_COUNTER = REGISTRY._names_to_collectors["checkout_requests_total"]
except KeyError:
    REQUEST_COUNTER = Counter("checkout_requests_total", "Nombre de requêtes par client", ["customer_id"])

Instrumentator().instrument(app).expose(app, endpoint="/metrics", summary='Get service metrics', tags=["Metrics"])

# ENV Variables
API_KEY = os.getenv("API_KEY", "test")
NATS_HOST = os.getenv("NATS_HOST", "")
NATS_PORT = os.getenv("NATS_PORT", "")
CARTSERVICE_URL = os.getenv("CARTSERVICE_URL", "http://127.0.0.1")
CARTSERVICE_API_KEY = os.getenv("CARTSERVICE_API_KEY", "")
CUSTOMERSSERVICE_URL = os.getenv("CUSTOMERSSERVICE_URL", "")
CUSTOMERSSERVICE_API_KEY = os.getenv("CUSTOMERSSERVICE_API_KEY", "")
PRODUCTCATALOGSERVICE_URL = os.getenv("PRODUCTCATALOGSERVICE_URL", "")
PRODUCTCATALOGSERVICE_API_KEY = os.getenv("PRODUCTCATALOGSERVICE_API_KEY", "")
PAYMENTSERVICE_URL = os.getenv("PAYMENTSERVICE_URL", "")
PAYMENTSERVICE_API_KEY = os.getenv("PAYMENTSERVICE_API_KEY", "")

# Logger
logger = logging.getLogger()
logging.basicConfig(level=logging.DEBUG)

def verifyJSON(data):
    schema = {
        "type": "object",
        "properties": {
            "customer_id": {"type": "integer"},
            "consignee": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "address": {"type": "string"},
                    "city": {"type": "string"},
                    "postalzip": {"type": "string"}
                },
                "required": ["name", "address", "city", "postalzip"]
            },
            "credit_card": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "number": {"type": "string"},
                    "cvv": {"type": "string"},
                    "expiration_year": {"type": "integer"},
                    "expiration_month": {"type": "integer"}
                },
                "required": ["owner", "number", "cvv", "expiration_year", "expiration_month"]
            }

        },
        "required": ["customer_id", "consignee", "credit_card"]
    }
    jsonschema.validate(instance=data, schema=schema)


@app.post("/order", summary="Process the order", tags=["Service API"])
async def order(data: Dict, x_api_key: str = Header(None)):
    # Vérification Clé API
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Incorrect or missing API key")
    
    # Vérification JSON
    try:
        verifyJSON(data)
    except jsonschema.ValidationError:
        raise HTTPException(status_code=401, detail="Incorrect JSON schema")
    
    # Metrics
    REQUEST_COUNTER.labels(data["customer_id"]).inc()
    
    # 1. Get Cart
    headers = {"X-API-KEY": CARTSERVICE_API_KEY}
    res = requests.get(f"http://{CARTSERVICE_URL}/cart/{data["customer_id"]}", headers=headers)
    if res.status_code != 200:
        raise HTTPException(status_code=res.status_code, detail=res.text)
    cart = res.json()

    # 2. Get User infos
    headers = {"X-API-KEY": CUSTOMERSSERVICE_API_KEY}
    res = requests.get(f"http://{CUSTOMERSSERVICE_URL}/customer/{data["customer_id"]}", headers=headers)
    if res.status_code != 200:
        raise HTTPException(status_code=res.status_code, detail=res.text)
    customer = res.json()

    # 3. Get Total price
    total_price = 0
    for item in cart["items"]:
        headers = {"X-API-KEY": PRODUCTCATALOGSERVICE_API_KEY}
        res = requests.get(f"http://{PRODUCTCATALOGSERVICE_URL}/product/{item["product_id"]}", headers=headers)
        if res.status_code != 200:
            raise HTTPException(status_code=res.status_code, detail=res.text)
        product = res.json()
        total_price = total_price + (product["price"] * item["quantity"])

    # 4. Create order JSON
    order = {}
    order["order"] = {
        "reference": random.randint(100000000000,999999999999),
        "date": datetime.datetime.today().strftime("%Y-%m-%d")
    }
    order["customer"] = customer
    order["items"] = cart["items"]
    order["total_items"] = cart["items"]
    order["total_price"] = total_price

    # 4. Payment validation
    headers = {"X-API-KEY": PAYMENTSERVICE_API_KEY}
    payment_data = {}
    payment_data["amount"] = total_price
    payment_data["credit_card"] = data["credit_card"]
    res = requests.post(f"http://{PAYMENTSERVICE_URL}/payment", headers=headers, json=payment_data)
    if res.status_code != 200:
        raise HTTPException(status_code=res.status_code, detail=res.text)
    payment = res.json()

    # 5. Send NATS message
    logger.info("Debut NATS")
    nc = await nats.connect(f"{NATS_HOST}:{NATS_PORT}")
    #await nc.publish("order", order)
    await nc.publish("order", json.dumps(order).encode('utf-8'))
    await nc.flush()
    await nc.close()
    logger.info("Fin NATS")

    # 6. Delete Cart
    headers = {"X-API-KEY": CARTSERVICE_API_KEY}
    res = requests.delete(f"http://{CARTSERVICE_URL}/cart/{data["customer_id"]}", headers=headers)
    if res.status_code != 200:
        raise HTTPException(status_code=res.status_code, detail=res.text)


    return {"message": "ok"}



if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
