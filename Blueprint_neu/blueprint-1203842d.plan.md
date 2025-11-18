<!-- 1203842d-b610-465b-bb00-e5268e91d39d 1c8ef847-6df3-4c7a-9170-562f80cdc4ae -->
# Unihockey Blueprint (.NET 8, Clean Architecture, MAUI + Blazor)

## Ausgangslage und Ziele

- Ersetzt Android + Streamlit durch .NET MAUI (Windows/Surface) und Blazor Server.
- Backend-Migration zu ASP.NET Core (.NET 8) mit Clean Architecture und SQL Server.
- Realtime via Polling (2s) für Dashboard und MAUI; server‑authoritative Timer.
- Offline-Fähigkeit in MAUI mittels SQLite-Cache und Last-Write-Wins (LWW) Sync.
- ML.NET v1: Spielergebnis-Vorhersage; PDF via QuestPDF bei Spielende.
- Lokales Developer-Setup; kein Auth zunächst, später erweiterbar.

## Technologie-Stack

- .NET 8, C#, Visual Studio 2022
- ASP.NET Core (Web API), Blazor Server, .NET MAUI (Windows)
- SQL Server (Server), SQLite (MAUI Offline)
- EF Core 8, AutoMapper, FluentValidation, Serilog
- ML.NET, QuestPDF

## Repository-Struktur (neu)

```
Projektumsetzung/dotnet/
  src/
    Core/
      Domain/
      Application/
    Infrastructure/
    WebApi/
    BlazorServer/
    MauiApp/
  tests/
```

## Clean Architecture Layering

- Domain: Entities, Enums, ggf. Domain-Events
- Application: UseCases (Interactors), Ports/Interfaces, DTOs
- Infrastructure: EF Core DbContext/Repos, ML, PDF, Zeitquelle
- WebApi: HTTP-Endpunkte, Mapping, Validation
- BlazorServer: UI, Pages, Services, Polling
- MauiApp: MVVM, Pages, Services, SQLite, Sync

## Datenmodell (1:1 übernommen)

- Player(Id, FirstName, LastName, Number, Position)
- Game(Id, Date, Opponent, Home, Status, Period, StartTimeUtc?, EndTimeUtc?, UpdatedAtUtc)
- Event(Id, GameId, PlayerId?, Type, Period, TimestampUtc, MetaJson, UpdatedAtUtc)
- GamePlayer(GameId, PlayerId, IsStarting, UpdatedAtUtc)
- Enums: EventType, GameStatus, Period

## Datenbanken

- Server: SQL Server (EF Core Code-First, Migrations).
- Client (MAUI): SQLite Spiegel-Schema + Felder `UpdatedAtUtc`, `IsDeleted`, `SyncStatus`, `ClientUpdatedAtUtc`.

## API-Design (v1)

Base: `/api/v1`

- Players
  - GET `/players`
  - POST `/players`
  - PUT `/players/{id}`
  - DELETE `/players/{id}` (soft delete → `IsDeleted`)
- Games
  - POST `/games` (inkl. Roster)
  - GET `/games/live` (max. 1 laufendes Spiel oder 204)
  - GET `/games/{id}`
  - POST `/games/{id}/start`
  - POST `/games/{id}/period/start`
  - POST `/games/{id}/period/stop`
  - POST `/games/{id}/end` (triggert PDF-Job)
- Events
  - GET `/games/{id}/events?since=2025-01-01T00:00:00Z`
  - POST `/games/{id}/events`
  - DELETE `/events/{id}` (undo)
- Delta/Sync
  - GET `/sync/players?since=...`
  - GET `/sync/games?since=...`
  - GET `/sync/events?gameId=...&since=...`
- Stats
  - GET `/stats/summary?gameId=` (leer = alle Spiele)
- PDF
  - GET `/games/{id}/report`

Antwort-DTOs führen `UpdatedAtUtc` immer mit.

## Timer-Logik (server‑authoritative)

- Server speichert Start/Stop-Zeitpunkte je Periode; aktuelle Spielzeit wird aus Serverzeit berechnet.
- Clients zeigen berechnete Serverzeit an; kein lokales Fortlaufen maßgeblich für State.

## Polling & Realtime

- Intervall: 2s (MAUI und Dashboard)
- Delta-Endpunkte mit `since` zur Bandbreitenreduktion
- ETag/If-Modified-Since optional (später), zunächst einfache Timestamps

## MAUI Offline & Sync (LWW)

- Outbox-Queue: lokal erzeugte Änderungen (Events, Game lifecycle) werden gepuffert.
- Push (bei Online): Sende Änderungen mit `ClientUpdatedAtUtc`; Server setzt authoritative `UpdatedAtUtc` und löst Konflikte via LWW.
- Pull (2s): Delta-GETs ziehen neue/aktualisierte Datensätze; `IsDeleted` respektieren.
- Konfliktfälle (Beispiel Event-Edit/Delete): Server entscheidet per LWW; Client übernimmt Merge-Antwort.

## ML.NET: Spielergebnis-Vorhersage v1

- Features (v1 minimal): Tore pro Drittel, Heim/Auswärts, Form (letzte N Spiele), Gesamt-Schüsse, Strafen.
- Pipeline: Data prep → Train/Test → Binary Classification (z.B. SdcaLogisticRegression) → `model.zip`.
- Serving: `IPredictionService` in Infrastructure; WebApi-Endpoint nutzt es, Dashboard blendet Prognose unter Liveticker ein.

## PDF (QuestPDF)

- Auslöser: `POST /games/{id}/end` → Background-Job
- Inhalt: Spielzusammenfassung, definierte Statistiken, Events-Timeline
- Storage: `reports/{gameId}.pdf` lokal; Download via GET.

## Dashboard (Blazor Server)

- Seiten
  - Liveticker: zeigt nur laufendes Spiel; darunter KI-Prognose.
  - Statistik: Auswahl „alle Spiele“ oder spezifisches Spiel; zeigt definierte Statistiken.
  - Spielzusammenfassung: Liste abgeschlossener Spiele mit PDF-Links.
- Implementierung: `PeriodicTimer` (2s) + `ApiClient`; StateHasChanged auf Delta.

## MAUI App (MVVM)

- Pages: `GameSetupPage`, `GamePlayPage`, `SettingsPage` (Server-URL), `Components: SyncStatusBar`.
- Services: `ApiClient`, `SyncService` (2s Pull + Outbox Push), `LocalDbService`.
- Daten: SQLite Tabellen spiegeln Server-Entities + Sync-Felder; Migrations light.

## Statistiken (gemäß Projektplan)

- Global: Spiele gesamt, Siege/Niederlagen, Tore, Top-Spieler (Tore/Assists), Strafen.
- Pro Spiel: Tore/Assists pro Drittel, Schüsse, Faceoffs (falls vorhanden), Timeline.

## Logging & Config

- Serilog Console + File (lokal). `appsettings.Development.json` mit ConnectionStrings.
- SQL Server Dev Connection: `Server=localhost;Database=Unihockey;Trusted_Connection=True;TrustServerCertificate=True;`

## Testing-Strategie

- xUnit Unit-Tests (Domain, UseCases, ML Feature Engineering)
- Integrationstests: WebApi + EF Core (Testcontainer SQL Server)
- BUnit: Blazor-Komponenten (Smoke)
- Manuelle MAUI-Tests

## Phasenplan (Implementierungsreihenfolge)

1. Lösungsskelett und Projekte anlegen, Referenzen, Basis-Konfiguration
2. Domain-Modelle + Application UseCases
3. Infrastructure: EF Core + SQL Server + Repositories
4. WebApi: Endpoints/DTOs/Validation, Timer-Logik
5. BlazorServer: 3 Seiten, Polling, Anzeige
6. MAUI: MVVM, Offline-Cache, Sync (2s)
7. ML.NET: Training + Serving, Anzeige im Dashboard
8. PDF: Generator, Trigger bei Spielende, Downloadseite
9. Tests: Unit, Integration,

### To-dos

- [ ] Erzeuge .NET 8 Solution mit 5 Projekten (Core, Application, Infrastructure, WebApi, BlazorServer, MauiApp)
- [ ] Implementiere Domain-Entities und Enums 1:1 aus altem Schema
- [ ] Richte EF Core für SQL Server ein, Migrations und DbContext
- [ ] Implementiere Kern-UseCases (CreateGame, AddEvent, EndGame, GetStats)
- [ ] Erstelle WebApi Endpoints inkl. DTOs, Mapping, Validation
- [ ] Implementiere Blazor-Seiten Liveticker, Statistik, Zusammenfassung (Polling 2s)
- [ ] Implementiere MAUI MVVM Pages, Offline-Cache, Sync (2s), Outbox
- [ ] Baue ML.NET Pipeline, trainiere Outcome-Modell, integriere Predictor
- [ ] Implementiere PDF-Generator und Trigger bei Spielende, Download
- [ ] Schreibe Unit- und Integrationstests inkl. BUnit Smoke Tests