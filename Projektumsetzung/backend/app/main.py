from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import create_tables
from .api.routes import players, games, events, websocket
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Unihockey Stats API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    create_tables()
    logger.info("Backend started")

# Include routers
app.include_router(players.router, prefix="/api")
app.include_router(games.router, prefix="/api")
app.include_router(events.router, prefix="/api")
app.include_router(websocket.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Unihockey Stats API is running"}
