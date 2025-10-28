from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from ..models.event import Event, EventType
from ..schemas.event import EventCreate, EventResponse
from ..websocket.manager import ConnectionManager

# Globale ConnectionManager-Instanz
manager = ConnectionManager()

async def create_event(db: Session, event: EventCreate) -> Event:
    """Erstellt ein neues Event"""
    db_event = Event(
        game_id=event.game_id,
        player_id=event.player_id,
        line_number=event.line_number,
        event_type=event.event_type,
        game_time=event.game_time
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    
    # WebSocket-Broadcast
    event_data = {
        "type": "event_created",
        "event": EventResponse.model_validate(db_event).model_dump(),
        "statistics": await get_event_statistics(db, event.game_id)
    }
    await manager.broadcast_to_game(event.game_id, event_data)
    
    return db_event

async def get_game_events(db: Session, game_id: int, include_deleted: bool = False) -> List[Event]:
    """
    Gibt alle Events eines Spiels zurück, chronologisch sortiert.
    Standardmäßig nur nicht-gelöschte Events.
    """
    query = db.query(Event).filter(Event.game_id == game_id)
    if not include_deleted:
        query = query.filter(Event.is_deleted == False)
    
    return query.order_by(Event.game_time.asc(), Event.timestamp.asc()).all()

async def get_latest_event(db: Session, game_id: int) -> Optional[Event]:
    """Gibt das neueste nicht-gelöschte Event eines Spiels zurück"""
    return db.query(Event).filter(
        Event.game_id == game_id,
        Event.is_deleted == False
    ).order_by(Event.timestamp.desc()).first()

async def undo_latest_event(db: Session, game_id: int) -> Optional[Event]:
    """
    Markiert das neueste Event als gelöscht (is_deleted=True).
    Gibt das gelöschte Event zurück oder None, falls kein Event vorhanden.
    """
    latest_event = await get_latest_event(db, game_id)
    if latest_event:
        latest_event.is_deleted = True
        db.commit()
        db.refresh(latest_event)
        
        # WebSocket-Broadcast
        event_data = {
            "type": "event_deleted",
            "event": EventResponse.model_validate(latest_event).model_dump(),
            "statistics": await get_event_statistics(db, game_id)
        }
        await manager.broadcast_to_game(game_id, event_data)
    
    return latest_event

async def get_event_statistics(db: Session, game_id: int) -> Dict[str, Any]:
    """
    Berechnet Statistiken aus Events:
    - Tore pro Spieler
    - Assists pro Spieler
    - Plus/Minus pro Spieler
    - Plus/Minus pro Linie
    - Bully-Quote pro Spieler
    - Powerplay-Statistiken
    - Boxplay-Statistiken
    
    Ignoriert gelöschte Events (is_deleted=True).
    """
    events = await get_game_events(db, game_id, include_deleted=False)
    
    # Initialisiere Statistiken
    player_stats = {}
    line_stats = {}
    
    for event in events:
        if event.player_id:
            if event.player_id not in player_stats:
                player_stats[event.player_id] = {
                    'goals': 0, 'assists': 0, 'plus_minus': 0,
                    'bully_won': 0, 'bully_lost': 0,
                    'powerplay_plus': 0, 'powerplay_minus': 0,
                    'boxplay_plus': 0, 'boxplay_minus': 0
                }
            
            # Zähle verschiedene Event-Typen
            if event.event_type == EventType.GOAL:
                player_stats[event.player_id]['goals'] += 1
            elif event.event_type == EventType.ASSIST:
                player_stats[event.player_id]['assists'] += 1
            elif event.event_type == EventType.PLUS:
                player_stats[event.player_id]['plus_minus'] += 1
            elif event.event_type == EventType.MINUS:
                player_stats[event.player_id]['plus_minus'] -= 1
            elif event.event_type == EventType.BULLY_WON:
                player_stats[event.player_id]['bully_won'] += 1
            elif event.event_type == EventType.BULLY_LOST:
                player_stats[event.player_id]['bully_lost'] += 1
            elif event.event_type == EventType.POWERPLAY_PLUS:
                player_stats[event.player_id]['powerplay_plus'] += 1
            elif event.event_type == EventType.POWERPLAY_MINUS:
                player_stats[event.player_id]['powerplay_minus'] += 1
            elif event.event_type == EventType.BOXPLAY_PLUS:
                player_stats[event.player_id]['boxplay_plus'] += 1
            elif event.event_type == EventType.BOXPLAY_MINUS:
                player_stats[event.player_id]['boxplay_minus'] += 1
        
        # Linien-Statistiken
        if event.line_number:
            if event.line_number not in line_stats:
                line_stats[event.line_number] = {'plus_minus': 0}
            
            if event.event_type == EventType.LINE_PLUS:
                line_stats[event.line_number]['plus_minus'] += 1
            elif event.event_type == EventType.LINE_MINUS:
                line_stats[event.line_number]['plus_minus'] -= 1
    
    return {
        'player_statistics': player_stats,
        'line_statistics': line_stats,
        'total_events': len(events)
    }
