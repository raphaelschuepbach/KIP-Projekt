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
        "line_plus_minus": {1: 0, 2: 0, 3: 0},
        "player_bully_won": {},
        "player_bully_lost": {},
        "powerplay_plus": 0,
        "powerplay_minus": 0,
        "boxplay_plus": 0,
        "boxplay_minus": 0,
    }
    
    for event in events:
        player_id = event.player_id
        line_num = event.line_number
        event_type = event.event_type
        
        # Tore
        if event_type == EventType.GOAL and player_id:
            stats["player_goals"][player_id] = stats["player_goals"].get(player_id, 0) + 1
        
        # Assists
        if event_type == EventType.ASSIST and player_id:
            stats["player_assists"][player_id] = stats["player_assists"].get(player_id, 0) + 1
        
        # Plus/Minus
        if event_type == EventType.PLUS:
            if player_id:
                stats["player_plus_minus"][player_id] = stats["player_plus_minus"].get(player_id, 0) + 1
            if line_num:
                stats["line_plus_minus"][line_num] = stats["line_plus_minus"].get(line_num, 0) + 1
        
        if event_type == EventType.MINUS:
            if player_id:
                stats["player_plus_minus"][player_id] = stats["player_plus_minus"].get(player_id, 0) - 1
            if line_num:
                stats["line_plus_minus"][line_num] = stats["line_plus_minus"].get(line_num, 0) - 1
        
        # Bully
        if event_type == EventType.BULLY_WON and player_id:
            stats["player_bully_won"][player_id] = stats["player_bully_won"].get(player_id, 0) + 1
        if event_type == EventType.BULLY_LOST and player_id:
            stats["player_bully_lost"][player_id] = stats["player_bully_lost"].get(player_id, 0) + 1
        
        # Powerplay/Boxplay
        if event_type == EventType.POWERPLAY_PLUS:
            stats["powerplay_plus"] += 1
        if event_type == EventType.POWERPLAY_MINUS:
            stats["powerplay_minus"] += 1
        if event_type == EventType.BOXPLAY_PLUS:
            stats["boxplay_plus"] += 1
        if event_type == EventType.BOXPLAY_MINUS:
            stats["boxplay_minus"] += 1
    
    return stats

