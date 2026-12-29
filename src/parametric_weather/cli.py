"""CLI for Parametric Weather Insurance Pricer + LM Studio."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import demo_parametric_contracts, price_parametric_contract, query_lm_studio_weather_brief
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Parametric Weather Insurance Pricer + Local LM Studio Brief")
    parser.add_argument("--sims", type=int, default=2000)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    quotes = [price_parametric_contract(c, n_sims=args.sims) for c in demo_parametric_contracts()]
    if args.lm_studio:
        brief, mode = query_lm_studio_weather_brief(quotes, base_url=args.lm_studio_url, model=args.model)
    else:
        brief, mode = query_lm_studio_weather_brief(quotes, base_url="http://127.0.0.1:1/offline", timeout=0.05)

    print(f"=== Parametric Weather Insurance Pricer ({args.sims} sims) ===")
    for q in quotes:
        print(f"  {q.name:28s} | P(Trig)={q.trigger_prob*100:5.1f}% | E[Pay]=${q.expected_payout:8,.0f} | RoL={q.rate_on_line*100:5.2f}% | Prem=${q.gross_premium:8,.0f}")
    print(f"  Brief [{mode}]: {brief}")
    if args.report is not None:
        generate_html_report(quotes, brief, mode, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
