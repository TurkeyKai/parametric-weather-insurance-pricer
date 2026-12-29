"""Unit tests for parametric_weather."""

from __future__ import annotations

import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from parametric_weather import (
    ParametricContract,
    demo_parametric_contracts,
    generate_html_report,
    price_parametric_contract,
    query_lm_studio_weather_brief,
)


class _MockHTTPResponse:
    def __init__(self, payload: dict) -> None:
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> "_MockHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class TestParametricWeather(unittest.TestCase):
    def test_lower_trigger_increases_above_contract_premium(self) -> None:
        tight = ParametricContract("Tight", "HEAT_CDD", 380.0, 480.0, 500_000.0, 300.0, 50.0, "ABOVE")
        loose = ParametricContract("Loose", "HEAT_CDD", 320.0, 420.0, 500_000.0, 300.0, 50.0, "ABOVE")
        q_tight = price_parametric_contract(tight, n_sims=1500, seed=42)
        q_loose = price_parametric_contract(loose, n_sims=1500, seed=42)
        self.assertGreater(q_loose.expected_payout, q_tight.expected_payout)
        self.assertGreater(q_loose.trigger_prob, q_tight.trigger_prob)

    def test_drought_below_trigger_pays_positive_expected_loss(self) -> None:
        drought = demo_parametric_contracts()[1]
        q = price_parametric_contract(drought, n_sims=1500, seed=7)
        self.assertGreater(q.expected_payout, 0.0)
        self.assertGreater(q.gross_premium, q.expected_payout)
        self.assertLessEqual(q.p95_payout, drought.max_payout)

    def test_gross_premium_matches_risk_load_formula(self) -> None:
        c = demo_parametric_contracts()[0]
        q = price_parametric_contract(c, n_sims=1000, seed=11)
        self.assertAlmostEqual(q.gross_premium, q.expected_payout * (1.0 + c.risk_load), places=6)

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        quotes = [price_parametric_contract(c, n_sims=500, seed=5) for c in demo_parametric_contracts()]
        mock_resp = _MockHTTPResponse({"choices": [{"message": {"content": "Windstorm RoL is attractive; verify weather station distance."}}]})
        with patch("urllib.request.urlopen", return_value=mock_resp):
            txt, mode = query_lm_studio_weather_brief(quotes)
        self.assertEqual(mode, "lm_studio_live")
        self.assertIn("Windstorm", txt)

        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            fb, mode_fb = query_lm_studio_weather_brief(quotes)
        self.assertEqual(mode_fb, "offline_fallback")
        self.assertIn("Offline Deterministic", fb)

    def test_invalid_trigger_exhaustion_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            price_parametric_contract(ParametricContract("Bad", "HEAT", 400.0, 350.0, 100_000.0, 300.0, 40.0, "ABOVE"))

    def test_warm_svg_html_report_generation(self) -> None:
        quotes = [price_parametric_contract(c, n_sims=400, seed=42) for c in demo_parametric_contracts()]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "weather.html"
            doc = generate_html_report(quotes, "Brief", "offline_fallback", output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Parametric Weather", doc)


if __name__ == "__main__":
    unittest.main()
