from fastapi import FastAPI
from app.api.v1 import advice, farmer, calls, health
from app.api.v1 import calls
from app.api.v1 import audio
from app.api.v1 import analytics
from app.api.v1 import chat
from app.api.v1 import simulation


app = FastAPI(
    title="Sahyogi API",
    description="Voice-first multilingual farming advisory system",
    version="1.0.0"
)

# Include routers
app.include_router(advice.router, prefix="/api/v1/advice", tags=["Advice"])
app.include_router(farmer.router, prefix="/api/v1/farmer", tags=["Farmer"])
app.include_router(calls.router, prefix="/api/v1/calls", tags=["Calls"])
app.include_router(health.router, prefix="/api/v1/health", tags=["Health"])
app.include_router(calls.router, prefix="/api/v1/call")
app.include_router(audio.router, prefix="/api/v1/audio")
app.include_router(analytics.router, prefix="/api/v1/analytics")
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])
app.include_router(simulation.router, prefix="/api/v1/simulate-sell", tags=["Simulation"])


