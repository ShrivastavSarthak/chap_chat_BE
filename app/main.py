from fastapi import FastAPI
from app.db.db import CallDB
from app.router.auth_route import auth_route
from app.router.otp_route import otp_route
from app.router.chat_route import bot_route
from app.service.startup_service import lifespan
from fastapi.middleware.cors import CORSMiddleware
import os
import threading
import time
from urllib.request import urlopen


app = FastAPI(
    title="Chap chat BE",
    version= "1.0.0",
    lifespan=lifespan
)
origins = [
    "http://localhost:3000",
    "https://chap-chat-beib8sm3m-shrivastavsarthaks-projects.vercel.app",
    "https://chap-chat-ochre.vercel.app"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,            # Allows listed origins (or ["*"] for public testing)
    allow_credentials=True,           # Allows cookies and authorization headers
    allow_methods=["*"],              # Allows all HTTP methods (GET, POST, PUT, DELETE, OPTIONS, etc.)
    allow_headers=["*"],              # Allows all headers (e.g., Content-Type, Authorization)
)
CallDB()
app.include_router(auth_route)
app.include_router(otp_route)
app.include_router(bot_route)

@app.get("/health")
def read_root():
    print("FastAPI backend is running successfully!")
    return {"message": "FastAPI backend is running successfully!"}


def _health_check_cron():
    health_url = os.getenv("HEALTH_CHECK_URL", "http://127.0.0.1:8000/health")
    while True:
        time.sleep(60*5)
        try:
            with urlopen(health_url, timeout=10):
                pass
        except Exception as exc:
            print(f"Health check cron failed: {exc}")


threading.Thread(target=_health_check_cron, daemon=True).start()

@app.get("/")
async def root():
    print("-----------Port is running on 8000-------------------")
    return{
        "message":"Backend is running"
    }