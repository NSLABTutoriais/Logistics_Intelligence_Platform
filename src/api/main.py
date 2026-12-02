from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, StrictInt, StrictFloat, StrictStr
from src.inferencia import InferenceService

class Pickup(BaseModel):
    model_config=ConfigDict(extra='forbid')
    region_id: StrictInt
    aoi_type: StrictInt
    courier_id: StrictInt
    lng: StrictFloat
    lat: StrictFloat
    accept_time: StrictStr
    time_window_start: StrictStr
    time_window_end: StrictStr

@asynccontextmanager
async def lifespan(app):
    app.state.service=InferenceService(Path(__file__).resolve().parents[2]/'models/random_forest_d')
    try:
        yield
    finally:
        del app.state.service

app=FastAPI(title='NSLAB Logistics',lifespan=lifespan)
@app.get('/health')
def health(request: Request):
    return {'status':'ok','model_loaded':hasattr(request.app.state,'service')}
@app.get('/model/info')
def info(request: Request):
    s=request.app.state.service
    return {'model_id':s.metadata['model_id'],'run_id':s.metadata['run_id'],'score_calibration':s.contract['score_calibration']}
@app.post('/predict')
def predict(payload: Pickup, request: Request):
    try: return request.app.state.service.predict(payload.model_dump())
    except (ValueError,TypeError,KeyError) as exc: raise HTTPException(status_code=422,detail=str(exc)) from exc
