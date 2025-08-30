from math import exp

def risk_score(p):
    w = {}; s = 0.0
    s += 0.3; w["intercept"] = 0.3
    dose = (p["rt_dose_gy"] - 50.0) / 10.0; s += 0.25 * dose; w["rt_dose"] = 0.25 * dose
    time = p["days_since_rt"] / 180.0; s += -0.10 * time; w["time_since_rt"] = -0.10 * time
    if p["arch"] == "mandible": s += 0.10; w["arch_mandible"] = 0.10
    else: w["arch_mandible"] = 0.0
    if p["bone_type"] == "fibula_flap": s += 0.20; w["fibula_flap"] = 0.20
    else: w["fibula_flap"] = 0.0
    if p["grafting"]: s += -0.35; w["grafting_yes"] = -0.35
    else: w["grafting_yes"] = 0.0
    if p["thread_design"] == "active": s += -0.08; w["thread_active"] = -0.08
    else: w["thread_active"] = 0.0
    if p["primary_site"] == "tongue_floor": s += 0.08; w["primary_tongue_floor"] = 0.08
    else: w["primary_tongue_floor"] = 0.0
    if p.get("diabetes", False): s += 0.12; w["diabetes"] = 0.12
    else: w["diabetes"] = 0.0
    if p.get("smoker", False): s += 0.18; w["smoker"] = 0.18
    else: w["smoker"] = 0.0
    return s, w

def predict_survival_curve(payload, months=60):
    s, _ = risk_score(payload)
    k = 1.4; eta = 50.0
    xs = list(range(1, months + 1))
    mult = exp(s)
    surv = []
    for m in xs:
        H = ((m / eta) ** k) * mult
        S = exp(-H)
        surv.append(max(0.0, min(1.0, S)))
    return xs, surv

def summarize_points(months, surv):
    def near(mm):
        if mm in months:
            i = months.index(mm); return surv[i]
        return surv[min(len(surv)-1, mm-1)]
    return near(12), near(36), near(60)

def recs_from_payload(p, p12, p36, p60):
    recs = []
    if p["rt_dose_gy"] >= 63: recs.append("High-dose RT (≥63 Gy): consider grafting and delayed placement if feasible.")
    if p["days_since_rt"] < 180: recs.append("Very early post-RT (<6 months): elevated risk; consider postponing placement.")
    if p["bone_type"] == "fibula_flap": recs.append("Fibula flap site: plan for additional stabilization and careful loading.")
    if not p["grafting"]: recs.append("No grafting selected: model suggests grafting could be protective in irradiated bone.")
    if p["arch"] == "mandible": recs.append("Mandible: monitor closely for ORN risk and loading forces.")
    if p12 < 0.80: recs.append("Predicted 12-month survival below 80%: reassess timing/materials and optimize risk factors.")
    if p.get("smoker", False): recs.append("Smoking cessation strongly advised before implant placement.")
    if p.get("diabetes", False): recs.append("Optimize glycemic control pre-op to improve outcomes.")
    if p["thread_design"] == "active": recs.append("Active thread selected: proceed with controlled torque and staged loading.")
    else: recs.append("Passive thread: consider primary stability strategies (osteotomy, undersizing).")
    return recs
