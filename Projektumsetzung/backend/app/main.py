from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import create_tables, SessionLocal
from app import crud
from app.schemas.player import PlayerCreate
from app.models.player import PlayerRole
from app.api.routes import players, games, events, websocket
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Unihockey Stats API",
    version="1.0.0",
    description="API für Unihockey Statistik-System"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Für Development - in Production einschränken
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(players.router, prefix="/api/players", tags=["players"])
app.include_router(games.router, prefix="/api/games", tags=["games"])
app.include_router(events.router, prefix="/api/events", tags=["events"])
app.include_router(websocket.router, tags=["websocket"])


@app.on_event("startup")
async def startup_event():
    """Startup-Event: Erstellt Tabellen und loggt Status"""
    create_tables()
    # Seed: Standard-Spieler laden, falls leer
    db = SessionLocal()
    try:
        existing_players = await crud.player.get_all_players(db)
        if not existing_players:
            players_data = [
                {"name": "D.Geissbühler", "role": PlayerRole.FIELD_PLAYER},
                {"name": "B.Lüthi", "role": PlayerRole.FIELD_PLAYER},
                {"name": "L.Leuenberger", "role": PlayerRole.FIELD_PLAYER},
                {"name": "R.Schüpbach", "role": PlayerRole.FIELD_PLAYER},
                {"name": "M.Geissbühler", "role": PlayerRole.FIELD_PLAYER},
                {"name": "C.Mühle", "role": PlayerRole.FIELD_PLAYER},
                {"name": "N.Nyffenegger", "role": PlayerRole.FIELD_PLAYER},
                {"name": "M.Nyffeler", "role": PlayerRole.FIELD_PLAYER},
                {"name": "R.Moser", "role": PlayerRole.FIELD_PLAYER},
                {"name": "T.Loosli", "role": PlayerRole.FIELD_PLAYER},
                {"name": "B.Jordi", "role": PlayerRole.GOALKEEPER},
                {"name": "C.Loosli", "role": PlayerRole.GOALKEEPER},
                {"name": "M.Nyffenegger", "role": PlayerRole.FIELD_PLAYER},
            ]
            for pd in players_data:
                await crud.player.create_player(db, PlayerCreate(name=pd["name"], role=pd["role"]))
            logger.info("Standard-Spieler initialisiert (Startup-Seeding)")
        else:
            logger.info("Spieler bereits vorhanden: %d", len(existing_players))
    finally:
        db.close()
    logger.info("Backend started")
    logger.info("Database tables created")


@app.get("/health")
async def health_check():
    """Health-Check-Endpoint"""
    return {"status": "healthy", "message": "Unihockey Stats API is running"}


@app.get("/")
async def root():
    """Root-Endpoint"""
    return {
        "message": "Unihockey Stats API",
        "version": "1.0.0",
        "docs": "/docs"
    }

