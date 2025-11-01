# Unihockey Stats System (.NET 8)

Ein vollständiges System zur Erfassung und Analyse von Unihockey-Spieldaten mit .NET 8, Clean Architecture, MAUI (Windows/Surface) und Blazor Server Dashboard.

## Architektur

Das Projekt folgt Clean Architecture mit folgenden Schichten:

- **Domain**: Entities, Enums, Domain-Logik
- **Application**: Use Cases, Interfaces, DTOs
- **Infrastructure**: EF Core, Repositories, ML.NET, PDF-Generator
- **WebApi**: REST API Endpoints
- **BlazorServer**: Web Dashboard
- **MauiApp**: Windows/Surface App mit Offline-Funktionalität

## Technologie-Stack

- .NET 8, C#
- ASP.NET Core Web API
- Blazor Server
- .NET MAUI (Windows)
- SQL Server (Server)
- SQLite (MAUI Offline-Cache)
- EF Core 8
- AutoMapper
- ML.NET
- QuestPDF
- Serilog

## Voraussetzungen

- .NET 8 SDK
- Visual Studio 2022 (oder VS Code)
- SQL Server (lokal oder Express)
- Windows 10/11 (für MAUI)

## Setup

### 1. Datenbank einrichten

```sql
-- SQL Server Datenbank erstellen
CREATE DATABASE UnihockeyStats;
```

Connection String in `src/WebApi/appsettings.Development.json` anpassen:

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=localhost;Database=UnihockeyStats;Trusted_Connection=True;TrustServerCertificate=True;"
  }
}
```

### 2. Projekte starten

**Backend (WebApi):**
```bash
cd dotnet/src/WebApi
dotnet run
```
Läuft auf: `https://localhost:7001`

**Dashboard (BlazorServer):**
```bash
cd dotnet/src/BlazorServer
dotnet run
```
Läuft auf: `https://localhost:7002`

**MAUI App:**
```bash
cd dotnet/src/MauiApp
dotnet build
# In Visual Studio: F5 zum Starten
```

### 3. Migrationen (optional)

Bei Bedarf EF Core Migrationen erstellen:

```bash
cd dotnet/src/Infrastructure
dotnet ef migrations add InitialCreate --startup-project ../WebApi
dotnet ef database update --startup-project ../WebApi
```

## Features

### Backend API

- REST API unter `/api/v1`
- Server-authoritative Timer-Logik
- Delta-Synchronisation mit `since`-Parametern
- Automatische PDF-Generierung bei Spielende

### Dashboard (Blazor Server)

- **Liveticker**: Live-Anzeige des laufenden Spiels mit Events
- **Statistik**: Umfassende Statistiken für alle Spiele oder einzelnes Spiel
- **Spielzusammenfassung**: Liste abgeschlossener Spiele mit PDF-Download
- Polling alle 2 Sekunden für Live-Updates
- KI-Vorhersagen für Spielausgang

### MAUI App (Windows/Surface)

- Offline-fähige Datenerfassung
- SQLite-Cache mit automatischer Synchronisation
- Last-Write-Wins Konfliktlösung
- Sync alle 2 Sekunden bei Online-Verbindung
- Outbox-Pattern für zuverlässige Synchronisation

### ML.NET Integration

- Spielergebnis-Vorhersage-Modell
- Training auf historischen Spieldaten
- Feature Engineering: Tore pro Periode, Schüsse, Strafen, etc.
- Integration im Dashboard-Liveticker

### PDF-Generierung

- Automatische Erstellung bei Spielende
- QuestPDF-basiert
- Enthält: Spielzusammenfassung, Statistiken, Events-Timeline
- Download via Dashboard

## Projektstruktur

```
dotnet/
├── src/
│   ├── Core/
│   │   ├── Domain/              # Entities, Enums
│   │   └── Application/         # Use Cases, DTOs, Services
│   ├── Infrastructure/          # EF Core, Repositories, ML, PDF
│   ├── WebApi/                  # REST API Endpoints
│   ├── BlazorServer/            # Dashboard
│   └── MauiApp/                 # Windows App
└── tests/                       # Unit & Integration Tests
```

## API-Endpunkte

### Players
- `GET /api/v1/players` - Alle Spieler
- `POST /api/v1/players` - Neuen Spieler erstellen
- `PUT /api/v1/players/{id}` - Spieler aktualisieren
- `DELETE /api/v1/players/{id}` - Spieler löschen

### Games
- `GET /api/v1/games` - Alle Spiele
- `GET /api/v1/games/live` - Laufendes Spiel
- `POST /api/v1/games` - Neues Spiel erstellen
- `POST /api/v1/games/{id}/start` - Spiel starten
- `POST /api/v1/games/{id}/end` - Spiel beenden (triggert PDF)
- `GET /api/v1/games/{id}/report` - PDF herunterladen

### Events
- `GET /api/v1/events/game/{gameId}` - Events eines Spiels
- `POST /api/v1/events` - Event hinzufügen
- `DELETE /api/v1/events/{id}` - Event löschen (Undo)

### Sync
- `GET /api/v1/sync/players?since=...` - Delta-Sync Spieler
- `GET /api/v1/sync/games?since=...` - Delta-Sync Spiele
- `GET /api/v1/sync/events?gameId=...&since=...` - Delta-Sync Events

### Predictions
- `GET /api/v1/predictions/game/{gameId}` - KI-Vorhersage für Spiel

### Statistics
- `GET /api/v1/statistics/summary?gameId=...` - Statistiken (alle oder ein Spiel)

## Entwicklung

### Tests ausführen

```bash
cd dotnet/tests
dotnet test
```

### Logging

Serilog ist für alle Projekte konfiguriert:
- Console-Output
- Datei-Logs in `logs/` Verzeichnis

## Deployment

Für lokale Entwicklung sind alle Projekte konfiguriert. Für Production:

1. WebApi: IIS oder Container
2. BlazorServer: IIS oder Container
3. MAUI: MSIX-Package erstellen für Windows Store-Verteilung

## Nächste Schritte

- [ ] Multi-User-Unterstützung
- [ ] Authentifizierung (Microsoft Entra ID)
- [ ] Erweiterte ML-Features
- [ ] Mobile App (iOS/Android)
- [ ] Cloud-Deployment (Azure)

## Lizenz

Intern/Privat
