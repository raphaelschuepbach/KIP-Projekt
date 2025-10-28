from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, black, white, lightgrey
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.platypus.frames import Frame
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from typing import List, Dict, Any
import os
from datetime import datetime
from utils import *

class UnihockeyReportLabGenerator:
    def __init__(self, output_dir: str = "reports/"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Styles definieren
        self.styles = getSampleStyleSheet()
        self._define_custom_styles()
    
    def _define_custom_styles(self):
        """Definiert benutzerdefinierte Styles"""
        # Titel-Style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=18,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=Color(0.2, 0.4, 0.8)  # Blau
        ))
        
        # Header-Style
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=14,
            spaceAfter=12,
            textColor=Color(0.2, 0.4, 0.8)
        ))
        
        # Subheader-Style
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=8,
            textColor=Color(0.3, 0.3, 0.3)
        ))
        
        # Event-Style
        self.styles.add(ParagraphStyle(
            name='EventStyle',
            parent=self.styles['Normal'],
            fontSize=9,
            spaceAfter=3,
            leftIndent=10
        ))
    
    def generate_game_report(self, game_data: Dict[str, Any], output_filename: str = None) -> str:
        """Generiert einen vollständigen Spielbericht"""
        if not output_filename:
            game_id = game_data.get('id', 'unknown')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"spielbericht_{game_id}_{timestamp}.pdf"
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        # PDF erstellen
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=20*mm,
            bottomMargin=20*mm
        )
        
        # Story (Inhalt) erstellen
        story = []
        
        # Titel
        story.append(Paragraph("🏒 Unihockey Spielbericht", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))
        
        # Spiel-Informationen
        story.extend(self._create_game_info_section(game_data))
        story.append(Spacer(1, 12))
        
        # Zusammenfassung
        story.extend(self._create_summary_section(game_data))
        story.append(Spacer(1, 12))
        
        # Events nach Perioden
        story.extend(self._create_events_section(game_data))
        story.append(Spacer(1, 12))
        
        # Statistiken
        story.extend(self._create_statistics_section(game_data))
        story.append(Spacer(1, 12))
        
        # Spieler-Statistiken
        story.extend(self._create_player_stats_section(game_data))
        story.append(Spacer(1, 12))
        
        # Erkenntnisse
        story.extend(self._create_insights_section(game_data))
        
        # PDF generieren
        doc.build(story)
        
        return output_path
    
    def _create_game_info_section(self, game_data: Dict[str, Any]) -> List:
        """Erstellt Spiel-Informationen Sektion"""
        elements = []
        
        elements.append(Paragraph("Spiel-Informationen", self.styles['CustomHeading1']))
        
        # Spiel-Details Tabelle
        game_date = format_date(game_data.get('game_date', ''))
        opponent = game_data.get('opponent_name', 'Unbekannt')
        status = game_data.get('status', 'Unbekannt')
        duration = calculate_game_duration(game_data.get('events', []))
        
        info_data = [
            ['Gegner:', opponent],
            ['Datum:', game_date],
            ['Status:', status],
            ['Spieldauer:', duration],
            ['Spiel-ID:', str(game_data.get('id', 'N/A'))]
        ]
        
        info_table = Table(info_data, colWidths=[60*mm, 100*mm])
        info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(info_table)
        elements.append(Spacer(1, 8))
        
        return elements
    
    def _create_summary_section(self, game_data: Dict[str, Any]) -> List:
        """Erstellt Zusammenfassung Sektion"""
        elements = []
        
        elements.append(Paragraph("Zusammenfassung", self.styles['CustomHeading1']))
        
        events = game_data.get('events', [])
        if not events:
            elements.append(Paragraph("Keine Events erfasst.", self.styles['Normal']))
            return elements
        
        # Event-Statistiken
        event_counts = {}
        for event in events:
            event_type = event.get('event_type', '')
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        # Wichtige Statistiken
        goals = event_counts.get('goal', 0)
        assists = event_counts.get('assist', 0)
        penalties = event_counts.get('penalty', 0)
        total_events = len(events)
        
        summary_data = [
            ['Tore:', str(goals)],
            ['Assists:', str(assists)],
            ['Strafen:', str(penalties)],
            ['Gesamt-Events:', str(total_events)]
        ]
        
        summary_table = Table(summary_data, colWidths=[60*mm, 100*mm])
        summary_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(summary_table)
        
        return elements
    
    def _create_events_section(self, game_data: Dict[str, Any]) -> List:
        """Erstellt Events Sektion"""
        elements = []
        
        elements.append(Paragraph("Events nach Perioden", self.styles['CustomHeading1']))
        
        events = game_data.get('events', [])
        if not events:
            elements.append(Paragraph("Keine Events erfasst.", self.styles['Normal']))
            return elements
        
        # Events nach Perioden gruppieren
        periods = group_events_by_period(events)
        player_map = game_data.get('player_map', {})
        
        for period_name, period_events in periods.items():
            if not period_events:
                continue
            
            elements.append(Paragraph(period_name, self.styles['CustomHeading2']))
            
            # Perioden-Statistiken
            period_stats = calculate_period_stats(period_events)
            stats_text = f"Tore: {period_stats['goals']}, Assists: {period_stats['assists']}, Strafen: {period_stats['penalties']}, Events: {period_stats['total_events']}"
            elements.append(Paragraph(stats_text, self.styles['Normal']))
            elements.append(Spacer(1, 6))
            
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
                elements.append(Paragraph(event_text, self.styles['EventStyle']))
            
            elements.append(Spacer(1, 8))
        
        return elements
    
    def _create_statistics_section(self, game_data: Dict[str, Any]) -> List:
        """Erstellt Statistiken Sektion"""
        elements = []
        
        elements.append(Paragraph("Detaillierte Statistiken", self.styles['CustomHeading1']))
        
        statistics = game_data.get('statistics', {})
        player_stats = statistics.get('player_statistics', {})
        line_stats = statistics.get('line_statistics', {})
        
        if not player_stats and not line_stats:
            elements.append(Paragraph("Keine Statistiken verfügbar.", self.styles['Normal']))
            return elements
        
        # Spieler-Statistiken Tabelle
        if player_stats:
            elements.append(Paragraph("Spieler-Statistiken", self.styles['CustomHeading2']))
            
            # Tabellen-Header
            header_data = [['Spieler', 'Tore', 'Assists', 'Plus/Minus', 'Bully', 'PP', 'BP']]
            
            # Spieler-Daten
            player_map = game_data.get('player_map', {})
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
                
                row_data = [
                    player_name,
                    str(goals),
                    str(assists),
                    f"{plus_minus:+d}",
                    bully_str,
                    pp_str,
                    bp_str
                ]
                header_data.append(row_data)
            
            # Tabelle erstellen
            stats_table = Table(header_data, colWidths=[50*mm, 15*mm, 15*mm, 20*mm, 20*mm, 20*mm, 20*mm])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), Color(0.8, 0.8, 0.8)),
                ('TEXTCOLOR', (0, 0), (-1, 0), black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, lightgrey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            elements.append(stats_table)
            elements.append(Spacer(1, 12))
        
        # Linien-Statistiken
        if line_stats:
            elements.append(Paragraph("Linien-Statistiken", self.styles['CustomHeading2']))
            
            line_data = [['Linie', 'Plus/Minus']]
            for line, stats in line_stats.items():
                plus_minus = stats.get('plus_minus', 0)
                line_data.append([f"Linie {line}", f"{plus_minus:+d}"])
            
            line_table = Table(line_data, colWidths=[60*mm, 40*mm])
            line_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), Color(0.8, 0.8, 0.8)),
                ('TEXTCOLOR', (0, 0), (-1, 0), black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, lightgrey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            elements.append(line_table)
        
        return elements
    
    def _create_player_stats_section(self, game_data: Dict[str, Any]) -> List:
        """Erstellt detaillierte Spieler-Statistiken Sektion"""
        elements = []
        
        elements.append(Paragraph("Top-Performer", self.styles['CustomHeading1']))
        
        statistics = game_data.get('statistics', {})
        player_stats = statistics.get('player_statistics', {})
        player_map = game_data.get('player_map', {})
        
        if not player_stats:
            elements.append(Paragraph("Keine Spieler-Statistiken verfügbar.", self.styles['Normal']))
            return elements
        
        # Top-Scorer
        top_scorer = max(player_stats.items(), key=lambda x: x[1].get('goals', 0))
        if top_scorer[1].get('goals', 0) > 0:
            scorer_name = get_player_name(top_scorer[0], player_map)
            goals = top_scorer[1].get('goals', 0)
            elements.append(Paragraph(f"🥇 Top-Scorer: {scorer_name} mit {goals} Toren", self.styles['Normal']))
        
        # Top-Assist-Geber
        top_assist = max(player_stats.items(), key=lambda x: x[1].get('assists', 0))
        if top_assist[1].get('assists', 0) > 0:
            assist_name = get_player_name(top_assist[0], player_map)
            assists = top_assist[1].get('assists', 0)
            elements.append(Paragraph(f"🎯 Top-Assist: {assist_name} mit {assists} Assists", self.styles['Normal']))
        
        # Bestes Plus/Minus
        best_plus_minus = max(player_stats.items(), key=lambda x: x[1].get('plus_minus', 0))
        if best_plus_minus[1].get('plus_minus', 0) > 0:
            pm_name = get_player_name(best_plus_minus[0], player_map)
            plus_minus = best_plus_minus[1].get('plus_minus', 0)
            elements.append(Paragraph(f"📈 Bestes Plus/Minus: {pm_name} mit {plus_minus:+d}", self.styles['Normal']))
        
        return elements
    
    def _create_insights_section(self, game_data: Dict[str, Any]) -> List:
        """Erstellt Erkenntnisse Sektion"""
        elements = []
        
        elements.append(Paragraph("KI-Erkenntnisse & Analyse", self.styles['CustomHeading1']))
        
        insights = generate_summary_insights(game_data)
        
        for insight in insights:
            elements.append(Paragraph(f"• {insight}", self.styles['Normal']))
        
        return elements
