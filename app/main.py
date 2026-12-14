from fastapi import FastAPI
from app.core.logging import setup_logging

setup_logging()
app = FastAPI(title="SmartLogi DMS")


@app.get("/")
def root():
    return {"message": "SmartLogi API is running"}