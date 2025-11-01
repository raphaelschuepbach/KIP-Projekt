# 📊 SSMS Einrichtung - Schritt für Schritt

## Schritt 1: SSMS öffnen

1. Öffnen Sie **SQL Server Management Studio** (SSMS)
2. Sie sehen den "Connect to Server" Dialog

## Schritt 2: Mit SQL Server verbinden

### Option A: Windows Authentication (Empfohlen)
- **Server name**: `localhost` oder `(local)` oder `localhost\SQLEXPRESS`
  - Falls SQL Server Express: `localhost\SQLEXPRESS`
  - Falls Full SQL Server: `localhost`
- **Authentication**: `Windows Authentication`
- Klicken Sie auf **Connect**

### Option B: Falls nicht funktioniert - SQL Server Express installieren
Falls keine Verbindung funktioniert, müssen Sie SQL Server Express installieren:
- Download: https://www.microsoft.com/sql-server/sql-server-downloads
- Wählen Sie "Express" (kostenlos)
- Installation dauert ~10 Minuten

## Schritt 3: Datenbank erstellen

Nach erfolgreicher Verbindung:

1. **Rechtsklick** auf "Databases" im Object Explorer (links)
2. Klicken Sie auf **"New Database..."**
3. Im Dialog:
   - **Database name**: `UnihockeyStats`
   - Klicken Sie auf **OK**

**ODER per SQL-Befehl:**
1. Klicken Sie auf **"New Query"** (oben in der Toolbar)
2. Tippen Sie ein:
```sql
CREATE DATABASE UnihockeyStats;
```
3. Klicken Sie auf **Execute** (oder F5)

## Schritt 4: Verbindung testen

1. Im Object Explorer sollten Sie jetzt "UnihockeyStats" unter "Databases" sehen
2. ✅ Datenbank ist bereit!

## Schritt 5: Connection String prüfen/anpassen

Jetzt müssen Sie die Connection String in Ihrem Projekt anpassen:

**Datei öffnen:**
```
KIP-Projekt\Projektumsetzung\dotnet\src\WebApi\appsettings.Development.json
```

**Falls SQL Server Express:**
```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=localhost\\SQLEXPRESS;Database=UnihockeyStats;Trusted_Connection=True;TrustServerCertificate=True;"
  }
}
```

**Falls Full SQL Server:**
```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Server=localhost;Database=UnihockeyStats;Trusted_Connection=True;TrustServerCertificate=True;"
  }
}
```

## ⚠️ WICHTIG: .NET SDK fehlt noch!

Aus Ihrer Terminal-Ausgabe sehe ich, dass **.NET SDK noch nicht installiert ist**.

### .NET 8 SDK installieren:

1. **Download**: https://dotnet.microsoft.com/download/dotnet/8.0
2. Wählen Sie **".NET 8 SDK"** (nicht Runtime!)
3. **Windows x64 Installer** herunterladen
4. Installer ausführen
5. Installation dauert ~5 Minuten

### Nach Installation prüfen:
Öffnen Sie ein **NEUES** PowerShell/Terminal-Fenster (wichtig - altes schließen!):
```powershell
dotnet --version
```
Sollte `8.0.xxx` oder höher anzeigen.

## 📋 Nächste Schritte nach SSMS + .NET Setup

1. ✅ SSMS Setup → **FERTIG** (Sie sind hier)
2. ⏳ .NET SDK installieren → **Als nächstes**
3. ⏳ Connection String anpassen
4. ⏳ Projekte starten

## 🆘 Hilfe bei Problemen

### "Cannot connect to server" in SSMS?
- Prüfen Sie ob SQL Server läuft:
  - Windows-Taste → "Services" → "SQL Server (MSSQLSERVER)" → sollte "Running" sein
- Oder installieren Sie SQL Server Express (siehe oben)

### SQL Server Name nicht gefunden?
- Try: `(local)`
- Oder: `localhost\SQLEXPRESS` (für Express)
- Oder: Öffnen Sie SQL Server Configuration Manager → schauen Sie nach Instance Name

### Welcher Server Name?
- Oeffnen Sie "SQL Server Configuration Manager"
- Unter "SQL Server Services" sehen Sie den exakten Service-Namen
- Oder: "SQL Server Browser" → Properties → zeigt Instance Name

---
**Fragen? Weiter geht's mit .NET SDK Installation!** 🚀
