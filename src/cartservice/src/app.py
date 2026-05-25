from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.responses import PlainTextResponse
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
from nats.errors import ConnectionClosedError, TimeoutError, NoServersError
import redis
import logging
# TEST

app = FastAPI(title="CartService", description="Service de gestion des paniers client", version="1.0.0", openapi_tags=[{"name": "Service API"}])

# Métrics
try:
    REQUEST_COUNTER = REGISTRY._names_to_collectors["cartservice_requests_total"]
except KeyError:
    REQUEST_COUNTER = Counter("cartservice_requests_total", "Nombre de requêtes par client et par méthode HTTP", ["customer_id", "method"])

Instrumentator().instrument(app).expose(app, endpoint="/metrics", summary='Get service metrics', tags=["Metrics"])

# ENV Variables
API_KEY = os.getenv("API_KEY", "test")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", 6379)
DB_NUM = os.getenv("DB_NUM", 0)

db = redis.Redis(host=DB_HOST, port=DB_PORT, db=0, decode_responses=True)


@app.get("/cart/{customer_id}", summary="Get the cart of a customer", tags=["Service API"])
async def get_cart(customer_id: int, x_api_key: str = Header(None)):
    # Métrics
    REQUEST_COUNTER.labels(customer_id, "GET").inc()

    # Vérification Clé API
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Incorrect or missing API key")
    
    # Get cart in db
    cart = db.get(customer_id)
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    return json.loads(cart)


@app.post("/cart/{customer_id}", summary="Add an item in the cart of a customer", tags=["Service API"])
async def set_cart(customer_id: int, request: Request, x_api_key: str = Header(None)):
    # Métrics
    REQUEST_COUNTER.labels(customer_id, "POST").inc()

    # Vérification Clé API
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Incorrect or missing API key")
    
    # Init cart if not exists
    if db.exists(customer_id) == 0:
        db.set(customer_id, '{"items": [], "total_items": 0}')

    # Get cart
    cart = db.get(customer_id)
    cart = json.loads(cart)

    # Payload de la requête
    payload = await request.json()

    # Ajout / update item
    ok = 0
    for item in cart["items"]:
        if item["product_id"] == payload["product_id"]:
            item["quantity"] += payload["quantity"]
            cart["total_items"] += payload["quantity"]
            ok = 1

    if ok == 0:
        cart["items"].append(payload)
        cart["total_items"] += payload["quantity"]

    # Sauvegarde
    db.set(customer_id, json.dumps(cart))

    return PlainTextResponse("Added", status_code=201)



@app.delete("/cart/{customer_id}", summary="Delete the cart of a customer", tags=["Service API"])
async def set_cart(customer_id: int, x_api_key: str = Header(None)):
    # Métrics
    REQUEST_COUNTER.labels(customer_id, "DELETE").inc()

    # Vérification Clé API
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Incorrect or missing API key")
    
    # Get cart in db
    cart = db.get(customer_id)
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    db.delete(customer_id)

    return "Ok"



if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=5000, reload=True)