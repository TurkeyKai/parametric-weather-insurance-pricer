"""Warm editorial HTML + SVG report for Parametric Weather Insurance Pricer."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

from .engine import ParametricQuote


def _rol_svg(quotes: Sequence[ParametricQuote]) -> str:
    w, h = 720, 44 + len(quotes) * 46
    max_r = max((q.rate_on_line for q in quotes), default=0.25) or 0.25
    bars = []
    for idx, q in enumerate(quotes):
        y = 20 + idx * 46
        bw = (q.rate_on_line / max_r) * 380
        bars.append(
            f'<text x="16" y="{y + 18}" font-size="13" fill="#3d2b1f" font-weight="700">{q.name}</text>'
            f'<rect x="235" y="{y + 4}" width="{max(10.0, bw):.1f}" height="22" rx="6" fill="#c2410c"/>'
            f'<text x="{243 + max(10.0, bw):.1f}" y="{y + 19}" font-size="12" fill="#7c2d12" font-weight="700">RoL {q.rate_on_line*100:.1f}% (${q.gross_premium:,.0f})</text>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>{"".join(bars)}</svg>'


def generate_html_report(
    quotes: Sequence[ParametricQuote],
    brief: str,
    mode: str,
    output_path: Optional[Path] = None,
) -> str:
    rows = "".join(
        f"<tr><td><strong>{q.name}</strong></td><td>{q.index_type}</td><td>{q.trigger_prob*100:.1f}%</td>"
        f"<td>${q.expected_payout:,.0f}</td><td><strong>{q.rate_on_line*100:.2f}%</strong></td><td><strong>${q.gross_premium:,.0f}</strong></td></tr>"
        for q in quotes
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Parametric Weather Insurance Pricing Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.memo{{background:#fef3c7;border-left:4px solid #c2410c;padding:14px 18px;border-radius:8px;margin:16px 0;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Parametric Weather &amp; Climate Index Insurance Pricing</h1>
<div class="memo"><strong>Climate Underwriting Brief ({mode}):</strong><br>{brief}</div>
<h2>Rate-on-Line (RoL) &amp; Gross Premium Comparison</h2>
{_rol_svg(quotes)}
<table><thead><tr><th>Contract</th><th>Index</th><th>Trigger Prob</th><th>Expected Payout</th><th>Rate on Line</th><th>Gross Premium</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
