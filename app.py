from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import io, csv
from typing import Dict

from schemas import PredictRequest
from engine import predict_survival_curve, summarize_points, risk_score, recs_from_payload

app = FastAPI(title="OncoRehab AI (Prototype)", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.post("/predict")
def predict(req: PredictRequest) -> Dict:
    p = req.model_dump()
    months, surv = predict_survival_curve(p, months=60)
    p12, p36, p60 = summarize_points(months, surv)
    score, weights = risk_score(p)
    recs = recs_from_payload(p, p12, p36, p60)
    return {
        "p_12m": round(p12, 3),
        "p_36m": round(p36, 3),
        "p_60m": round(p60, 3),
        "curve_months": months,
        "curve_survival": [round(x, 3) for x in surv],
        "risk_factors": {k: round(v, 3) for k, v in weights.items()},
        "recommendations": recs
    }

@app.post("/batch_predict")
def batch_predict(file: UploadFile = File(...)) -> Dict:
    content = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))
    out = []
    for row in reader:
        p = {
            "age": int(row["age"]),
            "sex": row.get("sex", "male"),
            "rt_dose_gy": float(row["rt_dose_gy"]),
            "days_since_rt": int(row["days_since_rt"]),
            "arch": row["arch"],
            "bone_type": row["bone_type"],
            "grafting": str(row["grafting"]).lower() in ("1","true","yes"),
            "thread_design": row["thread_design"],
            "primary_site": row["primary_site"],
            "diabetes": str(row.get("diabetes","false")).lower() in ("1","true","yes"),
            "smoker": str(row.get("smoker","false")).lower() in ("1","true","yes"),
        }
        months, surv = predict_survival_curve(p, months=60)
        p12, p36, p60 = summarize_points(months, surv)
        recs = recs_from_payload(p, p12, p36, p60)
        out.append({
            "age": p["age"],
            "sex": p["sex"],
            "p_12m": round(p12, 3),
            "p_36m": round(p36, 3),
            "p_60m": round(p60, 3),
            "recommendations": "; ".join(recs),
        })
    return {"count": len(out), "results": out}
