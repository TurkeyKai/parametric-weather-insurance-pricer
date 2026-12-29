"""Parametric Weather & Catastrophe Index Insurance Pricer + Local LM Studio Brief."""

from .engine import (
    ParametricContract,
    ParametricQuote,
    demo_parametric_contracts,
    price_parametric_contract,
    query_lm_studio_weather_brief,
)
from .report import generate_html_report

__all__ = [
    "ParametricContract",
    "ParametricQuote",
    "price_parametric_contract",
    "query_lm_studio_weather_brief",
    "demo_parametric_contracts",
    "generate_html_report",
]
