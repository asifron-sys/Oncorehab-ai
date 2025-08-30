from pydantic import BaseModel, Field
from typing import Literal

Arch = Literal["maxilla", "mandible"]
BoneType = Literal["native", "fibula_flap"]
ThreadDesign = Literal["active", "passive"]
PrimarySite = Literal["tongue_floor", "buccal_mucosa", "gingiva", "other"]

class PredictRequest(BaseModel):
    age: int = Field(..., ge=18, le=100)
    sex: Literal["male", "female", "other"] = "male"
    rt_dose_gy: float = Field(..., ge=0, le=120)
    days_since_rt: int = Field(..., ge=0, le=3650)
    arch: Arch
    bone_type: BoneType
    grafting: bool
    thread_design: ThreadDesign
    primary_site: PrimarySite
    diabetes: bool = False
    smoker: bool = False
