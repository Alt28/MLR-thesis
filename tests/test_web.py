"""Temporary artificial fixtures verify the local HTTP workflow, never thesis results."""
import time
from io import BytesIO
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from backend.app.main import create_app


@pytest.fixture
def web(tmp_path):
    with TestClient(create_app(tmp_path / "web")) as client:
        yield client


def upload(web, data, declare=False):
    result = web.post("/api/experiments", files={"file": ("ARTIFICIAL_TEST.csv", data.to_csv(index=False).encode(), "text/csv")})
    assert result.status_code == 201, result.text
    state = result.json()
    if declare:
        config = {**state['config'], 'observed_targets_confirmed': True, 'prediction_inputs_available': True,
                  'research_notes': {'transport_mode': 'bus'}}
        result = web.put('/api/experiments/' + state['id'] + '/config', json={'revision': state['revision'], 'config': config})
        assert result.status_code == 200, result.text
        state = result.json()
    return state


def wait_for_job(web, sid):
    for _ in range(150):
        result = web.get(f"/api/experiments/{sid}").json()
        if result["status"] != "running": return result
        time.sleep(.05)
    pytest.fail("Training job timed out")


def test_validation_and_templates(web, fixture_data):
    assert web.get("/api/health").json()["application"] == "transit-lab"
    assert web.get("/api/templates/xlsx").status_code == 200
    assert "Station / Stop" in web.get("/api/templates/csv").text
    bad = web.post("/api/experiments", files={"file": ("bad.csv", b"wrong\n123", "text/csv")})
    assert bad.status_code == 400 and "Missing required" in bad.text
    assert web.get("/api/not-a-real-route").status_code == 404
    assert web.post("/api/experiments", headers={"Origin": "https://external.example"}, files={"file": ("a.csv", b"x")}).status_code == 403
    assert web.post("/api/experiments", files={"file": ("corrupt.xlsx", b"not an Excel archive")}).status_code == 400


@pytest.mark.parametrize("extension", ["csv", "xlsx"])
@pytest.mark.parametrize("target", [None, "", "   ", "omitted"])
def test_blank_wait_upload_is_prediction_without_creating_training_run(web, fixture_data, extension, target):
    data = fixture_data.head(1).copy()
    if target == "omitted":
        data = data.drop(columns="Actual Waiting Time")
    else:
        data["Actual Waiting Time"] = target
    stream = BytesIO()
    if extension == "xlsx":
        data.to_excel(stream, index=False)
        content = stream.getvalue()
    else:
        content = data.to_csv(index=False).encode()
    files = {"file": (f"unknown_wait.{extension}", content)}
    inspected = web.post("/api/datasets/inspect", files=files)
    assert inspected.status_code == 200, inspected.text
    assert {k: inspected.json()[k] for k in ("purpose", "rows", "recorded_waits", "unknown_waits", "target_column_present")} == {"purpose": "prediction", "rows": 1, "recorded_waits": 0,
                                "unknown_waits": 1, "target_column_present": target != "omitted"}
    assert web.get("/api/experiments").json() == []
    # Accepting a prediction upload never relaxes the labeled-training requirement.
    assert web.post("/api/experiments", files=files).status_code == 400
    assert web.get("/api/experiments").json() == []


def test_inspection_rejects_mixed_targets_and_missing_predictors_but_keeps_real_zero(web, fixture_data):
    def inspect(data):
        return web.post("/api/datasets/inspect", files={"file": ("test.csv", data.to_csv(index=False).encode())})
    data = fixture_data.copy()
    data["Actual Waiting Time"] = 0
    assert inspect(data).json()["purpose"] == "training"
    data["Actual Waiting Time"] = [0] + [None] * (len(data) - 1)
    response = inspect(data)
    assert response.status_code == 400 and "Separate rows" in response.text
    data["Actual Waiting Time"] = "not measured"
    assert inspect(data).status_code == 400
    data["Actual Waiting Time"] = None
    missing = inspect(data.drop(columns="Vehicle Frequency"))
    assert missing.status_code == 400 and "Vehicle Frequency" in missing.text
    data["Passenger Volume"] = None
    preview = inspect(data)
    assert preview.status_code == 200
    assert preview.json()["purpose"] == "source_review"
    assert preview.json()["missing_predictors"] == {"Passenger Volume": len(data)}
    assert web.post("/api/experiments", files={"file": ("test.csv", data.to_csv(index=False).encode())}).status_code == 400
    assert web.get("/api/experiments").json() == []


def test_deployment_allows_configured_frontend_origin(monkeypatch, tmp_path):
    monkeypatch.setenv("MLR_ALLOWED_ORIGINS", "https://mlr-sigma.vercel.app")
    with TestClient(create_app(tmp_path / "public")) as client:
        assert client.get("/api/experiments").status_code == 200
        assert client.post(
            "/api/experiments",
            headers={"Origin": "https://mlr-sigma.vercel.app"},
            files={"file": ("bad.csv", b"invalid\nvalue", "text/csv")},
        ).status_code == 400
        assert client.post(
            "/api/experiments",
            headers={"Origin": "https://other.example"},
            files={"file": ("bad.csv", b"invalid\nvalue", "text/csv")},
        ).status_code == 403


def test_complete_web_workflow(web, fixture_data):
    labeled = fixture_data.copy()
    labeled['Transport Mode'] = 'Bus'
    labeled['Station ID'] = ['ST-01', 'ST-02'] * (len(labeled) // 2)
    s = upload(web, labeled, declare=True)
    base = f"/api/experiments/{s['id']}"
    assert s["metrics"] == [] and s["approved"] is False
    assert web.get(base + "/tables/dataset?limit=5").json()["total"] == 80
    assert web.post(base + "/train", json={"revision": 2, "selection": "enhanced"}).status_code == 409
    assert web.post(base + "/train", json={"revision": 2, "selection": "baseline"}).status_code == 202
    s = wait_for_job(web, s["id"])
    assert s["trained"] == ["Baseline MLR"]
    assert not s["export_ready"]
    config = s["config"]
    from conftest import classification_config
    approved = classification_config().to_dict()
    for key in ('category_severity', 'numerical_directions', 'classification_approved'):
        config[key] = approved[key]
    config['research_notes']['classification_rationale'] = 'Artificial approval fixture'
    s = web.put(base + "/config", json={"revision": 2, "config": config, "approve_interactions": True}).json()
    assert s["revision"] == 3 and s["trained"] == []
    assert web.post(base + "/train", json={"revision": 2}).status_code == 409
    assert web.post(base + "/train", json={"revision": 3}).status_code == 202
    s = wait_for_job(web, s["id"])
    assert s["status"] == "complete", s.get("error")
    assert len(s["metrics"]) == 2 and len(s["figures"]) == 12
    assert len(s["mode_metrics"]) == 2
    assert s["station_aggregation"]["available"] and s["station_aggregation"]["station_count"] == 3
    station_rows = web.get(base + "/tables/station_summary").json()
    assert station_rows["total"] == 3
    assert sum(row["Test Records"] for row in station_rows["rows"]) == s["test"]
    assert web.get(base + "/download/csv?table=mode_metrics").status_code == 200
    assert s["study_available"] and len(s["study_metrics"]) == 4
    bus = web.get(base + "/tables/predictions?transport_mode=bus").json()
    train = web.get(base + "/tables/predictions?transport_mode=train").json()
    assert bus["total"] == s["transport"]["test_counts"]["bus"]
    assert train["total"] == s["transport"]["test_counts"]["train"]
    assert bus["total"] + train["total"] == s["test"]
    assert all(row["Transport Mode"] == "Bus" for row in bus["rows"])
    assert all(row["Transport Mode"] == "Train" for row in train["rows"])
    assert web.get(base + "/tables/predictions?transport_mode=unspecified").json()["total"] == 0
    assert web.get(base + "/tables/predictions?transport_mode=ferry").status_code == 422
    assert web.get(base + "/tables/coefficients?transport_mode=bus").status_code == 400
    assert web.get(base).json()["metrics"] == s["metrics"]
    assert s["provenance"]["status"] == "undocumented"
    assert web.get(base + "/tables/study_predictions").json()["total"] == 16
    assert web.get(base + "/download/csv?table=study_comparisons").status_code == 200
    assert "Pending configuration" not in s["distribution"]
    for kind in ["excel", "bundle", "config", "reviews", "methodology"]:
        assert web.get(base + "/download/" + kind).status_code == 200
    assert "Methodology as implemented" in web.get(base + "/download/methodology").text
    assert web.get(base + "/download/csv?table=predictions").status_code == 200
    assert web.get(base + "/figures/rmse").headers["content-type"] == "image/png"
    from PIL import Image
    from io import BytesIO
    dark_figure = web.get(base + "/figures/rmse?theme=dark")
    light_figure = web.get(base + "/figures/rmse")
    assert max(Image.open(BytesIO(dark_figure.content)).getpixel((0, 0))[:3]) < 60
    assert min(Image.open(BytesIO(light_figure.content)).getpixel((0, 0))[:3]) > 240
    assert web.get(base + "/download/csv?table=../../metadata").status_code == 404
    assert web.get(base + "/tables/classification").json()["total"] == 16
    target_free = labeled.drop(columns=["Actual Waiting Time"]).to_csv(index=False).encode()
    forecast = web.post(base + "/predict", data={"transport_mode":"bus", "inputs_available":"true"}, files={"file": ("future.csv", target_free, "text/csv")})
    assert forecast.status_code == 200, forecast.text
    summary = forecast.json()["sop_summary"]
    # The run reports which uploaded categories it has never seen, so the page can pick a covering run.
    stations = sorted(labeled["Station / Stop"].astype(str).unique().tolist())
    matched = web.post("/api/experiments/match", json={"values": {"Station / Stop": stations + ["NEVER TRAINED"]}, "transport_mode": "bus"}).json()
    mine = next(m for m in matched if m["id"] == s["id"])
    assert mine["missing"].get("Station / Stop") == ["NEVER TRAINED"] and mine["missing_count"] == 1
    covered = web.post("/api/experiments/match", json={"values": {"Station / Stop": stations}, "transport_mode": "bus"}).json()
    assert next(m for m in covered if m["id"] == s["id"])["missing_count"] == 0
    assert summary["rows"] == len(labeled) and {p["predictor"] for p in summary["sop1"]} <= {"Passenger Volume", "Vehicle Frequency"}
    waits = summary["sop1_waits"]
    assert waits is not None and waits["capped_rows"] >= 0 and waits["mean_abs_change"] >= 0
    assert "Traditional Predicted Waiting Time" in forecast.json()["columns"]
    assert summary["sop2"]["mean_abs_difference"] >= 0 and sum(summary["sop3"]["enhanced_counts"].values()) == len(labeled)
    assert summary["sop3"]["same_condition_pct"] is None or 0 <= summary["sop3"]["same_condition_pct"] <= 100
    denied = web.post(base + "/predict", files={"file": ("future.csv", target_free)})
    assert denied.status_code == 400 and "prediction time" in denied.text
    wrong_mode = web.post(base + "/predict", data={"transport_mode": "train", "inputs_available": "true"},
                          files={"file": ("future.csv", target_free)})
    assert wrong_mode.status_code == 400 and "does not match" in wrong_mode.text
    unknown = labeled.drop(columns="Actual Waiting Time").copy()
    unknown["Station / Stop"] = "UNSEEN"
    denied = web.post(base + "/predict", data={"transport_mode": "bus", "inputs_available": "true"},
                      files={"file": ("unknown.csv", unknown.to_csv(index=False).encode())})
    assert denied.status_code == 400 and "Unseen station" in denied.text
    assert len(forecast.json()["rows"]) == len(labeled)
    assert "Enhanced Predicted Waiting Time" in forecast.json()["columns"]
    assert forecast.json()["station_aggregation"]["station_count"] == 3
    assert "Actual Waiting Time" not in forecast.json()["columns"]
    before_forecast = web.get(base).json()
    for extension in ("csv", "xlsx"):
        blank = labeled.copy()
        blank["Actual Waiting Time"] = [None, "", "  ", "\t"] * (len(blank) // 4)
        stream = BytesIO()
        if extension == "xlsx":
            blank.to_excel(stream, index=False)
            content = stream.getvalue()
        else:
            content = blank.to_csv(index=False).encode()
        predicted = web.post(base + "/predict", data={"revision": s["revision"], "transport_mode":"bus", "inputs_available":"true"},
                             files={"file": (f"blank_waits.{extension}", content)})
        assert predicted.status_code == 200, predicted.text
        # Blank targets cannot enter either model or create pretend accuracy scores.
        assert predicted.json() == forecast.json()
        assert not any("Error" in column or column in ("MSE", "RMSE") for column in predicted.json()["columns"])
    assert web.get(base).json() == before_forecast
    assert web.get("/api/experiments").json()[0]["status"] == "complete"
    stale_prediction = web.post(base + "/predict", data={"revision": s["revision"] - 1},
                                files={"file": ("future.csv", target_free)})
    assert stale_prediction.status_code == 409
    labeled_prediction = web.post(base + "/predict", data={"inputs_available": "true"}, files={"file": ("labeled.csv", labeled.to_csv(index=False).encode(), "text/csv")})
    # Recorded waits are used only to score the predictions; rows the run was fitted on are not scored.
    assert labeled_prediction.status_code == 200, labeled_prediction.text
    evaluation = labeled_prediction.json()["sop_summary"]["evaluation"]
    assert evaluation["excluded_training_rows"] == s["training"]
    assert evaluation["rows"] == len(labeled) - s["training"]
    assert set(evaluation["arms"]) >= {"B", "C"} and evaluation["arms"]["C"]["RMSE"] >= 0
    # The Traditional MLR is arm A (original data, no IQR control); the overall test compares it with the Enhanced MLR.
    assert set(evaluation["tests"]) == {"A vs B", "A vs D", "B vs C", "A vs C"} and set(evaluation["classification"]) == {"traditional", "enhanced"}
    assert labeled_prediction.json()["rows"][0]["Actual Waiting Time"] == pytest.approx(float(labeled.iloc[0]["Actual Waiting Time"]))
    partly = labeled.copy()
    partly.loc[partly.index[0], "Actual Waiting Time"] = None
    partial_prediction = web.post(base + "/predict", data={"inputs_available": "true"},
                                  files={"file": ("partial.csv", partly.to_csv(index=False).encode(), "text/csv")})
    assert partial_prediction.status_code == 400 and "every row" in partial_prediction.text
    invalid_prediction = web.post(base + "/predict", files={"file": ("bad.csv", b"invalid\nvalue", "text/csv")})
    assert invalid_prediction.status_code == 400 and "Missing required" in invalid_prediction.text
    # Reload server-created state: persisted models/results retain their exact revision.
    web.app.state.store.sessions.clear()
    restored = web.get(base).json()
    assert restored["metrics"] == s["metrics"] and restored["export_ready"]
    assert restored["study_metrics"] == s["study_metrics"]
    assert len(web.get("/api/experiments").json()) == 1


def test_review_invalidates_and_persists(web, fixture_data):
    data = fixture_data.copy()
    data["Passenger Volume"] = 10.
    data.at[data.index[0], "Passenger Volume"] = 100000.
    s = upload(web, data)
    base = f"/api/experiments/{s['id']}"
    flags = web.get(base + "/tables/flags").json()["rows"]
    assert flags
    rid = flags[0]["Record ID"]
    record = web.get(base + "/records/" + rid).json()
    assert record["flagged"]
    response = web.put(base + "/reviews", json={"revision": 1, "record_id": rid, "action": "retain", "reason": "Verified artificial fixture"})
    assert response.status_code == 200
    assert response.json()["revision"] == 2
    assert web.get(base + "/tables/history").json()["total"] == 1
    web.app.state.store.sessions.clear()
    restored = web.get(base).json()
    assert restored["revision"] == 2 and restored["reviewed"] == 1
    assert web.put(base + "/reviews", json={"revision": 2, "record_id": "TEST_ONLY", "action": "exclude", "reason": "Invalid"}).status_code == 400


def test_single_action_analysis_preserves_reviews_and_requires_confirmation(web, fixture_data):
    data = fixture_data.copy()
    data["Passenger Volume"] = 10.
    data.loc[data.index[:4], "Passenger Volume"] = 100000.
    s = upload(web, data, declare=True)
    base = f"/api/experiments/{s['id']}"
    assert s["flagged"] > 1
    assert web.post(base + "/analyze", json={"revision": 2}).status_code == 409
    assert web.post(base + "/analyze", json={"revision": 2, "approve_interactions": True}).status_code == 409
    unchanged = web.get(base).json()
    assert unchanged["revision"] == 2 and unchanged["approved"] is False and unchanged["reviewed"] == 0
    flag = web.get(base + "/tables/flags").json()["rows"][0]
    rid = flag["Record ID"]
    s = web.put(base + "/reviews", json={"revision": 2, "record_id": rid, "action": "exclude", "reason": "Artificial test of exclusion persistence"}).json()
    assert web.post(base + "/analyze", json={"revision": 2, "approve_interactions": True, "retain_remaining": True, "retain_reason": "Fixture"}).status_code == 409
    assert web.post(base + "/analyze", json={"revision": s["revision"], "approve_interactions": True, "retain_remaining": True}).status_code == 202
    s = wait_for_job(web, s["id"])
    assert s["status"] == "complete" and s["reviewed"] == s["flagged"]
    assert s["reviewed_training"] == s["training"] - 1
    assert s["config"]["category_severity"] == unchanged["config"]["category_severity"]
    decisions = web.get(base + "/download/reviews").json()["decisions"]
    assert decisions[rid]["action"] == "exclude"
    from backend.app.services.experiments import DEFAULT_RETAIN_REASON
    assert all(v["action"] == "retain" and v["reason"] == DEFAULT_RETAIN_REASON for k, v in decisions.items() if k != rid)
    # JSON arrays and Python tuple defaults describe the same approved terms.
    documented = web.put(base + "/config", json={"revision": s["revision"], "config": {
        **s["config"], "research_notes": {"source_type": "simulated", "source_reference": "Artificial test fixture"}
    }}).json()
    assert documented["approved"] is True
    assert documented["reviewed"] == s["reviewed"]
    assert documented["provenance"]["status"] == "prototype"
    assert not documented["export_ready"]



@pytest.mark.parametrize("key,value", [("category_severity", []), ("category_severity", {"Traffic Condition": []}), ("numerical_directions", None), ("vehicle_frequency_unit", 100), ("random_state", -1), ("split_method", "chronological"), ("split_group_column", 5)])
def test_invalid_web_settings_do_not_mutate_experiment(web, fixture_data, key, value):
    s = upload(web, fixture_data)
    config = {**s["config"], key: value}
    base = f"/api/experiments/{s['id']}"
    assert web.put(base + "/config", json={"revision": 1, "config": config}).status_code == 400
    assert web.get(base).json()["revision"] == 1


def test_legacy_classification_requires_rerun_without_overwriting_saved_results(web, fixture_data):
    s = upload(web, fixture_data, declare=True)
    base = f"/api/experiments/{s['id']}"
    response = web.post(base + '/analyze', json={'revision': s['revision'], 'approve_interactions': True,
                                              'retain_remaining': True, 'retain_reason': 'Artificial fixture'})
    assert response.status_code == 202
    s = wait_for_job(web, s['id'])
    assert s['export_ready'] and not s['classification_stale']
    session = web.app.state.store.get(s['id'])
    old_export = session['export_dir']
    original_predictions = session['result'].predictions.copy(deep=True)
    del session['result'].classifier.method_version
    web.app.state.store.save(session)
    web.app.state.store.sessions.clear()
    stale = web.get(base).json()
    assert stale['classification_stale'] and not stale['export_ready']
    assert Path(old_export).exists()
    import pandas as pd
    pd.testing.assert_frame_equal(web.app.state.store.get(s['id'])['result'].predictions, original_predictions)
    assert web.post(base + '/analyze', json={'revision': stale['revision']}).status_code == 202
    fresh = wait_for_job(web, s['id'])
    assert fresh['export_ready'] and not fresh['classification_stale']
    assert fresh['classification_rules']['category_mappings']
    assert Path(old_export).exists()


def test_library_lists_purpose_per_page():
    from backend.app.services.dataset_library import purpose
    assert purpose({"filename": "NYC_BUS_PREDICTION_SET_100.csv"}) == "prediction"
    assert purpose({"filename": "TRAIN_NYC_HEADWAY_WAITS_TRAINING_2000.csv"}) == "training"
    assert purpose({"filename": "anything.csv", "purpose": "prediction"}) == "prediction"
    assert purpose({"filename": "AC_SOURCE_REVIEW.csv", "kind": "source_review"}) == "both"


def test_hosted_library_offers_only_quick_training_files(tmp_path, monkeypatch):
    import json
    from backend.app.services.dataset_library import entries
    items = [{"id": "full", "filename": "TRAIN_FULL_TRAINING.csv", "records": 10000},
             {"id": "quick", "filename": "TRAIN_FULL_TRAINING_2000.csv", "records": 2000},
             {"id": "predict", "filename": "NYC_TRAIN_PREDICTION_SET_50.csv", "records": 50}]
    for item in items:
        (tmp_path / item["filename"]).write_text("a\n1\n", encoding="utf-8")
    (tmp_path / "library.json").write_text(json.dumps(items), encoding="utf-8")
    monkeypatch.setenv("MLR_DATASET_LIBRARY_DIR", str(tmp_path))
    monkeypatch.delenv("MLR_LIBRARY_MAX_TRAINING_ROWS", raising=False)
    monkeypatch.delenv("RENDER", raising=False)
    assert [x["id"] for x in entries()] == ["full", "quick", "predict"]
    monkeypatch.setenv("RENDER", "true")
    assert [x["id"] for x in entries()] == ["quick", "predict"]
    monkeypatch.setenv("MLR_LIBRARY_MAX_TRAINING_ROWS", "0")
    assert [x["id"] for x in entries()] == ["full", "quick", "predict"]


def test_status_endpoint_is_small(web, fixture_data):
    state = upload(web, fixture_data)
    status = web.get(f"/api/experiments/{state['id']}/status")
    assert status.status_code == 200
    assert status.json() == {"id": state["id"], "status": "ready", "error": None, "revision": state["revision"]}
    assert web.get("/api/experiments/missing/status").status_code == 404


def test_interaction_breakdown_matches_the_enhanced_prediction(web, fixture_data):
    s = upload(web, fixture_data, declare=True)
    base = f"/api/experiments/{s['id']}"
    assert web.post(base + "/interaction-breakdown", json={"values": {}}).status_code == 422
    response = web.post(base + '/analyze', json={'revision': s['revision'], 'approve_interactions': True,
                                              'retain_remaining': True, 'retain_reason': 'Artificial fixture'})
    assert response.status_code == 202
    s = wait_for_job(web, s['id'])
    session = web.app.state.store.get(s['id'])
    models = session['result'].models
    row = session['prepared'].test.iloc[[0]]
    from src.config import PREDICTORS
    values = {p: (row[p].iloc[0].item() if hasattr(row[p].iloc[0], 'item') else row[p].iloc[0]) for p in PREDICTORS}
    body = web.post(base + "/interaction-breakdown", json={"values": values})
    assert body.status_code == 200, body.text
    data = body.json()
    expected = models.predict(row)
    assert abs(data["enhanced"] - expected["Enhanced Predicted Waiting Time"].iloc[0]) < 1e-9
    assert abs(data["without_interactions"] - expected["Baseline Predicted Waiting Time"].iloc[0]) < 1e-9
    assert abs(data["total"] - sum(t["contribution"] for t in data["terms"])) < 1e-9
    for t in data["terms"]:  # every listed term is one of the fitted interaction columns, valued like the model sees it
        if t["column"]:
            assert t["column"] in models.features.interaction_columns
            assert abs(t["contribution"] - t["value"] * t["coefficient"]) < 1e-9
    only = session['result'].study["interaction_model"]  # SOP 2 on its own: values used as entered, never capped
    assert abs(data["interaction_only"]["enhanced"] - only.predict(row)["Enhanced Predicted Waiting Time"].iloc[0]) < 1e-9
    assert all(v["capped"] is None for v in data["interaction_only"]["numeric"].values())
