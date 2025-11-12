"""
Linien-Button-Komponenten
"""
import dash_bootstrap_components as dbc
from dash import html


def create_line_buttons(is_finished: bool = False, line_stats: dict = None):
    """Erstellt Plus/Minus-Buttons für jede Linie (1-3) mit aktuellen Werten
    
    Args:
        is_finished: Ob das Spiel beendet ist
        line_stats: Dictionary mit Linien-Statistiken {line_number: {"plus": count, "minus": count}}
    """
    line_stats = line_stats or {}
    line_cards = []
    
    for line_num in [1, 2, 3]:
        # Hole aktuelle Werte für diese Linie
        line_stat = line_stats.get(line_num, {})
        plus_count = line_stat.get("plus", 0)
        minus_count = line_stat.get("minus", 0)
        current_value = plus_count - minus_count
        
        # Plus-Button
        plus_button = dbc.Button(
            f"+",
            id={"type": "line-event-button", "line_number": line_num, "event_type": "line_plus"},
            color="success",
            size="lg",
            className="me-2",
            disabled=is_finished,
            style={"minWidth": "80px", "fontSize": "1.5rem", "fontWeight": "bold", "opacity": "0.5" if is_finished else "1.0"}
        )
        
        # Minus-Button
        minus_button = dbc.Button(
            f"-",
            id={"type": "line-event-button", "line_number": line_num, "event_type": "line_minus"},
            color="danger",
            size="lg",
            className="me-2",
            disabled=is_finished,
            style={"minWidth": "80px", "fontSize": "1.5rem", "fontWeight": "bold", "opacity": "0.5" if is_finished else "1.0"}
        )
        
        line_cards.append(
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5(f"Linie {line_num}", className="mb-2 text-center"),
                        html.Div([
                            html.Strong(f"Aktueller Wert: {current_value:+d}", className="d-block text-center mb-3", 
                                      style={"fontSize": "1.2rem", "color": "#007bff"})
                        ]),
                        dbc.ButtonGroup([
                            plus_button,
                            minus_button
                        ], className="w-100 d-flex justify-content-center")
                    ])
                ], className="mb-3", style={"borderLeft": "4px solid #007bff"})
            ], width=12, md=4)
        )
    
    return dbc.Row(line_cards)

