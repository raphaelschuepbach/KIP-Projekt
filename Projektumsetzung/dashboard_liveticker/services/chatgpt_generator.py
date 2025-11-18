"""
ChatGPT-Integration für variierende Spielzusammenfassungen
"""
import os
from typing import Dict, List, Optional
import json

# Lade .env Datei falls vorhanden
try:
    from dotenv import load_dotenv
    from pathlib import Path
    # Lade .env aus dem dashboard_liveticker Verzeichnis
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(env_path)
except ImportError:
    pass
except Exception as e:
    print(f"WARNUNG: Fehler beim Laden der .env Datei: {e}")

# Optionale OpenAI-Integration
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("WARNUNG: OpenAI-Bibliothek nicht installiert. Installiere mit: pip install openai")


class ChatGPTGenerator:
    """Generiert variierende Spielzusammenfassungen mit ChatGPT"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        self.enabled = OPENAI_AVAILABLE and self.api_key is not None
        
        if OPENAI_AVAILABLE and self.api_key:
            # Neue OpenAI API (v1.0+)
            self.client = openai.OpenAI(api_key=self.api_key)
            print("✅ ChatGPT-Integration aktiviert")
        else:
            self.client = None
            if not OPENAI_AVAILABLE:
                print("⚠️  ChatGPT-Integration deaktiviert: OpenAI-Bibliothek nicht installiert")
            elif not self.api_key:
                print("⚠️  ChatGPT-Integration deaktiviert: OPENAI_API_KEY nicht gesetzt")
    
    def generate_narrative(self, game: Dict, events: List[Dict], statistics: Dict, 
                         player_names: Dict, base_narrative: str = None) -> Optional[str]:
        """
        Generiert eine variierende Spielzusammenfassung mit ChatGPT
        
        Args:
            game: Spiel-Daten
            events: Liste der Events
            statistics: Statistiken
            player_names: Dictionary mit Spieler-Namen (player_id -> name)
            base_narrative: Optionale Basis-Zusammenfassung als Fallback
            
        Returns:
            Generierter Text oder None bei Fehler
        """
        if not self.enabled:
            return base_narrative
        
        try:
            # Bereite Daten für ChatGPT vor
            own_score = 0
            opponent_score = 0
            game_players = game.get("players", []) or game.get("game_players", [])
            player_ids_set = {p.get("id") or p.get("player_id") for p in game_players if p.get("id") or p.get("player_id")}
            
            active_events = [e for e in events if not e.get("is_deleted", False)]
            active_events.sort(key=lambda x: (x.get("game_time", 0), x.get("timestamp", "")))
            
            for event in active_events:
                if event.get("event_type") == "goal":
                    player_id = event.get("player_id")
                    if player_id and player_id in player_ids_set:
                        own_score += 1
                    else:
                        opponent_score += 1
            
            # Extrahiere wichtige Informationen
            player_goals = statistics.get("player_goals", {}) or {}
            player_assists = statistics.get("player_assists", {}) or {}
            top_scorer_id = max(player_goals.items(), key=lambda x: x[1])[0] if player_goals else None
            top_scorer_name = player_names.get(top_scorer_id, "Unbekannt") if top_scorer_id else "Unbekannt"
            top_scorer_goals = player_goals.get(top_scorer_id, 0) if top_scorer_id else 0
            
            # Erstelle Prompt für ChatGPT
            prompt = f"""Erstelle eine spannende, journalistische Spielzusammenfassung für ein Unihockey-Spiel.

Spiel-Daten:
- Gegner: {game.get('opponent_name', 'Unbekannt')}
- Finalstand: {own_score}:{opponent_score} für die Wygorazzi
- Top-Scorer: {top_scorer_name} mit {top_scorer_goals} Tor(en)
- Gesamt-Tore: {sum(player_goals.values())}
- Gesamt-Assists: {sum(player_assists.values())}

Anforderungen:
- Schreibe im Stil eines Sportreporters
- Verwende abwechslungsreiche Formulierungen (nicht immer die gleichen Sätze)
- Erwähne wichtige Momente des Spiels
- Erwähne den Top-Scorer
- Erwähne die Teamleistung
- 3-5 Absätze, insgesamt etwa 200-300 Wörter
- Professionell, aber lebendig geschrieben

Erstelle eine einzigartige, abwechslungsreiche Zusammenfassung:"""

            # Rufe ChatGPT API auf
            if self.client:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "Du bist ein erfahrener Sportreporter, der spannende und abwechslungsreiche Spielzusammenfassungen schreibt."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=500,
                    temperature=0.8  # Höhere Temperatur für mehr Variation
                )
                
                generated_text = response.choices[0].message.content.strip()
                print("✅ ChatGPT-Zusammenfassung generiert")
                return generated_text
            else:
                return base_narrative
                
        except Exception as e:
            print(f"⚠️  Fehler bei ChatGPT-Generierung: {e}")
            print("   Verwende Standard-Zusammenfassung als Fallback")
            return base_narrative


# Globale Instanz
chatgpt_generator = ChatGPTGenerator()

