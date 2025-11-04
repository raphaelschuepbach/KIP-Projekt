"""
Offline-Indikator-Komponente
"""
import dash_bootstrap_components as dbc
from dash import html


def create_offline_indicator(is_online: bool) -> html.Div:
    """Erstellt Offline-Indikator"""
    if is_online:
        return dbc.Badge(
            "Online",
            color="success",
            className="me-2"
        )
    else:
        return dbc.Badge(
            "Offline",
            color="danger",
            className="me-2"
        )

