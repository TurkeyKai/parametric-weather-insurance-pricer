# Parametric Weather & Climate Index Insurance Pricer (`parametric-weather-insurance-pricer`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency** climate InsurTech pricing engine for **parametric weather contracts** (Ontario Heat CDD, Prairie Drought Rainfall, Atlantic Hurricane Wind) computing trigger probabilities, expected payouts, **Rate-on-Line (RoL)**, and native **local LM Studio (`http://localhost:1234/v1`)** underwriting briefs.  
> 零依赖气候指数与参数型保险定价引擎：涵盖安省高温 CDD、草原干旱降雨量与大西洋飓风风速触发器，计算触发概率、期望赔付、费率（RoL）并原生接入本地 **LM Studio** 出具核保简报。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/parametric-weather-insurance-pricer.git
cd parametric-weather-insurance-pricer
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m parametric_weather --report docs/sample_weather_report.html
open docs/sample_weather_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
