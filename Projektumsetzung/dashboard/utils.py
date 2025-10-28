import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict, Any
from datetime import datetime

def format_time(seconds: int) -> str:
    """Formatiert Sekunden zu MM:SS"""
    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes:02d}:{remaining_seconds:02d}"

def format_timestamp(timestamp: str) -> str:
    """Formatiert Timestamp zu lesbarem Format"""
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime("%H:%M:%S")
    except:
        return timestamp

def get_event_color(event_type: str) -> str:
    """Gibt Farbe für Event-Typ zurück"""
    colors = {
        'goal': '#4CAF50',
        'assist': '#2196F3',
        'plus': '#8BC34A',
        'minus': '#FF9800',
        'penalty': '#F44336',
        'bully_won': '#9C27B0',
        'bully_lost': '#607D8B',
        'powerplay_plus': '#00BCD4',
        'powerplay_minus': '#FF5722',
        'boxplay_plus': '#795548',
        'boxplay_minus': '#9E9E9E',
        'line_plus': '#3F51B5',
        'line_minus': '#E91E63'
    }
    return colors.get(event_type, '#757575')

def get_event_icon(event_type: str) -> str:
    """Gibt Icon für Event-Typ zurück"""
    icons = {
        'goal': '⚽',
        'assist': '🎯',
        'plus': '➕',
        'minus': '➖',
        'penalty': '⚠️',
        'bully_won': '✅',
        'bully_lost': '❌',
        'powerplay_plus': '⚡',
        'powerplay_minus': '⚡',
        'boxplay_plus': '🛡️',
        'boxplay_minus': '🛡️',
        'line_plus': '📈',
        'line_minus': '📉'
    }
    return icons.get(event_type, '📊')

def create_player_stats_chart(stats: Dict[str, Any]) -> go.Figure:
    """Erstellt Balkendiagramm für Spieler-Statistiken"""
    if not stats.get('player_statistics'):
        return go.Figure()
    
    player_stats = stats['player_statistics']
    
    # Daten für verschiedene Statistiken sammeln
    players = list(player_stats.keys())
    goals = [player_stats[p].get('goals', 0) for p in players]
    assists = [player_stats[p].get('assists', 0) for p in players]
    plus_minus = [player_stats[p].get('plus_minus', 0) for p in players]
    
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=('Tore', 'Assists', 'Plus/Minus'),
        specs=[[{"type": "bar"}, {"type": "bar"}, {"type": "bar"}]]
    )
    
    # Tore
    fig.add_trace(
        go.Bar(x=players, y=goals, name='Tore', marker_color='#4CAF50'),
        row=1, col=1
    )
    
    # Assists
    fig.add_trace(
        go.Bar(x=players, y=assists, name='Assists', marker_color='#2196F3'),
        row=1, col=2
    )
    
    # Plus/Minus
    fig.add_trace(
        go.Bar(x=players, y=plus_minus, name='Plus/Minus', marker_color='#FF9800'),
        row=1, col=3
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        title_text="Spieler-Statistiken"
    )
    
    return fig

def create_line_stats_chart(stats: Dict[str, Any]) -> go.Figure:
    """Erstellt Balkendiagramm für Linien-Statistiken"""
    if not stats.get('line_statistics'):
        return go.Figure()
    
    line_stats = stats['line_statistics']
    
    lines = list(line_stats.keys())
    plus_minus = [line_stats[line].get('plus_minus', 0) for line in lines]
    
    fig = go.Figure(data=[
        go.Bar(
            x=[f"Linie {line}" for line in lines],
            y=plus_minus,
            marker_color=['#3F51B5', '#4CAF50', '#FF9800'][:len(lines)]
        )
    ])
    
    fig.update_layout(
        title="Linien-Statistiken (Plus/Minus)",
        xaxis_title="Linie",
        yaxis_title="Plus/Minus",
        height=300
    )
    
    return fig

def create_event_timeline(events: List[Dict[str, Any]]) -> go.Figure:
    """Erstellt Timeline der Events"""
    if not events:
        return go.Figure()
    
    # Events nach Zeit sortieren
    sorted_events = sorted(events, key=lambda x: x.get('game_time', 0))
    
    times = [event.get('game_time', 0) for event in sorted_events]
    event_types = [event.get('event_type', '') for event in sorted_events]
    players = [event.get('player_id', '') for event in sorted_events]
    
    # Farben für verschiedene Event-Typen
    colors = [get_event_color(event_type) for event_type in event_types]
    
    fig = go.Figure(data=go.Scatter(
        x=times,
        y=[1] * len(times),  # Alle Events auf einer Linie
        mode='markers',
        marker=dict(
            size=20,
            color=colors,
            symbol='circle'
        ),
        text=[f"{get_event_icon(et)} {et}" for et in event_types],
        hovertemplate="<b>%{text}</b><br>Zeit: %{x}<br>Spieler: %{customdata}<extra></extra>",
        customdata=players
    ))
    
    fig.update_layout(
        title="Event-Timeline",
        xaxis_title="Spielzeit (Sekunden)",
        yaxis_title="",
        height=200,
        yaxis=dict(showticklabels=False, range=[0.5, 1.5]),
        showlegend=False
    )
    
    return fig
