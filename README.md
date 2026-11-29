# HealthMatch AI

IS 517 class project. Predicts a person's yearly medical spending from their health answers, then ranks 2026
Illinois Marketplace plans by expected yearly cost. Plain-language overview: [HANDOVER.md](HANDOVER.md).

> Research prototype for IS 517. Estimates use MEPS 2023 + 2024 spending (2024 dollars) and 2026 Illinois
> Marketplace plans under stated assumptions. Not insurance or medical advice.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,app]"
```

## Run the app

```bash
PYTHONPATH=src streamlit run app/streamlit_app.py
```

Opens at http://localhost:8501. Four sections: your profile, your care outlook, your best plans, why this
result. Pick a sample person to try it. The app stores nothing and logs no answers; it runs only on your machine.

## Rebuild everything from the raw data

```bash
PYTHONPATH=src python -m healthmatch.pipeline    # about 1 hour
pytest                                          # all checks
```

What each model file is for: [artifacts/models/README.md](artifacts/models/README.md).
Results: [reports/results.md](reports/results.md). Decisions: [SUMMARY.md](SUMMARY.md). Steps: [STEPS.md](STEPS.md).
