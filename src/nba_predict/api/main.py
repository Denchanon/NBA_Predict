"""FastAPI app (Step 3.3).

Run: uvicorn nba_predict.api.main:app --reload   then open /docs
"""
from fastapi import FastAPI

app = FastAPI(title="NBA Predict")


@app.get("/health")
def health():
    return {"status": "ok"}


# TODO: GET /championship-odds
# TODO: GET /predict?home=BOS&away=LAL
# TODO: GET /teams/{abbr}/history
