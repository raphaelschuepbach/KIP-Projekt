"""
Home-Layout für Liveticker-Dashboard
"""
import dash_bootstrap_components as dbc
from dash import html, dcc


def home_layout():
    """Layout für Startseite"""
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                # Logo und Willkommensnachricht
                html.Div([
                    html.Div([
                        # Logo - wird über /assets/logo.png geladen oder kann per CSS angepasst werden
                        html.Img(
                            src="/assets/logo.png",
                            alt="UHc Wygorazzi wyssachen Logo",
                            style={
                                "maxWidth": "200px",
                                "maxHeight": "200px",
                                "margin": "0 auto",
                                "display": "block",
                                "marginBottom": "30px",
                                "objectFit": "contain"
                            }
                        ),
                        html.H1(
                            "UHC Wygorazzi Wyssachen",
                            className="text-center mb-4",
                            style={
                                "fontSize": "2.5rem",
                                "fontWeight": "bold",
                                "color": "#1a1a1a",
                                "marginBottom": "20px"
                            }
                        )
                        
                            
                    ], style={
                        "padding": "40px 20px",
                        "backgroundColor": "rgba(255, 255, 255, 0.95)",
                        "borderRadius": "15px",
                        "marginBottom": "50px",
                        "boxShadow": "0 4px 6px rgba(0, 0, 0, 0.1)"
                    })
                ], className="mb-5"),
                
                # Drei Buttons in der Mitte
                html.Div([
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardBody([
                                    html.Div([
                                        html.I(className="fas fa-chart-line fa-3x mb-3", style={"color": "#007bff"}),
                                        html.H3("Statistiken", className="mb-3"),
                                        html.P(
                                            "Detaillierte Spielstatistiken und Analysen",
                                            className="text-muted mb-4"
                                        ),
                                        dbc.Button(
                                            "Zu den Statistiken",
                                            href="/statistics",
                                            color="primary",
                                            size="lg",
                                            className="w-100",
                                            style={"fontSize": "1.1rem"}
                                        )
                                    ], className="text-center")
                                ])
                            ], className="h-100 shadow-sm", style={
                                "border": "none",
                                "borderRadius": "15px",
                                "transition": "transform 0.3s ease, box-shadow 0.3s ease",
                                "cursor": "pointer",
                                "backgroundColor": "rgba(255, 255, 255, 0.95)"
                            }, id="statistics-card"),
                        ], width=4, className="mb-4 mb-md-0"),
                        
                        dbc.Col([
                            dbc.Card([
                                dbc.CardBody([
                                    html.Div([
                                        html.I(className="fas fa-broadcast-tower fa-3x mb-3", style={"color": "#28a745"}),
                                        html.H3("Liveticker", className="mb-3"),
                                        html.P(
                                            "Echtzeit-Spielereignisse und Live-Updates",
                                            className="text-muted mb-4"
                                        ),
                                        dbc.Button(
                                            "Zum Liveticker",
                                            href="/liveticker",
                                            color="success",
                                            size="lg",
                                            className="w-100",
                                            style={"fontSize": "1.1rem"}
                                        )
                                    ], className="text-center")
                                ])
                            ], className="h-100 shadow-sm", style={
                                "border": "none",
                                "borderRadius": "15px",
                                "transition": "transform 0.3s ease, box-shadow 0.3s ease",
                                "cursor": "pointer",
                                "backgroundColor": "rgba(255, 255, 255, 0.95)"
                            }, id="liveticker-card"),
                        ], width=4, className="mb-4 mb-md-0"),
                        
                        dbc.Col([
                            dbc.Card([
                                dbc.CardBody([
                                    html.Div([
                                        html.I(className="fas fa-file-alt fa-3x mb-3", style={"color": "#ffc107"}),
                                        html.H3("Spielzusammenfassung", className="mb-3"),
                                        html.P(
                                            "Vollständige Spielberichte und Zusammenfassungen",
                                            className="text-muted mb-4"
                                        ),
                                        dbc.Button(
                                            "Zum Bericht",
                                            href="/report",
                                            color="warning",
                                            size="lg",
                                            className="w-100",
                                            style={"fontSize": "1.1rem"}
                                        )
                                    ], className="text-center")
                                ])
                            ], className="h-100 shadow-sm", style={
                                "border": "none",
                                "borderRadius": "15px",
                                "transition": "transform 0.3s ease, box-shadow 0.3s ease",
                                "cursor": "pointer",
                                "backgroundColor": "rgba(255, 255, 255, 0.95)"
                            }, id="report-card"),
                        ], width=4)
                    ], className="justify-content-center")
                ], style={
                    "padding": "20px 0"
                })
            ], width=12, className="d-flex flex-column justify-content-center", style={
                "minHeight": "70vh"
            })
        ])
    ], fluid=True, className="p-4", style={
        "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        "minHeight": "100vh",
        "paddingTop": "60px",
        "paddingBottom": "60px"
    })

