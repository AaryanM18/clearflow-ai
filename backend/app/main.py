
from fastapi import FastAPI

app = FastAPI(
    title="ClearFlow AI",
    description="AI-powered customs clearance and shipment management system",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to ClearFlow AI",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ClearFlow AI Backend"
    }
