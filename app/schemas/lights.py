from pydantic import BaseModel, Field


class BrightnessRequest(BaseModel):
    percent: int = Field(..., ge=1, le=100, examples=[50])


class ColorRequest(BaseModel):
    color: str = Field(..., min_length=1, examples=["red"])
