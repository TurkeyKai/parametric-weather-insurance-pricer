"""Zero-dependency Parametric Weather Index Insurance Pricer (HDD/CDD, Wind, Drought) + LM Studio."""

from __future__ import annotations

import json
import random
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import List, Sequence, Tuple


@dataclass(frozen=True)
class ParametricContract:
    name: str
    index_type: str  # "HEAT_CDD", "DROUGHT_RAIN", "WIND_CAT"
    trigger: float
    exhaustion: float  # payout scales linearly from trigger to exhaustion
    max_payout: float
    index_mean: float
    index_std: float
    direction: str = "ABOVE"  # "ABOVE" (heat/wind) or "BELOW" (drought rainfall)
    risk_load: float = 0.22


@dataclass(frozen=True)
class ParametricQuote:
    name: str
    index_type: str
    trigger_prob: float
    expected_payout: float
    p95_payout: float
    rate_on_line: float
    gross_premium: float


def price_parametric_contract(c: ParametricContract, n_sims: int = 2000, seed: int = 42) -> ParametricQuote:
    """Monte Carlo pricing of a linear-exit parametric weather index contract."""
    if c.max_payout <= 0.0 or c.index_std <= 0.0:
        raise ValueError("max_payout and index_std must be positive")
    if c.direction not in ("ABOVE", "BELOW"):
        raise ValueError("direction must be 'ABOVE' or 'BELOW'")
    if c.direction == "ABOVE" and c.exhaustion <= c.trigger:
        raise ValueError("For ABOVE triggers, exhaustion must exceed trigger")
    if c.direction == "BELOW" and c.exhaustion >= c.trigger:
        raise ValueError("For BELOW triggers, exhaustion must be below trigger")

    rng = random.Random(seed)
    payouts: List[float] = []
    triggers = 0
    span = abs(c.exhaustion - c.trigger)

    for _ in range(n_sims):
        obs = max(0.0, rng.gauss(c.index_mean, c.index_std))
        if c.direction == "ABOVE":
            excess = max(0.0, obs - c.trigger)
        else:
            excess = max(0.0, c.trigger - obs)
        if excess > 0.0:
            triggers += 1
        frac = min(1.0, excess / span)
        payouts.append(frac * c.max_payout)

    payouts.sort()
    exp_pay = sum(payouts) / n_sims
    p95 = payouts[min(n_sims - 1, int(0.95 * (n_sims - 1)))]
    gross = exp_pay * (1.0 + c.risk_load)
    rol = gross / c.max_payout

    return ParametricQuote(
        name=c.name,
        index_type=c.index_type,
        trigger_prob=triggers / n_sims,
        expected_payout=exp_pay,
        p95_payout=p95,
        rate_on_line=rol,
        gross_premium=gross,
    )


def query_lm_studio_weather_brief(
    quotes: Sequence[ParametricQuote],
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 8.0,
) -> Tuple[str, str]:
    """Query local LM Studio for a climate parametric underwriting & basis-risk brief."""
    tot_prem = sum(q.gross_premium for q in quotes)
    fallback = (
        f"Offline Deterministic Parametric Weather Brief: Priced {len(quotes)} index contracts totaling "
        f"${tot_prem:,.0f} gross premium across heatwave, drought, and windstorm triggers. "
        f"Parametric settlement eliminates loss-adjustment lag; monitor basis risk between station index and insured site."
    )
    items = [f"{q.name}(P_trig={q.trigger_prob*100:.1f}%,RoL={q.rate_on_line*100:.1f}%,Prem=${q.gross_premium:,.0f})" for q in quotes]
    prompt = f"You are a Climate Reinsurance Actuary. Summarize these parametric weather quotes in 3 crisp sentences: {', '.join(items)}."
    payload = json.dumps(
        {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2, "max_tokens": 180}
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"].strip()
            if text:
                return text, "lm_studio_live"
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        pass
    return fallback, "offline_fallback"


def demo_parametric_contracts() -> List[ParametricContract]:
    return [
        ParametricContract("Ontario Summer Heat CDD", "HEAT_CDD", trigger=340.0, exhaustion=460.0, max_payout=500_000.0, index_mean=290.0, index_std=55.0, direction="ABOVE"),
        ParametricContract("Prairie Wheat Drought Rain", "DROUGHT_RAIN", trigger=180.0, exhaustion=90.0, max_payout=750_000.0, index_mean=235.0, index_std=48.0, direction="BELOW"),
        ParametricContract("Atlantic Hurricane Wind", "WIND_CAT", trigger=120.0, exhaustion=185.0, max_payout=2_000_000.0, index_mean=88.0, index_std=26.0, direction="ABOVE"),
    ]
