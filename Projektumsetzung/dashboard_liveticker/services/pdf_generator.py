"""
PDF-Generator für Spielberichte
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from typing import Dict, List
from datetime import datetime
import io


class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        """Initialisiert PDF-Styles"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f77b4'),
            alignment=TA_CENTER,
            spaceAfter=30
        )
        
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        )
    
    def generate_game_report(self, game: Dict, events: List[Dict], statistics: Dict, predictions: Dict = None, narrative_text: str = None) -> bytes:
        """Generiert PDF-Bericht für ein Spiel"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        
        story = []
        
        # Titel
        story.append(Paragraph("Spielbericht", self.title_style))
        story.append(Spacer(1, 0.5*cm))
        
        # Spiel-Info
        story.append(Paragraph("Spiel-Informationen", self.heading_style))
        game_info = [
            ["Gegner:", game.get("opponent_name", "Unbekannt")],
            ["Datum:", game.get("game_date", "Unbekannt")],
            ["Status:", game.get("status", "Unbekannt")],
        ]
        game_table = Table(game_info, colWidths=[4*cm, 10*cm])
        game_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.grey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(game_table)
        story.append(Spacer(1, 0.5*cm))
        
        # Spielzusammenfassung (narrativer Text)
        if narrative_text:
            story.append(Paragraph("Spielzusammenfassung", self.heading_style))
            # Erstelle einen Style für den narrativen Text
            narrative_style = ParagraphStyle(
                'NarrativeText',
                parent=self.styles['Normal'],
                fontSize=11,
                leading=16,
                alignment=TA_LEFT,
                spaceAfter=12
            )
            # Teile den Text in Absätze auf (bei doppelten Zeilenumbrüchen)
            paragraphs = narrative_text.split('\n\n')
            for para in paragraphs:
                if para.strip():
                    # Ersetze einzelne Zeilenumbrüche durch Leerzeichen
                    para = para.replace('\n', ' ').strip()
                    if para:
                        story.append(Paragraph(para, narrative_style))
            story.append(Spacer(1, 0.5*cm))
        
        # Statistiken
        story.append(Paragraph("Statistiken", self.heading_style))
        stats_data = [
            ["Metrik", "Wert"]
        ]
        
        # Tore
        total_goals = sum(statistics.get("player_goals", {}).values())
        stats_data.append(["Tore", str(total_goals)])
        
        # Assists
        total_assists = sum(statistics.get("player_assists", {}).values())
        stats_data.append(["Assists", str(total_assists)])
        
        # Plus/Minus
        total_plus = sum(statistics.get("line_plus_minus", {}).values())
        stats_data.append(["Plus/Minus", str(total_plus)])
        
        stats_table = Table(stats_data)
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 0.5*cm))
        
        # Spieler-Statistiken
        if statistics.get("player_goals"):
            story.append(Paragraph("Spieler-Statistiken", self.heading_style))
            player_stats = [["Spieler-ID", "Tore", "Assists", "Plus/Minus"]]
            
            all_player_ids = set()
            all_player_ids.update(statistics.get("player_goals", {}).keys())
            all_player_ids.update(statistics.get("player_assists", {}).keys())
            all_player_ids.update(statistics.get("player_plus_minus", {}).keys())
            
            for player_id in sorted(all_player_ids):
                goals = statistics.get("player_goals", {}).get(player_id, 0)
                assists = statistics.get("player_assists", {}).get(player_id, 0)
                plus_minus = statistics.get("player_plus_minus", {}).get(player_id, 0)
                player_stats.append([str(player_id), str(goals), str(assists), str(plus_minus)])
            
            player_table = Table(player_stats)
            player_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(player_table)
            story.append(Spacer(1, 0.5*cm))
        
        # KI-Vorhersagen
        if predictions:
            story.append(Paragraph("KI-Vorhersagen", self.heading_style))
            pred_data = [
                ["Vorhersage", "Wert"]
            ]
            pred_data.append(["Siegwahrscheinlichkeit", f"{predictions.get('win_probability', 0):.1f}%"])
            pred_data.append(["Konfidenz", f"{predictions.get('confidence', 0):.1f}%"])
            
            pred_table = Table(pred_data)
            pred_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(pred_table)
            story.append(Spacer(1, 0.5*cm))
        
        # Event-Liste
        if events:
            story.append(Paragraph("Event-Chronologie", self.heading_style))
            event_data = [["Zeit", "Event-Typ", "Spieler-ID", "Linie"]]
            
            for event in events[:50]:  # Erste 50 Events
                if event.get("is_deleted", False):
                    continue
                
                game_time = event.get("game_time", 0)
                minutes = game_time // 60
                seconds = game_time % 60
                time_str = f"{minutes:02d}:{seconds:02d}"
                
                event_data.append([
                    time_str,
                    event.get("event_type", ""),
                    str(event.get("player_id", "")),
                    str(event.get("line_number", ""))
                ])
            
            event_table = Table(event_data)
            event_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
            ]))
            story.append(event_table)
        
        # PDF generieren
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()


# Globale Instanz
pdf_generator = PDFGenerator()

