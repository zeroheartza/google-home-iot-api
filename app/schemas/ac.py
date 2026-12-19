from enum import Enum

from pydantic import BaseModel, Field


class ACMode(str, Enum):
    cool = "cool"
    heat = "heat"
    dry = "dry"
    fan = "fan"
    auto = "auto"


class TemperatureRequest(BaseModel):
    degrees: int = Field(..., ge=16, le=30, examples=[25])


class ModeRequest(BaseModel):
    mode: ACMode
