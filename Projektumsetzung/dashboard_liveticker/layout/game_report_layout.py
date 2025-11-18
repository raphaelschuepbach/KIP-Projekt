"""
Spielbericht-Layout
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def game_report_layout():
    """Layout für Spielbericht"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Spielbericht", className="mb-4"),
                
                # Spiel-Auswahl
                dbc.Select(
                    id="report-game-select",
                    options=[],
                    placeholder="Spiel auswählen...",
                    className="mb-3"
                ),
                
                # PDF-Download
                html.Div([
                    dbc.Button(
                        "PDF herunterladen",
                        id="pdf-download-button",
                        color="primary",
                        className="mb-3"
                    ),
                    html.A(
                        "",
                        id="pdf-download-link",
                        download="spielbericht.pdf",
                        style={"display": "none"}
                    ),
                    dcc.Store(id="pdf-download-trigger", data=0)  # Trigger für Client-Side Callback
                ]),
                
                # Spielbericht-Inhalt
                html.Div(id="report-content")
            ], width=12)
        ])
    ], fluid=True, className="p-4")

