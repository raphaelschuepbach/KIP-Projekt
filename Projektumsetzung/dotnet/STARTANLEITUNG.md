# 🚀 Projekt-Start Anleitung

## 📍 Projektstruktur

```
KIP-Projekt/
└── Projektumsetzung/
    └── dotnet/                    ← HIER IST IHR .NET PROJEKT
        ├── src/
        │   ├── Core/              (Domain + Application)
        │   ├── Infrastructure/    (EF Core, Repositories, ML, PDF)
        │   ├── WebApi/            ← BACKEND API (startet zuerst)
        │   ├── BlazorServer/      ← DASHBOARD (startet als zweites)
        │   └── MauiApp/           ← WINDOWS APP (Visual Studio)
        ├── tests/                 (Unit + Integration Tests)
        ├── README.md              ← Vollständige Dokumentation
        ├── IMPLEMENTIERUNG.md     ← Implementierungs-Übersicht
        └── quick-start.bat        ← Schnellstart-Skript
```

## 🎯 Schritt-für-Schritt: Projekt starten

### Schritt 1: Voraussetzungen prüfen

**Benötigt:**
- ✅ .NET 8 SDK (prüfen mit `dotnet --version`)
- ✅ Visual Studio 2022 (für MAUI App)
- ✅ SQL Server (Express oder Developer Edition)

**Prüfen:**
```powershell
dotnet --version
# Sollte 8.0.x oder höher zeigen
```

### Schritt 2: Datenbank einrichten

**SQL Server Management Studio (SSMS) öffnen oder SQL Server Management Tools:**

```sql
-- Datenbank erstellen
CREATE DATABASE UnihockeyStats;
```

**ODER über Command Line:**
```powershell
sqlcmd -S localhost -E -Q "CREATE DATABASE UnihockeyStats"
```

### Schritt 3: Connection String konfigurieren

**Datei öffnen:**
```
dotnet/src/WebApi/appsettings.Development.json
```

**Connection String anpassen:**
```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=localhost;Database=UnihockeyStats;Trusted_Connection=True;TrustServerCertificate=True;"
  }
}
```

**Hinweis:** Falls Sie einen anderen Server/Namen verwenden, anpassen!

### Schritt 4: NuGet Packages herunterladen

```powershell
cd dotnet
dotnet restore
```

### Schritt 5: Projekt kompilieren

```powershell
dotnet build
```

### Schritt 6: Datenbank erstellen (optional - automatisch beim Start)

Die Datenbank wird beim ersten Start automatisch erstellt durch `EnsureCreated()`.

**ODER manuell Migrationen (falls gewünscht):**
```powershell
# Installieren Sie zuerst EF Tools:
dotnet tool install --global dotnet-ef

# Migration erstellen:
cd src/Infrastructure
dotnet ef migrations add InitialCreate --startup-project ../WebApi

# Datenbank erstellen:
dotnet ef database update --startup-project ../WebApi
```

### Schritt 7: Backend API starten

**Terminal 1:**
```powershell
cd dotnet/src/WebApi
dotnet run
```

**Sollte laufen auf:**
- HTTPS: `https://localhost:7001`
- HTTP: `http://localhost:5001`

**Testen:** Öffnen Sie `https://localhost:7001/swagger` im Browser

### Schritt 8: Blazor Dashboard starten

**Terminal 2:**
```powershell
cd dotnet/src/BlazorServer
dotnet run
```

**Sollte laufen auf:**
- `https://localhost:7002` oder `http://localhost:5002`

**Öffnen im Browser:** Die URL wird in der Konsole angezeigt

### Schritt 9: MAUI App starten

**Visual Studio 2022 öffnen:**
1. Projekt öffnen: `dotnet/UnihockeyStats.sln`
2. Rechtsklick auf `MauiApp` Projekt → "Set as Startup Project"
3. F5 drücken oder "Start Debugging"

**Erstmalig:**
- MAUI-Workload wird installiert (kann etwas dauern)
- App wird auf Ihrem Windows-Rechner gestartet

## 📋 Quick Start (Ein Befehl)

```powershell
cd dotnet
.\quick-start.bat
```

## ✅ Was funktioniert bereits?

- ✅ Alle Projekte kompilieren
- ✅ Backend API läuft
- ✅ Dashboard läuft
- ✅ MAUI App startet
- ✅ Datenbank wird automatisch erstellt
- ✅ Alle API Endpoints sind verfügbar

## ⚠️ Noch zu erledigende Aufgaben

### 🔴 WICHTIG - Müssen Sie noch machen:

1. **SQL Server Connection String anpassen**
   - `src/WebApi/appsettings.Development.json`
   - Falls nicht lokal: Server-Name/Port anpassen

2. **Testdaten erstellen (optional für Testing)**
   - Spieler anlegen in MAUI App oder über API
   - Erste Spiele testen

3. **ML.NET Modell trainieren (später)**
   - Benötigt: Mindestens 10 abgeschlossene Spiele
   - Endpoint: `POST /api/v1/predictions/train`

### 🟡 Optional - Für später:

4. **Migrationen einrichten** (falls Sie Production-Nutzung planen)
5. **Produktions-Konfiguration** (Connection Strings für Production)
6. **SSL-Zertifikate** (für HTTPS in Production)
7. **User-Authentifizierung** (falls Multi-User geplant)

## 🐛 Troubleshooting

### Backend startet nicht?
```powershell
# Prüfen Sie die Connection String
# Prüfen Sie ob SQL Server läuft:
Get-Service MSSQLSERVER
```

### Dashboard kann nicht zu Backend verbinden?
```powershell
# Prüfen Sie die BaseUrl in:
src/BlazorServer/Program.cs
# Sollte auf https://localhost:7001/api/v1/ zeigen
```

### MAUI App kompiliert nicht?
- Visual Studio 2022 Version 17.8+ benötigt
- MAUI-Workload installieren: `dotnet workload install maui`

### Datenbank-Fehler?
- Prüfen Sie SQL Server ist gestartet
- Prüfen Sie Windows Authentication funktioniert
- Prüfen Sie Connection String (TrustServerCertificate=true für Dev)

## 📖 Weitere Dokumentation

- **README.md** - Vollständige Projekt-Dokumentation
- **IMPLEMENTIERUNG.md** - Implementierungs-Details
- **API Dokumentation** - Unter `/swagger` im laufenden Backend

## 🎉 Fertig!

Nach diesen Schritten sollten alle drei Komponenten laufen:
1. ✅ Backend API (Terminal 1)
2. ✅ Dashboard (Terminal 2 / Browser)
3. ✅ MAUI App (Visual Studio)

**Viel Erfolg! 🚀**
