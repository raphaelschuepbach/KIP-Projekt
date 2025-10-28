# Unihockey Stats - KI-gestützte Live-Datenerfassung

Ein vollständiges System für die Live-Erfassung von Unihockey-Statistiken mit KI-Vorhersagen und Dashboard.

## Projekt-Übersicht

**Ziel:** Native Android-App für Live-Spielstatistiken gekoppelt mit Streamlit-Dashboard für Liveticker, Grafiken, KI-Vorhersagen und PDF-Berichte.

**Hauptkomponenten:**
1. **Android-App (Tablet)** - Datenerfassung während des Spiels
2. **Python Backend (FastAPI)** - API & Datenverwaltung
3. **Streamlit Dashboard** - Visualisierung & Liveticker
4. **KI-Modul** - Vorhersagen
5. **PDF-Generator** - Spielzusammenfassungen

## Architektur

### Backend (FastAPI)
- **Framework:** FastAPI mit SQLAlchemy
- **Datenbank:** PostgreSQL (Produktion), SQLite (Development)
- **Features:** REST API, WebSocket für Live-Updates
- **Endpoints:** Players, Games, Events, Statistics

### Android App
- **Sprache:** Kotlin mit Jetpack Compose
- **Architektur:** MVVM mit Repository Pattern
- **Datenbank:** Room (SQLite) für Offline-Speicherung
- **Features:** Live-Datenerfassung, Offline-Sync, WebSocket-Updates

### Dashboard (Streamlit)
- **Framework:** Streamlit
- **Features:** Liveticker, Grafiken, KI-Vorhersagen, PDF-Export

## Setup

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
# PostgreSQL Datenbank einrichten und .env konfigurieren
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Android Setup
```bash
cd android
# Android Studio öffnen und Projekt importieren
# Gradle Sync durchführen
# App auf Tablet/Emulator installieren
```

## API Endpoints

### Players
- `GET /api/players` - Alle Spieler
- `GET /api/players/{id}` - Einzelner Spieler
- `POST /api/players` - Neuen Spieler erstellen
- `DELETE /api/players/{id}` - Spieler löschen

### Games
- `POST /api/games` - Neues Spiel erstellen
- `GET /api/games` - Alle Spiele
- `GET /api/games/{id}` - Spiel mit Details
- `PATCH /api/games/{id}/status` - Status ändern
- `GET /api/games/{id}/players` - Spieler des Spiels

### Events
- `POST /api/events` - Neues Event erstellen
- `GET /api/games/{id}/events` - Events eines Spiels
- `POST /api/games/{id}/events/undo` - Letztes Event rückgängig
- `GET /api/games/{id}/statistics` - Statistiken

### WebSocket
- `WS /ws/games/{id}` - Live-Updates für ein Spiel

## Event-Typen

- **Tore & Assists:** `goal`, `assist`
- **Plus/Minus:** `plus`, `minus`
- **Strafen:** `penalty`
- **Bully:** `bully_won`, `bully_lost`
- **Powerplay/Boxplay:** `powerplay_plus`, `powerplay_minus`, `boxplay_plus`, `boxplay_minus`
- **Linien:** `line_plus`, `line_minus`

## Entwicklung

Das Projekt folgt der Implementierungsanleitung in `blueprint/unihockey_implementation_plan.md` mit 25 sequenziellen Prompts.

### Aktueller Status
- ✅ Backend Grundstruktur (Prompts 1-7)
- ✅ Android App Setup (Prompt 8)
- 🔄 Room-Datenbank (Prompt 9)
- ⏳ Domain-Modelle (Prompt 10)
- ⏳ Weitere Prompts...

## Lizenz

Projekt für Raphael Schüpbach - KIP Modul