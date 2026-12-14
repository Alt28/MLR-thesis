from pathlib import Path
from typing import Literal
from fastapi import APIRouter, Request, UploadFile, File, Form, Query, HTTPException
from fastapi.responses import FileResponse
from ..schemas.requests import AnalysisRequest, CloudImportRequest, ConfigRequest, ReviewRequest, TrainingRequest
from ..config import PROJECT_ROOT, MAX_UPLOAD_BYTES
from src.config import ResearchConfig, PREDICTORS, TARGET
from src.step1_dataset_collection import inspect_dataset_bytes, write_templates

router = APIRouter(prefix="/api")


@router.get("/health")
def health():
    return {"status": "ok", "application": "transit-lab", "version": "2.0.0"}


@router.get("/schema")
def schema():
    return {"predictors": PREDICTORS, "target": TARGET, "defaults": ResearchConfig().to_dict(), "max_upload_mb": MAX_UPLOAD_BYTES // (1024 * 1024)}


@router.get("/templates/{extension}")
def template(extension: str):
    if extension not in ("csv", "xlsx"): raise HTTPException(404, "Template not found.")
    write_templates(PROJECT_ROOT / "data")
    path = PROJECT_ROOT / "data" / f"transportation_template.{extension}"
    return FileResponse(path, filename=path.name)


@router.get("/experiments")
def experiments(request: Request):
    return request.app.state.store.list()


@router.post("/experiments/match")
def match_runs(payload: dict, request: Request):
    values = payload.get("values") or {}
    if not isinstance(values, dict) or not all(isinstance(v, list) for v in values.values()):
        raise HTTPException(422, "values must map each categorical predictor to a list of values.")
    mode = payload.get("transport_mode", "unknown")
    return request.app.state.store.match({k: v[:5000] for k, v in values.items()}, mode if mode in ("bus", "train") else "unknown")


@router.post("/datasets/inspect")
async def inspect_dataset(file: UploadFile = File(...)):
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(content) > MAX_UPLOAD_BYTES: raise HTTPException(413, "The dataset exceeds the 25 MB upload limit.")
    if not content: raise ValueError("Choose a nonempty dataset.")
    from starlette.concurrency import run_in_threadpool
    return await run_in_threadpool(inspect_dataset_bytes, file.filename or "dataset.csv", content)


@router.get("/datasets/library")
def dataset_library():
    from ..services.dataset_library import entries
    return entries()


@router.get("/datasets/library/{dataset_id}")
def library_file(dataset_id: str):
    from ..services.dataset_library import dataset_path
    try:
        path = dataset_path(dataset_id)
    except FileNotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
    return FileResponse(path, filename=path.name)


@router.post("/experiments", status_code=201)
async def upload(request: Request, file: UploadFile = File(...)):
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(content) > MAX_UPLOAD_BYTES: raise HTTPException(413, "The dataset exceeds the 25 MB upload limit.")
    if not content: raise ValueError("Choose a nonempty recorded dataset.")
    # Run parsing in a thread, keeping the API responsive while Excel is read.
    from starlette.concurrency import run_in_threadpool
    return await run_in_threadpool(request.app.state.store.create, file.filename or "dataset.csv", content)


@router.get("/experiments/{sid}")
def experiment(sid: str, request: Request):
    store = request.app.state.store
    with store.lock: return store.summary(store.get(sid))


@router.get("/experiments/{sid}/status")
def experiment_status(sid: str, request: Request):
    """Small progress check for polling while training runs (the full summary is large)."""
    store = request.app.state.store
    with store.lock:
        s = store.get(sid)
        return {"id": sid, "status": s["status"], "error": s.get("error"), "revision": s["revision"]}


@router.post("/experiments/{sid}/interaction-breakdown")
def interaction_breakdown(sid: str, payload: dict, request: Request):
    """The interaction terms applied to one observation's six predictor values.

    The main fields describe the saved Enhanced MLR (after IQR control). `interaction_only` describes SOP 2 on its
    own: the interaction terms added to the Traditional MLR, with the values used as entered.
    """
    import pandas as pd
    from src.config import NUMERICAL
    values = payload.get("values") if isinstance(payload, dict) else None
    if not isinstance(values, dict):
        raise HTTPException(422, "Send the observation's predictor values.")
    missing = [p for p in PREDICTORS if values.get(p) in (None, "")]
    if missing:
        raise HTTPException(422, "Missing predictor values: " + ", ".join(missing) + ".")
    row = {}
    for p in PREDICTORS:
        if p in NUMERICAL:
            try:
                row[p] = float(values[p])
            except (TypeError, ValueError):
                raise HTTPException(422, f"{p} must be a number.")
        else:
            row[p] = str(values[p])
    store = request.app.state.store
    with store.lock:
        s = store.get(sid)
        if s.get("result") is None:
            raise HTTPException(409, "Train both models to view the interaction terms.")
        models = s["result"].models
        only = (getattr(s["result"], "study", None) or {}).get("interaction_model")
    data = pd.DataFrame([row])
    try:
        return {**models.interaction_breakdown(data), "interaction_only": only.interaction_breakdown(data) if only is not None else None}
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


@router.post("/cloud-import", status_code=201)
async def cloud_import(payload: CloudImportRequest, request: Request):
    from ..services.cloud_import import fetch_dataset
    from starlette.concurrency import run_in_threadpool
    name, content = await fetch_dataset(payload.url, payload.provider)
    return await run_in_threadpool(request.app.state.store.create, name, content)


@router.put("/experiments/{sid}/config")
def configuration(sid: str, payload: ConfigRequest, request: Request):
    return request.app.state.store.configure(sid, payload)


@router.put("/experiments/{sid}/reviews")
def review(sid: str, payload: ReviewRequest, request: Request):
    return request.app.state.store.review(sid, payload)


@router.post("/experiments/{sid}/train", status_code=202)
def train(sid: str, payload: TrainingRequest, request: Request):
    return request.app.state.store.train(sid, payload)


@router.post("/experiments/{sid}/analyze", status_code=202)
def analyze(sid: str, payload: AnalysisRequest, request: Request):
    return request.app.state.store.analyze(sid, payload)  # go to ExperimentStore.analyze() in experiments.py (Stop 47)


@router.post("/experiments/{sid}/predict")
async def predict(sid: str, request: Request, file: UploadFile = File(...), revision: int | None = Form(None, ge=1),
                  transport_mode: Literal["unknown", "bus", "train"] = Form("unknown"), inputs_available: bool = Form(False)):
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(content) > MAX_UPLOAD_BYTES: raise HTTPException(413, "The prediction dataset exceeds the 25 MB upload limit.")
    if not content: raise ValueError("Choose a nonempty prediction dataset.")
    from starlette.concurrency import run_in_threadpool
    return await run_in_threadpool(
        request.app.state.store.predict, sid, file.filename or "prediction.csv", content, revision, transport_mode, inputs_available)


@router.get("/experiments/{sid}/tables/{name}")
def table(sid: str, name: str, request: Request, search: str = "", offset: int = Query(0, ge=0), limit: int = Query(25, ge=1, le=200), transport_mode: Literal["all", "bus", "train", "unspecified"] = "all"):
    return request.app.state.store.table(sid, name, search, offset, limit, transport_mode)


@router.get("/experiments/{sid}/records/{record_id:path}")
def record(sid: str, record_id: str, request: Request):
    return request.app.state.store.record(sid, record_id)


@router.get("/experiments/{sid}/figures/{name}")
def figure(sid: str, name: str, request: Request, theme: Literal["light", "dark"] = "light"):
    return FileResponse(request.app.state.store.figure(sid, name, theme), media_type="image/png")


@router.get("/experiments/{sid}/download/{kind}")
def download(sid: str, kind: str, request: Request, table: str | None = None):
    path = request.app.state.store.artifact(sid, kind, table)
    return FileResponse(path, filename=path.name)
