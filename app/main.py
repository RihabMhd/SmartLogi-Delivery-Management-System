from fastapi import FastAPI
from app.core.logging import setup_logging
from app.modules.zones.router import router 
setup_logging()
app = FastAPI(title="SmartLogi DMS")

app.include_router(router)

@app.get("/")
def root():
    return {"message": "SmartLogi API is running"}