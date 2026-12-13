"""Build CODE_GUIDE.md: every line the code passes through, stop by stop, in the order of the Proposed Algorithm.

    python scripts/build_code_guide.py                  writes CODE_GUIDE.md
    python scripts/build_code_guide.py --check          only checks that CODE_GUIDE.md matches the code
    python scripts/build_code_guide.py --html FILE      also writes a printable HTML copy

The line numbers are searched in the code every time, so run this again after editing src/.
"""
from pathlib import Path
import argparse
import ast
import html
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "CODE_GUIDE.md"
MAIN = "src/proposed_algorithm.py"
CONFIG = "src/config.py"
S1 = "src/step1_dataset_collection.py"
S2 = "src/step2_irregularity_detection.py"
S3 = "src/step3_interaction_terms.py"
S45 = "src/step4_5_training_and_prediction.py"
S6 = "src/step6_model_evaluation.py"
S7 = "src/step7_station_classification.py"
S8 = "src/step8_return_results.py"
API = "backend/app/api/routes.py"
STORE = "backend/app/services/experiments.py"
TRAINING_PAGE = "frontend/src/pages/AnalysisPage.tsx"
PREDICT_PAGE = "frontend/src/pages/PredictionPage.tsx"
HOOK = "frontend/src/hooks/useExperiment.ts"
CLIENT = "frontend/src/services/api.ts"


def lines_of(file):
    return (ROOT / file).read_text(encoding="utf-8-sig").splitlines()


def line_of(file, anchor):
    """Line number of `anchor`. "A>>B" means the first line containing B after the only line containing A."""
    first, _, then = anchor.partition(">>")
    lines = lines_of(file)
    found = [i for i, line in enumerate(lines, 1) if first in line]
    if len(found) != 1:
        raise SystemExit(f"{file}: {first!r} was found on {len(found)} lines, expected 1.")
    if not then:
        return found[0]
    later = [i for i, line in enumerate(lines, 1) if i > found[0] and then in line]
    if not later:
        raise SystemExit(f"{file}: {then!r} was not found after line {found[0]}.")
    return later[0]


def code(file, first, last):
    """The code from line `first` to `last`, with its line numbers and without the shared indentation."""
    lines = lines_of(file)[first - 1:last]
    indent = min(len(line) - len(line.lstrip()) for line in lines if line.strip())
    return [(first + i, line[indent:]) for i, line in enumerate(lines)]


def function_names(file):
    """For each line of a Python file, the function it belongs to, as Class.method or function."""
    names = {}

    def visit(node, prefix=""):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + ".")
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for number in range(child.lineno, child.end_lineno + 1):
                    names.setdefault(number, prefix + child.name)  # the outer function wins over a nested helper
                visit(child, prefix)
    visit(ast.parse((ROOT / file).read_text(encoding="utf-8-sig")))
    return names


def S(file, at, n=1, text="", step="", fn=None, move=None, id=None):
    """One stop of the trip: `n` lines of `file` starting at the line found by `at`."""
    return dict(file=file, at=at, n=n, text=text, step=step, fn=fn, move=move, id=id)


# ======================================================================================================
# THE THREE TRIPS. Each section is one step of the thesis; each S(...) is one place the code passes through.
# {name} in a text becomes "Stop N" of the stop with id=name.
# ======================================================================================================

TRIPS = [
    ("Biyahe 1: Pag-upload ng dataset (Step 1, 2a, 2b)",
     "Nagsisimula kapag pumili ka ng CSV o Excel file sa Training page. Natatapos kapag lumabas ang \"Dataset ready\".", [
        ("Sa website: pagpili ng file", [
            S(TRAINING_PAGE, "const upload = async (file: File) => {", 7, fn="upload() sa Training page",
              text="Pinili mo ang file. Ipapa-check muna ito sa server (`api.inspect`) bago i-upload.",
              move="Papasok sa `api.inspect()`"),
            S(CLIENT, "inspect: (file: File)", fn="api.inspect()",
              text="Ipinapadala ang file sa server, sa address na `/api/datasets/inspect`.",
              move="Lilipat sa server (Python)"),
            S(API, "async def inspect_dataset(", 7,
              text="Tinatanggap ang file (hanggang 25 MB), tapos tinatawag ang `inspect_dataset_bytes()`.",
              move="Papasok sa `inspect_dataset_bytes()`"),
            S(S1, "def inspect_dataset_bytes(", 7,
              text="Binubuksan at chine-check ang file gamit ang `read_frame()` at `validate_data()` (ang detalye ng dalawa ay nasa "
                   "{read} at {vd}). Binibilang kung ilang row ang may Actual Waiting Time.",
              move="Tutuloy sa dulo ng parehong function"),
            S(S1, 'return {"purpose": "training" if recorded', text="Kapag lahat ng row ay may wait, ang sagot ay `training`.",
              move="Babalik sa website (sa `upload()` ng Training page), dala ang `purpose`"),
            S(TRAINING_PAGE, "else await w.upload(file)", fn="upload() sa Training page",
              text="Training file ito, kaya ia-upload na.", move="Papasok sa `w.upload()`"),
            S(HOOK, "const upload = (file: File) => perform(", fn="useExperiment.upload()",
              text="Tinatawag ang `api.upload()`. Kapag tapos na, lalabas ang \"Dataset ready\".", move="Papasok sa `api.upload()`"),
            S(CLIENT, "upload: (file: File)", fn="api.upload()",
              text="Ipinapadala ang file sa `/api/experiments`.", move="Lilipat sa server (Python)"),
            S(API, "async def upload(request", 8, text="Tinatanggap ang file, tapos tinatawag ang `create()`.",
              move="Papasok sa `ExperimentStore.create()`"),
            S(STORE, "def create(self, name, content):", 8,
              text="Sine-save ang file sa sariling folder, sa loob ng `.web-data/`."),
            S(STORE, "config = ResearchConfig(**documented_units(path))", 2,
              text="Kinukuha ang settings sa `src/config.py` (80/20, seed 42, 1.5 × IQR, at iba pa). "
                   "Tapos tinatawag ang **Proposed Algorithm**.",
              move="Papasok sa `prepare_experiment()`, ang simula ng Proposed Algorithm"),
        ]),
        ("STEP 1. DATASET COLLECTION", [
            S(MAIN, "def prepare_experiment(", 3, step="1",
              text="Simula ng Proposed Algorithm. Kinokopya ang settings at chine-check gamit ang `validate()`."),
            S(CONFIG, "def validate(self):", 4, step="1",
              text="Isa-isang chine-check ang settings. Halimbawa: dapat number ang seed, at dapat nasa pagitan ng 0 at 1 ang test size. "
                   "Kapag may mali, dito hihinto ang lahat. Kapag tama, ibinabalik ang settings (`return self`)."),
            S(MAIN, "if isinstance(source, pd.DataFrame):", 7, step="1a",
              text="Galing sa website ang file (hindi table), kaya ang `else` (line 56) ang dadaanan, papunta sa `load_dataset()`."),
            S(S1, "def load_dataset(path):", 4, step="1a", text="Binabasa ang laman ng file.", id="ldb"),
            S(S1, "def load_dataset_bytes(", 6, step="1a",
              text="Dalawang trabaho: buksan ang file (`read_frame`), tapos i-check ang mga column (`validate_data`)."),
            S(S1, "def read_frame(stream, suffix):", 9, step="1a", id="read",
              text="Binubuksan ang CSV. Bawal ang dalawang column na pareho ang pangalan. (Kung Excel, lines 47 hanggang 58 ang dadaanan.)"),
            S(S1, "return validate_data(data, require_target=require_target)", step="1a",
              text="Bumalik dito dala ang table. Susunod, chine-check ang bawat column."),
            S(S1, "def validate_data(frame,", 7, step="1a, 1b", id="vd",
              text="Simula ng pag-check. Kung `Observed Vehicle Frequency` ang pangalan ng column, ginagawang `Vehicle Frequency`."),
            S(S1, "required = [*PREDICTORS", 8, step="1a, 1b",
              text="**Ito ang Step 1a at 1b.** Kailangan ang 6 predictors (X) at ang `Actual Waiting Time` (y). "
                   "Kapag may kulang na column o walang laman ang file, hihinto."),
            S(S1, "def validate_data(>>for col in required:", 5, step="1a, 1b",
              text="Bawal ang blankong cell sa mga kailangang column."),
            S(S1, "for col in (*NUMERICAL,", 14, step="1a, 1b",
              text="Passenger Volume, Vehicle Frequency at Actual Waiting Time: dapat number, hindi blanko, at hindi negative."),
            S(S1, "def validate_data(>>for col in CATEGORICAL:", 10, step="1a",
              text="Station, Time of Day, Day of Week at Month of Year: inaayos ang pagkakasulat (hal. `monday` → `Monday`). "
                   "Kapag hindi kilala ang category, hihinto."),
            S(S1, "if ROW_ID not in data:", 10, step="1a",
              text="Binibigyan ng `Record ID` ang bawat row kung wala pa, at bawal ang dalawang row na pareho ang ID."),
            S(S1, "def validate_prediction_timing(data):", 5, step="1a",
              text="Kung walang timestamp columns ang file, babalik agad dito (line 125)."),
            S(S1, "return data.set_index(ROW_ID, drop=False)", step="1a, 1b", id="vd_end",
              text="Tapos na ang pag-check. Ibinabalik ang malinis na table.",
              move="Babalik sa `load_dataset_bytes()` → `load_dataset()` → `prepare_experiment()`, dala ang `data`"),
            S(MAIN, "data = load_dataset(source)", 4, step="1a",
              text="Nasa `data` na ang buong dataset. Kinukuha rin ang pangalan at unique code (SHA-256) ng file, "
                   "para mapatunayan kung anong dataset ang ginamit. Susunod, ang `check_transport_mode()`."),
            S(MAIN, "def check_transport_mode(", 4, text="Bawal paghaluin ang bus at train. Tinitingnan muna kung ano ang laman ng file."),
            S(S1, "def dataset_mode(data):", 3, text="Kinukuha ang bus o train ng bawat row."),
            S(S1, "def transport_labels(frame, config):", 13,
              text="Hinahanap ang column na `Transport Mode`. Bawat row ay nagiging `bus` o `train`."),
            S(S1, "modes = set(labels)", 4, text="Dapat iisa lang ang mode sa buong file. Ibinabalik ang `bus` o `train`."),
            S(MAIN, 'declared = config.research_notes.get("transport_mode"', 3,
              text="Kapag hindi tugma ang file sa piniling mode, hihinto."),
            S(MAIN, "# 1c. X and y are separated", 3, step="1c, 1d",
              text="**Step 1c:** Ang paghiwalay ng X at y ay nangyayari mamaya, sa Step 4 ({xy}). **Step 1d:** hahatiin na ang dataset."),
            S(S1, "def split_dataset(data, config):", 14, step="1d",
              text="**Ito ang Step 1d.** Kailangan ng 10 rows man lang. Random ang hati (`train_test_split`), pero laging pareho ang rows "
                   "dahil sa seed 42: 80% training, 20% test. Ang test rows ay hindi na gagamitin sa pag-aaral ng model."),
        ]),
        ("STEP 2. IRREGULARITY DETECTION (SOLUTION 1: IQR), 2a at 2b", [
            S(MAIN, "# 2a. Q1, Q3, IQR", 2, step="2a", text="Training rows lang (`train`) ang ipinapasok."),
            S(S2, "def fit_iqr(", 11, step="2a",
              text="**Ito ang Step 2a.** Para sa Passenger Volume, Vehicle Frequency at Actual Waiting Time: Q1 (25%), Q3 (75%), "
                   "IQR = Q3 − Q1, Lower Bound = Q1 − 1.5 × IQR, Upper Bound = Q3 + 1.5 × IQR. Ibinabalik ang table na ito."),
            S(MAIN, "# 2b. Flag the training values", 2, step="2b",
              text="Ang table ng bounds ay nasa `bounds` na. Ipapasok ito sa `flag_irregularities()`."),
            S(S2, "def flag_irregularities(", 9, step="2b",
              text="**Ito ang Step 2b.** Bawat value na mas mababa sa Lower Bound o mas mataas sa Upper Bound ay nililista: "
                   "Record ID, factor, value, at ang dalawang bound. Hindi pa binabago ang value dito."),
            S(MAIN, "return PreparedExperiment(", 2,
              text="Pinagsasama ang lahat: settings, buong data, training rows, test rows, bounds, flags. "
                   "Kinukuha rin ang notes tungkol sa source ng data (`source_declarations`)."),
            S(S1, "def source_declarations(source, notes):", 4,
              text="Binabasa ang notes ng researcher (hal. recorded o simulated ang data). Para lang ito sa records, hindi sa computation.",
              move="Babalik sa `prepare_experiment()`, na gumagawa ng `PreparedExperiment`"),
            S(MAIN, "class PreparedExperiment:", 13, fn="PreparedExperiment (lalagyan)",
              text="Ito ang laman ng ibinabalik. Tandaan ang `training` (original 80%, walang capping) at `iqr_bounds`: gagamitin ang dalawa sa pag-train.",
              move="Babalik sa `create()` sa backend, dala ang `prepared`"),
            S(STORE, "s = dict(id=sid, name=Path(", 8,
              text="Sine-save ang lahat sa `.web-data/`, tapos ibinabalik ang summary sa website. "
                   "Lalabas ang \"Dataset ready. Select Train & evaluate\". **Tapos ang Biyahe 1.**",
              move="Tapos ang upload. Ang susunod ay kapag pinindot ang Train & evaluate"),
        ]),
    ]),

    ("Biyahe 2: Pagpindot ng Train & evaluate (Step 2c hanggang Step 8)",
     "Nagsisimula sa button na Train & evaluate. Natatapos kapag lumabas ang results sa website.", [
        ("Sa website: pagpindot ng Train & evaluate", [
            S(TRAINING_PAGE, "const run = () =>", fn="run() sa Training page",
              text="Isang click lang: itinatala ang declarations, tinatanggap ang interaction terms at IQR capping, tapos nagte-train.",
              move="Papasok sa `w.analyze()`"),
            S(HOOK, "const analyze = (approve = false", 5, fn="useExperiment.analyze()",
              text="Tinatawag ang `api.analyze()`. Pagkatapos, binabantayan ng website kung tapos na ang training (`started`).",
              move="Papasok sa `api.analyze()`"),
            S(CLIENT, "analyze: (s: Experiment", fn="api.analyze()",
              text="Ipinapadala sa `/api/experiments/<id>/analyze`.", move="Lilipat sa server (Python)"),
            S(API, "def analyze(sid: str, payload: AnalysisRequest", 2, text="Tinatawag ang `analyze()` ng backend."),
            S(STORE, "def analyze(self, sid, request):", 11,
              text="Chine-check kung pinakabagong bersyon ang data, tapos itinatala ang declarations (`_declare_inputs`)."),
            S(STORE, "def _declare_inputs(self, s):", 16,
              text="Itinatala na recorded ang waits at alam na ang counts bago ang prediction time. Kailangan ito bago mag-train.",
              move="Babalik sa `analyze()`, papunta sa `require_training_declarations()`"),
            S(MAIN, "def require_training_declarations(", 10, id="req",
              text="Huling check bago mag-train: iisang mode (bus o train), at naka-declare ang source ng waits. Kapag kulang, hihinto."),
            S(STORE, 'remaining = sorted(set(s["prepared"].flags', 15,
              text="Ang mga flagged row na wala pang desisyon ay itinatalang \"retain\" (itatago, hindi buburahin). Tapos tinatawag ang `train()`."),
            S(STORE, "def train(self, sid, request):", 11,
              text="Ginagawang `running` ang status, tapos pinapatakbo ang `_train_job()` sa background. "
                   "Agad sumasagot sa website na `running`.", move="Papasok sa `_train_job()` (background)"),
            S(STORE, "def _train_job(self, sid, selection):", 9,
              text="Habang nagte-train, every 3 seconds tinatanong ng website kung tapos na ({poll}). Dito tinatawag ang Proposed Algorithm.",
              move="Papasok sa `run_experiment()`"),
        ]),
        ("STEP 2. IRREGULARITY DETECTION (SOLUTION 1: IQR), 2c at 2e", [
            S(MAIN, "def run_experiment(", 3, step="2c",
              text="Simula ng training. Chine-check ulit ang declarations, parehong daan ng {req}."),
            S(MAIN, "# 2c, 2e. Cap the flagged", 3, step="2c, 2e",
              text="Ang `prepared.training` ay hindi gagalawin; iyon ang gagamitin ng Traditional MLR. Ang capped na kopya ay ilalagay sa `capped_training`."),
            S(S2, "def control_training(", 6, step="2c",
              text="Una, ilalapat ang desisyon ng researcher sa bawat flagged row (`apply_reviews`)."),
            S(S2, "def apply_reviews(", 13, step="2c",
              text="Bawat flagged Record ID: kinukuha ang desisyon. Galing sa website, lahat ay `retain`, kaya walang binabago dito; "
                   "itinatala lang (audit)."),
            S(S2, "if len(reviewed) < 2:", 3, step="2c",
              text="Ibinabalik ang rows at ang record, matapos dumaan ulit sa `validate_data()` ({vd} hanggang {vd_end})."),
            S(S2, 'if getattr(prepared.config, "iqr_treatment"', 4, step="2c",
              text="Ang setting ay `cap`, kaya tutuloy sa capping."),
            S(S2, "capped = data.copy()", 14, step="2c, 2e",
              text="**Ito ang Step 2c.** Para sa bawat factor: `clip(low, high)`. Ang mas mababa sa Lower Bound ay nagiging Lower Bound; "
                   "ang mas mataas sa Upper Bound ay nagiging Upper Bound. Walang row na binubura. "
                   "**Step 2e:** bawat binago ay itinatala (original value at capped value)."),
            S(S2, "if len(changes):", 12, step="2e",
              text="Bawat capped row ay may record na `cap`, kasama ang original at capped values. "
                   "Ibinabalik ang `capped_training` at ang record (`audit`)."),
        ]),
        ("STEP 3. INTERACTION TERMS (SOLUTION 2): paghahanap ng pinakamagandang terms", [
            S(MAIN, "# 3b, 3c, 3h. Try every pair", 2, step="3b, 3c, 3h",
              text="Ang `capped_training` ang ipinapasok: training rows lang, hindi kasama ang test rows."),
            S(S3, "def choose_interaction_terms(", 9, step="3b, 3c", id="ci",
              text="Ang setting ay `automatic`, kaya susubukan ang lahat ng kombinasyon (`screen_interactions`)."),
            S(S3, "folds = list(KFold(", 4, step="3h",
              text="Hinahati sa **5 parts** (5 folds) ang training rows. Unang sinusukat ang error ng model na **walang** interaction term."),
            S(S3, "def _cv_mse(", 12, step="3h",
              text="**Ito ang Step 3h.** Limang beses: mag-train sa 4 parts (parehong `fit()` ng {fit}), mag-predict sa natitirang part "
                   "(parehong `predict()` ng {pred}), kunin ang MSE. Ang sagot ay ang average ng 5 MSE."),
            S(S3, 'rows = [{"Order": "none"', 16, step="3b, 3c",
              text="**Step 3b at 3c.** 15 pairs at 20 grupo ng tatlo. Ang may `Station / Stop` ay hindi sinusubukan (daan-daang stations). "
                   "Bawat natitira ay sinusukat gamit ang `_cv_mse()`, parehong daan ng nakaraang stop."),
            S(S3, "def screen_interactions(>>table = pd.DataFrame(rows)", 14, step="3b, 3c",
              text="Inaayos mula pinakamababang error. Pinipili ang pinakamababa sa pairs at sa grupo ng tatlo, kung mas mababa ito "
                   "kaysa walang interaction. Sa train at bus data: **PV × VF** at **PV × VF × Time of Day** "
                   "(PV = Passenger Volume, VF = Vehicle Frequency)."),
            S(S3, "return replace(config, pairwise_interactions=pairwise", step="3b, 3c", id="ci_end",
              text="Isinusulat ang napiling terms sa settings, kasama ang table ng lahat ng sinubukan."),
            S(MAIN, "= choose_interaction_terms(capped_training>>config = prepared.config", 3, step="3b, 3c",
              text="Ang `config` ay may napiling terms na. Para sa Model D (Solution 2 lang), inuulit ang paghahanap gamit ang "
                   "original rows: parehong daan ng {ci} hanggang {ci_end}."),
        ]),
        ("STEP 4. MODEL TRAINING (kasama ang 1c at ang pagbuo ng columns ng Step 3)", [
            S(MAIN, "# 4a. Baseline: the Traditional MLR", 2, step="4a",
              text="**Model A, ang Traditional MLR.** `prepared.training` (original, walang IQR) at `selection=\"baseline\"` (walang interaction terms).",
              move="Papasok sa `MLRModels(config)`, tapos sa `.fit()`"),
            S(S45, "class MLRModels>>def __init__(self, config):", 3, step="4a", id="fit",
              text="Ginagawa ang model. Ang `clip_bounds` ay `None`: **walang IQR capping ang Traditional MLR**.",
              move="Papasok sa `fit()`"),
            S(S45, 'def fit(self, training, selection="both", inference=True):', 5, step="4a"),
            S(S45, "X, y = organize_x_and_y(training)", step="1c", text="Kailangan munang paghiwalayin ang X at y."),
            S(S1, "def organize_x_and_y(data):", 5, step="1c", id="xy",
              text="**Ito ang Step 1c.** X = ang 6 predictors. y = ang Actual Waiting Time."),
            S(S45, "self.features = FeatureBuilder(self.config).fit(X)", step="3",
              text="Bubuuin ang columns ng regression mula sa X.", move="Papasok sa `FeatureBuilder.fit()`"),
            S(S3, "class FeatureBuilder>>def fit(self, training):", 11, step="3a, 3f",
              text="**Step 3f:** bawat category ay nagiging 0/1 columns; ang unang category ang reference (walang column). "
                   "**Step 3a:** nananatili ang 6 predictors bilang main effects."),
            S(S3, "self.interaction_columns = {}", 4, step="3d",
              text="Kinukuha ang listahan ng interaction terms (`interaction_specification`)."),
            S(S3, "def interaction_specification(config):", 16, step="3g",
              text="Ang napiling pair at grupo ng tatlo. **Step 3g (hierarchy):** idinadagdag ang maliliit na parte ng grupo ng tatlo "
                   "(PV × Time of Day, VF × Time of Day)."),
            S(S3, "for term in self.terms:", 6, step="3d",
              text="Inililista ang pangalan ng bawat bagong column (hal. `Passenger Volume × Vehicle Frequency`)."),
            S(S3, "self.centers = ({col:", 3, step="3g",
              text="**Step 3g (centering):** kinukuha ang training average ng PV at VF; ibabawas ito bago mag-multiply."),
            S(S45, "self.models = {}", 10, step="4a",
              text="Dalawang posibleng model: `Baseline MLR` (walang interaction) at `Enhanced MLR` (may interaction). "
                   "Ang Model A ay `baseline` lang, kaya isang beses lang iikot. (Kaya \"Baseline MLR\" ang pangalan nito sa loob.)"),
            S(S45, "x = self.features.transform(X, enhanced=enhanced)", step="3e",
              text="Gagawin ang mismong table ng numbers.", move="Papasok sa `transform()`"),
            S(S3, "def transform(self, data, enhanced=False):", 15, step="3e, 3f",
              text="**Step 3e:** parehong paraan para sa training, test at bagong data. Number = isang column; category = 0/1 columns."),
            S(S3, "if not np.isfinite(matrix).all():", 3, step="3e",
              text="Sa Model A, `enhanced=False`, kaya nilaktawan ang pag-multiply (lines 170 hanggang 186; makikita sa {mult}). Ibinabalik ang table."),
            S(S45, "model = LinearRegression().fit(x, y)", 2, step="4c",
              text="**Ito ang Step 4c, ang OLS.** Hinahanap ang b0, b1, b2... na may pinakamaliit na squared error, ang "
                   "β = (XᵀX)⁻¹Xᵀy sa thesis. Ang scikit-learn ang nagso-solve."),
            S(S45, "rank = int(model.rank_)", 10, step="4c",
              text="Itinatala ang checks ng model, tapos kinukuha ang standard errors at p-values (`ols_inference`)."),
            S(S45, "def ols_inference(x, y, model):", 15, step="4c",
              text="Dito lumalabas ang (XᵀX)⁻¹ (line 228): galing dito ang standard error, t, p-value at 95% interval ng bawat b."),
            S(S45, "self.vif[label] = variance_inflation(x)", 6, step="4c",
              text="VIF ng bawat column: kapag lampas 10, mataas ang overlap ng predictors. Nakatala ito bilang babala."),
            S(S45, "if rank < x.shape[1]:", 10, step="4a", id="fit_end",
              text="Huling babala, tapos ibinabalik ang trained model (`return self`)."),
            S(MAIN, "# 4b. The Enhanced MLR", 2, step="4b",
              text="**Model B at Model C.** `capped_training` (may IQR). Parehong daan ng {fit} hanggang {fit_end}, pero dalawang beses "
                   "iikot: Baseline MLR (Model B, walang interaction) at Enhanced MLR (Model C). Sa Model C, `enhanced=True`, kaya "
                   "dadaan sa pag-multiply sa susunod na stop.",
              move="Sa pag-ikot ng Enhanced MLR, papasok sa `transform()` at dadaan sa pag-multiply"),
            S(S3, "if enhanced and self.interaction_columns:", 17, step="3d, 3e", id="mult",
              text="**Ito ang Step 3d.** Para sa bawat interaction term: (PV − average) × (VF − average) × ... "
                   "Idinadagdag ang products bilang bagong columns sa tabi ng main effects. Tapos babalik sa OLS ({ols}) hanggang {fit_end}.",
              move="Pagkatapos ng OLS at checks, babalik sa `run_experiment()`"),
            S(MAIN, "# Solution 2 alone (Model D): original rows", 2, step="4b",
              text="**Model D (Solution 2 lang).** Original rows, walang IQR, pero may interaction terms. Parehong daan ng "
                   "{fit} hanggang {fit_end}, kasama ang {mult}."),
        ]),
        ("STEP 2d. Pag-save ng bounds para sa bagong data", [
            S(MAIN, "# 2d. Save the training bounds", 3, step="2d",
              text="Ang setting ay `cap`, kaya isinasave ang bounds sa loob ng Models B at C."),
            S(S2, "def predictor_bounds(bounds):", 3, step="2d",
              text="**Step 2d.** Kinukuha ang Lower at Upper Bound ng PV at VF mula sa training. Ito ang gagamiting pang-cap sa test at bagong data."),
        ]),
        ("STEP 5. WAIT-TIME PREDICTION", [
            S(MAIN, "predictions = models.predict(prepared.test)", step="5a, 5b",
              text="Magpe-predict ang Models B at C sa 20% test rows."),
            S(S45, "def predict(self, data, strict_categories=False):", 8, step="5", id="pred",
              text="Chine-check muna kung tugma ang model, at kung may station o category na hindi nakita sa training."),
            S(S3, "def unknown_categories(self, data):", 8, step="5",
              text="Inililista ang categories na wala sa training. Ibinabalik ang listahan."),
            S(S45, "inputs = cap_new_observations(", step="2d", text="Bago mag-predict, ica-cap muna ang inputs."),
            S(S2, "def cap_new_observations(data, bounds):", 9, step="2d",
              text="**Step 2d.** Gamit ang **training bounds**, ica-cap ang PV at VF. Ang Actual Waiting Time ay hindi ginagalaw. "
                   "Sa Model A at D, `None` ang bounds, kaya ibinabalik nang walang pagbabago (line 117)."),
            S(S45, "def predict(self, data, strict_categories=False):>>output = pd.DataFrame(index=data.index)", 14, step="5a, 5b, 5c",
              id="pred_end",
              text="**Step 5a at 5b.** Para sa bawat model: gawin ang columns (parehong `transform()` ng {transform}, at {mult} kapag Enhanced), "
                   "tapos b0 + b1X1 + b2X2 + ... **Step 5c:** itinatabi ang prediction at ang error (actual − predicted)."),
            S(MAIN, "all_predictions = predict_all_models(", step="5c",
              text="Pagsasamahin ang predictions ng apat na models."),
            S(S45, "def predict_all_models(", 16, step="5a, 5c",
              text="Model A at Model D ay nagpe-predict dito: parehong daan ng {pred} hanggang {pred_end}, pero walang capping "
                   "(`clip_bounds` = None). Isang table: Record ID, actual wait, at prediction at error ng A, B, C, D."),
        ]),
        ("STEP 6. MODEL EVALUATION", [
            S(MAIN, "# 6a, 6b, 6c, 6d. MSE and RMSE", 2, step="6"),
            S(S6, "original, capped = len(prepared.training), len(controlled)", 6, step="6b",
              text="Para sa bawat model (A, B, D, C): kinukuha ang MSE at RMSE gamit ang `metrics()`."),
            S(S6, "def metrics(actual, predicted):", 11, step="6a, 6b",
              text="**Step 6a at 6b.** Kinukumpara ang predicted sa actual. MSE = average ng (actual − predicted)². "
                   "RMSE = square root ng MSE (minutes). Kasama rin ang MAE at R²."),
            S(S6, "identical_data = prepared.training.equals(controlled)", 6, step="6c, 6d",
              text="Apat na comparison: A vs B (Solution 1), B vs C, A vs C (dalawang solution), A vs D (Solution 2)."),
            S(S6, "def _comparison(", 12, step="6c, 6d",
              text="**Step 6c at 6d.** Gaano bumaba ang MSE at RMSE mula sa unang model papunta sa pangalawa. Positive = bumaba ang error."),
            S(S6, 'grouped = prepared.config.split_method == "grouped"', 14, step="6d",
              text="Itinatala kung paano hinati ang data, at ibinabalik ang scores, comparisons at predictions."),
            S(MAIN, "study.update(", 3, step="6",
              text="Idinadagdag ang trained Models A at D sa results. Kinukuha rin ang scores ng B at C para sa charts (`compare_models`) "
                   "at ayon sa Bus o Train (`metrics_by_mode`)."),
            S(S6, "def compare_models(actual, predictions):", 5, step="6b",
              text="Parehong `metrics()` ({metrics}) para sa Model B at C. Ito ang gamit ng MSE at RMSE charts.",
              move="Babalik sa `run_experiment()` (line 125), papasok sa `metrics_by_mode()`"),
            S(S6, "def metrics_by_mode(", 14, step="6b", text="Parehong scores, nakalista sa ilalim ng Bus o Train."),
        ]),
        ("STEP 7. STATION CLASSIFICATION (SOLUTION 3)", [
            S(MAIN, "# 7b. Learn the severity rules", 2, step="7b",
              text="Ang rules ay ginagawa mula sa `capped_training` lang.", move="Papasok sa `StationClassifier.fit()`"),
            S(S7, "class StationClassifier>>def fit(self, training):", 14, step="7b",
              text="Kinukuha ang Q1, Q2, Q3 ng PV at VF, at ang Q1, Q2, Q3 ng actual waits. Chine-check kung may variation "
                   "(`variation_status`), tapos sinusukat ang epekto ng bawat factor (`adjusted_effects`)."),
            S(S7, "def variation_status(values, quartiles):", 11, step="7b",
              text="Kapag pare-pareho ang values, hindi magagamit ang quartiles.",
              move="Babalik sa `StationClassifier.fit()` (line 86), papasok sa `adjusted_effects()`"),
            S(S7, "beta = np.linalg.lstsq(design, y, rcond=None)[0]", 15, step="7b",
              text="Isang simpleng OLS sa training rows. Para sa bawat factor: kapag tinanggal, gaano lumaki ang error? "
                   "Ang p-value nito ang nagsasabi kung may epekto talaga ang factor sa wait."),
            S(S7, "self._fit_numerical_rules(training)", 4, step="7b",
              text="Gagawin ang rules ng numbers (PV, VF), tapos ng categories."),
            S(S7, "def _fit_numerical_rules(>>for col in NUMERICAL:", 19, step="7b",
              text="Para sa PV at VF: kung mas mataas ba o mas mababa ang mas masama (galing sa sign ng b). Kapag p-value ≥ 0.05, "
                   "walang epekto, kaya laging 0 ang score.",
              move="Babalik sa `StationClassifier.fit()` (line 90), papasok sa `_fit_category_rules()`"),
            S(S7, "def _fit_category_rules(", 5, step="7b", text="Kinukuha muna ang average wait ng bawat category (`category_evidence`)."),
            S(S7, "def category_evidence(training):", 10, step="7b",
              text="Para sa bawat station, oras, araw at buwan: ilang rows, average wait, at median wait."),
            S(S7, "def _fit_category_rules(>>for row in rows:", 18, step="7b",
              text="**Score ng category:** ang average wait nito ay inilalagay sa Q1, Q2, Q3 ng waits: hanggang Q1 = 0, hanggang Q2 = 1, "
                   "hanggang Q3 = 2, lampas = 3. Itinatabi ang score ng bawat category.",
              move="Babalik sa `StationClassifier.fit()` (line 91), papasok sa `_rule_record()`"),
            S(S7, "def _rule_record(self, training):", 3, step="7b",
              text="Itinatala ang lahat ng rules para sa results. Babalik sa `fit()`, na nagbabalik ng `self`."),
            S(MAIN, "# 7a to 7f. Six predictors", 2, step="7a",
              text="Ang test rows at ang wait na prinedict ng **Enhanced MLR** (Model C) ang ipinapasok."),
            S(S7, "def classify(self, observations, predicted_wait):", 12, step="7a, 7b", id="cls",
              text="**Step 7b para sa categories:** bawat row ay kumukuha ng score ng station, oras, araw at buwan nito."),
            S(S7, "def classify(>>for col in NUMERICAL:", 9, step="7b",
              text="Para sa PV at VF: score mula sa quartiles (`numerical_severity`)."),
            S(S7, "def numerical_severity(", 6, step="7b",
              text="Hanggang Q1 = 0, hanggang Q2 = 1, hanggang Q3 = 2, lampas = 3 (baliktad kapag ang mababa ang masama)."),
            S(S7, 'output["Waiting Time Used for Classification"]', 3, step="7f, 7b",
              text="**Step 7f:** ang negative na predicted wait ay ginagawang 0. Tapos ang score ng wait (`waiting_time_severity`)."),
            S(S7, "def waiting_time_severity(", 3, step="7b",
              text="Hanggang 5 minutes = 0, hanggang 8 = 1, hanggang 12 = 2, lampas 12 = 3."),
            S(S7, "severity_columns = [f", 8, step="7a, 7c",
              text="**Step 7a:** 6 predictors + predicted wait = 7 scores. **Step 7c:** Multi-Factor Station Score = sum ng 7 scores ÷ 7."),
            S(S7, "# STEP 7d: score -> Normal Operation", 3, step="7d",
              text="Bawat score ay ginagawang condition (`station_label`)."),
            S(S7, "def station_label(", 5, step="7d",
              text="**Step 7d.** Below 0.75 = Normal Operation, below 1.50 = Minor Delay, below 2.25 = Moderate Delay, hanggang 3 = Severe Delay."),
            S(S7, "reasons = []", 10, step="7e", id="cls_end",
              text="**Step 7e.** Para sa bawat row: kung may kulang na score, nakasulat kung bakit. Ibinabalik ang lahat ng scores at conditions."),
            S(MAIN, "# 6d. Statistical checks", 2, step="6d",
              text="Ngayong may conditions na, saka maikukumpara ang predicted condition sa totoong condition."),
            S(S6, "def validation_report(", 24, step="6d",
              text="Apat na checks: paired tests, cross-validation, condition agreement ng Enhanced, at ng Traditional."),
            S(S6, "def paired_error_tests(", 8, step="6d",
              text="Wilcoxon at paired t-test sa squared errors ng dalawang model, row by row: may totoong pagkakaiba ba?",
              move="Babalik sa `validation_report()` (line 234), papasok sa `cross_validate()`"),
            S(S6, "def cross_validate(training, config):", 16, step="6d",
              text="5 folds × 10 ulit sa training rows lang (B vs C). Bawat fold ay dumadaan sa {fit} hanggang {fit_end} at {pred} hanggang {pred_end}.",
              move="Babalik sa `validation_report()` (line 238), papasok sa `classification_agreement()`"),
            S(S6, "def classification_agreement(", 7, step="6d",
              text="Dalawang beses kina-classify ang test rows (parehong daan ng {cls} hanggang {cls_end}): gamit ang actual wait, at gamit ang "
                   "predicted wait. Ilang rows ang parehong condition?",
              move="Babalik sa `validation_report()` (line 241), papasok sa `condition_comparison()`"),
            S(S6, "def condition_comparison(", 9, step="6d",
              text="Parehong comparison, para sa Traditional MLR (Model A). Ibinabalik lahat sa `run_experiment()`."),
        ]),
        ("STEP 8. RETURN THE RESULT", [
            S(MAIN, "output = join_columns(", step="8b, 8d", text="Pinagsasama ang test rows, predictions at conditions."),
            S(MAIN, "def join_columns(", 5, step="8b, 8d", text="Isang table, magkakatabi ang tatlo."),
            S(MAIN, "station_summary, station_aggregation = aggregate_station_scores(", step="8e",
              text="Gagawin ang summary bawat station."),
            S(S7, 'summary = grouped.groupby("Station ID"', 11, step="8e",
              text="**Step 8e.** Average na score ng bawat station, tapos ang condition nito (parehong `station_label()`)."),
            S(MAIN, "warnings = run_warnings(", step="8f", text="Kinukuha ang lahat ng babala."),
            S(S8, "def run_warnings(", 16, step="8f",
              text="**Step 8f.** Mga dapat malaman tungkol sa run: flagged rows, bagong categories, negative predictions, at iba pa."),
            S(MAIN, "return ExperimentResult(", 2, step="8",
              text="Tapos na ang `run_experiment()`. Ibinabalik ang lahat ng results.",
              move="Babalik sa `_train_job()` sa backend, dala ang `result`"),
            S(STORE, "partials = {label: result.models.only(label)", 8, step="8",
              text="Itinatabi ang models at ang napiling terms, tapos sine-save ang files (`export_experiment`)."),
            S(S8, "def export_experiment(", 8, step="8",
              text="Gumagawa ng folder para sa run na ito, tapos kinukuha ang lahat ng tables (`result_tables`)."),
            S(S8, "def result_tables(result):", 18, step="8a to 8e",
              text="**Step 8a hanggang 8e.** Bawat table na nakikita sa website: predictions (8b, 8d), MSE at RMSE (8c), "
                   "coefficients (8a), station summary, flagged at capped values, at bounds (8e)."),
            S(S8, 'with pd.ExcelWriter(directory / "experiment.xlsx"', 10, step="8",
              text="Bawat table ay sine-save bilang CSV at bilang sheet ng Excel file."),
            S(S8, 'joblib.dump({"original_baseline"', 3, step="8f",
              text="Sine-save ang apat na trained models at ang station rules (`models.joblib`), ang charts, at ang record ng run. "
                   "Ito ang gagamitin ng Test & Predict."),
            S(S8, '(directory / "METHODOLOGY.md").write_text(', 2, step="8f",
              text="Isinusulat ang methods ng run na ito, tapos ibinabalik ang folder.", move="Babalik sa `_train_job()`"),
            S(STORE, "self._add_web_files(s, export_dir)", 6, step="8",
              text="Ginagawang `complete` ang status at sine-save.",
              move="Sa website, makikita ng status check na `complete` na"),
            S(HOOK, "if (state.status !== 'running') {", 7, fn="useExperiment (status check)", id="poll", step="8",
              text="Ito ang tumitingin every 3 seconds. Pag `complete` na, kinukuha ang results at ipinapakita sa website. "
                   "**Tapos ang Biyahe 2 (Step 9: END).**", move="Tapos ang training"),
        ]),
    ]),

    ("Biyahe 3: Test & Predict (bagong data, walang training)",
     "Nagsisimula sa Generate predictions. Ginagamit ang naka-save na models; walang bagong training dito.", [
        ("Sa website at sa backend", [
            S(PREDICT_PAGE, "const predict = async () => {", 7, fn="predict() sa Test & Predict page",
              text="Ipinapadala ang file at ang napiling trained model.", move="Papasok sa `api.predict()`"),
            S(CLIENT, "predict: (s: Experiment, file: File", 8, fn="api.predict()",
              text="Ipinapadala sa `/api/experiments/<id>/predict`.", move="Lilipat sa server (Python)"),
            S(API, "async def predict(sid: str", 10, text="Tinatanggap ang file, tapos tinatawag ang `predict()` ng backend."),
            S(STORE, "def predict(self, sid, name, content", 10,
              text="Chine-check na tapos ang training ng napiling model, tapos binubuksan ang file."),
            S(S1, "def load_prediction_dataset_bytes(", 12,
              text="Parehong pagbasa at pag-check ng {ldb} hanggang {vd_end}, pero puwedeng walang Actual Waiting Time."),
            S(STORE, "# Recorded waits never enter either model", 15,
              text="Kung may actual wait ang file, inaalis ito sa input (pang-score lang mamaya). Chine-check na tugma ang bus o train.",
              move="Papasok sa `predict_new_observations()`"),
        ]),
        ("STEP 2d, 5 at 7 gamit ang naka-save na models", [
            S(MAIN, "def predict_new_observations(", 7, step="2d, 5b",
              text="Kinukuha ang naka-save na Models A at D. Models B at C: parehong daan ng {pred} hanggang {pred_end}. "
                   "Dito, **ica-cap ang inputs gamit ang training bounds (Step 2d)**, at bawal ang station na hindi nakita sa training."),
            S(MAIN, "# STEP 5a. The Traditional MLR (Model A)", 6, step="5a",
              text="Model A at Model D: parehong `predict()`, pero walang capping."),
            S(MAIN, "# STEP 7. Station condition from the six", 3, step="7",
              text="Station condition gamit ang Enhanced prediction: parehong daan ng {cls} hanggang {cls_end}.",
              move="Babalik sa `predict()` ng backend, dala ang predictions at conditions"),
            S(STORE, "originals = data.copy()", 15,
              text="Pinagsasama sa isang table. Station summary (parehong {agg}). Kung may actual waits, kinukuha ang MSE at RMSE "
                   "(`_prediction_evaluation`)."),
            S(STORE, "def _prediction_evaluation(", 15,
              text="Hindi isinasama ang rows na ginamit sa training. MSE at RMSE ng bawat model gamit ang `metrics()` ({metrics}).",
              move="Babalik sa `predict()` ng backend, na nagpapadala ng results sa website"),
            S(PREDICT_PAGE, "if (request.current === current) setResult(value)", fn="predict() sa Test & Predict page",
              text="Ipinapakita sa website ang predictions ng apat na models at ang station condition. **Tapos ang Biyahe 3.**"),
        ]),
    ]),
]

EXTRA_IDS = {"transform": (S3, "def transform(self, data, enhanced=False):"), "ols": (S45, "model = LinearRegression().fit(x, y)"),
             "metrics": (S6, "def metrics(actual, predicted):"), "agg": (S7, 'summary = grouped.groupby("Station ID"')}


def link(file, number):
    return f"[{file}:{number}]({file}#L{number})"


def short(file, number):
    return f"{Path(file).name}:{number}"


def collect():
    """Number every stop, find its lines, and the function it is in."""
    names, stops = {}, []
    for trip, intro, sections in TRIPS:
        for heading, items in sections:
            for item in items:
                first = line_of(item["file"], item["at"])
                if item["file"].endswith(".py"):
                    names.setdefault(item["file"], function_names(item["file"]))
                    fn = item["fn"] or names[item["file"]].get(first, "(top of file)")
                else:
                    fn = item["fn"] or Path(item["file"]).name
                stops.append(dict(item, trip=trip, intro=intro, heading=heading, number=len(stops) + 1, line=first, fn=fn,
                                  code=code(item["file"], first, first + item["n"] - 1)))
    ids = {s["id"]: s for s in stops if s["id"]}
    for name, (file, anchor) in EXTRA_IDS.items():
        line = line_of(file, anchor)
        ids[name] = next(s for s in stops if s["file"] == file and s["line"] <= line < s["line"] + max(s["n"], 1))
    return stops, ids


def move_text(stop, after):
    """How the trip goes from one stop to the next."""
    if stop["move"]:
        return stop["move"]
    target = after["fn"].split(".")[-1]
    if after["fn"] == stop["fn"] and after["file"] == stop["file"]:
        return f"Tutuloy sa `{stop['fn']}()`"
    if any(re.search(rf"\b{re.escape(target)}\(", line) for _, line in stop["code"]):
        return f"Papasok sa `{after['fn']}()`"
    return f"Babalik sa `{after['fn']}()`"


def numbered(rows):
    return [f"{n:>4}  {line}".rstrip() for n, line in rows]


def build():
    """The whole guide as Markdown text."""
    stops, ids = collect()
    fill = lambda text: re.sub(r"\{(\w+)\}", lambda m: f"Stop {ids[m.group(1)]['number']}", text)

    out = ["# Code guide: ang biyahe ng Proposed Algorithm sa code", "",
           "Parang biyahe papuntang Quiapo: hindi ka makakarating nang hindi dumadaan sa mga lugar sa pagitan. "
           "Ganoon din ang code. Bawat **Stop** ay isang lugar sa code na dinadaanan, sunod-sunod, walang nilalaktawan: "
           "papasok sa isang function, tapos babalik sa tumawag. Sa dulo ng bawat stop, nakasulat kung saan ang **susunod**.", "",
           f"Lahat ng biyahe ay dumadaan sa [{MAIN}]({MAIN}): nandoon ang Step 1 hanggang Step 8, sunod-sunod.", "",
           "Sa VS Code: **Ctrl + G** para pumunta sa line number. **Ctrl + P** para magbukas ng file. "
           "**Ctrl + click** sa pangalan ng function para pumasok dito, at **Alt + ←** para bumalik.", "",
           "## Hanapin ang step", "", "| Step sa thesis | Mga stop |", "|---|---|"]
    order = ["1", "1a", "1b", "1c", "1d", "2a", "2b", "2c", "2d", "2e", "3", "3a", "3b", "3c", "3d", "3e", "3f", "3g", "3h",
             "4a", "4b", "4c", "5", "5a", "5b", "5c", "6", "6a", "6b", "6c", "6d", "7", "7a", "7b", "7c", "7d", "7e", "7f",
             "8", "8a to 8e", "8b", "8d", "8e", "8f"]
    found = {}
    for s in stops:
        for label in filter(None, (x.strip() for x in s["step"].split(","))):
            found.setdefault(label, []).append(s["number"])
    for label in sorted(found, key=lambda x: order.index(x) if x in order else len(order)):
        out.append(f"| **{label}** | " + ", ".join(str(n) for n in found[label]) + " |")

    out += ["", "## Apat na models", "",
            "| Model | Pangalan sa thesis | Training rows | Interaction terms | Nasa code bilang |", "|---|---|---|---|---|",
            "| A | Traditional MLR | original | wala | `traditional` |",
            "| B | MLR + IQR (Solution 1) | capped | wala | `models`, \"Baseline MLR\" |",
            "| D | MLR + Interaction Terms (Solution 2) | original | meron | `interaction_only` |",
            "| C | Enhanced MLR (Solution 1 + 2) | capped | meron | `models`, \"Enhanced MLR\" |", "",
            "**Ingat dito:** ang \"Baseline\" sa loob ng code ay pangalan lang ng model na walang interaction terms. "
            "Ang baseline sa thesis (Step 4a) ay Model A, ang `traditional`.", ""]

    trip = heading = None
    for s, after in zip(stops, [*stops[1:], None]):
        if s["trip"] != trip:
            trip = s["trip"]
            out += [f"## {trip}", "", s["intro"], ""]
        if s["heading"] != heading:
            heading = s["heading"]
            section = [x for x in stops if x["heading"] == heading and x["trip"] == trip]
            out += [f"### {heading}", "", "**Ruta:** " + " → ".join(f"{x['number']} {short(x['file'], x['line'])}" for x in section), ""]
        step = f" · Step {s['step']}" if s["step"] else ""
        name = s["fn"] if " " in s["fn"] or s["fn"].endswith(")") else s["fn"] + "()"
        out += [f"#### Stop {s['number']}{step} · `{name}`", "", link(s["file"], s["line"]), "",
                "```python", *numbered(s["code"]), "```", ""]
        if s["text"]:
            out += [fill(s["text"]), ""]
        if after:
            out += [f"➡ **{move_text(s, after)}** → Stop {after['number']}, {link(after['file'], after['line'])}", ""]
    return "\n".join(out)


def to_html(text):
    """A printable copy. Handles only the Markdown that build() writes."""
    def inline(part):
        part = html.escape(part, quote=False)
        part = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"<span class='loc'>\1</span>", part)
        part = re.sub(r"`([^`]+)`", r"<code>\1</code>", part)
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", part)

    body, lines, i, opened = [], text.split("\n"), 0, False
    while i < len(lines):
        line = lines[i]
        if line.startswith("#### "):
            body.append(("</section>" if opened else "") + f"<section><h4>{inline(line[5:])}</h4>"); opened = True
        elif line.startswith("#"):
            if opened:
                body.append("</section>"); opened = False
            level = len(line) - len(line.lstrip("#"))
            body.append(f"<h{level}>{inline(line[level + 1:])}</h{level}>")
        elif line.startswith("```"):
            end = lines.index("```", i + 1)
            rows = [re.match(r"( *\d+)(.*)", row).groups() for row in lines[i + 1:end]]
            body.append("<pre>" + "".join(f"<div class='ln'><i>{n.strip()}</i><span>{html.escape(rest[2:]) or ' '}</span></div>"
                                          for n, rest in rows) + "</pre>")
            i = end
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([cell.strip() for cell in lines[i].strip("|").split("|")]); i += 1
            body.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>" + "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in rows[2:]) + "</table>")
            continue
        elif line.strip():
            kind = "next" if line.startswith("➡") else "route" if line.startswith("**Ruta:**") else "where" if line.startswith("[") else ""
            body.append(f"<p class='{kind}'>{inline(line)}</p>")
        i += 1
    style = """@page{size:A4;margin:13mm 12mm 14mm}*{box-sizing:border-box}
body{font-family:"Segoe UI",Calibri,Arial,sans-serif;color:#1d2433;font-size:9.6pt;line-height:1.42;margin:0 auto;max-width:900px;-webkit-print-color-adjust:exact;print-color-adjust:exact}
h1{font-size:18pt;margin:0 0 6px;color:#0b5f57}h2{font-size:14.5pt;margin:20px 0 6px;padding:5px 9px;background:#0b5f57;color:#fff;border-radius:4px;break-after:avoid}
h3{font-size:11.5pt;margin:16px 0 4px;padding-bottom:2px;border-bottom:2px solid #0b5f57;color:#0b5f57;break-after:avoid}
h4{font-size:10pt;margin:0 0 2px;color:#123}section{border:1px solid #d9dee8;border-radius:5px;padding:7px 10px;margin:6px 0;break-inside:avoid}
p{margin:4px 0}.loc{font-family:Consolas,monospace;font-size:8.6pt;font-weight:700;color:#0b5f57}
code{font-family:Consolas,monospace;font-size:8.6pt;background:#eef2f5;padding:0 3px;border-radius:3px}
pre{background:#f5f7f9;border:1px solid #e1e6ec;border-radius:4px;padding:5px 7px;margin:4px 0;font-family:Consolas,monospace;font-size:7.7pt;line-height:1.38}
.ln{display:flex}.ln i{flex:0 0 30px;color:#8692a0;font-style:normal}.ln span{white-space:pre-wrap;overflow-wrap:anywhere}
.where{margin:0}.next{background:#e6f4f1;border-left:4px solid #0b877c;padding:3px 8px;margin:5px 0 0}
.route{background:#fff8e6;border:1px solid #f0dca8;border-radius:4px;padding:5px 8px;font-size:8.4pt;font-family:Consolas,monospace;line-height:1.6;break-inside:avoid}
table{border-collapse:collapse;width:100%;margin:6px 0;font-size:9pt}th,td{border:1px solid #d9dee8;padding:3px 7px;text-align:left;vertical-align:top}
th{background:#eef4f3}tr{break-inside:avoid}"""
    return ("<!doctype html><html lang='fil'><head><meta charset='utf-8'><title>Code Guide</title><style>" + style + "</style></head><body>"
            + "".join(body) + ("</section>" if opened else "") + "</body></html>")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--html", type=Path)
    options = parser.parse_args()
    content = build()
    if options.check:
        if not GUIDE.exists() or GUIDE.read_text(encoding="utf-8") != content:
            sys.exit("CODE_GUIDE.md is outdated. Run: python scripts/build_code_guide.py")
        print("CODE_GUIDE.md matches the code.")
    else:
        GUIDE.write_text(content, encoding="utf-8", newline="\n")
        print("Wrote CODE_GUIDE.md")
    if options.html:
        options.html.write_text(to_html(content), encoding="utf-8")
        print(f"Wrote {options.html}")
