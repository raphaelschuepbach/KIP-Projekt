from sqlalchemy.orm import Session
from sqlalchemy import select, desc
from typing import List, Dict, Any
from app.models.event import Event, EventType
from app.schemas.event import EventCreate


async def create_event(db: Session, event: EventCreate) -> Event:
    """Erstellt ein neues Event"""
    db_event = Event(**event.model_dump())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    
    # Broadcast WebSocket-Update
    from app.websocket.manager import manager
    from app.schemas.event import EventResponse
    from app import crud as crud_module
    
    event_response = EventResponse.model_validate(db_event)
    statistics = await get_event_statistics(db, event.game_id)
    
    await manager.broadcast_to_game(event.game_id, {
        "type": "event_created",
        "event": event_response.model_dump(),
        "statistics": statistics
    })
    
    return db_event


async def get_game_events(db: Session, game_id: int, include_deleted: bool = False) -> List[Event]:
    """Gibt alle Events eines Spiels zurück, chronologisch sortiert"""
    query = select(Event).where(Event.game_id == game_id)
    if not include_deleted:
        query = query.where(Event.is_deleted == False)
    query = query.order_by(Event.game_time.asc(), Event.timestamp.asc())
    result = db.execute(query)
    return result.scalars().all()


async def get_latest_event(db: Session, game_id: int) -> Event | None:
    """Gibt das neueste nicht-gelöschte Event eines Spiels zurück"""
    result = db.execute(
        select(Event)
        .where(Event.game_id == game_id, Event.is_deleted == False)
        .order_by(desc(Event.timestamp))
        .limit(1)
    )
    return result.scalar_one_or_none()


async def undo_latest_event(db: Session, game_id: int) -> Event | None:
    """Markiert das neueste Event als gelöscht (is_deleted=True)"""
    event = await get_latest_event(db, game_id)
    if not event:
        return None
    
    event.is_deleted = True
    db.commit()
    db.refresh(event)
    
    # Broadcast WebSocket-Update
    from app.websocket.manager import manager
    from app.schemas.event import EventResponse
    
    event_response = EventResponse.model_validate(event)
    statistics = await get_event_statistics(db, game_id)
    
    await manager.broadcast_to_game(game_id, {
        "type": "event_deleted",
        "event": event_response.model_dump(),
        "statistics": statistics
    })
    
    return event


async def get_event_statistics(db: Session, game_id: int) -> Dict[str, Any]:
    """Berechnet Statistiken aus Events"""
    events = await get_game_events(db, game_id, include_deleted=False)
    
    stats = {
        "player_goals": {},
        "player_assists": {},
        "player_plus_minus": {},
        "player_penalties": {},
        "line_plus_minus": {1: 0, 2: 0, 3: 0},
        "player_bully_won": {},
        "player_bully_lost": {},
        "player_powerplay_plus": {},
        "player_powerplay_minus": {},
        "player_boxplay_plus": {},
        "player_boxplay_minus": {},
    }
    
    for event in events:
        player_id = event.player_id
        line_num = event.line_number
        event_type = event.event_type
        
        # Tore
        if event_type == EventType.GOAL and player_id:
            stats["player_goals"][player_id] = stats["player_goals"].get(player_id, 0) + 1
        
        # Assists - nur zählen wenn es ein zugehöriges Tor gibt
        if event_type == EventType.ASSIST and player_id:
            # Prüfe ob es ein Tor mit dem gleichen game_time gibt (oder innerhalb von ±20 Sekunden)
            assist_time = event.game_time
            has_goal = False
            for other_event in events:
                if (other_event.event_type == EventType.GOAL and 
                    other_event.game_time >= max(0, assist_time - 20) and
                    other_event.game_time <= assist_time + 20 and
                    not other_event.is_deleted):
                    has_goal = True
                    break
            
            # Nur zählen wenn ein Tor gefunden wurde
            if has_goal:
                stats["player_assists"][player_id] = stats["player_assists"].get(player_id, 0) + 1
        
        # Plus/Minus (nur für Spieler, NICHT für Linien)
        if event_type == EventType.PLUS:
            if player_id:
                stats["player_plus_minus"][player_id] = stats["player_plus_minus"].get(player_id, 0) + 1
            # WICHTIG: line_num wird hier NICHT mehr verwendet, da Linien-Statistik nur von line_plus/line_minus Events kommt
        
        if event_type == EventType.MINUS:
            if player_id:
                stats["player_plus_minus"][player_id] = stats["player_plus_minus"].get(player_id, 0) - 1
            # WICHTIG: line_num wird hier NICHT mehr verwendet, da Linien-Statistik nur von line_plus/line_minus Events kommt
        
        # Linien-Plus/Minus (NUR von Linien-Buttons, nicht von Spieler-Plus/Minus-Events)
        if event_type == EventType.LINE_PLUS and line_num:
            stats["line_plus_minus"][line_num] = stats["line_plus_minus"].get(line_num, 0) + 1
        
        if event_type == EventType.LINE_MINUS and line_num:
            stats["line_plus_minus"][line_num] = stats["line_plus_minus"].get(line_num, 0) - 1
        
        # Strafen
        if event_type == EventType.PENALTY and player_id:
            stats["player_penalties"][player_id] = stats["player_penalties"].get(player_id, 0) + 1
        
        # Bully
        if event_type == EventType.BULLY_WON and player_id:
            stats["player_bully_won"][player_id] = stats["player_bully_won"].get(player_id, 0) + 1
        if event_type == EventType.BULLY_LOST and player_id:
            stats["player_bully_lost"][player_id] = stats["player_bully_lost"].get(player_id, 0) + 1
        
        # Powerplay/Boxplay pro Spieler
        if event_type == EventType.POWERPLAY_PLUS and player_id:
            if "player_powerplay_plus" not in stats:
                stats["player_powerplay_plus"] = {}
            stats["player_powerplay_plus"][player_id] = stats["player_powerplay_plus"].get(player_id, 0) + 1
        if event_type == EventType.POWERPLAY_MINUS and player_id:
            if "player_powerplay_minus" not in stats:
                stats["player_powerplay_minus"] = {}
            stats["player_powerplay_minus"][player_id] = stats["player_powerplay_minus"].get(player_id, 0) + 1
        if event_type == EventType.BOXPLAY_PLUS and player_id:
            if "player_boxplay_plus" not in stats:
                stats["player_boxplay_plus"] = {}
            stats["player_boxplay_plus"][player_id] = stats["player_boxplay_plus"].get(player_id, 0) + 1
        if event_type == EventType.BOXPLAY_MINUS and player_id:
            if "player_boxplay_minus" not in stats:
                stats["player_boxplay_minus"] = {}
            stats["player_boxplay_minus"][player_id] = stats["player_boxplay_minus"].get(player_id, 0) + 1
    
    return stats

