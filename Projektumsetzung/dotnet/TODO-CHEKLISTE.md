# ✅ To-Do Checkliste: Was Sie noch machen müssen

## 🔴 KRITISCH - Vor dem ersten Start

### 1. SQL Server einrichten
- [ ] SQL Server installiert (Express/Developer Edition)
- [ ] SQL Server läuft (Service gestartet)
- [ ] Datenbank `UnihockeyStats` erstellt
  ```sql
  CREATE DATABASE UnihockeyStats;
  ```

### 2. Connection String konfigurieren
- [ ] Datei öffnen: `dotnet/src/WebApi/appsettings.Development.json`
- [ ] Connection String anpassen:
  - Server-Name (falls nicht `localhost`)
  - Datenbank-Name (`UnihockeyStats`)
  - Authentication (Windows/SQL Server Auth)
- [ ] Falls SQL Server Auth: Username/Password eintragen

### 3. Base-URL für Dashboard konfigurieren
- [ ] Datei öffnen: `dotnet/src/BlazorServer/Program.cs`
- [ ] BaseAddress prüfen (sollte `https://localhost:7001/api/v1/` sein)
- [ ] Falls Backend auf anderem Port: Anpassen

## 🟡 WICHTIG - Nach dem ersten Start

### 4. Testdaten erstellen
- [ ] Erste Spieler anlegen (via MAUI App oder API)
- [ ] Erstes Test-Spiel erstellen
- [ ] Events während des Spiels erfassen
- [ ] Spiel beenden und PDF prüfen

### 5. System testen
- [ ] Backend API testen (`/swagger`)
- [ ] Dashboard öffnen und prüfen
- [ ] MAUI App starten und Navigation testen
- [ ] Offline-Funktionalität testen (WLAN aus)
- [ ] Sync testen (WLAN wieder ein)

## 🟢 OPTIONAL - Für später

### 6. ML.NET Modell trainieren
- [ ] Mindestens 10 Spiele beendet haben
- [ ] Modell trainieren: `POST /api/v1/predictions/train`
- [ ] Vorhersagen im Dashboard testen

### 7. Produktions-Vorbereitung (später)
- [ ] Production Connection Strings
- [ ] SSL-Zertifikate für HTTPS
- [ ] Logging-Konfiguration für Production
- [ ] Error-Handling verbessern

### 8. Erweiterte Features (später)
- [ ] User-Authentifizierung (falls Multi-User)
- [ ] Rollenverwaltung
- [ ] Export-Funktionen erweitern
- [ ] Performance-Optimierungen

## 📝 Entwicklungs-Tasks (nach Bedarf)

### Code-Verbesserungen (optional)
- [ ] Unit-Tests erweitern
- [ ] Integration-Tests ausbauen
- [ ] Code-Dokumentation ergänzen
- [ ] UI/UX verbessern

### Deployment-Vorbereitung (später)
- [ ] Docker-Container erstellen (optional)
- [ ] Azure/AWS Deployment vorbereiten
- [ ] CI/CD Pipeline einrichten (optional)

## ✅ Bereits erledigt (nicht mehr nötig!)

- ✅ Alle Projekte erstellt
- ✅ Domain-Modelle implementiert
- ✅ EF Core konfiguriert
- ✅ Use Cases implementiert
- ✅ WebApi Endpoints erstellt
- ✅ Blazor Dashboard implementiert
- ✅ MAUI App implementiert
- ✅ Offline-Sync implementiert
- ✅ ML.NET Pipeline erstellt
- ✅ PDF-Generator implementiert
- ✅ Tests erstellt

## 🚀 Nächste Schritte (Reihenfolge)

1. **JETZT**: SQL Server einrichten + Connection String
2. **DANN**: Backend starten und testen
3. **DANN**: Dashboard starten
4. **DANN**: MAUI App starten
5. **SPÄTER**: Testdaten erstellen und System testen

## 📞 Bei Problemen

- **README.md** lesen für Details
- **STARTANLEITUNG.md** für Schritt-für-Schritt
- **IMPLEMENTIERUNG.md** für technische Details
- **Swagger UI** für API-Dokumentation (`/swagger`)

---

**Viel Erfolg beim Start! 🎉**
