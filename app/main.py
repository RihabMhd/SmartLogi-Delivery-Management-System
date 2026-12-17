from fastapi import FastAPI
from app.core.logging import setup_logging
from app.modules.zones.router import router as zones_router
from app.core.exception_handlers import register_exception_handlers

setup_logging()
app = FastAPI(title="SmartLogi DMS")
register_exception_handlers(app)
app.include_router(zones_router)

@app.get("/")
def root():
    return {"message": "SmartLogi API is running"}