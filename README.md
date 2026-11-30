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

Opens at http://localhost:8501. A step-by-step guide: start page, 2 question steps, then Tasks 1 to 5 one per page. Press Next to move on; pick a made-up
sample person if you just want to see how it works. The app stores nothing and runs only on your machine.

## Host it (Streamlit Community Cloud, private)

1. Go to https://share.streamlit.io, sign in with the GitHub account that owns this repo, allow access to private repos.
2. **Create app** -> deploy from GitHub: repo `anishakango/HealthMatchAI`, branch `main`,
   main file `app/streamlit_app.py`.
3. **Advanced settings**: Python **3.13**. No secrets needed.
4. **Deploy**. It installs `requirements.txt` (versions pinned to the saved models) and takes a few minutes.
5. Keep it private: in the app's **Share** / sharing settings, check it is not public, then invite viewers by
   email (instructor, classmates).

Every push to `main` redeploys. The app sleeps when unused; the first visit wakes it in about 30 seconds.

## Rebuild everything from the raw data

```bash
PYTHONPATH=src python -m healthmatch.pipeline    # about 1 hour
pytest                                          # all checks
```

What each model file is for: [artifacts/models/README.md](artifacts/models/README.md).
Results: [reports/results.md](reports/results.md). Decisions: [SUMMARY.md](SUMMARY.md). Steps: [STEPS.md](STEPS.md).
