from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
import os
from datetime import datetime
from typing import List, Dict, Any
from utils import *

class UnihockeyWeasyPrintGenerator:
    def __init__(self, output_dir: str = "reports/"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # CSS-Styles
        self.css_styles = """
        @page {
            size: A4;
            margin: 20mm;
        }
        
        body {
            font-family: 'Arial', sans-serif;
            font-size: 10pt;
            line-height: 1.4;
            color: #333;
        }
        
        .header {
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 2px solid #2563eb;
            padding-bottom: 15px;
        }
        
        .title {
            font-size: 24pt;
            font-weight: bold;
            color: #2563eb;
            margin-bottom: 10px;
        }
        
        .subtitle {
            font-size: 14pt;
            color: #666;
        }
        
        .section {
            margin-bottom: 25px;
        }
        
        .section-title {
            font-size: 16pt;
            font-weight: bold;
            color: #2563eb;
            margin-bottom: 15px;
            border-left: 4px solid #2563eb;
            padding-left: 10px;
        }
        
        .subsection-title {
            font-size: 12pt;
            font-weight: bold;
            color: #374151;
            margin-bottom: 10px;
            margin-top: 15px;
        }
        
        .info-table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 15px;
        }
        
        .info-table th,
        .info-table td {
            border: 1px solid #d1d5db;
            padding: 8px 12px;
            text-align: left;
        }
        
        .info-table th {
            background-color: #f3f4f6;
            font-weight: bold;
        }
        
        .stats-table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 15px;
            font-size: 9pt;
        }
        
        .stats-table th,
        .stats-table td {
            border: 1px solid #d1d5db;
            padding: 6px 8px;
            text-align: center;
        }
        
        .stats-table th {
            background-color: #2563eb;
            color: white;
            font-weight: bold;
        }
        
        .stats-table tr:nth-child(even) {
            background-color: #f9fafb;
        }
        
        .event-item {
            margin-bottom: 5px;
            padding: 5px;
            border-left: 3px solid #e5e7eb;
            padding-left: 10px;
        }
        
        .event-goal { border-left-color: #10b981; }
        .event-assist { border-left-color: #3b82f6; }
        .event-plus { border-left-color: #84cc16; }
        .event-minus { border-left-color: #f59e0b; }
        .event-penalty { border-left-color: #ef4444; }
        .event-bully-won { border-left-color: #8b5cf6; }
        .event-bully-lost { border-left-color: #6b7280; }
        
        .period-section {
            margin-bottom: 20px;
            page-break-inside: avoid;
        }
        
        .period-title {
            font-size: 14pt;
            font-weight: bold;
            color: #374151;
            background-color: #f3f4f6;
            padding: 8px 12px;
            margin-bottom: 10px;
            border-radius: 4px;
        }
        
        .period-stats {
            font-size: 9pt;
            color: #6b7280;
            margin-bottom: 10px;
        }
        
        .insight-item {
            margin-bottom: 8px;
            padding: 8px;
            background-color: #f0f9ff;
            border-left: 4px solid #0ea5e9;
            border-radius: 4px;
        }
        
        .top-performer {
            display: inline-block;
            margin-right: 20px;
            margin-bottom: 10px;
            padding: 8px 12px;
            background-color: #fef3c7;
            border-radius: 6px;
            font-weight: bold;
        }
        
        .footer {
            margin-top: 30px;
            padding-top: 15px;
            border-top: 1px solid #e5e7eb;
            font-size: 8pt;
            color: #6b7280;
            text-align: center;
        }
        """
    
    def generate_game_report(self, game_data: Dict[str, Any], output_filename: str = None) -> str:
        """Generiert einen vollständigen Spielbericht mit WeasyPrint"""
        if not output_filename:
            game_id = game_data.get('id', 'unknown')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"spielbericht_{game_id}_{timestamp}.pdf"
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        # HTML-Inhalt generieren
        html_content = self._generate_html_content(game_data)
        
        # PDF generieren
        font_config = FontConfiguration()
        html_doc = HTML(string=html_content)
        css_doc = CSS(string=self.css_styles)
        
        html_doc.write_pdf(
            output_path,
            stylesheets=[css_doc],
            font_config=font_config
        )
        
        return output_path
    
    def _generate_html_content(self, game_data: Dict[str, Any]) -> str:
        """Generiert HTML-Inhalt für den Bericht"""
        html_parts = []
        
        # HTML-Header
        html_parts.append("""
        <!DOCTYPE html>
        <html lang="de">
        <head>
            <meta charset="UTF-8">
            <title>Unihockey Spielbericht</title>
        </head>
        <body>
        """)
        
        # Header
        html_parts.append(self._generate_header(game_data))
        
        # Spiel-Informationen
        html_parts.append(self._generate_game_info_section(game_data))
        
        # Zusammenfassung
        html_parts.append(self._generate_summary_section(game_data))
        
        # Events nach Perioden
        html_parts.append(self._generate_events_section(game_data))
        
        # Statistiken
        html_parts.append(self._generate_statistics_section(game_data))
        
        # Top-Performer
        html_parts.append(self._generate_top_performers_section(game_data))
        
        # Erkenntnisse
        html_parts.append(self._generate_insights_section(game_data))
        
        # Footer
        html_parts.append(self._generate_footer())
        
        # HTML-Footer
        html_parts.append("""
        </body>
        </html>
        """)
        
        return "\n".join(html_parts)
    
    def _generate_header(self, game_data: Dict[str, Any]) -> str:
        """Generiert HTML-Header"""
        game_date = format_date(game_data.get('game_date', ''))
        opponent = game_data.get('opponent_name', 'Unbekannt')
        
        return f"""
        <div class="header">
            <div class="title">🏒 Unihockey Spielbericht</div>
            <div class="subtitle">{opponent} - {game_date}</div>
        </div>
        """
    
    def _generate_game_info_section(self, game_data: Dict[str, Any]) -> str:
        """Generiert Spiel-Informationen Sektion"""
        game_date = format_date(game_data.get('game_date', ''))
        opponent = game_data.get('opponent_name', 'Unbekannt')
        status = game_data.get('status', 'Unbekannt')
        duration = calculate_game_duration(game_data.get('events', []))
        
        return f"""
        <div class="section">
            <div class="section-title">Spiel-Informationen</div>
            <table class="info-table">
                <tr><th>Gegner:</th><td>{opponent}</td></tr>
                <tr><th>Datum:</th><td>{game_date}</td></tr>
                <tr><th>Status:</th><td>{status}</td></tr>
                <tr><th>Spieldauer:</th><td>{duration}</td></tr>
                <tr><th>Spiel-ID:</th><td>{game_data.get('id', 'N/A')}</td></tr>
            </table>
        </div>
        """
    
    def _generate_summary_section(self, game_data: Dict[str, Any]) -> str:
        """Generiert Zusammenfassung Sektion"""
        events = game_data.get('events', [])
        if not events:
            return """
            <div class="section">
                <div class="section-title">Zusammenfassung</div>
                <p>Keine Events erfasst.</p>
            </div>
            """
        
        # Event-Statistiken
        event_counts = {}
        for event in events:
            event_type = event.get('event_type', '')
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        goals = event_counts.get('goal', 0)
        assists = event_counts.get('assist', 0)
        penalties = event_counts.get('penalty', 0)
        total_events = len(events)
        
        return f"""
        <div class="section">
            <div class="section-title">Zusammenfassung</div>
            <table class="info-table">
                <tr><th>Tore:</th><td>{goals}</td></tr>
                <tr><th>Assists:</th><td>{assists}</td></tr>
                <tr><th>Strafen:</th><td>{penalties}</td></tr>
                <tr><th>Gesamt-Events:</th><td>{total_events}</td></tr>
            </table>
        </div>
        """
    
    def _generate_events_section(self, game_data: Dict[str, Any]) -> str:
        """Generiert Events Sektion"""
        events = game_data.get('events', [])
        if not events:
            return """
            <div class="section">
                <div class="section-title">Events nach Perioden</div>
                <p>Keine Events erfasst.</p>
            </div>
            """
        
        # Events nach Perioden gruppieren
        periods = group_events_by_period(events)
        player_map = game_data.get('player_map', {})
        
        html_parts = ['<div class="section">']
        html_parts.append('<div class="section-title">Events nach Perioden</div>')
        
        for period_name, period_events in periods.items():
            if not period_events:
                continue
            
            html_parts.append(f'<div class="period-section">')
            html_parts.append(f'<div class="period-title">{period_name}</div>')
            
            # Perioden-Statistiken
            period_stats = calculate_period_stats(period_events)
            stats_text = f"Tore: {period_stats['goals']}, Assists: {period_stats['assists']}, Strafen: {period_stats['penalties']}, Events: {period_stats['total_events']}"
            html_parts.append(f'<div class="period-stats">{stats_text}</div>')
            
            # Events auflisten
            for event in sorted(period_events, key=lambda x: x.get('game_time', 0)):
                event_type = event.get('event_type', '')
                game_time = event.get('game_time', 0)
                player_id = event.get('player_id', '')
                line_number = event.get('line_number')
                
                # Event-Text erstellen
                icon = get_event_icon(event_type)
                description = get_event_description(event_type)
                player_name = get_player_name(player_id, player_map)
                line_name = get_line_name(line_number)
                time_str = format_time(game_time)
                
                event_text = f"{icon} {description} - {player_name} ({line_name}) - {time_str}"
                css_class = f"event-{event_type.replace('_', '-')}"
                
                html_parts.append(f'<div class="event-item {css_class}">{event_text}</div>')
            
            html_parts.append('</div>')
        
        html_parts.append('</div>')
        return '\n'.join(html_parts)
    
    def _generate_statistics_section(self, game_data: Dict[str, Any]) -> str:
        """Generiert Statistiken Sektion"""
        statistics = game_data.get('statistics', {})
        player_stats = statistics.get('player_statistics', {})
        line_stats = statistics.get('line_statistics', {})
        
        if not player_stats and not line_stats:
            return """
            <div class="section">
                <div class="section-title">Detaillierte Statistiken</div>
                <p>Keine Statistiken verfügbar.</p>
            </div>
            """
        
        html_parts = ['<div class="section">']
        html_parts.append('<div class="section-title">Detaillierte Statistiken</div>')
        
        # Spieler-Statistiken Tabelle
        if player_stats:
            html_parts.append('<div class="subsection-title">Spieler-Statistiken</div>')
            
            # Tabellen-Header
            header_html = '<tr><th>Spieler</th><th>Tore</th><th>Assists</th><th>Plus/Minus</th><th>Bully</th><th>PP</th><th>BP</th></tr>'
            
            # Spieler-Daten
            player_map = game_data.get('player_map', {})
            rows_html = []
            
            for player_id, stats in player_stats.items():
                player_name = get_player_name(player_id, player_map)
                goals = stats.get('goals', 0)
                assists = stats.get('assists', 0)
                plus_minus = stats.get('plus_minus', 0)
                bully_won = stats.get('bully_won', 0)
                bully_lost = stats.get('bully_lost', 0)
                pp_plus = stats.get('powerplay_plus', 0)
                pp_minus = stats.get('powerplay_minus', 0)
                bp_plus = stats.get('boxplay_plus', 0)
                bp_minus = stats.get('boxplay_minus', 0)
                
                bully_str = f"{bully_won}/{bully_won + bully_lost}" if (bully_won + bully_lost) > 0 else "0/0"
                pp_str = f"{pp_plus}/{pp_minus}" if (pp_plus + pp_minus) > 0 else "0/0"
                bp_str = f"{bp_plus}/{bp_minus}" if (bp_plus + bp_minus) > 0 else "0/0"
                
                row_html = f'<tr><td>{player_name}</td><td>{goals}</td><td>{assists}</td><td>{plus_minus:+d}</td><td>{bully_str}</td><td>{pp_str}</td><td>{bp_str}</td></tr>'
                rows_html.append(row_html)
            
            table_html = f'<table class="stats-table"><thead>{header_html}</thead><tbody>{"".join(rows_html)}</tbody></table>'
            html_parts.append(table_html)
        
        # Linien-Statistiken
        if line_stats:
            html_parts.append('<div class="subsection-title">Linien-Statistiken</div>')
            
            line_rows = []
            for line, stats in line_stats.items():
                plus_minus = stats.get('plus_minus', 0)
                line_rows.append(f'<tr><td>Linie {line}</td><td>{plus_minus:+d}</td></tr>')
            
            line_table_html = f'<table class="info-table"><tr><th>Linie</th><th>Plus/Minus</th></tr>{"".join(line_rows)}</table>'
            html_parts.append(line_table_html)
        
        html_parts.append('</div>')
        return '\n'.join(html_parts)
    
    def _generate_top_performers_section(self, game_data: Dict[str, Any]) -> str:
        """Generiert Top-Performer Sektion"""
        statistics = game_data.get('statistics', {})
        player_stats = statistics.get('player_statistics', {})
        player_map = game_data.get('player_map', {})
        
        if not player_stats:
            return """
            <div class="section">
                <div class="section-title">Top-Performer</div>
                <p>Keine Spieler-Statistiken verfügbar.</p>
            </div>
            """
        
        html_parts = ['<div class="section">']
        html_parts.append('<div class="section-title">Top-Performer</div>')
        
        # Top-Scorer
        top_scorer = max(player_stats.items(), key=lambda x: x[1].get('goals', 0))
        if top_scorer[1].get('goals', 0) > 0:
            scorer_name = get_player_name(top_scorer[0], player_map)
            goals = top_scorer[1].get('goals', 0)
            html_parts.append(f'<div class="top-performer">🥇 Top-Scorer: {scorer_name} mit {goals} Toren</div>')
        
        # Top-Assist-Geber
        top_assist = max(player_stats.items(), key=lambda x: x[1].get('assists', 0))
        if top_assist[1].get('assists', 0) > 0:
            assist_name = get_player_name(top_assist[0], player_map)
            assists = top_assist[1].get('assists', 0)
            html_parts.append(f'<div class="top-performer">🎯 Top-Assist: {assist_name} mit {assists} Assists</div>')
        
        # Bestes Plus/Minus
        best_plus_minus = max(player_stats.items(), key=lambda x: x[1].get('plus_minus', 0))
        if best_plus_minus[1].get('plus_minus', 0) > 0:
            pm_name = get_player_name(best_plus_minus[0], player_map)
            plus_minus = best_plus_minus[1].get('plus_minus', 0)
            html_parts.append(f'<div class="top-performer">📈 Bestes Plus/Minus: {pm_name} mit {plus_minus:+d}</div>')
        
        html_parts.append('</div>')
        return '\n'.join(html_parts)
    
    def _generate_insights_section(self, game_data: Dict[str, Any]) -> str:
        """Generiert Erkenntnisse Sektion"""
        insights = generate_summary_insights(game_data)
        
        html_parts = ['<div class="section">']
        html_parts.append('<div class="section-title">KI-Erkenntnisse & Analyse</div>')
        
        for insight in insights:
            html_parts.append(f'<div class="insight-item">• {insight}</div>')
        
        html_parts.append('</div>')
        return '\n'.join(html_parts)
    
    def _generate_footer(self) -> str:
        """Generiert Footer"""
        timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")
        return f"""
        <div class="footer">
            <p>Generiert am {timestamp} | Unihockey Stats System</p>
        </div>
        """
