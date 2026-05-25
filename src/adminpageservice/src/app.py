from fastapi import FastAPI, Request, status, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
import uvicorn
from pathlib import Path
from starlette.middleware.sessions import SessionMiddleware
import os
import redis
import json
import psycopg2
from psycopg2.extras import RealDictCursor
import asyncio
import nats
# TEST


ADMIN_USERNAME = os.getenv("ADMIN_USERNAMEname", "admin")
ADMIN_PASSWORD = os.getenv("admin_password", "toto")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", 6379)
DB_NUM = os.getenv("DB_NUM", 0)
POSTGRES_DB = os.getenv("POSTGRES_DB", "customers")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "customers-db-service")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "Totoroekgnrekojrefiorjefionoeringiorenjùrioengeo123")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", 5432)
POSTGRES_USER = os.getenv("POSTGRES_USER", "admin")


app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.add_middleware(SessionMiddleware, secret_key="toto123456", max_age=3600)


@app.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login", response_class=HTMLResponse)
async def login_post(request: Request):
    form = await request.form()
    username = form.get("username")
    password = form.get("password")

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        request.session["logged"] = True
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    
    return templates.TemplateResponse("login.html", {"request": request, "error": "Identifiants incorrects"}) 


@app.get("/", response_class=HTMLResponse)
async def main(request: Request):

    if "logged" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    
    return templates.TemplateResponse("main.html", {"request": request})


@app.get("/commandes", response_class=HTMLResponse)
async def commands(request: Request):

    if "logged" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    
    orders_data = []
    try:
        db = redis.Redis(host=DB_HOST, port=DB_PORT, db=0, decode_responses=True)
        keys = db.keys("*")
        if keys:
            values = db.mget(keys)
            for val in values:
                if val:
                    orders_data.append(json.loads(val))
    except Exception as e:
        print(f"Error connecting to Redis: {e}")
    
    return templates.TemplateResponse("commandes.html", {"request": request, "orders": orders_data})


@app.get("/clients", response_class=HTMLResponse)
async def commands(request: Request):

    if "logged" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    
    try:
        conn = psycopg2.connect(host=POSTGRES_HOST,port=POSTGRES_PORT,database=POSTGRES_DB,user=POSTGRES_USER,password=POSTGRES_PASSWORD)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT * FROM customers")
        customers = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error connecting to Postgres: {e}")
        customers = []

    return templates.TemplateResponse("clients.html", {"request": request, "clients": customers})


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=9000, reload=True)