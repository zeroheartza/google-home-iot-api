"""
Run:
    uvicorn app.main:app --reload                 # http://127.0.0.1:8000
    uvicorn app.main:app --host 0.0.0.0           # reachable from the LAN (set IOT_API_KEY)

Interactive docs: http://127.0.0.1:8000/docs
"""
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.security import verify_api_key
from app.routers import ac, general, lights
from app.services.assistant import AssistantError, AssistantNotAuthorized

app = FastAPI(
    title="Google Home IoT API",
    description="Control lights and air conditioner linked to Google Home.",
    version="1.0.0",
    dependencies=[Depends(verify_api_key)],
)

app.include_router(general.router)
app.include_router(lights.router)
app.include_router(ac.router)


@app.exception_handler(AssistantNotAuthorized)
def not_authorized_handler(request: Request, exc: AssistantNotAuthorized):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(AssistantError)
def assistant_error_handler(request: Request, exc: AssistantError):
    return JSONResponse(status_code=502, content={"detail": f"Google Assistant error: {exc}"})
