# KI-gestützte Live-Datenerfassung für Unihockey - Vollständiger Implementierungsplan

## Projekt-Übersicht

**Ziel:** Native Android-App für Live-Spielstatistiken gekoppelt mit Streamlit-Dashboard für Liveticker, Grafiken, KI-Vorhersagen und PDF-Berichte.

**Hauptkomponenten:**
1. Android-App (Tablet) - Datenerfassung
2. Python Backend (FastAPI) - API & Datenverwaltung
3. Streamlit Dashboard - Visualisierung & Liveticker
4. KI-Modul - Vorhersagen
5. PDF-Generator - Spielzusammenfassungen

---

Architektur-Entscheidungen
Technologie-Stack

Android App: Kotlin, Jetpack Compose, Room (SQLite), Retrofit/OkHttp
Backend: FastAPI, SQLAlchemy, WebSockets
Dashboard: Streamlit, Plotly/Altair
KI: scikit-learn/TensorFlow Lite
PDF: ReportLab/WeasyPrint
Datenbank: PostgreSQL (Produktion), SQLite (App-lokal)

Kommunikation

REST API für CRUD-Operationen
WebSockets für Live-Updates
HTTPS/WSS für sichere Übertragung

Phase 1: Grundlagen & Infrastruktur
1.1 Backend-Basis
Ziel: Minimal funktionsfähiges Backend mit Datenbank
1.2 Datenmodell
Ziel: Vollständige Datenbankstruktur
1.3 API-Grundgerüst
Ziel: REST-Endpunkte für grundlegende Operationen

Phase 2: Android-App Grundfunktionen
2.1 App-Projekt Setup
Ziel: Leeres Projekt mit Navigation
2.2 Lokale Datenbank
Ziel: Room-Datenbank mit Offline-Speicherung
2.3 Spieler-Setup-Screen
Ziel: UI für Spieler-Aktivierung und Linienzuordnung
2.4 Hauptspiel-Screen Layout
Ziel: UI-Layout ohne Funktionalität

Phase 3: Kernevents & Timer
3.1 Timer-Implementierung
Ziel: Spielzeit-Management mit Phasen
3.2 Event-Erfassung Basis
Ziel: Tore, Assists, Plus/Minus
3.3 Erweiterte Events
Ziel: Strafen, Bully, Powerplay, Boxplay
3.4 Rückgängig-Funktion
Ziel: Event-Löschung

Phase 4: Backend-Integration
4.1 Synchronisations-Service
Ziel: Offline → Online Sync
4.2 WebSocket-Implementierung Backend
Ziel: Live-Updates vom Backend
4.3 WebSocket-Implementierung App
Ziel: App empfängt Live-Updates

Phase 5: Streamlit Dashboard
5.1 Dashboard-Basis
Ziel: Streamlit-App mit Spiel-Auswahl
5.2 Liveticker
Ziel: Zweigeteilte Event-Anzeige
5.3 Grafiken
Ziel: Balkendiagramme für alle Statistiken

Phase 6: KI-Vorhersagen
6.1 Datenaufbereitung
Ziel: Feature-Engineering
6.2 Basis-Modell
Ziel: Einfaches Vorhersagemodell
6.3 Erweiterte Vorhersagen
Ziel: Alle geforderten Vorhersagen
6.4 Integration in Dashboard
Ziel: Live-Anzeige der Vorhersagen

Phase 7: PDF-Generierung
7.1 PDF-Basis-Template
Ziel: Grundstruktur
7.2 Vollständiger PDF-Bericht
Ziel: Alle Inhalte inkl. KI-Vorhersagen
7.3 Cloud-Speicherung & Download
Ziel: Archiv-Funktion

Phase 8: Polishing & Testing
8.1 UI-Verbesserungen
Ziel: Farbcodierung, Bestätigungsdialoge
8.2 Error-Handling
Ziel: Robuste Fehlerbehandlung
8.3 End-to-End Testing
Ziel: Vollständiger Workflow-Test

## Implementierungs-Prompts

Die folgenden 25 Prompts bauen aufeinander auf und sollten sequenziell an ein Code-generierendes LLM gegeben werden.

---
Erstelle ein FastAPI-Backend-Projekt für eine Unihockey-Statistik-App mit folgender Struktur:

**Anforderungen:**
- Python 3.11+
- FastAPI Framework
- Project Structure:
```
  backend/
  ├── app/
  │   ├── __init__.py
  │   ├── main.py
  │   ├── config.py
  │   ├── database.py
  │   └── models/
  │       └── __init__.py
  ├── requirements.txt
  └── README.md
```

**Dependencies (requirements.txt):**
- fastapi
- uvicorn[standard]
- sqlalchemy
- psycopg2-binary
- pydantic
- python-dotenv
- websockets

**main.py:**
- Erstelle eine FastAPI-App-Instanz
- Füge CORS-Middleware hinzu (allow_origins=["*"] für Development)
- Erstelle einen Health-Check-Endpoint: GET /health
- Füge einen Startup-Event hinzu, der "Backend started" loggt

**database.py:**
- SQLAlchemy Engine-Setup mit PostgreSQL-Connection-String aus .env
- SessionLocal Factory
- Base = declarative_base()
- get_db() Dependency-Funktion

**config.py:**
- Settings-Klasse mit pydantic BaseSettings
- DATABASE_URL, HOST, PORT aus Environment-Variablen

**.env-Beispieldatei:**
- DATABASE_URL=postgresql://user:password@localhost:5432/unihockey_stats
- HOST=0.0.0.0
- PORT=8000

Implementiere nur diese Basis-Struktur. Der Code sollte starten und der /health-Endpoint sollte funktionieren.

---

### Prompt 2: Datenbank-Modelle

```
Erweitere das bestehende Backend-Projekt um vollständige SQLAlchemy-Modelle.

**Kontext:**
Das Projekt hat bereits eine Basis-Struktur mit database.py und models/__init__.py.

**Aufgabe:**
Erstelle in app/models/ folgende Dateien mit SQLAlchemy-Modellen:

**1. app/models/player.py:**
```
- Player-Modell:
  - id (Integer, Primary Key)
  - name (String(100), Unique, Not Null)
  - role (Enum: "goalkeeper", "field_player")
  - created_at (DateTime, default=now)
```

**2. app/models/game.py:**
```
- Game-Modell:
  - id (Integer, Primary Key)
  - opponent_name (String(100), Not Null)
  - game_date (DateTime, Not Null)
  - status (Enum: "setup", "running", "paused", "finished")
  - created_at (DateTime)
  - finished_at (DateTime, Nullable)
  
- GamePlayer-Modell (Junction Table):
  - id (Integer, Primary Key)
  - game_id (ForeignKey -> Game)
  - player_id (ForeignKey -> Player)
  - line_number (Integer, Nullable, 1-3 für Feldspieler, Null für Torhüter)
  - is_active (Boolean, default=True)
  - Relationship zu Game und Player
```

**3. app/models/event.py:**
```
- Event-Modell:
  - id (Integer, Primary Key)
  - game_id (ForeignKey -> Game)
  - player_id (ForeignKey -> Player, Nullable)
  - line_number (Integer, Nullable)
  - event_type (Enum: "goal", "assist", "plus", "minus", "penalty", "bully_won", "bully_lost", "powerplay_plus", "powerplay_minus", "boxplay_plus", "boxplay_minus", "line_plus", "line_minus")
  - game_time (Integer, Sekunden seit Spielstart)
  - timestamp (DateTime, default=now)
  - is_deleted (Boolean, default=False)
  - Relationships zu Game und Player
```

**4. app/models/__init__.py:**
Importiere alle Modelle und Base.

**5. Migration Script (app/database.py erweitern):**
Füge eine Funktion `create_tables()` hinzu, die Base.metadata.create_all(bind=engine) aufruft.

**6. Update main.py:**
Importiere create_tables und rufe es im Startup-Event auf.

Stelle sicher, dass alle Modelle korrekt mit Foreign Keys und Relationships definiert sind.
---

### Prompt 3: Pydantic Schemas

```
Erstelle Pydantic-Schemas für Request/Response-Validierung.

**Kontext:**
Das Backend hat SQLAlchemy-Modelle für Player, Game, GamePlayer und Event.

**Aufgabe:**
Erstelle app/schemas/ mit folgenden Dateien:

**1. app/schemas/player.py:**
```python
- PlayerBase (name, role)
- PlayerCreate (inherits PlayerBase)
- PlayerResponse (inherits PlayerBase, add: id, created_at)
  - Config: from_attributes = True
```

**2. app/schemas/game.py:**
```python
- GameCreate (opponent_name, game_date)
- GamePlayerAssignment (player_id, line_number or null)
- GameSetup (opponent_name, game_date, players: List[GamePlayerAssignment])
- GameResponse (id, opponent_name, game_date, status, created_at, finished_at)
- GameDetail (inherits GameResponse, add: players: List mit Player-Info und Linie)
```

**3. app/schemas/event.py:**
```python
- EventCreate (game_id, player_id optional, line_number optional, event_type, game_time)
- EventResponse (inherits EventCreate, add: id, timestamp, is_deleted)
```

**4. app/schemas/__init__.py:**
Importiere alle Schemas.

Alle Response-Schemas sollen `model_config = ConfigDict(from_attributes=True)` haben.
---

### Prompt 4: CRUD-Operationen für Player

```
Implementiere CRUD-Operationen für Player.

**Kontext:**
Backend hat SQLAlchemy-Modelle und Pydantic-Schemas.

**Aufgabe:**
Erstelle app/crud/player.py mit folgenden Funktionen:

async def get_all_players(db: Session) -> List[Player]:
    """Gibt alle Spieler zurück"""

async def get_player(db: Session, player_id: int) -> Player | None:
    """Gibt einen Spieler nach ID zurück"""

async def create_player(db: Session, player: PlayerCreate) -> Player:
    """Erstellt einen neuen Spieler"""

async def delete_player(db: Session, player_id: int) -> bool:
    """Löscht einen Spieler (nur wenn nicht in aktiven Spielen)"""

**Erstelle app/crud/__init__.py** und importiere die Funktionen.

**Erstelle app/api/routes/players.py:**
Router mit folgenden Endpoints:
- GET /players → Liste aller Spieler
- GET /players/{player_id} → Ein Spieler
- POST /players → Neuen Spieler erstellen
- DELETE /players/{player_id} → Spieler löschen

Alle Endpoints nutzen die CRUD-Funktionen und geben Pydantic-Schemas zurück.

**Update app/main.py:**
Importiere den players-Router und füge ihn mit app.include_router(players.router, prefix="/api") hinzu.

Teste die Endpoints manuell oder mit pytest.
```

---

### Prompt 5: CRUD-Operationen für Games

```
Implementiere CRUD-Operationen für Spiele.

**Kontext:**
Backend hat Player-CRUD und API-Endpoints.

**Aufgabe:**

**1. app/crud/game.py:**
async def create_game(db: Session, game_data: GameSetup) -> Game:
    """
    Erstellt ein neues Spiel:
    - Game-Objekt mit opponent_name, game_date, status="setup"
    - GamePlayer-Einträge für jeden zugewiesenen Spieler mit line_number
    """

async def get_game(db: Session, game_id: int) -> Game | None:
    """Gibt ein Spiel mit allen GamePlayer-Einträgen zurück"""

async def get_all_games(db: Session, status: str = None) -> List[Game]:
    """Gibt alle Spiele zurück, optional gefiltert nach Status"""

async def update_game_status(db: Session, game_id: int, status: str) -> Game:
    """Aktualisiert den Status eines Spiels"""

async def get_game_players(db: Session, game_id: int) -> List[GamePlayer]:
    """Gibt alle Spieler eines Spiels mit Linienzuordnung zurück"""

**2. app/api/routes/games.py:**
Router mit:
- POST /games → Neues Spiel erstellen (GameSetup)
- GET /games → Alle Spiele (optional filter by status)
- GET /games/{game_id} → Ein Spiel mit Details
- PATCH /games/{game_id}/status → Status ändern (z.B. "setup" → "running")
- GET /games/{game_id}/players → Spieler des Spiels

**3. Update app/main.py:**
Include games-Router.

Implementiere die Funktionen vollständig und stelle sicher, dass Transaktionen korrekt gehandhabt werden (db.commit(), db.refresh()).
```

---

### Prompt 6: Event-CRUD und Rückgängig-Funktion

```
Implementiere Event-Erfassung mit Rückgängig-Funktion.

**Kontext:**
Backend hat Game-CRUD implementiert.

**Aufgabe:**

**1. app/crud/event.py:**
async def create_event(db: Session, event: EventCreate) -> Event:
    """Erstellt ein neues Event"""

async def get_game_events(db: Session, game_id: int, include_deleted: bool = False) -> List[Event]:
    """
    Gibt alle Events eines Spiels zurück, chronologisch sortiert.
    Standardmäßig nur nicht-gelöschte Events.
    """

async def get_latest_event(db: Session, game_id: int) -> Event | None:
    """Gibt das neueste nicht-gelöschte Event eines Spiels zurück"""

async def undo_latest_event(db: Session, game_id: int) -> Event | None:
    """
    Markiert das neueste Event als gelöscht (is_deleted=True).
    Gibt das gelöschte Event zurück oder None, falls kein Event vorhanden.
    """

async def get_event_statistics(db: Session, game_id: int) -> dict:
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

**2. app/api/routes/events.py:**
Router mit:
- POST /events → Neues Event erstellen
- GET /games/{game_id}/events → Alle Events eines Spiels
- POST /games/{game_id}/events/undo → Letztes Event rückgängig machen
- GET /games/{game_id}/statistics → Statistiken berechnen

**3. Update app/main.py:**
Include events-Router.

Die undo-Funktion soll KEIN Event löschen, sondern nur is_deleted=True setzen, damit ein Audit-Trail erhalten bleibt.
```

---

### Prompt 7: WebSocket für Live-Updates (Backend)

```
Implementiere WebSocket-Unterstützung für Live-Updates.

**Kontext:**
Backend hat vollständige REST-API für Games und Events.

**Aufgabe:**

**1. app/websocket/manager.py:**
```python
from fastapi import WebSocket
from typing import List, Dict

class ConnectionManager:
    def __init__(self):
        # Dictionary: game_id -> List[WebSocket]
        self.active_connections: Dict[int, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, game_id: int):
        """Akzeptiert WebSocket-Verbindung und fügt sie zu game_id hinzu"""
        await websocket.accept()
        if game_id not in self.active_connections:
            self.active_connections[game_id] = []
        self.active_connections[game_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, game_id: int):
        """Entfernt WebSocket-Verbindung"""
        if game_id in self.active_connections:
            self.active_connections[game_id].remove(websocket)
    
    async def broadcast_to_game(self, game_id: int, message: dict):
        """Sendet Nachricht an alle Verbindungen eines Spiels"""
        if game_id in self.active_connections:
            for connection in self.active_connections[game_id]:
                await connection.send_json(message)
```

**2. app/api/routes/websocket.py:**
```python
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()
manager = ConnectionManager()

@router.websocket("/ws/games/{game_id}")
async def websocket_endpoint(websocket: WebSocket, game_id: int):
    await manager.connect(websocket, game_id)
    try:
        while True:
            # Warte auf Nachrichten (Ping/Pong zur Verbindungserhaltung)
            data = await websocket.receive_text()
            # Optional: Echo zurücksenden
            await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket, game_id)
```

**3. app/crud/event.py erweitern:**
Importiere manager aus websocket.py. Nach jedem create_event und undo_latest_event:
```python
# Event-Daten für WebSocket vorbereiten
event_data = {
    "type": "event_created" oder "event_deleted",
    "event": EventResponse.from_orm(event).dict(),
    "statistics": await get_event_statistics(db, event.game_id)
}
await manager.broadcast_to_game(event.game_id, event_data)
```

**4. Update app/main.py:**
Include websocket-Router.

Teste WebSocket-Verbindung mit einem WebSocket-Client (z.B. wscat oder Python websockets library).
---

### Prompt 8: Android-App Projekt Setup

```
Erstelle ein Android-App-Projekt für die Unihockey-Statistik-Erfassung.

**Anforderungen:**
- Kotlin
- Jetpack Compose
- Minimum SDK: 26 (Android 8.0)
- Target SDK: 34

**Projekt-Struktur:**
```
app/
├── src/main/
│   ├── java/com/unihockey/stats/
│   │   ├── MainActivity.kt
│   │   ├── UnihockeyApp.kt
│   │   ├── navigation/
│   │   │   └── Navigation.kt
│   │   ├── ui/
│   │   │   ├── theme/
│   │   │   └── screens/
│   │   ├── data/
│   │   ├── domain/
│   │   └── di/
│   └── AndroidManifest.xml
└── build.gradle.kts
```

**build.gradle.kts (app-level):**
Dependencies:
- Jetpack Compose (BOM 2024.02.00)
- Navigation Compose
- Room (2.6.1)
- Retrofit (2.9.0)
- OkHttp (4.12.0)
- Hilt (für Dependency Injection)
- Kotlinx Coroutines
- Kotlinx Serialization

**MainActivity.kt:**
```kotlin
Setze Compose-Content mit UnihockeyApp() Composable.
```

**UnihockeyApp.kt:**
```kotlin
@Composable
fun UnihockeyApp() {
    UnihockeyTheme {
        Surface(modifier = Modifier.fillMaxSize()) {
            NavigationHost()
        }
    }
}
```

**navigation/Navigation.kt:**
```kotlin
sealed class Screen(val route: String) {
    object GameSetup : Screen("game_setup")
    object GamePlay : Screen("game_play/{gameId}") {
        fun createRoute(gameId: Int) = "game_play/$gameId"
    }
}

@Composable
fun NavigationHost(navController: NavHostController = rememberNavController()) {
    NavHost(navController, startDestination = Screen.GameSetup.route) {
        composable(Screen.GameSetup.route) {
            GameSetupScreen(onGameStarted = { gameId ->
                navController.navigate(Screen.GamePlay.createRoute(gameId))
            })
        }
        composable(
            route = Screen.GamePlay.route,
            arguments = listOf(navArgument("gameId") { type = NavType.IntType })
        ) { backStackEntry ->
            val gameId = backStackEntry.arguments?.getInt("gameId") ?: 0
            GamePlayScreen(gameId = gameId)
        }
    }
}
```

**ui/screens/GameSetupScreen.kt und GamePlayScreen.kt:**
Erstelle leere Composables mit Placeholder-Text.

**ui/theme/:**
Erstelle Theme mit:
- Line1Color = Color.Blue
- Line2Color = Color.Green
- Line3Color = Color(0xFFFF9800) // Orange
- GoalkeeperColor = Color.Gray

**AndroidManifest.xml:**
- Internet-Permission
- Landscape-Orientation für MainActivity

Implementiere nur die Basis-Struktur. Die App sollte compilieren und zwischen zwei leeren Screens navigieren können.

---

### Prompt 9: Room-Datenbank für Offline-Speicherung

Implementiere lokale Room-Datenbank für Offline-Funktionalität.

**Kontext:**
Android-App hat Basis-Struktur mit Navigation.

**Aufgabe:**

**1. data/local/entities/:**
Erstelle Entity-Klassen:
```kotlin
@Entity(tableName = "players")
data class PlayerEntity(
    @PrimaryKey val id: Int,
    val name: String,
    val role: String, // "goalkeeper" oder "field_player"
    val createdAt: Long
)

@Entity(tableName = "games")
data class GameEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val opponentName: String,
    val gameDate: Long,
    val status: String, // "setup", "running", "paused", "finished"
    val createdAt: Long,
    val finishedAt: Long?,
    val syncedToServer: Boolean = false,
    val serverId: Int? = null
)

@Entity(
    tableName = "game_players",
    foreignKeys = [
        ForeignKey(entity = GameEntity::class, parentColumns = ["id"], childColumns = ["gameId"], onDelete = ForeignKey.CASCADE),
        ForeignKey(entity = PlayerEntity::class, parentColumns = ["id"], childColumns = ["playerId"], onDelete = ForeignKey.CASCADE)
    ]
)
data class GamePlayerEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val gameId: Int,
    val playerId: Int,
    val lineNumber: Int?, // 1-3 oder null für Torhüter
    val isActive: Boolean
)

@Entity(
    tableName = "events",
    foreignKeys = [
        ForeignKey(entity = GameEntity::class, parentColumns = ["id"], childColumns = ["gameId"], onDelete = ForeignKey.CASCADE)
    ]
)
data class EventEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val gameId: Int,
    val playerId: Int?,
    val lineNumber: Int?,
    val eventType: String,
    val gameTime: Int, // Sekunden
    val timestamp: Long,
    val isDeleted: Boolean = false,
    val syncedToServer: Boolean = false,
    val serverId: Int? = null
)
```

**2. data/local/dao/:**
Erstelle DAOs:
```kotlin
@Dao
interface PlayerDao {
    @Query("SELECT * FROM players ORDER BY name")
    fun getAllPlayers(): Flow<List<PlayerEntity>>
    
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertAll(players: List<PlayerEntity>)
}

@Dao
interface GameDao {
    @Insert
    suspend fun insertGame(game: GameEntity): Long
    
    @Query("SELECT * FROM games WHERE id = :gameId")
    fun getGame(gameId: Int): Flow<GameEntity?>
    
    @Query("SELECT * FROM games ORDER BY gameDate DESC")
    fun getAllGames(): Flow<List<GameEntity>>
    
    @Update
    suspend fun updateGame(game: GameEntity)
}

@Dao
interface GamePlayerDao {
    @Insert
    suspend fun insertGamePlayers(gamePlayers: List<GamePlayerEntity>)
    
    @Query("SELECT * FROM game_players WHERE gameId = :gameId")
    fun getGamePlayers(gameId: Int): Flow<List<GamePlayerEntity>>
}

@Dao
interface EventDao {
    @Insert
    suspend fun insertEvent(event: EventEntity): Long
    
    @Query("SELECT * FROM events WHERE gameId = :gameId AND isDeleted = 0 ORDER BY gameTime ASC, timestamp ASC")
    fun getGameEvents(gameId: Int): Flow<List<EventEntity>>
    
    @Query("SELECT * FROM events WHERE gameId = :gameId AND isDeleted = 0 ORDER BY timestamp DESC LIMIT 1")
    suspend fun getLatestEvent(gameId: Int): EventEntity?
    
    @Update
    suspend fun updateEvent(event: EventEntity)
}
```

**3. data/local/UnihockeyDatabase.kt:**
```kotlin
@Database(
    entities = [PlayerEntity::class, GameEntity::class, GamePlayerEntity::class, EventEntity::class],
    version = 1,
    exportSchema = false
)
abstract class UnihockeyDatabase : RoomDatabase() {
    abstract fun playerDao(): PlayerDao
    abstract fun gameDao(): GameDao
    abstract fun gamePlayerDao(): GamePlayerDao
    abstract fun eventDao(): EventDao
}
```

**4. di/DatabaseModule.kt:**
Erstelle Hilt-Modul für Database und DAOs:
```kotlin
@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {
    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): UnihockeyDatabase {
        return Room.databaseBuilder(
            context,
            UnihockeyDatabase::class.java,
            "unihockey_stats_db"
        ).build()
    }
    
    @Provides
    fun providePlayerDao(db: UnihockeyDatabase) = db.playerDao()
    
    @Provides
    fun provideGameDao(db: UnihockeyDatabase) = db.gameDao()
    
    @Provides
    fun provideGamePlayerDao(db: UnihockeyDatabase) = db.gamePlayerDao()
    
    @Provides
    fun provideEventDao(db: UnihockeyDatabase) = db.eventDao()
}
```

Stelle sicher, dass die App nach dieser Änderung noch kompiliert.

---

### Prompt 10: Domain-Modelle und Repositories

```
Erstelle Domain-Modelle und Repository-Interfaces.

**Kontext:**
Android-App hat Room-Datenbank mit Entities und DAOs.

**Aufgabe:**

**1. domain/model/:**
Erstelle Domain-Modelle (ohne Annotations, reine Kotlin Data Classes):
```kotlin
data class Player(
    val id: Int,
    val name: String,
    val role: PlayerRole
)

enum class PlayerRole {
    GOALKEEPER, FIELD_PLAYER
}

data class Game(
    val id: Int,
    val opponentName: String,
    val gameDate: Long,
    val status: GameStatus,
    val createdAt: Long,
    val finishedAt: Long?
)

enum class GameStatus {
    SETUP, RUNNING, PAUSED, FINISHED
}

data class GamePlayer(
    val gameId: Int,
    val player: Player,
    val lineNumber: Int?, // 1-3 oder null
    val isActive: Boolean
)

data class Event(
    val id: Int,
    val gameId: Int,
    val playerId: Int?,
    val lineNumber: Int?,
    val eventType: EventType,
    val gameTime: Int,
    val timestamp: Long,
    val isDeleted: Boolean
)

enum class EventType {
    GOAL, ASSIST, PLUS, MINUS, PENALTY,
    BULLY_WON, BULLY_LOST,
    POWERPLAY_PLUS, POWERPLAY_MINUS,
    BOXPLAY_PLUS, BOXPLAY_MINUS,
    LINE_PLUS, LINE_MINUS
}
```

**2. domain/repository/:**
Erstelle Repository-Interfaces:
```kotlin
interface PlayerRepository {
    fun getAllPlayers(): Flow<List<Player>>
    suspend fun syncPlayers()
}

interface GameRepository {
    suspend fun createGame(opponentName: String, gameDate: Long, playerAssignments: List<Pair<Int, Int?>>): Int
    fun getGame(gameId: Int): Flow<Game?>
    fun getAllGames(): Flow<List<Game>>
    suspend fun updateGameStatus(gameId: Int, status: GameStatus)
}

interface EventRepository {
    suspend fun createEvent(event: Event)
    fun getGameEvents(gameId: Int): Flow<List<Event>>
    suspend fun undoLatestEvent(gameId: Int): Boolean
}
```

**3. data/repository/:**
Implementiere die Repositories:
```kotlin
class PlayerRepositoryImpl @Inject constructor(
    private val playerDao: PlayerDao,
private val apiService: ApiService // Wird später implementiert
) : PlayerRepository {

override fun getAllPlayers(): Flow<List<Player>> {
    return playerDao.getAllPlayers().map { entities ->
        entities.map { it.toDomain() }
    }
}

override suspend fun syncPlayers() {
    // Placeholder - wird später mit API-Call gefüllt
    // Für jetzt: Hardcoded-Spieler einfügen
    val players = listOf(
        PlayerEntity(1, "D.Geissbühler", "field_player", System.currentTimeMillis()),
        PlayerEntity(2, "B.Lüthi", "field_player", System.currentTimeMillis()),
        PlayerEntity(3, "L.Leuenberger", "field_player", System.currentTimeMillis()),
        PlayerEntity(4, "R.Schüpbach", "field_player", System.currentTimeMillis()),
        PlayerEntity(5, "M.Geissbühler", "field_player", System.currentTimeMillis()),
        PlayerEntity(6, "C.Mühle", "field_player", System.currentTimeMillis()),
        PlayerEntity(7, "N.Nyffenegger", "field_player", System.currentTimeMillis()),
        PlayerEntity(8, "M.Nyffeler", "field_player", System.currentTimeMillis()),
        PlayerEntity(9, "R.Moser", "field_player", System.currentTimeMillis()),
        PlayerEntity(10, "T.Loosli", "field_player", System.currentTimeMillis()),
        PlayerEntity(11, "B.Jordi", "goalkeeper", System.currentTimeMillis()),
        PlayerEntity(12, "C.Loosli", "goalkeeper", System.currentTimeMillis())
    )
    playerDao.insertAll(players)
}

}
class GameRepositoryImpl @Inject constructor(
private val gameDao: GameDao,
private val gamePlayerDao: GamePlayerDao,
private val playerDao: PlayerDao
) : GameRepository {
 override suspend fun createGame(
    opponentName: String,
    gameDate: Long,
    playerAssignments: List<Pair<Int, Int?>>
): Int {
    val game = GameEntity(
        opponentName = opponentName,
        gameDate = gameDate,
        status = "setup",
        createdAt = System.currentTimeMillis(),
        finishedAt = null
    )
    val gameId = gameDao.insertGame(game).toInt()
    
    val gamePlayers = playerAssignments.map { (playerId, lineNumber) ->
        GamePlayerEntity(
            gameId = gameId,
            playerId = playerId,
            lineNumber = lineNumber,
            isActive = true
        )
    }
    gamePlayerDao.insertGamePlayers(gamePlayers)
    
    return gameId
}

override fun getGame(gameId: Int): Flow<Game?> {
    return gameDao.getGame(gameId).map { it?.toDomain() }
}

override fun getAllGames(): Flow<List<Game>> {
    return gameDao.getAllGames().map { entities ->
        entities.map { it.toDomain() }
    }
}

override suspend fun updateGameStatus(gameId: Int, status: GameStatus) {
    gameDao.getGame(gameId).firstOrNull()?.let { game ->
        gameDao.updateGame(
            game.copy(
                status = status.name.lowercase(),
                finishedAt = if (status == GameStatus.FINISHED) System.currentTimeMillis() else null
            )
        )
    }
}

class EventRepositoryImpl @Inject constructor(
private val eventDao: EventDao
) : EventRepository {

override suspend fun createEvent(event: Event) {
    eventDao.insertEvent(event.toEntity())
}

override fun getGameEvents(gameId: Int): Flow<List<Event>> {
    return eventDao.getGameEvents(gameId).map { entities ->
        entities.map { it.toDomain() }
    }
}

override suspend fun undoLatestEvent(gameId: Int): Boolean {
    val latestEvent = eventDao.getLatestEvent(gameId) ?: return false
    eventDao.updateEvent(latestEvent.copy(isDeleted = true))
    return true
}

**4. data/mapper/:**
Erstelle Mapper-Extensions:
```kotlin
// EntityMapper.kt
fun PlayerEntity.toDomain() = Player(
    id = id,
    name = name,
    role = if (role == "goalkeeper") PlayerRole.GOALKEEPER else PlayerRole.FIELD_PLAYER
)

fun GameEntity.toDomain() = Game(
    id = id,
    opponentName = opponentName,
    gameDate = gameDate,
    status = GameStatus.valueOf(status.uppercase()),
    createdAt = createdAt,
    finishedAt = finishedAt
)

fun EventEntity.toDomain() = Event(
    id = id,
    gameId = gameId,
    playerId = playerId,
    lineNumber = lineNumber,
    eventType = EventType.valueOf(eventType.uppercase()),
    gameTime = gameTime,
    timestamp = timestamp,
    isDeleted = isDeleted
)

fun Event.toEntity() = EventEntity(
    id = id,
    gameId = gameId,
    playerId = playerId,
    lineNumber = lineNumber,
    eventType = eventType.name.lowercase(),
    gameTime = gameTime,
    timestamp = timestamp,
    isDeleted = isDeleted
)
```

**5. di/RepositoryModule.kt:**
```kotlin
@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {
    
    @Binds
    abstract fun bindPlayerRepository(impl: PlayerRepositoryImpl): PlayerRepository
    
    @Binds
    abstract fun bindGameRepository(impl: GameRepositoryImpl): GameRepository
    
    @Binds
    abstract fun bindEventRepository(impl: EventRepositoryImpl): EventRepository
}
```

Die App sollte weiterhin kompilieren. Die Repositories sind bereit für die UI-Integration.
---

### Prompt 11: GameSetup-Screen UI und ViewModel

```
Implementiere den GameSetup-Screen mit vollständiger Funktionalität.

**Kontext:**
Android-App hat Domain-Modelle, Repositories und Room-Datenbank.

**Aufgabe:**

**1. ui/screens/gamesetup/GameSetupViewModel.kt:**
```kotlin
@HiltViewModel
class GameSetupViewModel @Inject constructor(
    private val playerRepository: PlayerRepository,
    private val gameRepository: GameRepository
) : ViewModel() {
    
    private val _players = MutableStateFlow<List<Player>>(emptyList())
    val players: StateFlow<List<Player>> = _players.asStateFlow()
    
    private val _selectedPlayers = MutableStateFlow<Map<Int, Int?>>(emptyMap())
    val selectedPlayers: StateFlow<Map<Int, Int?>> = _selectedPlayers.asStateFlow()
    
    private val _opponentName = MutableStateFlow("")
    val opponentName: StateFlow<String> = _opponentName.asStateFlow()
    
    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading.asStateFlow()
    
    init {
        loadPlayers()
    }
    
    private fun loadPlayers() {
        viewModelScope.launch {
            playerRepository.syncPlayers() // Initial sync
            playerRepository.getAllPlayers().collect { players ->
                _players.value = players
            }
        }
    }
    
    fun setOpponentName(name: String) {
        _opponentName.value = name
    }
    
    fun togglePlayerSelection(playerId: Int, lineNumber: Int?) {
        _selectedPlayers.value = _selectedPlayers.value.toMutableMap().apply {
            if (containsKey(playerId)) {
                remove(playerId)
            } else {
                put(playerId, lineNumber)
            }
        }
    }
    
    fun setLineNumber(playerId: Int, lineNumber: Int?) {
        _selectedPlayers.value = _selectedPlayers.value.toMutableMap().apply {
            put(playerId, lineNumber)
        }
    }
    
    fun createGame(onGameCreated: (Int) -> Unit) {
        viewModelScope.launch {
            if (_opponentName.value.isBlank() || _selectedPlayers.value.isEmpty()) {
                return@launch
            }
            
            _isLoading.value = true
            val gameId = gameRepository.createGame(
                opponentName = _opponentName.value,
                gameDate = System.currentTimeMillis(),
                playerAssignments = _selectedPlayers.value.toList()
            )
            _isLoading.value = false
            onGameCreated(gameId)
        }
    }
}
```

**2. ui/screens/gamesetup/GameSetupScreen.kt:**
```kotlin
@Composable
fun GameSetupScreen(
    viewModel: GameSetupViewModel = hiltViewModel(),
    onGameStarted: (Int) -> Unit
) {
    val players by viewModel.players.collectAsState()
    val selectedPlayers by viewModel.selectedPlayers.collectAsState()
    val opponentName by viewModel.opponentName.collectAsState()
    val isLoading by viewModel.isLoading.collectAsState()
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Text(
            text = "Neues Spiel erstellen",
            style = MaterialTheme.typography.headlineMedium,
            modifier = Modifier.padding(bottom = 16.dp)
        )
        
        OutlinedTextField(
            value = opponentName,
            onValueChange = { viewModel.setOpponentName(it) },
            label = { Text("Gegnername") },
            modifier = Modifier
                .fillMaxWidth()
                .padding(bottom = 24.dp)
        )
        
        Text(
            text = "Spieler auswählen und Linie zuordnen:",
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier.padding(bottom = 8.dp)
        )
        
        LazyColumn(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
        ) {
            items(players) { player ->
                PlayerSelectionItem(
                    player = player,
                    isSelected = selectedPlayers.containsKey(player.id),
                    selectedLine = selectedPlayers[player.id],
                    onToggleSelection = { viewModel.togglePlayerSelection(player.id, null) },
                    onLineSelected = { line -> viewModel.setLineNumber(player.id, line) }
                )
            }
        }
        
        Button(
            onClick = { viewModel.createGame(onGameStarted) },
            enabled = !isLoading && opponentName.isNotBlank() && selectedPlayers.isNotEmpty(),
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 16.dp)
        ) {
            if (isLoading) {
                CircularProgressIndicator(
                    modifier = Modifier.size(24.dp),
                    color = MaterialTheme.colorScheme.onPrimary
                )
            } else {
                Text("Spiel starten")
            }
        }
    }
}

@Composable
fun PlayerSelectionItem(
    player: Player,
    isSelected: Boolean,
    selectedLine: Int?,
    onToggleSelection: () -> Unit,
    onLineSelected: (Int?) -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (isSelected) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface
        )
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Checkbox(
                checked = isSelected,
                onCheckedChange = { onToggleSelection() }
            )
            
            Text(
                text = player.name,
                modifier = Modifier
                    .weight(1f)
                    .padding(start = 8.dp),
                style = MaterialTheme.typography.bodyLarge
            )
            
            if (isSelected && player.role == PlayerRole.FIELD_PLAYER) {
                Row(
                    horizontalArrangement = Arrangement.spacedBy(4.dp)
                ) {
                    listOf(1, 2, 3).forEach { line ->
                        FilterChip(
                            selected = selectedLine == line,
                            onClick = { onLineSelected(line) },
                            label = { Text("L$line") },
                            colors = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = when (line) {
                                    1 -> Line1Color
                                    2 -> Line2Color
                                    else -> Line3Color
                                }
                            )
                        )
                    }
                }
            } else if (isSelected && player.role == PlayerRole.GOALKEEPER) {
                Text(
                    text = "Torhüter",
                    style = MaterialTheme.typography.bodySmall,
                    color = GoalkeeperColor
                )
            }
        }
    }
}
```

**3. Update MainActivity.kt:**
Füge @AndroidEntryPoint-Annotation hinzu.

**4. Update Application-Class:**
Erstelle UnihockeyApplication.kt:
```kotlin
@HiltAndroidApp
class UnihockeyApplication : Application()
```

Update AndroidManifest.xml mit android:name=".UnihockeyApplication".

Die App sollte nun den GameSetup-Screen anzeigen, Spieler laden und ein Spiel erstellen können.

---

### Prompt 12: GamePlay-Screen - Timer und Layout

```
Implementiere den GamePlay-Screen mit Timer-Funktionalität.

**Kontext:**
Android-App kann Spiele erstellen und zur GamePlay-Screen navigieren.

**Aufgabe:**

**1. domain/model/GameTimer.kt:**
```kotlin
data class GameTime(
    val totalSeconds: Int,
    val phase: GamePhase
) {
    val displayMinutes: Int = totalSeconds / 60
    val displaySeconds: Int = totalSeconds % 60
    
    fun formatTime(): String = "%02d:%02d".format(displayMinutes, displaySeconds)
}

enum class GamePhase {
    FIRST_HALF,    // 0-1200s (0:00-20:00)
    PAUSE,         // 1200-1800s (20:00-30:00)
    SECOND_HALF,   // 1800-3000s (30:00-50:00)
    OVERTIME       // >3000s (wird auf 40:00 geloggt)
}

fun Int.toGamePhase(): GamePhase = when {
    this < 1200 -> GamePhase.FIRST_HALF
    this < 1800 -> GamePhase.PAUSE
    this < 3000 -> GamePhase.SECOND_HALF
    else -> GamePhase.OVERTIME
}
```

**2. ui/screens/gameplay/GamePlayViewModel.kt:**
```kotlin
@HiltViewModel
class GamePlayViewModel @Inject constructor(
    private val gameRepository: GameRepository,
    private val eventRepository: EventRepository,
    savedStateHandle: SavedStateHandle
) : ViewModel() {
    
    private val gameId: Int = savedStateHandle.get<Int>("gameId") ?: 0
    
    private val _gameTime = MutableStateFlow(GameTime(0, GamePhase.FIRST_HALF))
    val gameTime: StateFlow<GameTime> = _gameTime.asStateFlow()
    
    private val _isTimerRunning = MutableStateFlow(false)
    val isTimerRunning: StateFlow<Boolean> = _isTimerRunning.asStateFlow()
    
    private val _events = MutableStateFlow<List<Event>>(emptyList())
    val events: StateFlow<List<Event>> = _events.asStateFlow()
    
    private var timerJob: Job? = null
    
    init {
        loadEvents()
    }
    
    private fun loadEvents() {
        viewModelScope.launch {
            eventRepository.getGameEvents(gameId).collect { events ->
                _events.value = events
            }
        }
    }
    
    fun startTimer() {
        if (_isTimerRunning.value) return
        
        _isTimerRunning.value = true
        gameRepository.updateGameStatus(gameId, GameStatus.RUNNING)
        
        timerJob = viewModelScope.launch {
            while (isActive) {
                delay(1000)
                val newSeconds = _gameTime.value.totalSeconds + 1
                _gameTime.value = GameTime(newSeconds, newSeconds.toGamePhase())
                
                // Auto-pause bei 20:00
                if (newSeconds == 1200) {
                    pauseTimer()
                    gameRepository.updateGameStatus(gameId, GameStatus.PAUSED)
                }
            }
        }
    }
    
    fun pauseTimer() {
        _isTimerRunning.value = false
        timerJob?.cancel()
    }
    
    fun resumeTimer() {
        startTimer()
    }
    
    fun recordEvent(eventType: EventType, playerId: Int?, lineNumber: Int?) {
        viewModelScope.launch {
            val gameTimeSeconds = if (_gameTime.value.totalSeconds > 3000) {
                2400 // 40:00 für Events nach 50:00
            } else {
                _gameTime.value.totalSeconds
            }
            
            val event = Event(
                id = 0,
                gameId = gameId,
                playerId = playerId,
                lineNumber = lineNumber,
                eventType = eventType,
                gameTime = gameTimeSeconds,
                timestamp = System.currentTimeMillis(),
                isDeleted = false
            )
            eventRepository.createEvent(event)
        }
    }
    
    fun undoLastEvent() {
        viewModelScope.launch {
            eventRepository.undoLatestEvent(gameId)
        }
    }
    
    fun finishGame() {
        pauseTimer()
        viewModelScope.launch {
            gameRepository.updateGameStatus(gameId, GameStatus.FINISHED)
        }
    }
    
    override fun onCleared() {
        super.onCleared()
        timerJob?.cancel()
    }
}
```

**3. ui/screens/gameplay/GamePlayScreen.kt:**
```kotlin
@Composable
fun GamePlayScreen(
    gameId: Int,
    viewModel: GamePlayViewModel = hiltViewModel()
) {
    val gameTime by viewModel.gameTime.collectAsState()
    val isTimerRunning by viewModel.isTimerRunning.collectAsState()
    val events by viewModel.events.collectAsState()
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.White)
            .padding(16.dp)
    ) {
        // Timer und Steuerung
        TimerControls(
            gameTime = gameTime,
            isRunning = isTimerRunning,
            onStart = { viewModel.startTimer() },
            onPause = { viewModel.pauseTimer() },
            onResume = { viewModel.resumeTimer() },
            onUndo = { viewModel.undoLastEvent() },
            onFinish = { viewModel.finishGame() }
        )
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Placeholder für Spieler-Buttons (nächster Schritt)
        Text(
            text = "Spieler-Buttons kommen als nächstes",
            style = MaterialTheme.typography.bodyLarge,
            modifier = Modifier.padding(16.dp)
        )
    }
}

@Composable
fun TimerControls(
    gameTime: GameTime,
    isRunning: Boolean,
    onStart: () -> Unit,
    onPause: () -> Unit,
    onResume: () -> Unit,
    onUndo: () -> Unit,
    onFinish: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = when (gameTime.phase) {
                GamePhase.FIRST_HALF -> Color(0xFFE3F2FD)
                GamePhase.PAUSE -> Color(0xFFFFF9C4)
                GamePhase.SECOND_HALF -> Color(0xFFE8F5E9)
                GamePhase.OVERTIME -> Color(0xFFFFEBEE)
            }
        )
    ) {
        Column(
            modifier = Modifier.padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = gameTime.formatTime(),
                style = MaterialTheme.typography.displayLarge,
                fontWeight = FontWeight.Bold
            )
            
            Text(
                text = when (gameTime.phase) {
                    GamePhase.FIRST_HALF -> "Erste Halbzeit"
                    GamePhase.PAUSE -> "PAUSE"
                    GamePhase.SECOND_HALF -> "Zweite Halbzeit"
                    GamePhase.OVERTIME -> "Verlängerung (Events = 40:00)"
                },
                style = MaterialTheme.typography.titleMedium,
                modifier = Modifier.padding(top = 8.dp)
            )
            
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(top = 16.dp),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                if (!isRunning && gameTime.totalSeconds == 0) {
                    Button(onClick = onStart) {
                        Text("Start")
                    }
                } else if (isRunning) {
                    Button(onClick = onPause) {
                        Text("Pause")
                    }
                } else {
                    Button(onClick = onResume) {
                        Text("Weiter")
                    }
                }
                
                Button(
                    onClick = onUndo,
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary)
                ) {
                    Text("Rückgängig")
                }
                
                Button(
                    onClick = onFinish,
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error)
                ) {
                    Text("Spiel beenden")
                }
            }
        }
    }
}
```

Die App sollte nun den Timer starten, pausieren und die Spielphasen korrekt anzeigen. Event-Buttons folgen im nächsten Schritt.
---

### Prompt 13: GamePlay-Screen - Spieler-Buttons und Event-Erfassung

```
Implementiere Spieler-Buttons mit Event-Erfassung im GamePlay-Screen.

**Kontext:**
GamePlay-Screen hat Timer-Funktionalität, benötigt nun Spieler-Buttons.

**Aufgabe:**

**1. Erweitere GamePlayViewModel.kt:**
```kotlin
// Füge hinzu:
private val _gamePlayers = MutableStateFlow<List<GamePlayer>>(emptyList())
val gamePlayers: StateFlow<List<GamePlayer>> = _gamePlayers.asStateFlow()

init {
    loadEvents()
    loadGamePlayers()
}

private fun loadGamePlayers() {
    viewModelScope.launch {
        // Kombiniere Daten aus game_players und players
        // Vereinfachte Version - kann später optimiert werden
        gamePlayerDao.getGamePlayers(gameId).collect { gamePlayerEntities ->
            val players = playerRepository.getAllPlayers().first()
            val gamePlayers = gamePlayerEntities.map { gp ->
                val player = players.find { it.id == gp.playerId }
                GamePlayer(
                    gameId = gp.gameId,
                    player = player ?: return@map null,
                    lineNumber = gp.lineNumber,
                    isActive = gp.isActive
                )
            }.filterNotNull()
            _gamePlayers.value = gamePlayers
        }
    }
}

// Berechne, ob Buttons deaktiviert sein sollen
val buttonsEnabled: StateFlow<Boolean> = _gameTime.map { time ->
    time.phase != GamePhase.PAUSE
}.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), true)
```

**2. ui/screens/gameplay/components/PlayerButton.kt:**
```kotlin
@Composable
fun PlayerButton(
    player: Player,
    lineNumber: Int?,
    onEventClick: (EventType) -> Unit,
    enabled: Boolean
) {
    val backgroundColor = when (lineNumber) {
        1 -> Line1Color
        2 -> Line2Color
        3 -> Line3Color
        else -> GoalkeeperColor
    }
    
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        colors = CardDefaults.cardColors(containerColor = backgroundColor.copy(alpha = 0.2f))
    ) {
        Column(
            modifier = Modifier.padding(12.dp)
        ) {
            Text(
                text = player.name,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(bottom = 8.dp)
            )
            
            // Event-Buttons basierend auf Spielerrolle
            if (player.role == PlayerRole.FIELD_PLAYER) {
                FieldPlayerButtons(onEventClick, enabled)
            } else {
                GoalkeeperButtons(onEventClick, enabled)
            }
        }
    }
}

@Composable
fun FieldPlayerButtons(onEventClick: (EventType) -> Unit, enabled: Boolean) {
    // Reihe 1: Tor, Assist
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        EventButton(
            text = "Tor",
            onClick = { onEventClick(EventType.GOAL) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF4CAF50))
        )
        EventButton(
            text = "Assist",
            onClick = { onEventClick(EventType.ASSIST) },
            enabled = enabled,
            modifier = Modifier.weight(1f)
        )
    }
    
    Spacer(modifier = Modifier.height(8.dp))
    
    // Reihe 2: Plus, Minus
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        EventButton(
            text = "+",
            onClick = { onEventClick(EventType.PLUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2196F3))
        )
        EventButton(
            text = "−",
            onClick = { onEventClick(EventType.MINUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFF44336))
        )
    }
    
    Spacer(modifier = Modifier.height(8.dp))
    
    // Reihe 3: Strafe, Bully+, Bully-
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        EventButton(
            text = "Strafe",
            onClick = { onEventClick(EventType.PENALTY) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFFF9800))
        )
        EventButton(
            text = "Bully+",
            onClick = { onEventClick(EventType.BULLY_WON) },
            enabled = enabled,
            modifier = Modifier.weight(1f)
        )
        EventButton(
            text = "Bully−",
            onClick = { onEventClick(EventType.BULLY_LOST) },
            enabled = enabled,
            modifier = Modifier.weight(1f)
        )
    }
    
    Spacer(modifier = Modifier.height(8.dp))
    
    // Reihe 4: Powerplay
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        EventButton(
            text = "PP+",
            onClick = { onEventClick(EventType.POWERPLAY_PLUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF9C27B0))
        )
        EventButton(
            text = "PP−",
            onClick = { onEventClick(EventType.POWERPLAY_MINUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF9C27B0).copy(alpha = 0.6f))
        )
    }
    
    Spacer(modifier = Modifier.height(8.dp))
    
    // Reihe 5: Boxplay
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        EventButton(
            text = "BP+",
            onClick = { onEventClick(EventType.BOXPLAY_PLUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF795548))
        )
        EventButton(
            text = "BP−",
            onClick = { onEventClick(EventType.BOXPLAY_MINUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF795548).copy(alpha = 0.6f))
        )
    }
}

@Composable
fun GoalkeeperButtons(onEventClick: (EventType) -> Unit, enabled: Boolean) {
    // Torhüter haben nur Assist, Plus, Minus
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        EventButton(
            text = "Assist",
            onClick = { onEventClick(EventType.ASSIST) },
            enabled = enabled,
            modifier = Modifier.weight(1f)
        )
        EventButton(
            text = "+",
            onClick = { onEventClick(EventType.PLUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2196F3))
        )
        EventButton(
            text = "−",
            onClick = { onEventClick(EventType.MINUS) },
            enabled = enabled,
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFF44336))
        )
    }
}

@Composable
fun EventButton(
    text: String,
    onClick  : () -> Unit,
enabled: Boolean,
modifier: Modifier = Modifier,
colors: ButtonColors = ButtonDefaults.buttonColors()
) {
Button(
onClick = onClick,
enabled = enabled,
modifier = modifier.height(48.dp),
colors = colors
) {
Text(
text = text,
style = MaterialTheme.typography.labelLarge,
fontWeight = FontWeight.Bold
)
}
}
**3. ui/screens/gameplay/components/LineButtons.kt:**
```kotlin
@Composable
fun LineButtons(
    onLineEvent: (Int, EventType) -> Unit,
    enabled: Boolean
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFF5F5F5))
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            Text(
                text = "Linien-Statistik",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(bottom = 8.dp)
            )
            
            listOf(
                Triple(1, "Linie 1", Line1Color),
                Triple(2, "Linie 2", Line2Color),
                Triple(3, "Linie 3", Line3Color)
            ).forEach { (lineNumber, lineName, color) ->
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 4.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = lineName,
                        style = MaterialTheme.typography.bodyLarge,
                        modifier = Modifier.weight(1f),
                        color = color
                    )
                    
                    Button(
                        onClick = { onLineEvent(lineNumber, EventType.LINE_PLUS) },
                        enabled = enabled,
                        colors = ButtonDefaults.buttonColors(containerColor = color)
                    ) {
                        Text("+")
                    }
                    
                    Button(
                        onClick = { onLineEvent(lineNumber, EventType.LINE_MINUS) },
                        enabled = enabled,
                        colors = ButtonDefaults.buttonColors(containerColor = color.copy(alpha = 0.6f))
                    ) {
                        Text("−")
                    }
                }
            }
        }
    }
}
```

**4. Update GamePlayScreen.kt:**
```kotlin
@Composable
fun GamePlayScreen(
    gameId: Int,
    viewModel: GamePlayViewModel = hiltViewModel()
) {
    val gameTime by viewModel.gameTime.collectAsState()
    val isTimerRunning by viewModel.isTimerRunning.collectAsState()
    val events by viewModel.events.collectAsState()
    val gamePlayers by viewModel.gamePlayers.collectAsState()
    val buttonsEnabled by viewModel.buttonsEnabled.collectAsState()
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.White)
    ) {
        // Timer und Steuerung (bleibt immer sichtbar)
        TimerControls(
            gameTime = gameTime,
            isRunning = isTimerRunning,
            onStart = { viewModel.startTimer() },
            onPause = { viewModel.pauseTimer() },
            onResume = { viewModel.resumeTimer() },
            onUndo = { viewModel.undoLastEvent() },
            onFinish = { viewModel.finishGame() }
        )
        
        // Scrollbarer Bereich für Spieler und Linien
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            // Gruppiere Spieler nach Linie
            val fieldPlayers = gamePlayers.filter { it.player.role == PlayerRole.FIELD_PLAYER }
            val goalkeepers = gamePlayers.filter { it.player.role == PlayerRole.GOALKEEPER }
            
            // Linie 1
            val line1Players = fieldPlayers.filter { it.lineNumber == 1 }
            if (line1Players.isNotEmpty()) {
                item {
                    Text(
                        text = "Linie 1",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Line1Color,
                        modifier = Modifier.padding(top = 8.dp, bottom = 4.dp)
                    )
                }
                items(line1Players) { gamePlayer ->
                    PlayerButton(
                        player = gamePlayer.player,
                        lineNumber = gamePlayer.lineNumber,
                        onEventClick = { eventType ->
                            viewModel.recordEvent(eventType, gamePlayer.player.id, 1)
                        },
                        enabled = buttonsEnabled
                    )
                }
            }
            
            // Linie 2
            val line2Players = fieldPlayers.filter { it.lineNumber == 2 }
            if (line2Players.isNotEmpty()) {
                item {
                    Text(
                        text = "Linie 2",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Line2Color,
                        modifier = Modifier.padding(top = 8.dp, bottom = 4.dp)
                    )
                }
                items(line2Players) { gamePlayer ->
                    PlayerButton(
                        player = gamePlayer.player,
                        lineNumber = gamePlayer.lineNumber,
                        onEventClick = { eventType ->
                            viewModel.recordEvent(eventType, gamePlayer.player.id, 2)
                        },
                        enabled = buttonsEnabled
                    )
                }
            }
            
            // Linie 3
            val line3Players = fieldPlayers.filter { it.lineNumber == 3 }
            if (line3Players.isNotEmpty()) {
                item {
                    Text(
                        text = "Linie 3",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Line3Color,
                        modifier = Modifier.padding(top = 8.dp, bottom = 4.dp)
                    )
                }
                items(line3Players) { gamePlayer ->
                    PlayerButton(
                        player = gamePlayer.player,
                        lineNumber = gamePlayer.lineNumber,
                        onEventClick = { eventType ->
                            viewModel.recordEvent(eventType, gamePlayer.player.id, 3)
                        },
                        enabled = buttonsEnabled
                    )
                }
            }
            
            // Torhüter
            if (goalkeepers.isNotEmpty()) {
                item {
                    Text(
                        text = "Torhüter",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = GoalkeeperColor,
                        modifier = Modifier.padding(top = 8.dp, bottom = 4.dp)
                    )
                }
                items(goalkeepers) { gamePlayer ->
                    PlayerButton(
                        player = gamePlayer.player,
                        lineNumber = null,
                        onEventClick = { eventType ->
                            viewModel.recordEvent(eventType, gamePlayer.player.id, null)
                        },
                        enabled = buttonsEnabled
                    )
                }
            }
            
            // Linien-Buttons
            item {
                LineButtons(
                    onLineEvent = { lineNumber, eventType ->
                        viewModel.recordEvent(eventType, null, lineNumber)
                    },
                    enabled = buttonsEnabled
                )
            }
        }
    }
}
```

Die App sollte nun vollständig funktionsfähig sein für die Offline-Nutzung: Timer, Spieler-Buttons, Event-Erfassung und Rückgängig-Funktion.
---

### Prompt 14: Backend API-Integration - Retrofit Setup

```
Implementiere Retrofit für die Kommunikation mit dem Backend-API.

**Kontext:**
Android-App kann Events offline speichern. Jetzt Integration mit Backend-API.

**Aufgabe:**

**1. data/remote/dto/:**
Erstelle Data Transfer Objects:
```kotlin
// PlayerDto.kt
@Serializable
data class PlayerDto(
    val id: Int,
    val name: String,
    val role: String,
    val created_at: String
)

// GameDto.kt
@Serializable
data class GameCreateDto(
    val opponent_name: String,
    val game_date: Long,
    val players: List<GamePlayerAssignmentDto>
)

@Serializable
data class GamePlayerAssignmentDto(
    val player_id: Int,
    val line_number: Int?
)

@Serializable
data class GameResponseDto(
    val id: Int,
    val opponent_name: String,
    val game_date: Long,
    val status: String,
    val created_at: Long,
    val finished_at: Long?
)

// EventDto.kt
@Serializable
data class EventCreateDto(
    val game_id: Int,
    val player_id: Int?,
    val line_number: Int?,
    val event_type: String,
    val game_time: Int
)

@Serializable
data class EventResponseDto(
    val id: Int,
    val game_id: Int,
    val player_id: Int?,
    val line_number: Int?,
    val event_type: String,
    val game_time: Int,
    val timestamp: Long,
    val is_deleted: Boolean
)
```

**2. data/remote/ApiService.kt:**
```kotlin
interface ApiService {
    
    @GET("api/players")
    suspend fun getPlayers(): List<PlayerDto>
    
    @POST("api/games")
    suspend fun createGame(@Body game: GameCreateDto): GameResponseDto
    
    @GET("api/games/{gameId}")
    suspend fun getGame(@Path("gameId") gameId: Int): GameResponseDto
    
    @PATCH("api/games/{gameId}/status")
    suspend fun updateGameStatus(
        @Path("gameId") gameId: Int,
        @Body status: Map<String, String>
    ): GameResponseDto
    
    @POST("api/events")
    suspend fun createEvent(@Body event: EventCreateDto): EventResponseDto
    
    @GET("api/games/{gameId}/events")
    suspend fun getGameEvents(@Path("gameId") gameId: Int): List<EventResponseDto>
    
    @POST("api/games/{gameId}/events/undo")
    suspend fun undoLastEvent(@Path("gameId") gameId: Int): EventResponseDto?
    
    @GET("api/games/{gameId}/statistics")
    suspend fun getStatistics(@Path("gameId") gameId: Int): Map<String, Any>
}
```

**3. data/remote/mapper/DtoMapper.kt:**
```kotlin
fun PlayerDto.toEntity() = PlayerEntity(
    id = id,
    name = name,
    role = role,
    createdAt = created_at.toLongOrNull() ?: System.currentTimeMillis()
)

fun GameResponseDto.toEntity(syncedToServer: Boolean = true) = GameEntity(
    id = 0, // Local ID, wird von Room generiert
    opponentName = opponent_name,
    gameDate = game_date,
    status = status,
    createdAt = created_at,
    finishedAt = finished_at,
    syncedToServer = syncedToServer,
    serverId = id
)

fun EventResponseDto.toEntity(localGameId: Int, syncedToServer: Boolean = true) = EventEntity(
    id = 0, // Local ID
    gameId = localGameId,
    playerId = player_id,
    lineNumber = line_number,
    eventType = event_type,
    gameTime = game_time,
    timestamp = timestamp,
    isDeleted = is_deleted,
    syncedToServer = syncedToServer,
    serverId = id
)

fun Event.toCreateDto() = EventCreateDto(
    game_id = gameId,
    player_id = playerId,
    line_number = lineNumber,
    event_type = eventType.name.lowercase(),
    game_time = gameTime
)
```

**4. di/NetworkModule.kt:**
```kotlin
@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {
    
    @Provides
    @Singleton
    fun provideOkHttpClient(): OkHttpClient {
        return OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .readTimeout(30, TimeUnit.SECONDS)
            .writeTimeout(30, TimeUnit.SECONDS)
            .addInterceptor { chain ->
                val request = chain.request().newBuilder()
                    .addHeader("Content-Type", "application/json")
                    .build()
                chain.proceed(request)
            }
            .build()
    }
    
    @Provides
    @Singleton
    fun provideRetrofit(okHttpClient: OkHttpClient): Retrofit {
        return Retrofit.Builder()
            .baseUrl("http://10.0.2.2:8000/") // Android Emulator localhost
            .client(okHttpClient)
            .addConverterFactory(Json.asConverterFactory("application/json".toMediaType()))
            .build()
    }
    
    @Provides
    @Singleton
    fun provideApiService(retrofit: Retrofit): ApiService {
        return retrofit.create(ApiService::class.java)
    }
}
```

**5. build.gradle.kts erweitern:**
```kotlin
dependencies {
    // Existing dependencies...
    
    // Kotlinx Serialization
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.6.0")
    
    // Retrofit with Kotlinx Serialization
    implementation("com.squareup.retrofit2:retrofit:2.9.0")
    implementation("com.jakewharton.retrofit:retrofit2-kotlinx-serialization-converter:1.0.0")
}
```

**6. Update repositories für API-Calls:**
Erweitere PlayerRepositoryImpl:
```kotlin
override suspend fun syncPlayers() {
    try {
        val playersDto = apiService.getPlayers()
        val players = playersDto.map { it.toEntity() }
        playerDao.insertAll(players)
    } catch (e: Exception) {
        // Fallback auf lokale Daten oder Fehlermeldung
        Log.e("PlayerRepository", "Failed to sync players", e)
    }
}
```

Die API-Integration ist vorbereitet. Im nächsten Schritt: Synchronisations-Service.
---

### Prompt 15: Synchronisations-Service für Offline → Online

```
Implementiere einen Background-Service für automatische Synchronisation.

**Kontext:**
Android-App hat Retrofit-Setup. Events werden offline gespeichert und sollen automatisch synchronisiert werden.

**Aufgabe:**

**1. data/sync/SyncManager.kt:**
```kotlin
@Singleton
class SyncManager @Inject constructor(
    private val gameDao: GameDao,
    private val eventDao: EventDao,
    private val apiService: ApiService,
    private val context: Context
) {
    private val scope = CoroutineScope(Dispatchers.IO + SupervisorJob())
    
    fun startPeriodicSync() {
        scope.launch {
            while (isActive) {
                if (isNetworkAvailable()) {
                    syncUnsyncedData()
                }
                delay(30_000) // Alle 30 Sekunden prüfen
            }
        }
    }
    
    suspend fun syncUnsyncedData(): Boolean {
        return try {
            syncGames()
            syncEvents()
            true
        } catch (e: Exception) {
            Log.e("SyncManager", "Sync failed", e)
            false
        }
    }
    
    private suspend fun syncGames() {
        // Hole alle nicht-synchronisierten Spiele
        val unsyncedGames = gameDao.getUnsyncedGames()
        
        unsyncedGames.forEach { game ->
            try {
                // Erstelle Spiel auf Server
                val gamePlayers = gamePlayerDao.getGamePlayers(game.id).first()
                val gameCreateDto = GameCreateDto(
                    opponent_name = game.opponentName,
                    game_date = game.gameDate,
                    players = gamePlayers.map { gp ->
                        GamePlayerAssignmentDto(
                            player_id = gp.playerId,
                            line_number = gp.lineNumber
                        )
                    }
                )
                
                val response = apiService.createGame(gameCreateDto)
                
                // Update lokales Spiel mit Server-ID
                gameDao.updateGame(
                    game.copy(
                        syncedToServer = true,
                        serverId = response.id
                    )
                )
                
                Log.d("SyncManager", "Game ${game.id} synced, server ID: ${response.id}")
            } catch (e: Exception) {
                Log.e("SyncManager", "Failed to sync game ${game.id}", e)
            }
        }
    }
    
    private suspend fun syncEvents() {
        // Hole alle nicht-synchronisierten Events
        val unsyncedEvents = eventDao.getUnsyncedEvents()
        
        unsyncedEvents.forEach { event ->
            try {
                // Hole Server-ID des zugehörigen Spiels
                val game = gameDao.getGame(event.gameId).first() ?: return@forEach
                if (game.serverId == null) {
                    // Spiel noch nicht synchronisiert, warten
                    return@forEach
                }
                
                // Erstelle Event auf Server
                val eventCreateDto = EventCreateDto(
                    game_id = game.serverId,
                    player_id = event.playerId,
                    line_number = event.lineNumber,
                    event_type = event.eventType,
                    game_time = event.gameTime
                )
                
                val response = apiService.createEvent(eventCreateDto)
                
                // Update lokales Event
                eventDao.updateEvent(
                    event.copy(
                        syncedToServer = true,
                        serverId = response.id
                    )
                )
                
                Log.d("SyncManager", "Event ${event.id} synced, server ID: ${response.id}")
            } catch (e: Exception) {
                Log.e("SyncManager", "Failed to sync event ${event.id}", e)
            }
        }
    }
    
    private fun isNetworkAvailable(): Boolean {
        val connectivityManager = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val network = connectivityManager.activeNetwork ?: return false
        val capabilities = connectivityManager.getNetworkCapabilities(network) ?: return false
        return capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
    }
}
```

**2. Erweitere DAOs für Sync-Queries:**
```kotlin
// In GameDao.kt
@Query("SELECT * FROM games WHERE syncedToServer = 0")
suspend fun getUnsyncedGames(): List<GameEntity>

// In EventDao.kt
@Query("SELECT * FROM events WHERE syncedToServer = 0 AND isDeleted = 0")
suspend fun getUnsyncedEvents(): List<EventEntity>
```

**3. data/sync/SyncWorker.kt:**
```kotlin
@HiltWorker
class SyncWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted workerParams: WorkerParameters,
    private val syncManager: SyncManager
) : CoroutineWorker(context, workerParams) {
    
    override suspend fun doWork(): Result {
        return try {
            val success = syncManager.syncUnsyncedData()
            if (success) Result.success() else Result.retry()
        } catch (e: Exception) {
            Result.retry()
        }
    }
    
    companion object {
        const val WORK_NAME = "unihockey_sync_work"
        
        fun schedulePeriodicSync(context: Context) {
            val constraints = Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build()
            
            val syncRequest = PeriodicWorkRequestBuilder<SyncWorker>(
                15, TimeUnit.MINUTES
            )
                .setConstraints(constraints)
                .setBackoffCriteria(
                    BackoffPolicy.EXPONENTIAL,
                    WorkRequest.MIN_BACKOFF_MILLIS,
                    TimeUnit.MILLISECONDS
                )
                .build()
            
            WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                WORK_NAME,
                ExistingPeriodicWorkPolicy.KEEP,
                syncRequest
            )
        }
    }
}
```

**4. Update UnihockeyApplication.kt:**
```kotlin
@HiltAndroidApp
class UnihockeyApplication : Application(), Configuration.Provider {
    
    @Inject
    lateinit var syncManager: SyncManager
    
    @Inject
    lateinit var workerFactory: HiltWorkerFactory
    
    override fun onCreate() {
        super.onCreate()
        
        // Starte periodische Synchronisation
        syncManager.startPeriodicSync()
        
        // Schedule WorkManager für Background-Sync
        SyncWorker.schedulePeriodicSync(this)
    }
    
    override fun getWorkManagerConfiguration(): Configuration {
        return Configuration.Builder()
            .setWorkerFactory(workerFactory)
            .build()
    }
}
```

**5. build.gradle.kts erweitern:**
```kotlin
dependencies {
    // WorkManager
    implementation("androidx.work:work-runtime-ktx:2.9.0")
    implementation("androidx.hilt:hilt-work:1.1.0")
    kapt("androidx.hilt:hilt-compiler:1.1.0")
}
```

**6. AndroidManifest.xml:**
```xml
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
```

Die App synchronisiert nun automatisch im Hintergrund, wenn Internet verfügbar ist.
---

### Prompt 16: WebSocket-Client für Live-Updates (Android)

```
Implementiere WebSocket-Client in der Android-App für Live-Updates.

**Kontext:**
Backend sendet Live-Updates via WebSocket. Android-App soll diese empfangen.

**Aufgabe:**

**1. data/remote/WebSocketManager.kt:**
```kotlin
@Singleton
class WebSocketManager @Inject constructor(
    private val okHttpClient: OkHttpClient
) {
    private var webSocket: WebSocket? = null
    private val _events = MutableSharedFlow<WebSocketEvent>(replay = 0)
    val events: SharedFlow<WebSocketEvent> = _events.asSharedFlow()
    
    fun connect(gameId: Int) {
        disconnect()
        
        val request = Request.Builder()
            .url("ws://10.0.2.2:8000/api/ws/games/$gameId")
            .build()
        
        webSocket = okHttpClient.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                Log.d("WebSocket", "Connected to game $gameId")
                CoroutineScope(Dispatchers.IO).launch {
                    _events.emit(WebSocketEvent.Connected)
                }
            }
            
            override fun onMessage(webSocket: WebSocket, text: String) {
                Log.d("WebSocket", "Message received: $text")
                try {
                    val json = Json.parseToJsonElement(text).jsonObject
                    val type = json["type"]?.jsonPrimitive?.content
                    
                    when (type) {
                        "event_created", "event_deleted" -> {
                            CoroutineScope(Dispatchers.IO).launch {
                                _events.emit(WebSocketEvent.EventUpdate(text))
                            }
                        }
                        "pong" -> {
                            // Heartbeat response
                        }
                    }
                } catch (e: Exception) {
                    Log.e("WebSocket", "Failed to parse message", e)
                }
            }
            
            override fun onClosing(webSocket: WebSocket, code: Int, reason: String) {
                Log.d("WebSocket", "Closing: $code / $reason")
            }
            
            override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
                Log.d("WebSocket", "Closed: $code / $reason")
                CoroutineScope(Dispatchers.IO).launch {
                    _events.emit(WebSocketEvent.Disconnected)
                }
            }
            
            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                Log.e("WebSocket", "Connection failed", t)
                CoroutineScope(Dispatchers.IO).launch {
                    _events.emit(WebSocketEvent.Error(t.message ?: "Unknown error"))
                }
            }
        })
    }
    
    fun disconnect() {
        webSocket?.close(1000, "User disconnected")
        webSocket = null
    }
    
    fun sendPing() {
        webSocket?.send("ping")
    }
}

sealed class WebSocketEvent {
    object Connected : WebSocketEvent()
    object Disconnected : WebSocketEvent()
    data class EventUpdate(val data: String) : WebSocketEvent()
    data class Error(val message: String) : WebSocketEvent()
}
```

**2. Erweitere GamePlayViewModel.kt:**
```kotlin
@HiltViewModel
class GamePlayViewModel @Inject constructor(
    private val gameRepository: GameRepository,
    private val eventRepository: EventRepository,
    private val webSocketManager: WebSocketManager,
    savedStateHandle: SavedStateHandle
) : ViewModel() {
    
    // Existing code...
    
    private val _connectionStatus = MutableStateFlow<ConnectionStatus>(ConnectionStatus.Disconnected)
    val connectionStatus: StateFlow<ConnectionStatus> = _connectionStatus.asStateFlow()
    
    init {
        loadEvents()
        loadGamePlayers()
        connectWebSocket()
        observeWebSocketEvents()
    }
    
    private fun connectWebSocket() {
        viewModelScope.launch {
            webSocketManager.connect(gameId)
        }
    }
    
    private fun observeWebSocketEvents() {
        viewModelScope.launch {
            webSocketManager.events.collect { event ->
                when (event) {
                    is WebSocketEvent.Connected -> {
                        _connectionStatus.value = ConnectionStatus.Connected
                    }
                    is WebSocketEvent.Disconnected -> {
                        _connectionStatus.value = ConnectionStatus.Disconnected
                    }
                    is WebSocketEvent.EventUpdate -> {
                        // Events neu laden wenn Update kommt
                        loadEvents()
                    }
                    is WebSocketEvent.Error -> {
                        _connectionStatus.value = ConnectionStatus.Error(event.message)
                    }
                }
            }
        }
    }
    
    override fun onCleared() {
        super.onCleared()
        timerJob?.cancel()
        webSocketManager.disconnect()
    }
}

sealed class ConnectionStatus {
    object Connected : ConnectionStatus()
    object Disconnected : ConnectionStatus()
    data class Error(val message: String) : ConnectionStatus()
}
```

**3. Update GamePlayScreen.kt:**
Füge Connection-Status-Indikator hinzu:
```kotlin
@Composable
fun GamePlayScreen(
    gameId: Int,
    viewModel: GamePlayViewModel = hiltViewModel()
) {
    val gameTime by viewModel.gameTime.collectAsState()
    val isTimerRunning by viewModel.isTimerRunning.collectAsState()
    val events by viewModel.events.collectAsState()
    val gamePlayers by viewModel.gamePlayers.collectAsState()
    val buttonsEnabled by viewModel.buttonsEnabled.collectAsState()
    val connectionStatus by viewModel.connectionStatus.collectAsState()
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.White)
    ) {
        // Connection Status Badge
        ConnectionStatusBadge(connectionStatus)
        
        // Rest of the UI...
        TimerControls(...)
        LazyColumn(...) { ... }
    }
}

@Composable
fun ConnectionStatusBadge(status: ConnectionStatus) {
    val (color, text) = when (status) {
        is ConnectionStatus.Connected -> Color(0xFF4CAF50) to "Live"
        is ConnectionStatus.Disconnected -> Color(0xFFFF9800) to "Offline"
        is ConnectionStatus.Error -> Color(0xFFF44336) to "Fehler"
    }
    
    Surface(
        color = color,
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp),
        shape = RoundedCornerShape(4.dp)
    ) {
        Text(
            text = text,
            color = Color.White,
            style = MaterialTheme.typography.labelSmall,
            modifier = Modifier.padding(vertical = 4.dp, horizontal = 8.dp),
            textAlign = TextAlign.Center
        )
    }
}
```

Die App zeigt nun den Verbindungsstatus an und empfängt Live-Updates vom Backend.
---

### Prompt 17: Streamlit Dashboard - Basis-Setup

```
Erstelle ein Streamlit-Dashboard für Live-Visualisierung.

**Kontext:**
Backend und Android-App sind funktionsfähig. Jetzt Dashboard für Zuschauer.

**Aufgabe:**

**1. Projekt-Struktur:**
```
dashboard/
├── app.py
├── requirements.txt
├── config.py
├── utils/
│   ├── __init__.py
│   ├── api_client.py
│   └── data_processor.py
├── components/
│   ├── __init__.py
│   ├── liveticker.py
│   └── charts.py
└── README.md
```

**2. requirements.txt:**
```
streamlit==1.29.0
requests==2.31.0
pandas==2.1.4
plotly==5.18.0
websockets==12.0
python-dotenv==1.0.0
```

**3. config.py:**
```python
import os
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api")
WS_BASE_URL = os.getenv("WS_BASE_URL", "ws://localhost:8000/api/ws")
```

**4. utils/api_client.py:**
```python
import requests
from typing import List, Dict, Optional
from config import API_BASE_URL

class ApiClient:
    def __init__(self):
        self.base_url = API_BASE_URL
    
    def get_all_games(self) -> List[Dict]:
        """Hole alle Spiele"""
        try:
            response = requests.get(f"{self.base_url}/games")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching games: {e}")
            return []
    
    def get_game(self, game_id: int) -> Optional[Dict]:
"""Hole ein spezifisches Spiel"""
try:
response = requests.get(f"{self.base_url}/games/{game_id}")
response.raise_for_status()
return response.json()
except requests.exceptions.RequestException as e:
print(f"Error fetching game {game_id}: {e}")
return None

def get_game_events(self, game_id: int) -> List[Dict]:
    """Hole alle Events eines Spiels"""
    try:
        response = requests.get(f"{self.base_url}/games/{game_id}/events")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching events for game {game_id}: {e}")
        return []

def get_statistics(self, game_id: int) -> Dict:
    """Hole Statistiken eines Spiels"""
    try:
        response = requests.get(f"{self.base_url}/games/{game_id}/statistics")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching statistics for game {game_id}: {e}")
        return {}

def get_players(self) -> List[Dict]:
    """Hole alle Spieler"""
    try:
        response = requests.get(f"{self.base_url}/players")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching players: {e}")
        return []

**5. utils/data_processor.py:**
````python
import pandas as pd
from typing import List, Dict
from datetime import datetime

class DataProcessor:
    @staticmethod
    def events_to_dataframe(events: List[Dict]) -> pd.DataFrame:
        """Konvertiert Events zu DataFrame"""
        if not events:
            return pd.DataFrame()
        
        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df['game_time_formatted'] = df['game_time'].apply(
            lambda x: f"{x // 60:02d}:{x % 60:02d}"
        )
        return df
    
    @staticmethod
    def calculate_player_stats(events_df: pd.DataFrame) -> pd.DataFrame:
        """Berechnet Spielerstatistiken aus Events"""
        if events_df.empty:
            return pd.DataFrame()
        
        stats = {}
        
        for player_id in events_df['player_id'].dropna().unique():
            player_events = events_df[events_df['player_id'] == player_id]
            
            stats[player_id] = {
                'goals': len(player_events[player_events['event_type'] == 'goal']),
                'assists': len(player_events[player_events['event_type'] == 'assist']),
                'plus': len(player_events[player_events['event_type'] == 'plus']),
                'minus': len(player_events[player_events['event_type'] == 'minus']),
                'penalties': len(player_events[player_events['event_type'] == 'penalty']),
                'bully_won': len(player_events[player_events['event_type'] == 'bully_won']),
                'bully_lost': len(player_events[player_events['event_type'] == 'bully_lost'])
            }
            
            stats[player_id]['plus_minus'] = stats[player_id]['plus'] - stats[player_id]['minus']
            stats[player_id]['points'] = stats[player_id]['goals'] + stats[player_id]['assists']
            
            total_bully = stats[player_id]['bully_won'] + stats[player_id]['bully_lost']
            stats[player_id]['bully_percentage'] = (
                (stats[player_id]['bully_won'] / total_bully * 100) 
                if total_bully > 0 else 0
            )
        
        return pd.DataFrame.from_dict(stats, orient='index')
    
    @staticmethod
    def calculate_line_stats(events_df: pd.DataFrame) -> Dict[int, Dict]:
        """Berechnet Linienstatistiken"""
        if events_df.empty:
            return {}
        
        line_stats = {}
        
        for line in [1, 2, 3]:
            line_events = events_df[events_df['line_number'] == line]
            
            plus_count = len(line_events[line_events['event_type'] == 'line_plus'])
            minus_count = len(line_events[line_events['event_type'] == 'line_minus'])
            
            line_stats[line] = {
                'plus': plus_count,
                'minus': minus_count,
                'plus_minus': plus_count - minus_count
            }
        
        return line_stats
    
    @staticmethod
    def format_game_time(seconds: int) -> str:
        """Formatiert Spielzeit"""
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes:02d}:{secs:02d}"
````

**6. app.py:**
````python
import streamlit as st
from utils.api_client import ApiClient
from utils.data_processor import DataProcessor
import time

# Page Config
st.set_page_config(
    page_title="Wygorazzi Unihockey Live",
    page_icon="🏒",
    layout="wide"
)

# Initialize
if 'api_client' not in st.session_state:
    st.session_state.api_client = ApiClient()

if 'data_processor' not in st.session_state:
    st.session_state.data_processor = DataProcessor()

# Title
st.title("🏒 Wygorazzi Unihockey Live Dashboard")

# Sidebar - Game Selection
st.sidebar.header("Spiel auswählen")

games = st.session_state.api_client.get_all_games()

if not games:
    st.warning("Keine Spiele verfügbar. Bitte Backend starten.")
    st.stop()

# Create game options
game_options = ["Alle Spiele"] + [
    f"{game['opponent_name']} ({game['status']}) - ID: {game['id']}" 
    for game in games
]

selected_option = st.sidebar.selectbox(
    "Spiel:",
    game_options
)

# Auto-refresh
auto_refresh = st.sidebar.checkbox("Auto-Refresh (5 Sek.)", value=True)

if auto_refresh:
    st.sidebar.info("Dashboard aktualisiert sich automatisch alle 5 Sekunden")

# Parse selected game
if selected_option == "Alle Spiele":
    selected_game_id = None
else:
    # Extract game ID from selection
    selected_game_id = int(selected_option.split("ID: ")[-1].split(")")[0])

# Main Content
if selected_game_id:
    # Single Game View
    game = st.session_state.api_client.get_game(selected_game_id)
    
    if not game:
        st.error(f"Spiel {selected_game_id} nicht gefunden")
        st.stop()
    
    # Game Header
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.subheader(f"Wygorazzi vs {game['opponent_name']}")
    
    with col2:
        status_color = {
            'setup': '🔵',
            'running': '🟢',
            'paused': '🟡',
            'finished': '🔴'
        }
        st.metric("Status", f"{status_color.get(game['status'], '⚪')} {game['status'].upper()}")
    
    with col3:
        from datetime import datetime
        game_date = datetime.fromtimestamp(game['game_date'] / 1000)
        st.metric("Datum", game_date.strftime("%d.%m.%Y"))
    
    st.divider()
    
    # Load events
    events = st.session_state.api_client.get_game_events(selected_game_id)
    events_df = st.session_state.data_processor.events_to_dataframe(events)
    
    # Placeholder für Charts (nächster Schritt)
    st.subheader("📊 Statistiken")
    st.info("Grafiken werden im nächsten Schritt implementiert")
    
    st.divider()
    
    # Placeholder für Liveticker (nächster Schritt)
    st.subheader("📝 Liveticker")
    if not events_df.empty:
        st.dataframe(
            events_df[['game_time_formatted', 'event_type', 'player_id']].tail(10),
            use_container_width=True
        )
    else:
        st.info("Noch keine Events erfasst")
    
    st.divider()
    
    # Placeholder für KI-Vorhersagen (später)
    st.subheader("🤖 KI-Vorhersagen")
    st.info("KI-Vorhersagen werden später implementiert")

else:
    # All Games Overview
    st.subheader("Alle Spiele")
    
    games_data = []
    for game in games:
        games_data.append({
            'ID': game['id'],
            'Gegner': game['opponent_name'],
            'Status': game['status'],
            'Datum': datetime.fromtimestamp(game['game_date'] / 1000).strftime("%d.%m.%Y %H:%M")
        })
    
    if games_data:
        st.dataframe(games_data, use_container_width=True)
    else:
        st.info("Keine Spiele verfügbar")

# Auto-refresh logic
if auto_refresh:
    time.sleep(5)
    st.rerun()
````

**7. README.md:**
````markdown
# Wygorazzi Unihockey Dashboard

## Installation
```bash
cd dashboard
pip install -r requirements.txt
```

## Konfiguration

Erstelle `.env` Datei:
````
API_BASE_URL=http://localhost:8000/api
WS_BASE_URL=ws://localhost:8000/api/ws

streamlit run app.py
````

Dashboard läuft auf: http://localhost:8501
````

Das Dashboard sollte nun starten und Spiele anzeigen. Im nächsten Schritt: Grafiken und Liveticker.

---

### Prompt 18: Streamlit Dashboard - Grafiken

Implementiere Balkendiagramme für alle Statistiken im Dashboard.

**Kontext:**
Streamlit-Dashboard zeigt Spiele an. Jetzt Visualisierungen hinzufügen.

**Aufgabe:**

**1. components/charts.py:**
````python
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, List

class ChartGenerator:
    WYGORAZZI_COLOR = '#000000'  # Schwarz
    OPPONENT_COLOR = '#FF0000'   # Rot
    
    @staticmethod
    def create_goals_chart(player_stats: pd.DataFrame, players_dict: Dict) -> go.Figure:
        """Balkendiagramm für Tore pro Spieler"""
        if player_stats.empty or 'goals' not in player_stats.columns:
            return ChartGenerator._empty_chart("Keine Tordaten verfügbar")
        
        # Filter Spieler mit Toren
        goal_scorers = player_stats[player_stats['goals'] > 0].sort_values('goals', ascending=True)
        
        if goal_scorers.empty:
            return ChartGenerator._empty_chart("Noch keine Tore")
        
        player_names = [players_dict.get(int(pid), f"Spieler {pid}") 
                       for pid in goal_scorers.index]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=player_names,
            x=goal_scorers['goals'],
            orientation='h',
            marker_color=ChartGenerator.WYGORAZZI_COLOR,
            text=goal_scorers['goals'],
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Tore pro Spieler",
            xaxis_title="Anzahl Tore",
            yaxis_title="Spieler",
            height=max(300, len(goal_scorers) * 50),
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_assists_chart(player_stats: pd.DataFrame, players_dict: Dict) -> go.Figure:
        """Balkendiagramm für Assists pro Spieler"""
        if player_stats.empty or 'assists' not in player_stats.columns:
            return ChartGenerator._empty_chart("Keine Assist-Daten verfügbar")
        
        assist_makers = player_stats[player_stats['assists'] > 0].sort_values('assists', ascending=True)
        
        if assist_makers.empty:
            return ChartGenerator._empty_chart("Noch keine Assists")
        
        player_names = [players_dict.get(int(pid), f"Spieler {pid}") 
                       for pid in assist_makers.index]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=player_names,
            x=assist_makers['assists'],
            orientation='h',
            marker_color=ChartGenerator.WYGORAZZI_COLOR,
            text=assist_makers['assists'],
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Assists pro Spieler",
            xaxis_title="Anzahl Assists",
            yaxis_title="Spieler",
            height=max(300, len(assist_makers) * 50),
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_points_chart(player_stats: pd.DataFrame, players_dict: Dict) -> go.Figure:
        """Balkendiagramm für Tore+Assists (Punkte)"""
        if player_stats.empty or 'points' not in player_stats.columns:
            return ChartGenerator._empty_chart("Keine Punktedaten verfügbar")
        
        point_leaders = player_stats[player_stats['points'] > 0].sort_values('points', ascending=True)
        
        if point_leaders.empty:
            return ChartGenerator._empty_chart("Noch keine Punkte")
        
        player_names = [players_dict.get(int(pid), f"Spieler {pid}") 
                       for pid in point_leaders.index]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=player_names,
            x=point_leaders['points'],
            orientation='h',
            marker_color=ChartGenerator.WYGORAZZI_COLOR,
            text=point_leaders['points'],
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Scorerpunkte (Tore + Assists)",
            xaxis_title="Punkte",
            yaxis_title="Spieler",
            height=max(300, len(point_leaders) * 50),
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_plus_minus_chart(player_stats: pd.DataFrame, players_dict: Dict) -> go.Figure:
        """Balkendiagramm für Plus/Minus pro Spieler"""
        if player_stats.empty or 'plus_minus' not in player_stats.columns:
            return ChartGenerator._empty_chart("Keine Plus/Minus-Daten verfügbar")
        
        # Sortiere nach Plus/Minus
        sorted_stats = player_stats.sort_values('plus_minus', ascending=True)
        
        player_names = [players_dict.get(int(pid), f"Spieler {pid}") 
                       for pid in sorted_stats.index]
        
        # Farbcodierung: positiv = grün, negativ = rot
        colors = ['#4CAF50' if pm >= 0 else '#F44336' 
                 for pm in sorted_stats['plus_minus']]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=player_names,
            x=sorted_stats['plus_minus'],
            orientation='h',
            marker_color=colors,
            text=sorted_stats['plus_minus'],
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Plus/Minus pro Spieler",
            xaxis_title="Plus/Minus",
            yaxis_title="Spieler",
            height=max(300, len(sorted_stats) * 50),
            showlegend=False
        )
        
        # Nulllinie hinzufügen
        fig.add_vline(x=0, line_dash="dash", line_color="gray")
        
        return fig
    
    @staticmethod
    def create_line_plus_minus_chart(line_stats: Dict) -> go.Figure:
        """Balkendiagramm für Plus/Minus pro Linie"""
        if not line_stats:
            return ChartGenerator._empty_chart("Keine Linien-Daten verfügbar")
        
        lines = [f"Linie {line}" for line in sorted(line_stats.keys())]
        plus_minus_values = [line_stats[line]['plus_minus'] for line in sorted(line_stats.keys())]
        
        colors = ['#2196F3', '#4CAF50', '#FF9800']  # Blau, Grün, Orange
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=lines,
            y=plus_minus_values,
            marker_color=colors,
            text=plus_minus_values,
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Plus/Minus pro Linie",
            xaxis_title="Linie",
            yaxis_title="Plus/Minus",
            height=400,
            showlegend=False
        )
        
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        
        return fig
    
    @staticmethod
    def create_bully_chart(player_stats: pd.DataFrame, players_dict: Dict) -> go.Figure:
        """Balkendiagramm für Bully-Quote"""
        if player_stats.empty or 'bully_percentage' not in player_stats.columns:
            return ChartGenerator._empty_chart("Keine Bully-Daten verfügbar")
        
        # Filter Spieler die Bullys hatten
        bully_stats = player_stats[
            (player_stats['bully_won'] + player_stats['bully_lost']) > 0
        ].sort_values('bully_percentage', ascending=True)
        
        if bully_stats.empty:
            return ChartGenerator._empty_chart("Noch keine Bullys")
        
        player_names = [players_dict.get(int(pid), f"Spieler {pid}") 
                       for pid in bully_stats.index]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=player_names,
            x=bully_stats['bully_percentage'],
            orientation='h',
            marker_color=ChartGenerator.WYGORAZZI_COLOR,
            text=[f"{val:.1f}%" for val in bully_stats['bully_percentage']],
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Bully-Quote (%)",
            xaxis_title="Erfolgsquote (%)",
            yaxis_title="Spieler",
            height=max(300, len(bully_stats) * 50),
            showlegend=False,
            xaxis_range=[0, 100]
        )
        
        return fig
    
    @staticmethod
    def create_powerplay_boxplay_chart(events_df: pd.DataFrame) -> go.Figure:
        """Balkendiagramm für Powerplay und Boxplay Erfolgsquote"""
        if events_df.empty:
            return ChartGenerator._empty_chart("Keine Spezialteam-Daten verfügbar")
        
        pp_plus = len(events_df[events_df['event_type'] == 'powerplay_plus'])
        pp_minus = len(events_df[events_df['event_type'] == 'powerplay_minus'])
        bp_plus = len(events_df[events_df['event_type'] == 'boxplay_plus'])
        bp_minus = len(events_df[events_df['event_type'] == 'boxplay_minus'])
        
        pp_total = pp_plus + pp_minus
        bp_total = bp_plus + bp_minus
        
        pp_percentage = (pp_plus / pp_total * 100) if pp_total > 0 else 0
        bp_percentage = (bp_plus / bp_total * 100) if bp_total > 0 else 0
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=['Powerplay', 'Boxplay'],
            y=[pp_percentage, bp_percentage],
            marker_color=[ChartGenerator.WYGORAZZI_COLOR, ChartGenerator.WYGORAZZI_COLOR],
            text=[f"{pp_percentage:.1f}%<br>({pp_plus}/{pp_total})",
                  f"{bp_percentage:.1f}%<br>({bp_plus}/{bp_total})"],
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Spezialteam-Erfolgsquote",
            yaxis_title="Erfolgsquote (%)",
            height=400,
            showlegend=False,
            yaxis_range=[0, 100]
        )
        
        return fig
    
    @staticmethod
    def _empty_chart(message: str) -> go.Figure:
        """Erstellt ein leeres Diagramm mit Nachricht"""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            xaxis=dict(showticklabels=False, showgrid=False),
            yaxis=dict(showticklabels=False, showgrid=False),
            height=300
        )
        return fig
````

**2. Update app.py - Grafiken-Sektion:**
````python
# Nach dem Game Header und vor dem Liveticker:

if selected_game_id:
    # ... existing code ...
    
    st.divider()
    
    # Statistiken und Grafiken
    st.subheader("📊 Statistiken")
    
    if not events_df.empty:
        # Lade Spieler für Namen
        players = st.session_state.api_client.get_players()
        players_dict = {p['id']: p['name'] for p in players}
        
        # Berechne Statistiken
        player_stats = st.session_state.data_processor.calculate_player_stats(events_df)
        line_stats = st.session_state.data_processor.calculate_line_stats(events_df)
        
        # Importiere ChartGenerator
        from components.charts import ChartGenerator
        chart_gen = ChartGenerator()
        
        # Grafiken in Tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "Scoring", "Plus/Minus", "Spezialteams", "Linien"
        ])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(
                    chart_gen.create_goals_chart(player_stats, players_dict),
                    use_container_width=True
                )
            with col2:
                st.plotly_chart(
                    chart_gen.create_assists_chart(player_stats, players_dict),
                    use_container_width=True
                )
            
            st.plotly_chart(
                chart_gen.create_points_chart(player_stats, players_dict),
                use_container_width=True
            )
        
        with tab2:
            st.plotly_chart(
                chart_gen.create_plus_minus_chart(player_stats, players_dict),
                use_container_width=True
            )
        
        with tab3:
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(
                    chart_gen.create_bully_chart(player_stats, players_dict),
                    use_container_width=True
                )
            with col2:
                st.plotly_chart(
                    chart_gen.create_powerplay_boxplay_chart(events_df),
                    use_container_width=True
                )
        
        with tab4:
            st.plotly_chart(
                chart_gen.create_line_plus_minus_chart(line_stats),
                use_container_width=True
            )
    else:
        st.info("Noch keine Events für Statistiken erfasst")
    
    st.divider()
    
    # ... Liveticker folgt ...
````

Das Dashboard zeigt nun alle geforderten Grafiken in Tabs organisiert.

---

### Prompt 19: Streamlit Dashboard - Liveticker

```
Implementiere den zweigeteilten Liveticker im Dashboard.

**Kontext:**
Dashboard hat Grafiken. Jetzt interaktiver Liveticker.

**Aufgabe:**

**1. components/liveticker.py:**
````python
import streamlit as st
import pandas as pd
from datetime import datetime
from typing import List, Dict

class LiveTicker:
    @staticmethod
    def render(events_df: pd.DataFrame, players_dict: Dict, game_status: str):
        """Rendert den zweigeteilten Liveticker"""
        
        if game_status == 'paused':
            st.warning("⏸️ PAUSE")
        
        if events_df.empty:
            st.info("Warten auf erste Events...")
            return
        
        # Gruppiere Events nach Team (Wygorazzi vs Gegner)
        wygorazzi_events = events_df[events_df['player_id'].notna()].copy()
        
        # Sortiere nach Zeit (neueste zuerst)
        wygorazzi_events = wygorazzi_events.sort_values('game_time', ascending=False)
        
        # Erstelle zwei Spalten
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🏒 Wygorazzi")
            LiveTicker._render_team_events(wygorazzi_events, players_dict, is_wygorazzi=True)
        
        with col2:
            st.markdown("### 🔴 Gegner")
            # Für Gegner-Events: nur Gegentore (Minus-Events für Wygorazzi)
            opponent_events = events_df[
                events_df['event_type'].isin(['minus'])
            ].sort_values('game_time', ascending=False)
            LiveTicker._render_opponent_events(opponent_events)
    
    @staticmethod
    def _render_team_events(events_df: pd.DataFrame, players_dict: Dict, is_wygorazzi: bool):
        """Rendert Events für Wygorazzi"""
        
        event_icons = {
            'goal': '⚽',
            'assist': '🅰️',
            'plus': '➕',
            'minus': '➖',
            'penalty': '🟨',
            'bully_won': '🔵',
            'bully_lost': '🔴',
            'powerplay_plus': '💪',
            'powerplay_minus': '❌',
            'boxplay_plus': '🛡️',
            'boxplay_minus': '⚠️'
        }
        
        event_labels = {
            'goal': 'TOR',
            'assist': 'Assist',
            'plus': 'Plus',
            'minus': 'Minus',
            'penalty': 'Strafe',
            'bully_won': 'Bully gewonnen',
            'bully_lost': 'Bully verloren',
            'powerplay_plus': 'PP Tor',
            'powerplay_minus': 'PP erfolglos',
            'boxplay_plus': 'BP erfolgreich',
            'boxplay_minus': 'BP Gegentor'
        }
        
        # Zeige letzte 20 Events
        for _, event in events_df.head(20).iterrows():
            event_type = event['event_type']
            player_id = event.get('player_id')
            game_time = event['game_time_formatted']
            
            player_name = players_dict.get(int(player_id), "Unbekannt") if pd.notna(player_id) else ""
            
            icon = event_icons.get(event_type, '📌')
            label = event_labels.get(event_type, event_type)
            
            # Farbcodierung basierend auf Event-Typ
            if event_type == 'goal':
                bg_color = '#E8F5E9'  # Hell-Grün
                text_color = '#2E7D32'
            elif event_type == 'assist':
                bg_color = '#E3F2FD'  # Hell-Blau
                text_color = '#1565C0'
            elif event_type == 'penalty':
                bg_color = '#FFF9C4'  # Hell-Gelb
                text_color = '#F57F17'
            elif event_type == 'minus':
                bg_color = '#FFEBEE'  # Hell-Rot
                text_color = '#C62828'
            else:
                bg_color = '#F5F5F5'  # Grau
                text_color = '#424242'
            
            st.markdown(f"""
            <div style="
                background-color: {bg_color};
                padding: 10px;
                margin: 5px 0;
                border-radius: 5px;
                border-left: 4px solid {text_color};
            ">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: bold; color: {text_color};">
                        {icon} {game_time}
                    </span>
                    <span style="color: {text_color}; font-size: 0.9em;">
                        {label}
                    </span>
                </div>
                <div style="margin-top: 5px; color: {text_color};">
                    {player_name}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    @staticmethod
    def _render_opponent_events(events_df: pd.DataFrame):
        """Rendert Gegner-Events (Gegentore)"""
if events_df.empty:
st.info("Noch keine Gegentore")
return
for _, event in events_df.head(20).iterrows():
        game_time = event['game_time_formatted']
        
        st.markdown(f"""
        <div style="
            background-color: #FFEBEE;
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            border-left: 4px solid #C62828;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-weight: bold; color: #C62828;">
                    ⚽ {game_time}
                </span>
                <span style="color: #C62828; font-size: 0.9em;">
                    GEGENTOR
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
**2. Update app.py - Liveticker-Sektion:**
```python
# Nach den Grafiken:

if selected_game_id:
    # ... existing code (Grafiken) ...
    
    st.divider()
    
    # Liveticker
    st.subheader("📝 Liveticker")
    
    from components.liveticker import LiveTicker
    
    if not events_df.empty:
        LiveTicker.render(events_df, players_dict, game['status'])
    else:
        st.info("Warten auf erste Events...")
    
    st.divider()
    
    # ... KI-Vorhersagen folgen ...
```

**3. Erweitere Auto-Refresh mit WebSocket-Alternative:**
Update am Ende von app.py:
```python
# Auto-refresh logic (am Ende der Datei)
if auto_refresh and selected_game_id:
    # Zeige Countdown bis zum nächsten Refresh
    placeholder = st.sidebar.empty()
    
    for remaining in range(5, 0, -1):
        placeholder.info(f"Aktualisierung in {remaining} Sekunden...")
        time.sleep(1)
    
    placeholder.empty()
    st.rerun()
elif auto_refresh:
    time.sleep(5)
    st.rerun()
```

**4. Optional: Event-Filter für Liveticker:**
Füge in app.py vor dem Liveticker hinzu:
```python
# Event-Filter
with st.expander("🔍 Event-Filter"):
    show_goals = st.checkbox("Tore", value=True)
    show_assists = st.checkbox("Assists", value=True)
    show_penalties = st.checkbox("Strafen", value=True)
    show_plus_minus = st.checkbox("Plus/Minus", value=False)
    show_special_teams = st.checkbox("Spezialteams", value=True)
    show_bully = st.checkbox("Bullys", value=False)
    
    # Filter Events
    filtered_events = events_df.copy()
    
    filter_types = []
    if show_goals:
        filter_types.append('goal')
    if show_assists:
        filter_types.append('assist')
    if show_penalties:
        filter_types.append('penalty')
    if show_plus_minus:
        filter_types.extend(['plus', 'minus'])
    if show_special_teams:
        filter_types.extend(['powerplay_plus', 'powerplay_minus', 'boxplay_plus', 'boxplay_minus'])
    if show_bully:
        filter_types.extend(['bully_won', 'bully_lost'])
    
    if filter_types:
        filtered_events = events_df[events_df['event_type'].isin(filter_types)]
    else:
        filtered_events = pd.DataFrame()  # Zeige nichts wenn alle Filter aus

# Dann Liveticker mit filtered_events anstatt events_df
LiveTicker.render(filtered_events, players_dict, game['status'])
```

Der Liveticker ist nun vollständig und zeigt Events zweigeteilt mit Farbcodierung.
---

### Prompt 20: KI-Vorhersagemodell - Datenaufbereitung

```
Implementiere Feature-Engineering für KI-Vorhersagen.

**Kontext:**
Dashboard hat Grafiken und Liveticker. Jetzt KI-Komponente vorbereiten.

**Aufgabe:**

**1. Erstelle backend/app/ml/__init__.py:**
Leere Datei für Modul.

**2. backend/app/ml/feature_engineering.py:**
```python
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime

class FeatureEngineer:
    """Bereitet Features für ML-Modelle vor"""
    
    @staticmethod
    def prepare_game_features(events: List[Dict], game_time: int) -> Dict:
        """
        Erstellt Features aus Events für Vorhersagen
        
        Args:
            events: Liste von Event-Dicts
            game_time: Aktuelle Spielzeit in Sekunden
            
        Returns:
            Dictionary mit Features
        """
        if not events:
            return FeatureEngineer._empty_features(game_time)
        
        df = pd.DataFrame(events)
        
        # Zeitbasierte Features
        current_phase = FeatureEngineer._get_game_phase(game_time)
        elapsed_ratio = min(game_time / 2400, 1.0)  # Max 40:00
        
        # Scoring Features
        goals_for = len(df[df['event_type'] == 'goal'])
        goals_against = len(df[df['event_type'] == 'minus'])  # Vereinfachung
        goal_diff = goals_for - goals_against
        
        # Momentum (letzte 5 Minuten)
        recent_time = max(0, game_time - 300)
        recent_events = df[df['game_time'] >= recent_time]
        recent_goals_for = len(recent_events[recent_events['event_type'] == 'goal'])
        recent_goals_against = len(recent_events[recent_events['event_type'] == 'minus'])
        
        # Plus/Minus
        total_plus = len(df[df['event_type'] == 'plus'])
        total_minus = len(df[df['event_type'] == 'minus'])
        plus_minus_diff = total_plus - total_minus
        
        # Spezialteams
        pp_plus = len(df[df['event_type'] == 'powerplay_plus'])
        pp_minus = len(df[df['event_type'] == 'powerplay_minus'])
        pp_total = pp_plus + pp_minus
        pp_success_rate = pp_plus / pp_total if pp_total > 0 else 0.0
        
        bp_plus = len(df[df['event_type'] == 'boxplay_plus'])
        bp_minus = len(df[df['event_type'] == 'boxplay_minus'])
        bp_total = bp_plus + bp_minus
        bp_success_rate = bp_plus / bp_total if bp_total > 0 else 0.0
        
        # Penalties
        penalties = len(df[df['event_type'] == 'penalty'])
        
        # Bully
        bully_won = len(df[df['event_type'] == 'bully_won'])
        bully_lost = len(df[df['event_type'] == 'bully_lost'])
        bully_total = bully_won + bully_lost
        bully_success_rate = bully_won / bully_total if bully_total > 0 else 0.0
        
        # Linien-Performance
        line_stats = FeatureEngineer._calculate_line_features(df)
        
        # Spieler-Features
        player_stats = FeatureEngineer._calculate_player_features(df)
        
        return {
            # Zeit
            'game_time': game_time,
            'game_phase': current_phase,
            'elapsed_ratio': elapsed_ratio,
            
            # Scoring
            'goals_for': goals_for,
            'goals_against': goals_against,
            'goal_diff': goal_diff,
            'recent_goals_for': recent_goals_for,
            'recent_goals_against': recent_goals_against,
            
            # Performance
            'plus_minus_diff': plus_minus_diff,
            'penalties': penalties,
            
            # Spezialteams
            'pp_success_rate': pp_success_rate,
            'pp_opportunities': pp_total,
            'bp_success_rate': bp_success_rate,
            'bp_opportunities': bp_total,
            
            # Bully
            'bully_success_rate': bully_success_rate,
            'bully_total': bully_total,
            
            # Linien
            'line1_plus_minus': line_stats['line1_plus_minus'],
            'line2_plus_minus': line_stats['line2_plus_minus'],
            'line3_plus_minus': line_stats['line3_plus_minus'],
            
            # Top-Spieler
            'top_scorer_goals': player_stats['top_scorer_goals'],
            'top_scorer_points': player_stats['top_scorer_points'],
        }
    
    @staticmethod
    def _get_game_phase(game_time: int) -> int:
        """Gibt Spielphase zurück: 1=Erste Halbzeit, 2=Pause, 3=Zweite Halbzeit, 4=Overtime"""
        if game_time < 1200:
            return 1
        elif game_time < 1800:
            return 2
        elif game_time < 3000:
            return 3
        else:
            return 4
    
    @staticmethod
    def _calculate_line_features(df: pd.DataFrame) -> Dict:
        """Berechnet Linien-Features"""
        line_stats = {
            'line1_plus_minus': 0,
            'line2_plus_minus': 0,
            'line3_plus_minus': 0
        }
        
        for line in [1, 2, 3]:
            line_events = df[df['line_number'] == line]
            plus = len(line_events[line_events['event_type'] == 'line_plus'])
            minus = len(line_events[line_events['event_type'] == 'line_minus'])
            line_stats[f'line{line}_plus_minus'] = plus - minus
        
        return line_stats
    
    @staticmethod
    def _calculate_player_features(df: pd.DataFrame) -> Dict:
        """Berechnet Top-Spieler-Features"""
        player_goals = df[df['event_type'] == 'goal'].groupby('player_id').size()
        player_assists = df[df['event_type'] == 'assist'].groupby('player_id').size()
        
        top_scorer_goals = player_goals.max() if len(player_goals) > 0 else 0
        
        # Punkte pro Spieler
        player_points = pd.DataFrame({
            'goals': player_goals,
            'assists': player_assists
        }).fillna(0)
        player_points['total'] = player_points['goals'] + player_points['assists']
        
        top_scorer_points = player_points['total'].max() if len(player_points) > 0 else 0
        
        return {
            'top_scorer_goals': int(top_scorer_goals),
            'top_scorer_points': int(top_scorer_points)
        }
    
    @staticmethod
    def _empty_features(game_time: int) -> Dict:
        """Gibt leere Features zurück"""
        return {
            'game_time': game_time,
            'game_phase': FeatureEngineer._get_game_phase(game_time),
            'elapsed_ratio': min(game_time / 2400, 1.0),
            'goals_for': 0,
            'goals_against': 0,
            'goal_diff': 0,
            'recent_goals_for': 0,
            'recent_goals_against': 0,
            'plus_minus_diff': 0,
            'penalties': 0,
            'pp_success_rate': 0.0,
            'pp_opportunities': 0,
            'bp_success_rate': 0.0,
            'bp_opportunities': 0,
            'bully_success_rate': 0.0,
            'bully_total': 0,
            'line1_plus_minus': 0,
            'line2_plus_minus': 0,
            'line3_plus_minus': 0,
            'top_scorer_goals': 0,
            'top_scorer_points': 0
        }
    
    @staticmethod
    def prepare_historical_data(games: List[Dict]) -> pd.DataFrame:
        """
        Bereitet historische Spieldaten für Training vor
        
        Args:
            games: Liste von abgeschlossenen Spielen mit Events
            
        Returns:
            DataFrame mit Features und Labels
        """
        data = []
        
        for game in games:
            if game['status'] != 'finished':
                continue
            
            events = game.get('events', [])
            if not events:
                continue
            
            # Erstelle Features für verschiedene Zeitpunkte im Spiel
            time_points = [600, 1200, 1800, 2400]  # 10, 20, 30, 40 Minuten
            
            for time_point in time_points:
                events_until_now = [e for e in events if e['game_time'] <= time_point]
                features = FeatureEngineer.prepare_game_features(events_until_now, time_point)
                
                # Labels: Was passiert danach?
                events_after = [e for e in events if e['game_time'] > time_point]
                
                features['final_goals_for'] = len([e for e in events if e['event_type'] == 'goal'])
                features['final_goals_against'] = len([e for e in events if e['event_type'] == 'minus'])
                features['won_game'] = 1 if features['final_goals_for'] > features['final_goals_against'] else 0
                
                data.append(features)
        
        return pd.DataFrame(data)
```

**3. backend/requirements.txt erweitern:**
```
# Existing dependencies...
scikit-learn==1.3.2
numpy==1.26.2
pandas==2.1.4
joblib==1.3.2
```

Das Feature-Engineering ist bereit. Im nächsten Schritt: ML-Modelle trainieren.
---

### Prompt 21: KI-Vorhersagemodell - Basis-Modell

```
Implementiere ein einfaches ML-Modell für Vorhersagen.

**Kontext:**
Feature-Engineering ist implementiert. Jetzt Basis-Vorhersagemodell.

**Aufgabe:**

**1. backend/app/ml/predictor.py:**
```python
import numpy as np
from typing import Dict, Tuple, Optional
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
import joblib
import os

class GamePredictor:
    """ML-Modell für Spielvorhersagen"""
    
    def __init__(self):
        self.win_model = None
        self.goal_model = None
        self.trained = False
        
        # Versuche existierende Modelle zu laden
        self._load_models()
    
    def _load_models(self):
        """Lädt trainierte Modelle wenn vorhanden"""
        try:
            if os.path.exists('models/win_model.joblib'):
                self.win_model = joblib.load('models/win_model.joblib')
            if os.path.exists('models/goal_model.joblib'):
                self.goal_model = joblib.load('models/goal_model.joblib')
            
            if self.win_model and self.goal_model:
                self.trained = True
        except Exception as e:
            print(f"Could not load models: {e}")
    
    def train(self, historical_data):
        """
        Trainiert Modelle mit historischen Daten
        
        Args:
            historical_data: DataFrame mit Features und Labels
        """
        if historical_data.empty:
            print("No historical data available for training")
            return
        
        # Features
        feature_cols = [
            'game_time', 'game_phase', 'elapsed_ratio',
            'goals_for', 'goals_against', 'goal_diff',
            'recent_goals_for', 'recent_goals_against',
            'plus_minus_diff', 'penalties',
            'pp_success_rate', 'pp_opportunities',
            'bp_success_rate', 'bp_opportunities',
            'bully_success_rate', 'bully_total',
            'line1_plus_minus', 'line2_plus_minus', 'line3_plus_minus',
            'top_scorer_goals', 'top_scorer_points'
        ]
        
        X = historical_data[feature_cols]
        
        # Train Win Probability Model
        y_win = historical_data['won_game']
        self.win_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.win_model.fit(X, y_win)
        
        # Train Goal Prediction Model
        y_goals = historical_data['final_goals_for']
        self.goal_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.goal_model.fit(X, y_goals)
        
        self.trained = True
        
        # Speichere Modelle
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.win_model, 'models/win_model.joblib')
        joblib.dump(self.goal_model, 'models/goal_model.joblib')
        
        print("Models trained and saved successfully")
    
    def predict(self, features: Dict) -> Dict:
        """
        Erstellt Vorhersagen basierend auf aktuellen Features
        
        Args:
            features: Feature-Dictionary vom FeatureEngineer
            
        Returns:
            Dictionary mit Vorhersagen
        """
        if not self.trained:
            return self._default_predictions()
        
        # Konvertiere Features zu Array
        feature_array = self._features_to_array(features)
        
        # Siegwahrscheinlichkeit
        win_prob = self.win_model.predict_proba(feature_array)[0][1]
        
        # Erwartete Tore
        expected_goals = max(0, self.goal_model.predict(feature_array)[0])
        
        # Nächstes Tor Vorhersage
        next_goal_predictions = self._predict_next_goal(features)
        
        # Powerplay/Boxplay Vorhersagen
        pp_prediction = self._predict_powerplay_success(features)
        bp_prediction = self._predict_boxplay_success(features)
        
        # Tore pro Linie Vorhersage
        line_predictions = self._predict_line_performance(features)
        
        return {
            'win_probability': round(win_prob * 100, 1),
            'expected_final_goals': round(expected_goals, 1),
            'next_goal': next_goal_predictions,
            'powerplay_success': pp_prediction,
            'boxplay_success': bp_prediction,
            'line_predictions': line_predictions
        }
    
    def _features_to_array(self, features: Dict) -> np.ndarray:
        """Konvertiert Feature-Dict zu NumPy Array"""
        feature_order = [
            'game_time', 'game_phase', 'elapsed_ratio',
            'goals_for', 'goals_against', 'goal_diff',
            'recent_goals_for', 'recent_goals_against',
            'plus_minus_diff', 'penalties',
            'pp_success_rate', 'pp_opportunities',
            'bp_success_rate', 'bp_opportunities',
            'bully_success_rate', 'bully_total',
            'line1_plus_minus', 'line2_plus_minus', 'line3_plus_minus',
            'top_scorer_goals', 'top_scorer_points'
        ]
        
        return np.array([[features.get(f, 0) for f in feature_order]])
    
    def _predict_next_goal(self, features: Dict) -> Dict:
        """Vorhersage für nächstes Tor"""
        # Einfache Heuristik basierend auf Momentum
        goal_diff = features['goal_diff']
        recent_goals_for = features['recent_goals_for']
        recent_goals_against = features['recent_goals_against']
        
        # Basis-Wahrscheinlichkeit
        wygorazzi_prob = 50.0
        
        # Anpassungen
        wygorazzi_prob += goal_diff * 5  # Führung erhöht Chance
        wygorazzi_prob += (recent_goals_for - recent_goals_against) * 10  # Momentum
        wygorazzi_prob += features['plus_minus_diff'] * 2  # Performance
        
        # Clamp zwischen 10 und 90
        wygorazzi_prob = max(10, min(90, wygorazzi_prob))
        
        # Geschätzte Zeit bis zum nächsten Tor (Minuten)
        goals_per_minute = (features['goals_for'] + features['goals_against']) / max(1, features['game_time'] / 60)
        estimated_time = 1 / max(0.1, goals_per_minute) if goals_per_minute > 0 else 5.0
        
        return {
            'team_probability': {
                'wygorazzi': round(wygorazzi_prob, 1),
                'opponent': round(100 - wygorazzi_prob, 1)
            },
            'estimated_time_minutes': round(estimated_time, 1)
        }
    
    def _predict_powerplay_success(self, features: Dict) -> float:
        """Vorhersagt Powerplay-Erfolgswahrscheinlichkeit"""
        historical_rate = features['pp_success_rate']
        
        # Wenn keine Historie, verwende Liga-Durchschnitt (~20%)
        if features['pp_opportunities'] == 0:
            return 20.0
        
        # Gewichte historische Rate mit Momentum
        momentum_factor = 1 + (features['recent_goals_for'] - features['recent_goals_against']) * 0.1
        
        predicted_rate = historical_rate * 100 * momentum_factor
        return round(max(5, min(50, predicted_rate)), 1)
    
    def _predict_boxplay_success(self, features: Dict) -> float:
        """Vorhersagt Boxplay-Erfolgswahrscheinlichkeit"""
        historical_rate = features['bp_success_rate']
        
        # Wenn keine Historie, verwende Liga-Durchschnitt (~75%)
        if features['bp_opportunities'] == 0:
            return 75.0
        
        predicted_rate = historical_rate * 100
        return round(max(50, min(95, predicted_rate)), 1)
    
    def _predict_line_performance(self, features: Dict) -> Dict:
        """Vorhersagt erwartete Tore/Gegentore pro Linie"""
        remaining_time_ratio = max(0, (2400 - features['game_time']) / 2400)
        
        predictions = {}
        for line in [1, 2, 3]:
            plus_minus = features[f'line{line}_plus_minus']
            
            # Extrapoliere basierend auf bisheriger Performance
            expected_goals = max(0, plus_minus * (1 + remaining_time_ratio * 0.5))
            expected_against = max(0, -plus_minus * (1 + remaining_time_ratio * 0.5))
            
            predictions[f'line{line}'] = {
                'expected_goals': round(expected_goals, 1),
                'expected_against': round(expected_against, 1)
            }
        
        return predictions
    
    def _default_predictions(self) -> Dict:
        """Gibt Standard-Vorhersagen zurück wenn Modell nicht trainiert"""
        return {
            'win_probability': 50.0,
            'expected_final_goals': 5.0,
            'next_goal': {
                'team_probability': {
                    'wygorazzi': 50.0,
                    'opponent': 50.0
                },
                'estimated_time_minutes': 3.0
            },
            'powerplay_success': 20.0,
            'boxplay_success': 75.0,
            'line_predictions': {
                'line1': {'expected_goals': 0.0, 'expected_against': 0.0},
                'line2': {'expected_goals': 0.0, 'expected_against': 0.0},
                'line3': {'expected_goals': 0.0, 'expected_against': 0.0}
            }
        }

# Global Predictor Instanz
predictor = GamePredictor()
```

**2. backend/app/api/routes/predictions.py:**
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud.event import get_game_events
from app.ml.feature_engineering import FeatureEngineer
from app.ml.predictor import predictor

router = APIRouter()

@router.get("/games/{game_id}/predictions")
async def get_predictions(game_id: int, db: Session = Depends(get_db)):
    """
    Gibt KI-Vorhersagen für ein Spiel zurück
    """
    # Lade Events
    events = await get_game_events(db, game_id)
    
    if not events:
        return {"error": "No events found for game"}
    
    # Konvertiere zu Dicts
    events_dict = [
        {
            'game_time': e.game_time,
            'event_type': e.event_type,
            'player_id': e.player_id,
            'line_number': e.line_number
        }
        for e in events if not e.is_deleted
    ]
    
    # Aktuelle Spielzeit (letztes Event)
    current_time = max([e['game_time'] for e in events_dict]) if events_dict else 0
    
    # Features erstellen
    features = FeatureEngineer.prepare_game_features(events_dict, current_time)
    
    # Vorhersagen erstellen
    predictions = predictor.predict(features)
    
    return predictions
```

**3. Update backend/app/main.py:**
```python
from app.api.routes import predictions

# Im startup event oder direkt
app.include_router(predictions.router, prefix="/api", tags=["predictions"])
```

Das Basis-Modell ist implementiert und gibt Vorhersagen zurück (zunächst ohne Training, später mit historischen Daten).
---

### Prompt 22: Dashboard - KI-Vorhersagen Integration

```
Integriere KI-Vorhersagen im Streamlit-Dashboard.

**Kontext:**
Backend liefert KI-Vorhersagen via API. Dashboard soll diese anzeigen.

**Aufgabe:**

**1. Update dashboard/utils/api_client.py:**
```python
# Füge Methode hinzu:

def get_predictions(self, game_id: int) -> Dict:
    """Hole KI-Vorhersagen für ein Spiel"""
    try:
        response = requests.get(f"{self.base_url}/games/{game_id}/predictions")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching predictions for game {game_id}: {e}")
        return {}
```

**2. dashboard/components/predictions.py:**
```python
import streamlit as st
from typing import Dict

class PredictionsDisplay:
    @staticmethod
    def render(predictions: Dict, game_status: str):
        """Rendert KI-Vorhersagen"""
        
        if game_status == 'finished':
            st.info("⏹️ Spiel beendet - Vorhersagen deaktiviert")
            return
        
        if not predictions or 'error' in predictions:
            st.warning("Keine Vorhersagen verfügbar. Warte auf mehr Events...")
            return
        
        # Siegwahrscheinlichkeit
        st.subheader("🏆 Siegwahrscheinlichkeit")
        
        win_prob = predictions.get('win_probability', 50.0)
        lose_prob = 100 - win_prob
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric(
                "Wygorazzi",
                f"{win_prob}%",
                delta=f"{win_prob - 50:+.1f}% vs. 50/50" if win_prob != 50 else None
            )
            st.progress(win_prob / 100)
        
        with col2:
            st.metric(
                "Gegner",
                f"{lose_prob}%",
                delta=f"{lose_prob - 50:+.1f}% vs. 50/50" if lose_prob != 50 else None,
                delta_color="inverse"
            )
            st.progress(lose_prob / 100)
        
        st.divider()
        
        # Nächstes Tor
        st.subheader("⚽ Nächstes Tor")
        
        next_goal = predictions.get('next_goal', {})
        team_prob = next_goal.get('team_probability', {})
        est_time = next_goal.get('estimated_time_minutes', 0)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Wygorazzi Tor",
                f"{team_prob.get('wygorazzi', 50)}%"
            )
        
        with col2:
            st.metric(
                "Gegner Tor",
                f"{team_prob.get('opponent', 50)}%"
            )
        
        with col3:
            st.metric(
                "Geschätzte Zeit",
                f"{est_time:.1f} Min"
            )
        
        st.divider()
        
        # Erwartete Tore
        st.subheader("📊 Erwartete Endresultat-Tore")
        expected_goals = predictions.get('expected_final_goals', 0)
        st.metric("Wygorazzi", f"{expected_goals:.1f} Tore")
        
        st.divider()
        
        # Spezialteams
        st.subheader("💪 Spezialteam-Erfolgsaussichten")
        
        col1, col2 = st.columns(2)
        
        with col1:
            pp_success = predictions.get('powerplay_success', 20)
            st.metric(
"Powerplay",
f"{pp_success}%",
help="Wahrscheinlichkeit für Torerfolg beim nächsten Powerplay"
)
st.progress(pp_success / 100)
with col2:
        bp_success = predictions.get('boxplay_success', 75)
        st.metric(
            "Boxplay",
            f"{bp_success}%",
            help="Wahrscheinlichkeit ohne Gegentor in Unterzahl"
        )
        st.progress(bp_success / 100)
    
    st.divider()
    
    # Linien-Vorhersagen
    st.subheader("📈 Erwartete Performance pro Linie")
    
    line_predictions = predictions.get('line_predictions', {})
    
    for line_num in [1, 2, 3]:
        line_key = f'line{line_num}'
        line_data = line_predictions.get(line_key, {})
        
        expected_goals = line_data.get('expected_goals', 0)
        expected_against = line_data.get('expected_against', 0)
        
        line_colors = {1: '🔵', 2: '🟢', 3: '🟠'}
        
        with st.expander(f"{line_colors[line_num]} Linie {line_num}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Erwartete Tore", f"{expected_goals:.1f}")
            
            with col2:
                st.metric("Erwartete Gegentore", f"{expected_against:.1f}")
            
            with col3:
                diff = expected_goals - expected_against
                st.metric(
                    "Erwartete Differenz",
                    f"{diff:+.1f}",
                    delta=None if diff == 0 else ("Positiv" if diff > 0 else "Negativ")
                )
**3. Update dashboard/app.py - KI-Vorhersagen Sektion:**
```python
# Nach dem Liveticker:

if selected_game_id:
    # ... existing code (Grafiken, Liveticker) ...
    
    st.divider()
    
    # KI-Vorhersagen
    st.subheader("🤖 KI-Vorhersagen")
    
    from components.predictions import PredictionsDisplay
    
    predictions = st.session_state.api_client.get_predictions(selected_game_id)
    
    if predictions:
        PredictionsDisplay.render(predictions, game['status'])
    else:
        st.warning("KI-Vorhersagen können noch nicht berechnet werden. Warte auf mehr Spieldaten...")
    
    st.divider()
    
    # ... PDF-Download folgt ...
```

**4. Optional: Vorhersagen vs. Realität anzeigen:**
Füge in predictions.py hinzu:
```python
@staticmethod
def show_prediction_accuracy(predictions: Dict, actual_stats: Dict):
    """Zeigt Genauigkeit der Vorhersagen nach Spielende"""
    
    st.subheader("🎯 Vorhersagen vs. Realität")
    
    # Siegvorhersage
    predicted_win_prob = predictions.get('win_probability', 50)
    actual_won = actual_stats.get('won', False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            "Vorhergesagte Siegchance",
            f"{predicted_win_prob}%"
        )
    
    with col2:
        result = "✅ Gewonnen" if actual_won else "❌ Verloren"
        st.metric("Tatsächliches Ergebnis", result)
    
    # Tore-Vorhersage
    predicted_goals = predictions.get('expected_final_goals', 0)
    actual_goals = actual_stats.get('goals_for', 0)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Vorhergesagte Tore", f"{predicted_goals:.1f}")
    
    with col2:
        st.metric("Tatsächliche Tore", actual_goals)
    
    with col3:
        diff = abs(predicted_goals - actual_goals)
        accuracy = max(0, 100 - (diff * 20))  # -20% pro Tor Abweichung
        st.metric(
            "Genauigkeit",
            f"{accuracy:.0f}%",
            delta=f"±{diff:.1f} Tore"
        )
```

Die KI-Vorhersagen sind nun im Dashboard sichtbar und aktualisieren sich mit jedem Refresh.
---

### Prompt 23: PDF-Generator - Basis-Implementation

```
Implementiere PDF-Generierung für Spielzusammenfassungen.

**Kontext:**
Backend und Dashboard funktionieren. Jetzt automatische PDF-Berichte.

**Aufgabe:**

**1. backend/requirements.txt erweitern:**
```
reportlab==4.0.7
```

**2. backend/app/pdf/generator.py:**
```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
from typing import List, Dict
import io

class PDFGenerator:
    """Generiert PDF-Spielzusammenfassungen"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Erstellt custom Styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#000000'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#333333'),
            spaceAfter=12,
            spaceBefore=12
        ))
    
    def generate_game_report(
        self,
        game: Dict,
        events: List[Dict],
        statistics: Dict,
        predictions: Dict,
        players_dict: Dict
    ) -> bytes:
        """
        Generiert PDF-Bericht für ein Spiel
        
        Returns:
            PDF als Bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        story = []
        
        # Titel
        story.append(self._create_title(game))
        story.append(Spacer(1, 0.5*cm))
        
        # Spielergebnis
        story.append(self._create_game_result(game, statistics))
        story.append(Spacer(1, 0.5*cm))
        
        # Spielverlauf (Narrativ)
        story.append(self._create_game_narrative(game, events, statistics))
        story.append(Spacer(1, 0.5*cm))
        
        # Tore und Assists chronologisch
        story.append(self._create_scoring_summary(events, players_dict))
        story.append(Spacer(1, 0.5*cm))
        
        # Top-Spieler
        story.append(self._create_top_players(statistics, players_dict))
        story.append(Spacer(1, 0.5*cm))
        
        # Statistiken-Übersicht
        story.append(self._create_statistics_table(statistics))
        story.append(Spacer(1, 0.5*cm))
        
        # KI-Vorhersagen vs. Realität (wenn vorhanden)
        if predictions:
            story.append(self._create_predictions_section(predictions, statistics))
            story.append(Spacer(1, 0.5*cm))
        
        # Signatur
        story.append(self._create_signature())
        
        # Build PDF
        doc.build(story)
        
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def _create_title(self, game: Dict) -> Paragraph:
        """Erstellt Titelzeile"""
        opponent = game.get('opponent_name', 'Unbekannt')
        game_date = datetime.fromtimestamp(game.get('game_date', 0) / 1000)
        date_str = game_date.strftime('%d.%m.%Y')
        
        title = f"Wygorazzi vs. {opponent}<br/>{date_str}"
        return Paragraph(title, self.styles['CustomTitle'])
    
    def _create_game_result(self, game: Dict, statistics: Dict) -> Paragraph:
        """Erstellt Spielergebnis"""
        goals_for = statistics.get('total_goals', 0)
        goals_against = statistics.get('total_goals_against', 0)
        
        result = f"<b>Endresultat: {goals_for} : {goals_against}</b>"
        
        if goals_for > goals_against:
            result += " - <font color='green'>SIEG</font>"
        elif goals_for < goals_against:
            result += " - <font color='red'>NIEDERLAGE</font>"
        else:
            result += " - UNENTSCHIEDEN"
        
        return Paragraph(result, self.styles['Normal'])
    
    def _create_game_narrative(self, game: Dict, events: List[Dict], statistics: Dict) -> List:
        """Erstellt narrativen Spielverlauf"""
        elements = []
        
        elements.append(Paragraph(
            "<b>Spielverlauf</b>",
            self.styles['SectionHeader']
        ))
        
        # Analysiere Events für Narrative
        goals_for = statistics.get('total_goals', 0)
        goals_against = statistics.get('total_goals_against', 0)
        
        # Erste Halbzeit Events
        first_half_events = [e for e in events if e.get('game_time', 0) < 1200]
        first_half_goals = len([e for e in first_half_events if e.get('event_type') == 'goal'])
        
        # Zweite Halbzeit Events
        second_half_events = [e for e in events if 1800 <= e.get('game_time', 0) < 3000]
        second_half_goals = len([e for e in second_half_events if e.get('event_type') == 'goal'])
        
        # Generiere Narrative
        narrative = f"Das Spiel endete mit einem Resultat von {goals_for}:{goals_against}. "
        
        if first_half_goals > 0:
            narrative += f"In der ersten Halbzeit fielen {first_half_goals} Tor(e) für Wygorazzi. "
        else:
            narrative += "Die erste Halbzeit blieb torlos. "
        
        if second_half_goals > 0:
            narrative += f"In der zweiten Halbzeit konnten {second_half_goals} weitere Tor(e) erzielt werden. "
        
        # Plus/Minus Analyse
        plus_minus = statistics.get('team_plus_minus', 0)
        if plus_minus > 5:
            narrative += "Das Team zeigte eine dominante Leistung mit starkem Plus/Minus. "
        elif plus_minus < -5:
            narrative += "Das Team hatte defensiv Schwierigkeiten und ein negatives Plus/Minus. "
        
        # Spezialteams
        pp_success = statistics.get('powerplay_percentage', 0)
        if pp_success > 30:
            narrative += f"Das Powerplay war mit {pp_success:.0f}% Erfolgsquote sehr effektiv. "
        
        elements.append(Paragraph(narrative, self.styles['Normal']))
        
        return elements
    
    def _create_scoring_summary(self, events: List[Dict], players_dict: Dict) -> List:
        """Erstellt chronologische Tor- und Assist-Übersicht"""
        elements = []
        
        elements.append(Paragraph(
            "<b>Tore & Assists</b>",
            self.styles['SectionHeader']
        ))
        
        # Filter für Tore und Assists
        scoring_events = [
            e for e in events 
            if e.get('event_type') in ['goal', 'assist'] and not e.get('is_deleted', False)
        ]
        
        # Sortiere chronologisch
        scoring_events.sort(key=lambda x: x.get('game_time', 0))
        
        if not scoring_events:
            elements.append(Paragraph("Keine Tore oder Assists erfasst.", self.styles['Normal']))
            return elements
        
        # Erstelle Tabelle
        data = [['Zeit', 'Event', 'Spieler']]
        
        for event in scoring_events:
            game_time = event.get('game_time', 0)
            time_str = f"{game_time // 60:02d}:{game_time % 60:02d}"
            event_type = 'TOR' if event.get('event_type') == 'goal' else 'Assist'
            player_id = event.get('player_id')
            player_name = players_dict.get(player_id, 'Unbekannt') if player_id else '-'
            
            data.append([time_str, event_type, player_name])
        
        table = Table(data, colWidths=[3*cm, 3*cm, 8*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        
        return elements
    
    def _create_top_players(self, statistics: Dict, players_dict: Dict) -> List:
        """Erstellt Top-Spieler Übersicht"""
        elements = []
        
        elements.append(Paragraph(
            "<b>Top-Spieler</b>",
            self.styles['SectionHeader']
        ))
        
        player_stats = statistics.get('player_statistics', {})
        
        if not player_stats:
            elements.append(Paragraph("Keine Spielerstatistiken verfügbar.", self.styles['Normal']))
            return elements
        
        # Top Scorer
        top_scorer = max(player_stats.items(), key=lambda x: x[1].get('goals', 0), default=(None, {}))
        if top_scorer[0]:
            player_name = players_dict.get(int(top_scorer[0]), 'Unbekannt')
            goals = top_scorer[1].get('goals', 0)
            elements.append(Paragraph(
                f"<b>Torschützenkönig:</b> {player_name} ({goals} Tor(e))",
                self.styles['Normal']
            ))
        
        # Top Assister
        top_assister = max(player_stats.items(), key=lambda x: x[1].get('assists', 0), default=(None, {}))
        if top_assister[0]:
            player_name = players_dict.get(int(top_assister[0]), 'Unbekannt')
            assists = top_assister[1].get('assists', 0)
            elements.append(Paragraph(
                f"<b>Meiste Assists:</b> {player_name} ({assists} Assist(s))",
                self.styles['Normal']
            ))
        
        # Best Plus/Minus
        top_pm = max(player_stats.items(), key=lambda x: x[1].get('plus_minus', 0), default=(None, {}))
        if top_pm[0]:
            player_name = players_dict.get(int(top_pm[0]), 'Unbekannt')
            pm = top_pm[1].get('plus_minus', 0)
            elements.append(Paragraph(
                f"<b>Bestes Plus/Minus:</b> {player_name} ({pm:+d})",
                self.styles['Normal']
            ))
        
        return elements
    
    def _create_statistics_table(self, statistics: Dict) -> List:
        """Erstellt Statistik-Tabelle"""
        elements = []
        
        elements.append(Paragraph(
            "<b>Team-Statistiken</b>",
            self.styles['SectionHeader']
        ))
        
        data = [
            ['Kategorie', 'Wert'],
            ['Tore', str(statistics.get('total_goals', 0))],
            ['Gegentore', str(statistics.get('total_goals_against', 0))],
            ['Plus/Minus', f"{statistics.get('team_plus_minus', 0):+d}"],
            ['Strafen', str(statistics.get('total_penalties', 0))],
            ['Powerplay', f"{statistics.get('powerplay_percentage', 0):.1f}%"],
            ['Boxplay', f"{statistics.get('boxplay_percentage', 0):.1f}%"],
            ['Bully-Quote', f"{statistics.get('bully_percentage', 0):.1f}%"],
        ]
        
        table = Table(data, colWidths=[8*cm, 6*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        
        return elements
    
    def _create_predictions_section(self, predictions: Dict, statistics: Dict) -> List:
        """Erstellt KI-Vorhersagen vs. Realität Sektion"""
        elements = []
        
        elements.append(Paragraph(
            "<b>KI-Vorhersagen vs. Realität</b>",
            self.styles['SectionHeader']
        ))
        
        # Siegvorhersage
        predicted_win_prob = predictions.get('win_probability', 50)
        actual_won = statistics.get('total_goals', 0) > statistics.get('total_goals_against', 0)
        
        text = f"Die KI prognostizierte eine Siegwahrscheinlichkeit von {predicted_win_prob:.1f}%. "
        text += f"Tatsächlich wurde das Spiel {'gewonnen' if actual_won else 'verloren'}. "
        
        # Tor-Vorhersage
        predicted_goals = predictions.get('expected_final_goals', 0)
        actual_goals = statistics.get('total_goals', 0)
        goal_diff = abs(predicted_goals - actual_goals)
        
        text += f"Die KI sagte {predicted_goals:.1f} Tore voraus, tatsächlich wurden {actual_goals} Tore erzielt "
        text += f"(Abweichung: {goal_diff:.1f})."
        
        elements.append(Paragraph(text, self.styles['Normal']))
        
        return elements
    
    def _create_signature(self) -> Paragraph:
        """Erstellt Abschlusszeile"""
        signature = "<br/><br/><i>Automatisch generiert durch KIP Unihockey</i>"
        return Paragraph(signature, self.styles['Normal'])
```

**3. backend/app/api/routes/pdf.py:**
```python
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import game, event, player
from app.pdf.generator import PDFGenerator
from datetime import datetime

router = APIRouter()

@router.get("/games/{game_id}/pdf")
async def generate_game_pdf(game_id: int, db: Session = Depends(get_db)):
    """Generiert PDF-Bericht für ein Spiel"""
    
    # Lade Spieldaten
    game_data = await game.get_game(db, game_id)
    if not game_data:
        raise HTTPException(status_code=404, detail="Game not found")
    
    # Lade Events
    events_data = await event.get_game_events(db, game_id)
    events_dict = [
        {
            'game_time': e.game_time,
            'event_type': e.event_type,
            'player_id': e.player_id,
            'line_number': e.line_number,
            'is_deleted': e.is_deleted
        }
        for e in events_data
    ]
    
    # Lade Statistiken
    statistics = await event.get_event_statistics(db, game_id)
    
    # Lade Vorhersagen (optional)
    try:
        from app.ml.feature_engineering import FeatureEngineer
        from app.ml.predictor import predictor
        
        current_time = max([e['game_time'] for e in events_dict]) if events_dict else 0
        features = FeatureEngineer.prepare_game_features(events_dict, current_time)
        predictions = predictor.predict(features)
    except:
        predictions = {}
    
    # Lade Spieler
    players = await player.get_all_players(db)
    players_dict = {p.id: p.name for p in players}
    
    # Generiere PDF
    generator = PDFGenerator()
    pdf_bytes = generator.generate_game_report(
        game=game_data.__dict__,
        events=events_dict,
        statistics=statistics,
        predictions=predictions,
        players_dict=players_dict
    )
    
    # Dateiname
    opponent = game_data.opponent_name.replace(' ', '_')
    game_date = datetime.fromtimestamp(game_data.game_date / 1000).strftime('%Y%m%d')
    filename = f"Wygorazzi_vs_{opponent}_{game_date}.pdf"
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
```

**4. Update backend/app/main.py:**
```python
from app.api.routes import pdf

app.include_router(pdf.router, prefix="/api", tags=["pdf"])
```

Das Backend kann nun PDFs generieren. Im nächsten Schritt: Dashboard-Integration.

---

### Prompt 24: Dashboard - PDF-Download und Archiv

```
Implementiere PDF-Download und Archiv im Dashboard.

**Kontext:**
Backend generiert PDFs. Dashboard soll Download-Funktionen anbieten.

**Aufgabe:**

**1. Update dashboard/utils/api_client.py:**
```python
import requests
from typing import Optional

# Füge Methode hinzu:

def download_game_pdf(self, game_id: int) -> Optional[bytes]:
    """Lädt PDF für ein Spiel herunter"""
    try:
        response = requests.get(
            f"{self.base_url}/games/{game_id}/pdf",
            timeout=30
        )
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as e:
        print(f"Error downloading PDF for game {game_id}: {e}")
        return None
```

**2. Update dashboard/app.py - PDF-Sektion:**
```python
# Nach KI-Vorhersagen:

if selected_game_id:
    # ... existing code ...
    
    st.divider()
    
    # PDF-Download
    st.subheader("📄 Spielzusammenfassung")
    
    if game['status'] == 'finished':
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info("Spiel abgeschlossen - PDF-Zusammenfassung verfügbar")
        
        with col2:
            if st.button("📥 PDF herunterladen", type="primary"):
                with st.spinner("Generiere PDF..."):
                    pdf_bytes = st.session_state.api_client.download_game_pdf(selected_game_id)
                    
                    if pdf_bytes:
                        opponent = game['opponent_name'].replace(' ', '_')
                        game_date = datetime.fromtimestamp(game['game_date'] / 1000)
                        filename = f"Wygorazzi_vs_{opponent}_{game_date.strftime('%Y%m%d')}.pdf"
                        
                        st.download_button(
                            label="💾 Speichern",
                            data=pdf_bytes,
                            file_name=filename,
                            mime="application/pdf"
                        )
                        
                        st.success("PDF erfolgreich generiert!")
                    else:
                        st.error("Fehler beim Generieren des PDFs")
    else:
        st.info("PDF-Zusammenfassung ist nach Spielende verfügbar")
```

**3. Erstelle dashboard/pages/archive.py:**
```python
import streamlit as st
from datetime import datetime
import pandas as pd

st.set_page_config(
    page_title="Spielarchiv - Wygorazzi Unihockey",
    page_icon="📚",
    layout="wide"
)

# Initialize API Client
if 'api_client' not in st.session_state:
    from utils.api_client import ApiClient
    st.session_state.api_client = ApiClient()

st.title("📚 Spielarchiv")
st.markdown("Übersicht aller vergangenen Spiele mit PDF-Downloads")

# Lade alle Spiele
games = st.session_state.api_client.get_all_games()

# Filter für abgeschlossene Spiele
finished_games = [g for g in games if g['status'] == 'finished']

if not finished_games:
    st.info("Noch keine abgeschlossenen Spiele im Archiv")
    st.stop()

# Sortiere nach Datum (neueste zuerst)
finished_games.sort(key=lambda x: x['game_date'], reverse=True)

# Erstelle DataFrame für Anzeige
games_data = []
for game in finished_games:
    game_date = datetime.fromtimestamp(game['game_date'] / 1000)
    
    # Lade Statistiken
    stats = st.session_state.api_client.get_statistics(game['id'])
    goals_for = stats.get('total_goals', 0) if stats else 0
    goals_against = stats.get('total_goals_against', 0) if stats else 0
    
    result = "Sieg" if goals_for > goals_against else ("Niederlage" if goals_for < goals_against else "Unentschieden")
    
    games_data.append({
        'Datum': game_date.strftime('%d.%m.%Y'),
        'Gegner': game['opponent_name'],
        'Resultat': f"{goals_for}:{goals_against}",
        'Ergebnis': result,
        'ID': game['id']
    })

df = pd.DataFrame(games_data)

# Statistik-Übersicht
col1, col2, col3, col4 = st.columns(4)

total_games = len(finished_games)
wins = len([g for g in games_data if g['Ergebnis'] == 'Sieg'])
losses = len([g for g in games_data if g['Ergebnis'] == 'Niederlage'])
draws = len([g for g in games_data if g['Ergebnis'] == 'Unentschieden'])

with col1:
    st.metric("Gesamt Spiele", total_games)

with col2:
    st.metric("Siege", wins, delta=f"{wins/total_games*100:.1f}%" if total_games > 0 else "0%")

with col3:
    st.metric("Niederlagen", losses)

with col4:
    st.metric("Unentschieden", draws)

st.divider()

# Spiele-Tabelle mit PDF-Download
st.subheader("Alle Spiele")

for idx, row in df.iterrows():
    with st.expander(f"{row['Datum']} - Wygorazzi vs. {row['Gegner']} ({row['Resultat']})"):
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.write(f"**Datum:** {row['Datum']}")
            st.write(f"**Gegner:** {row['Gegner']}")
        
        with col2:
            st.write(f"**Resultat:** {row['Resultat']}")
            result_color = "🟢" if row['Ergebnis'] == "Sieg" else ("🔴" if row['Ergebnis'] == "Niederlage" else "🟡")
            st.write(f"**Ergebnis:** {result_color} {row['Ergebnis']}")
        
        with col3:
            # PDF-Download Button
            if st.button("📥 PDF", key=f"pdf_{row['ID']}"):
                with st.spinner("Lade PDF..."):
                    pdf_bytes = st.session_state.api_client.download_game_pdf(row['ID'])
                    
                    if pdf_bytes:
                        opponent = row['Gegner'].replace(' ', '_')
                        filename = f"Wygorazzi_vs_{opponent}_{row['Datum'].replace
('.', '')}.pdf"
st.download_button(
                        label="💾 Speichern",
                        data=pdf_bytes,
                        file_name=filename,
                        mime="application/pdf",
                        key=f"download_{row['ID']}"
                    )
                else:
                    st.error("Fehler beim Laden des PDFs")
        
        # Link zum Spiel-Detail
        if st.button("👁️ Details", key=f"view_{row['ID']}"):
            st.switch_page("app.py")
            # Note: In Streamlit können wir nicht direkt zur Main-App mit Parametern wechseln
            # Alternative: Session State verwenden
            st.session_state.selected_game_id = row['ID']
st.divider()
Export aller Spiele als CSV
st.subheader("📊 Daten exportieren")
if st.button("📥 Alle Spiele als CSV exportieren"):
csv = df.to_csv(index=False).encode('utf-8')
st.download_button(
label="💾 CSV herunterladen",
data=csv,
file_name=f"wygorazzi_archiv_{datetime.now().strftime('%Y%m%d')}.csv",
mime="text/csv"
)
**4. Update dashboard/app.py für Navigation:**
Füge am Anfang hinzu:
````python
# Sidebar Navigation
st.sidebar.markdown("---")
st.sidebar.subheader("📑 Navigation")

if st.sidebar.button("📚 Zum Spielarchiv"):
    st.switch_page("pages/archive.py")
````

**5. Erweitere get_event_statistics in backend/app/crud/event.py:**
````python
async def get_event_statistics(db: Session, game_id: int) -> dict:
    """
    Berechnet vollständige Statistiken aus Events
    """
    events = await get_game_events(db, game_id, include_deleted=False)
    
    if not events:
        return _empty_statistics()
    
    # Initialisiere Statistiken
    stats = {
        'total_goals': 0,
        'total_goals_against': 0,
        'team_plus_minus': 0,
        'total_penalties': 0,
        'powerplay_plus': 0,
        'powerplay_minus': 0,
        'powerplay_percentage': 0.0,
        'boxplay_plus': 0,
        'boxplay_minus': 0,
        'boxplay_percentage': 0.0,
        'bully_won': 0,
        'bully_lost': 0,
        'bully_percentage': 0.0,
        'player_statistics': {},
        'line_statistics': {}
    }
    
    # Zähle Events
    for event in events:
        event_type = event.event_type
        player_id = event.player_id
        line_number = event.line_number
        
        # Team-Statistiken
        if event_type == 'goal':
            stats['total_goals'] += 1
        elif event_type == 'minus':
            stats['total_goals_against'] += 1
        elif event_type == 'penalty':
            stats['total_penalties'] += 1
        elif event_type == 'powerplay_plus':
            stats['powerplay_plus'] += 1
        elif event_type == 'powerplay_minus':
            stats['powerplay_minus'] += 1
        elif event_type == 'boxplay_plus':
            stats['boxplay_plus'] += 1
        elif event_type == 'boxplay_minus':
            stats['boxplay_minus'] += 1
        elif event_type == 'bully_won':
            stats['bully_won'] += 1
        elif event_type == 'bully_lost':
            stats['bully_lost'] += 1
        
        # Spieler-Statistiken
        if player_id:
            if player_id not in stats['player_statistics']:
                stats['player_statistics'][player_id] = {
                    'goals': 0,
                    'assists': 0,
                    'plus': 0,
                    'minus': 0,
                    'plus_minus': 0,
                    'penalties': 0,
                    'bully_won': 0,
                    'bully_lost': 0
                }
            
            player_stats = stats['player_statistics'][player_id]
            
            if event_type == 'goal':
                player_stats['goals'] += 1
            elif event_type == 'assist':
                player_stats['assists'] += 1
            elif event_type == 'plus':
                player_stats['plus'] += 1
                player_stats['plus_minus'] += 1
            elif event_type == 'minus':
                player_stats['minus'] += 1
                player_stats['plus_minus'] -= 1
            elif event_type == 'penalty':
                player_stats['penalties'] += 1
            elif event_type == 'bully_won':
                player_stats['bully_won'] += 1
            elif event_type == 'bully_lost':
                player_stats['bully_lost'] += 1
        
        # Linien-Statistiken
        if line_number and event_type in ['line_plus', 'line_minus']:
            if line_number not in stats['line_statistics']:
                stats['line_statistics'][line_number] = {
                    'plus': 0,
                    'minus': 0,
                    'plus_minus': 0
                }
            
            line_stats = stats['line_statistics'][line_number]
            
            if event_type == 'line_plus':
                line_stats['plus'] += 1
                line_stats['plus_minus'] += 1
            elif event_type == 'line_minus':
                line_stats['minus'] += 1
                line_stats['plus_minus'] -= 1
    
    # Berechne Prozentsätze
    pp_total = stats['powerplay_plus'] + stats['powerplay_minus']
    stats['powerplay_percentage'] = (stats['powerplay_plus'] / pp_total * 100) if pp_total > 0 else 0.0
    
    bp_total = stats['boxplay_plus'] + stats['boxplay_minus']
    stats['boxplay_percentage'] = (stats['boxplay_plus'] / bp_total * 100) if bp_total > 0 else 0.0
    
    bully_total = stats['bully_won'] + stats['bully_lost']
    stats['bully_percentage'] = (stats['bully_won'] / bully_total * 100) if bully_total > 0 else 0.0
    
    # Team Plus/Minus
    stats['team_plus_minus'] = sum(ps['plus_minus'] for ps in stats['player_statistics'].values())
    
    return stats

def _empty_statistics() -> dict:
    """Gibt leere Statistiken zurück"""
    return {
        'total_goals': 0,
        'total_goals_against': 0,
        'team_plus_minus': 0,
        'total_penalties': 0,
        'powerplay_percentage': 0.0,
        'boxplay_percentage': 0.0,
        'bully_percentage': 0.0,
        'player_statistics': {},
        'line_statistics': {}
    }
````

Das Dashboard hat nun vollständige PDF-Download-Funktionalität und ein Archiv.
---

### Prompt 25: Dashboard - Finale Integration und Testing

---
Führe alle Komponenten zusammen und erstelle Test-Guidelines.

**Kontext:**
Alle Hauptkomponenten sind implementiert. Jetzt finale Integration und Testing.

**Aufgabe:**

**1. Erstelle backend/app/main.py - Finale Version:**
````python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.database import create_tables
from app.api.routes import players, games, events, predictions, pdf
from app.websocket.manager import websocket_router

# Logging Setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup und Shutdown Events"""
    # Startup
    logger.info("Starting Unihockey Stats Backend...")
    create_tables()
    logger.info("Database tables created/verified")
    
    # Optional: Lade vortrainierte ML-Modelle
    try:
        from app.ml.predictor import predictor
        predictor._load_models()
        logger.info("ML models loaded")
    except Exception as e:
        logger.warning(f"Could not load ML models: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Unihockey Stats Backend...")

# Create FastAPI App
app = FastAPI(
    title="Unihockey Stats API",
    description="API für Live-Spielstatistiken",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In Produktion spezifischer!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(players.router, prefix="/api", tags=["players"])
app.include_router(games.router, prefix="/api", tags=["games"])
app.include_router(events.router, prefix="/api", tags=["events"])
app.include_router(predictions.router, prefix="/api", tags=["predictions"])
app.include_router(pdf.router, prefix="/api", tags=["pdf"])
app.include_router(websocket_router, prefix="/api", tags=["websocket"])

# Health Check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Unihockey Stats Backend",
        "version": "1.0.0"
    }

# Root
@app.get("/")
async def root():
    return {
        "message": "Unihockey Stats API",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
````

**2. Erstelle TESTING.md:**
````markdown
# Testing-Guide: Unihockey Stats System

## Voraussetzungen

### Backend
```bash
cd backend
pip install -r requirements.txt
python -m app.main
```
Backend läuft auf: http://localhost:8000

### Dashboard
```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```
Dashboard läuft auf: http://localhost:8501

### Android App
- Öffne Projekt in Android Studio
- Baue und starte auf Emulator oder Gerät
- Stelle sicher: Emulator nutzt 10.0.2.2 für localhost

## Test-Szenarien

### 1. Vollständiger Spielablauf (End-to-End)

#### Backend starten
1. Backend starten: `python -m app.main`
2. Swagger UI öffnen: http://localhost:8000/docs
3. GET /api/players → Sollte 12 Spieler zurückgeben

#### Android App - Spiel erstellen
1. App starten
2. "Neues Spiel erstellen" Screen sollte erscheinen
3. Gegnername eingeben: "HC Testteam"
4. Mindestens 5 Spieler auswählen und Linien zuordnen
5. "Spiel starten" → Navigation zu GamePlay Screen

#### Android App - Events erfassen
1. Timer starten
2. Warte 5 Sekunden
3. Erfasse Tor für Spieler (z.B. D.Geissbühler)
4. Erfasse Assist für anderen Spieler
5. Erfasse Plus für alle Spieler auf dem Feld (mindestens 3)
6. Erfasse Minus Event (Gegentor)
7. Erfasse Strafe
8. Erfasse Bully+ und Bully-
9. Teste Rückgängig-Button → Letztes Event sollte verschwinden

#### Timer-Phasen testen
1. Lasse Timer bis 20:00 laufen → Automatische Pause
2. Buttons sollten deaktiviert sein
3. Timer weiter → 30:00 → Zweite Halbzeit beginnt
4. Buttons wieder aktiv

#### Dashboard - Live-Updates
1. Dashboard öffnen: http://localhost:8501
2. Spiel in Dropdown auswählen
3. Auto-Refresh aktivieren
4. Grafiken sollten erscheinen mit erfassten Events
5. Liveticker sollte Events chronologisch zeigen
6. KI-Vorhersagen sollten sichtbar sein
7. Erfasse neues Event in App → Dashboard aktualisiert in 5 Sekunden

### 2. Offline-Funktionalität testen

1. App starten und Spiel erstellen
2. Flugmodus aktivieren / Internet deaktivieren
3. Events erfassen (mindestens 10)
4. Prüfe: Events werden in lokaler Datenbank gespeichert
5. Internet wieder aktivieren
6. Events sollten automatisch synchronisiert werden
7. Dashboard prüfen → Events sollten erscheinen

### 3. WebSocket-Verbindung testen

1. Backend und App laufen
2. Öffne zweites Dashboard in anderem Browser
3. Erfasse Event in App
4. Beide Dashboards sollten gleichzeitig aktualisieren
5. Connection Status Badge in App sollte "Live" zeigen

### 4. KI-Vorhersagen testen

1. Spiel mit mindestens 20 Events erstellen
2. Dashboard öffnen → KI-Vorhersagen Sektion
3. Prüfe:
   - Siegwahrscheinlichkeit angezeigt
   - Nächstes Tor Vorhersage
   - Powerplay/Boxplay Prozente
   - Linien-Performance

### 5. PDF-Generierung testen

1. Spiel zu Ende spielen (Timer > 50:00)
2. "Spiel beenden" in App drücken → Bestätigen
3. Dashboard → Status sollte "finished" sein
4. "PDF herunterladen" Button klicken
5. PDF öffnen und prüfen:
   - Titelseite korrekt
   - Spielergebnis vorhanden
   - Tore/Assists chronologisch
   - Top-Spieler aufgelistet
   - KI-Vorhersagen vs. Realität
   - Signatur am Ende

### 6. Spielarchiv testen

1. Mehrere Spiele abschließen (mindestens 3)
2. Dashboard → Navigation → "Zum Spielarchiv"
3. Prüfe:
   - Alle Spiele aufgelistet
   - Statistik-Übersicht (Siege, Niederlagen)
   - PDF-Download für jedes Spiel
   - CSV-Export funktioniert

## Fehlersuche

### Backend startet nicht
- Prüfe: PostgreSQL läuft
- Prüfe: DATABASE_URL in .env korrekt
- Prüfe: Alle Dependencies installiert

### App kann nicht zu Backend verbinden
- Prüfe: Backend läuft auf Port 8000
- Emulator: Verwende 10.0.2.2 statt localhost
- Physisches Gerät: Verwende Computer-IP im gleichen Netzwerk

### Dashboard zeigt keine Daten
- Prüfe: Backend erreichbar (curl http://localhost:8000/health)
- Prüfe: API_BASE_URL in dashboard/config.py
- Prüfe: Browser Console für Fehler

### WebSocket verbindet nicht
- Prüfe: Port 8000 nicht durch Firewall blockiert
- Prüfe: Browser unterstützt WebSockets
- Prüfe: Backend-Logs für WebSocket-Fehler

### PDF-Generierung schlägt fehl
- Prüfe: reportlab installiert
- Prüfe: Schreibrechte im models/ Verzeichnis
- Prüfe: Backend-Logs für Stack-Trace

## Performance-Tests

### Viele Events
1. Erstelle Spiel mit 100+ Events
2. Prüfe: Dashboard lädt in < 3 Sekunden
3. Prüfe: Grafiken rendern schnell
4. Prüfe: PDF-Generierung < 5 Sekunden

### Mehrere gleichzeitige Nutzer
1. Öffne 5 Dashboard-Tabs
2. Alle sollten synchron aktualisieren
3. Keine Verzögerungen oder Fehler

## Akzeptanzkriterien

✅ Statistiker kann Spiel erstellen und Events erfassen
✅ Timer funktioniert mit allen Phasen
✅ Offline-Modus speichert und synchronisiert Events
✅ Dashboard zeigt Live-Updates
✅ Alle Grafiken werden korrekt angezeigt
✅ Liveticker zeigt Events chronologisch
✅ KI-Vorhersagen werden generiert
✅ PDF kann heruntergeladen werden
✅ Archiv zeigt alle abgeschlossenen Spiele
✅ Rückgängig-Funktion funktioniert
✅ WebSocket-Verbindung ist stabil
````

**3. Erstelle DEPLOYMENT.md:**
````markdown
# Deployment-Guide

## Backend-Deployment

### Option 1: Docker
```bash
# Dockerfile erstellen
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Option 2: Cloud Platform (Heroku, Railway, etc.)
1. PostgreSQL-Datenbank erstellen
2. Environment-Variablen setzen
3. Backend deployen
4. URL notieren für App-Konfiguration

## Dashboard-Deployment

### Streamlit Cloud (Empfohlen)
1. Repository auf GitHub pushen
2. https://streamlit.io/cloud
3. "New app" → Repository auswählen
4. Environment-Variablen setzen:
   - API_BASE_URL=https://your-backend.com/api
5. Deploy

## Android App

### Google Play Store
1. Signing-Key erstellen
2. Release-Build erstellen
3. Play Console hochladen
4. Beta-Testing einrichten

### Alternatives: APK-Verteilung
1. Release-APK bauen
2. Über eigene Website verteilen
3. Benutzer müssen "Unbekannte Quellen" erlauben

## Environment-Variablen

### Backend (.env)
````
DATABASE_URL=postgresql://user:pass@host:5432/dbname
SECRET_KEY=your-secret-key
ENVIRONMENT=production
````

### Dashboard (.env)
````
API_BASE_URL=https://your-backend.com/api
WS_BASE_URL=wss://your-backend.com/api/ws
````

### Android App (local.properties)
````
api.base.url=https://your-backend.com/api
ws.base.url=wss://your-backend.com/api/ws
````
````

**4. Erstelle README.md (Projekt-Root):**
````markdown
# KI-gestützte Live-Datenerfassung für Unihockey

Projekt für Wygorazzi Unihockey - Live-Spielstatistiken mit KI-Vorhersagen

## Komponenten

1. **Android App** - Tablet-App für Statistiker zur Event-Erfassung
2. **Backend API** - FastAPI-Server für Datenverwaltung und ML
3. **Dashboard** - Streamlit-Dashboard für Zuschauer mit Live-Updates

## Quick Start

Siehe detaillierte Anleitungen in:
- [TESTING.md](TESTING.md) - Test-Szenarien und Fehlersuche
- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment auf Produktionsumgebung

## Features

- ✅ Live-Event-Erfassung (Tore, Assists, Plus/Minus, etc.)
- ✅ Offline-Modus mit automatischer Synchronisation
- ✅ Live-Dashboard mit Grafiken und Liveticker
- ✅ KI-Vorhersagen (Siegwahrscheinlichkeit, nächstes Tor, etc.)
- ✅ Automatische PDF-Spielzusammenfassungen
- ✅ Spielarchiv mit Historie
- ✅ WebSocket für Echtzeit-Updates

## Technologie-Stack

- **Android**: Kotlin, Jetpack Compose, Room, Retrofit
- **Backend**: Python, FastAPI, SQLAlchemy, PostgreSQL
- **Dashboard**: Streamlit, Plotly, Pandas
- **ML**: scikit-learn

## Lizenz

Proprietary - Wygorazzi Unihockey
````

Das Projekt ist nun vollständig integriert mit Testing- und Deployment-Guides.



## Implementierungs-Reihenfolge

### Phase 1: Backend (Prompts 1-7)
1. Projekt-Setup
2. Datenbank-Modelle
3. Pydantic Schemas
4. CRUD Operationen (Player, Game, Event)
5. WebSocket-Integration

### Phase 2: Android App (Prompts 8-13)
6. App-Projekt Setup
7. Room-Datenbank
8. Domain-Modelle & Repositories
9. GameSetup-Screen
10. GamePlay-Screen mit Timer
11. Event-Erfassung

### Phase 3: Synchronisation (Prompts 14-16)
12. Retrofit API-Client
13. Sync-Manager
14. WebSocket-Client

### Phase 4: Dashboard (Prompts 17-19)
15. Dashboard-Basis
16. Grafiken
17. Liveticker

### Phase 5: KI & PDF (Prompts 20-24)
18. Feature-Engineering
19. ML-Modell
20. Dashboard-Integration KI
21. PDF-Generator
22. PDF-Download & Archiv

### Phase 6: Integration & Testing (Prompt 25)
23. Finale Integration
24. Testing-Guidelines
25. Deployment-Anleitung

---

## Wichtige Hinweise

### Kritische Regeln
1. **Browser Storage:** NIEMALS localStorage/sessionStorage in Android-App verwenden - nur React State oder In-Memory
2. **Sequenzielle Implementierung:** Jeden Prompt nacheinander umsetzen
3. **Testing:** Nach jedem Prompt testen ob Code funktioniert
4. **Inkrementell:** Keine großen Sprünge, jeder Schritt baut auf vorherigen auf

### Best Practices
- Fehlerbehandlung in jedem API-Call
- Logging für Debugging
- Offline-First-Ansatz für Android-App
- Auto-Refresh im Dashboard (5 Sekunden)
- Validierung auf Client und Server

### Performance-Tipps
- Datenbankindizes auf Foreign Keys
- Pagination bei vielen Spielen
- WebSocket-Reconnect-Logic
- Caching für Spielerliste

---

## Erfolgs-Kriterien

✅ Statistiker kann Spiel erstellen und Events erfassen
✅ Timer funktioniert mit automatischen Phasen
✅ Offline-Modus speichert und synchronisiert
✅ Dashboard zeigt Live-Updates
✅ Alle Grafiken korrekt
✅ Liveticker chronologisch
✅ KI-Vorhersagen funktionieren
✅ PDF-Download verfügbar
✅ Archiv mit Historie
✅ Rückgängig-Funktion
✅ Stabile WebSocket-Verbindung

---

## Nächste Schritte

1. Backend starten mit Prompt 1
2. Sequenziell durch alle Prompts arbeiten
3. Nach jedem Prompt testen
4. Bei Problemen: TESTING.md konsultieren
5. Am Ende: Vollständiger End-to-End-Test

---

## Support-Dokumente

Nach Abschluss aller Prompts erstellen:
- `TESTING.md` - Test-Szenarien
- `DEPLOYMENT.md` - Produktions-Deployment
- `README.md` - Projekt-Übersicht
- `API_DOCS.md` - API-Dokumentation

---

**Projekt:** KIP Raphael Schüpbach - Wygorazzi Unihockey
**Version:** 1.0
**Erstellt:** 2025-01-18
