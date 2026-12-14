# Code guide: ang biyahe ng Proposed Algorithm sa code

Parang biyahe papuntang Quiapo: hindi ka makakarating nang hindi dumadaan sa mga lugar sa pagitan. Ganoon din ang code. Bawat **Stop** ay isang lugar sa code na dinadaanan, sunod-sunod, walang nilalaktawan: papasok sa isang function, tapos babalik sa tumawag. Sa dulo ng bawat stop, nakasulat kung saan ang **susunod**.

Lahat ng biyahe ay dumadaan sa [src/proposed_algorithm.py](src/proposed_algorithm.py): nandoon ang Step 1 hanggang Step 8, sunod-sunod.

Sa VS Code: **Ctrl + G** para pumunta sa line number. **Ctrl + P** para magbukas ng file. **Ctrl + click** sa pangalan ng function para pumasok dito, at **Alt + ←** para bumalik.

## Hanapin ang step

| Step sa thesis | Mga stop |
|---|---|
| **1** | 12, 13 |
| **1a** | 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27 |
| **1b** | 19, 20, 21, 22, 26 |
| **1c** | 33, 72, 73 |
| **1d** | 33, 34 |
| **2a** | 35, 36 |
| **2b** | 37, 38 |
| **2c** | 53, 54, 55, 56, 57, 58, 59 |
| **2d** | 92, 93, 97, 98, 158 |
| **2e** | 54, 59, 60 |
| **3** | 74 |
| **3a** | 75 |
| **3b** | 61, 62, 65, 66, 67, 68 |
| **3c** | 61, 62, 65, 66, 67, 68 |
| **3d** | 76, 78, 90 |
| **3e** | 81, 82, 83, 90 |
| **3f** | 75, 82 |
| **3g** | 77, 79 |
| **3h** | 61, 63, 64 |
| **4a** | 69, 70, 71, 80, 88 |
| **4b** | 89, 91 |
| **4c** | 84, 85, 86, 87 |
| **5** | 95, 96 |
| **5a** | 94, 99, 101, 159 |
| **5b** | 94, 99, 158 |
| **5c** | 99, 100, 101 |
| **6** | 102, 108 |
| **6a** | 104 |
| **6b** | 103, 104, 109, 110 |
| **6c** | 105, 106 |
| **6d** | 105, 106, 107, 131, 132, 133, 134, 135, 136 |
| **7** | 160 |
| **7a** | 121, 122, 127 |
| **7b** | 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 122, 123, 124, 125, 126 |
| **7c** | 127 |
| **7d** | 128, 129 |
| **7e** | 130 |
| **7f** | 125 |
| **8** | 143, 144, 145, 147, 150, 151 |
| **8a to 8e** | 146 |
| **8b** | 137, 138 |
| **8d** | 137, 138 |
| **8e** | 139, 140 |
| **8f** | 141, 142, 148, 149 |

## Apat na models

| Model | Pangalan sa thesis | Training rows | Interaction terms | Nasa code bilang |
|---|---|---|---|---|
| A | Traditional MLR | original | wala | `traditional` |
| B | MLR + IQR (Solution 1) | capped | wala | `models`, "Baseline MLR" |
| D | MLR + Interaction Terms (Solution 2) | original | meron | `interaction_only` |
| C | Enhanced MLR (Solution 1 + 2) | capped | meron | `models`, "Enhanced MLR" |

**Ingat dito:** ang "Baseline" sa loob ng code ay pangalan lang ng model na walang interaction terms. Ang baseline sa thesis (Step 4a) ay Model A, ang `traditional`.

## Biyahe 1: Pag-upload ng dataset (Step 1, 2a, 2b)

Nagsisimula kapag pumili ka ng CSV o Excel file sa Training page. Natatapos kapag lumabas ang "Dataset ready".

### Sa website: pagpili ng file

**Ruta:** 1 AnalysisPage.tsx:36 → 2 api.ts:66 → 3 routes.py:46 → 4 step1_dataset_collection.py:310 → 5 step1_dataset_collection.py:329 → 6 AnalysisPage.tsx:42 → 7 useExperiment.ts:68 → 8 api.ts:67 → 9 routes.py:72 → 10 experiments.py:111 → 11 experiments.py:120

#### Stop 1 · `upload() sa Training page`

[frontend/src/pages/AnalysisPage.tsx:36](frontend/src/pages/AnalysisPage.tsx#L36)

```python
  36  const upload = async (file: File) => {
  37    if (inspecting.current || busy) return false
  38    inspecting.current = true; setChecking(true); setRejected(''); w.setError('')
  39    try {
  40      const inspection = await api.inspect(file)
  41      if (inspection.purpose !== 'training') onPredictionDataset({file, inspection})
  42      else await w.upload(file)
```

Pinili mo ang file. Ipapa-check muna ito sa server (`api.inspect`) bago i-upload.

➡ **Papasok sa `api.inspect()`** → Stop 2, [frontend/src/services/api.ts:66](frontend/src/services/api.ts#L66)

#### Stop 2 · `api.inspect()`

[frontend/src/services/api.ts:66](frontend/src/services/api.ts#L66)

```python
  66  inspect: (file: File) => { const data = new FormData(); data.append('file', file); return request<DatasetInspection>('/datasets/inspect', {method: 'POST', body: data}) },
```

Ipinapadala ang file sa server, sa address na `/api/datasets/inspect`.

➡ **Lilipat sa server (Python)** → Stop 3, [backend/app/api/routes.py:46](backend/app/api/routes.py#L46)

#### Stop 3 · `inspect_dataset()`

[backend/app/api/routes.py:46](backend/app/api/routes.py#L46)

```python
  46  async def inspect_dataset(file: UploadFile = File(...)):
  47      content = await file.read(MAX_UPLOAD_BYTES + 1)
  48      await file.close()
  49      if len(content) > MAX_UPLOAD_BYTES: raise HTTPException(413, "The dataset exceeds the 25 MB upload limit.")
  50      if not content: raise ValueError("Choose a nonempty dataset.")
  51      from starlette.concurrency import run_in_threadpool
  52      return await run_in_threadpool(inspect_dataset_bytes, file.filename or "dataset.csv", content)
```

Tinatanggap ang file (hanggang 25 MB), tapos tinatawag ang `inspect_dataset_bytes()`.

➡ **Papasok sa `inspect_dataset_bytes()`** → Stop 4, [src/step1_dataset_collection.py:310](src/step1_dataset_collection.py#L310)

#### Stop 4 · `inspect_dataset_bytes()`

[src/step1_dataset_collection.py:310](src/step1_dataset_collection.py#L310)

```python
 310  def inspect_dataset_bytes(name, content):
 311      """Validate an upload and identify its purpose without creating a training run."""
 312      data = validate_data(read_frame(BytesIO(content), Path(name).suffix.lower()),
 313                           require_target=False, allow_missing_predictors=True)
 314      missing = {col: int(data[col].isna().sum()) for col in NUMERICAL if data[col].isna().any()}
 315      recorded = int(recorded_target_mask(data).sum())
 316      if 0 < recorded < len(data):
```

Binubuksan at chine-check ang file gamit ang `read_frame()` at `validate_data()` (ang detalye ng dalawa ay nasa Stop 17 at Stop 19). Binibilang kung ilang row ang may Actual Waiting Time.

➡ **Tutuloy sa dulo ng parehong function** → Stop 5, [src/step1_dataset_collection.py:329](src/step1_dataset_collection.py#L329)

#### Stop 5 · `inspect_dataset_bytes()`

[src/step1_dataset_collection.py:329](src/step1_dataset_collection.py#L329)

```python
 329  return {"purpose": "training" if recorded else "source_review" if missing else "prediction", "rows": len(data),
```

Kapag lahat ng row ay may wait, ang sagot ay `training`.

➡ **Babalik sa website (sa `upload()` ng Training page), dala ang `purpose`** → Stop 6, [frontend/src/pages/AnalysisPage.tsx:42](frontend/src/pages/AnalysisPage.tsx#L42)

#### Stop 6 · `upload() sa Training page`

[frontend/src/pages/AnalysisPage.tsx:42](frontend/src/pages/AnalysisPage.tsx#L42)

```python
  42  else await w.upload(file)
```

Training file ito, kaya ia-upload na.

➡ **Papasok sa `w.upload()`** → Stop 7, [frontend/src/hooks/useExperiment.ts:68](frontend/src/hooks/useExperiment.ts#L68)

#### Stop 7 · `useExperiment.upload()`

[frontend/src/hooks/useExperiment.ts:68](frontend/src/hooks/useExperiment.ts#L68)

```python
  68  const upload = (file: File) => perform(async () => { accept(await api.upload(file)); setExperiments(await api.list()); setNotice('Dataset ready. Select Train & evaluate to continue.') }, 'upload')
```

Tinatawag ang `api.upload()`. Kapag tapos na, lalabas ang "Dataset ready".

➡ **Papasok sa `api.upload()`** → Stop 8, [frontend/src/services/api.ts:67](frontend/src/services/api.ts#L67)

#### Stop 8 · `api.upload()`

[frontend/src/services/api.ts:67](frontend/src/services/api.ts#L67)

```python
  67  upload: (file: File) => { const data = new FormData(); data.append('file', file); return request<Experiment>('/experiments', { method: 'POST', body: data }) },
```

Ipinapadala ang file sa `/api/experiments`.

➡ **Lilipat sa server (Python)** → Stop 9, [backend/app/api/routes.py:72](backend/app/api/routes.py#L72)

#### Stop 9 · `upload()`

[backend/app/api/routes.py:72](backend/app/api/routes.py#L72)

```python
  72  async def upload(request: Request, file: UploadFile = File(...)):
  73      content = await file.read(MAX_UPLOAD_BYTES + 1)
  74      await file.close()
  75      if len(content) > MAX_UPLOAD_BYTES: raise HTTPException(413, "The dataset exceeds the 25 MB upload limit.")
  76      if not content: raise ValueError("Choose a nonempty recorded dataset.")
  77      # Run parsing in a thread, keeping the API responsive while Excel is read.
  78      from starlette.concurrency import run_in_threadpool
  79      return await run_in_threadpool(request.app.state.store.create, file.filename or "dataset.csv", content)
```

Tinatanggap ang file, tapos tinatawag ang `create()`.

➡ **Papasok sa `ExperimentStore.create()`** → Stop 10, [backend/app/services/experiments.py:111](backend/app/services/experiments.py#L111)

#### Stop 10 · `ExperimentStore.create()`

[backend/app/services/experiments.py:111](backend/app/services/experiments.py#L111)

```python
 111  def create(self, name, content):
 112      suffix = Path(name).suffix.lower()
 113      if suffix not in (".csv", ".xlsx"): raise ValueError("Upload a CSV or .xlsx Excel dataset.")
 114      sid = uuid.uuid4().hex
 115      folder = self.directory(sid)
 116      folder.mkdir()
 117      path = folder / ("source" + suffix)
 118      path.write_bytes(content)
```

Sine-save ang file sa sariling folder, sa loob ng `.web-data/`.

➡ **Tutuloy sa `ExperimentStore.create()`** → Stop 11, [backend/app/services/experiments.py:120](backend/app/services/experiments.py#L120)

#### Stop 11 · `ExperimentStore.create()`

[backend/app/services/experiments.py:120](backend/app/services/experiments.py#L120)

```python
 120  config = ResearchConfig(**documented_units(path))
 121  prepared = prepare_experiment(path, config)  # go to prepare_experiment() in proposed_algorithm.py (Stop 12)
```

Kinukuha ang settings sa `src/config.py` (80/20, seed 42, 1.5 × IQR, at iba pa). Tapos tinatawag ang **Proposed Algorithm**.

➡ **Papasok sa `prepare_experiment()`, ang simula ng Proposed Algorithm** → Stop 12, [src/proposed_algorithm.py:44](src/proposed_algorithm.py#L44)

### STEP 1. DATASET COLLECTION

**Ruta:** 12 proposed_algorithm.py:44 → 13 config.py:103 → 14 proposed_algorithm.py:52 → 15 step1_dataset_collection.py:24 → 16 step1_dataset_collection.py:30 → 17 step1_dataset_collection.py:38 → 18 step1_dataset_collection.py:35 → 19 step1_dataset_collection.py:62 → 20 step1_dataset_collection.py:70 → 21 step1_dataset_collection.py:79 → 22 step1_dataset_collection.py:84 → 23 step1_dataset_collection.py:98 → 24 step1_dataset_collection.py:108 → 25 step1_dataset_collection.py:121 → 26 step1_dataset_collection.py:118 → 27 proposed_algorithm.py:58 → 28 proposed_algorithm.py:171 → 29 step1_dataset_collection.py:243 → 30 step1_dataset_collection.py:228 → 31 step1_dataset_collection.py:246 → 32 proposed_algorithm.py:174 → 33 proposed_algorithm.py:62 → 34 step1_dataset_collection.py:175

#### Stop 12 · Step 1 · `prepare_experiment()`

[src/proposed_algorithm.py:44](src/proposed_algorithm.py#L44)

```python
  44  def prepare_experiment(source, config):
  45      """Runs when a dataset is uploaded: STEP 1, STEP 2a and STEP 2b."""
  46      config = deepcopy(config).validate()  # go to ResearchConfig.validate() in config.py (Stop 13)
```

Simula ng Proposed Algorithm. Kinokopya ang settings at chine-check gamit ang `validate()`.

➡ **Papasok sa `ResearchConfig.validate()`** → Stop 13, [src/config.py:103](src/config.py#L103)

#### Stop 13 · Step 1 · `ResearchConfig.validate()`

[src/config.py:103](src/config.py#L103)

```python
 103  def validate(self):
 104      import math
 105      if self.schema_version != SCHEMA_VERSION:
 106          raise ValueError("This model uses an incompatible predictor schema. Train a new model with the current six predictors.")
```

Isa-isang chine-check ang settings. Halimbawa: dapat number ang seed, at dapat nasa pagitan ng 0 at 1 ang test size. Kapag may mali, dito hihinto ang lahat. Kapag tama, ibinabalik ang settings (`return self`).

➡ **Babalik sa `prepare_experiment()`** → Stop 14, [src/proposed_algorithm.py:52](src/proposed_algorithm.py#L52)

#### Stop 14 · Step 1a · `prepare_experiment()`

[src/proposed_algorithm.py:52](src/proposed_algorithm.py#L52)

```python
  52  if isinstance(source, pd.DataFrame):
  53      data = validate_data(source)
  54      source_name = "in-memory dataset"
  55      source_hash = sha256(data.to_csv(index=False).encode("utf-8")).hexdigest()
  56  else:
  57      source = Path(source)
  58      data = load_dataset(source)                         # go to load_dataset() in step1_dataset_collection.py
```

Galing sa website ang file (hindi table), kaya ang `else` (line 56) ang dadaanan, papunta sa `load_dataset()`.

➡ **Papasok sa `load_dataset()`** → Stop 15, [src/step1_dataset_collection.py:24](src/step1_dataset_collection.py#L24)

#### Stop 15 · Step 1a · `load_dataset()`

[src/step1_dataset_collection.py:24](src/step1_dataset_collection.py#L24)

```python
  24  def load_dataset(path):
  25      """STEP 1a. Gather the recorded observations from the uploaded file."""
  26      path = Path(path)
  27      return load_dataset_bytes(path.name, path.read_bytes(), require_target=True)  # go to load_dataset_bytes() in step1_dataset_collection.py (Stop 16)
```

Binabasa ang laman ng file.

➡ **Papasok sa `load_dataset_bytes()`** → Stop 16, [src/step1_dataset_collection.py:30](src/step1_dataset_collection.py#L30)

#### Stop 16 · Step 1a · `load_dataset_bytes()`

[src/step1_dataset_collection.py:30](src/step1_dataset_collection.py#L30)

```python
  30  def load_dataset_bytes(name, content, require_target=False):
  31      """Read the file, then check every column."""
  32      suffix = Path(name).suffix.lower()
  33      stream = BytesIO(content)
  34      data = read_frame(stream, suffix)                       # open the CSV or Excel file
  35      return validate_data(data, require_target=require_target)  # check the columns
```

Dalawang trabaho: buksan ang file (`read_frame`), tapos i-check ang mga column (`validate_data`).

➡ **Papasok sa `read_frame()`** → Stop 17, [src/step1_dataset_collection.py:38](src/step1_dataset_collection.py#L38)

#### Stop 17 · Step 1a · `read_frame()`

[src/step1_dataset_collection.py:38](src/step1_dataset_collection.py#L38)

```python
  38  def read_frame(stream, suffix):
  39      """Open the CSV or Excel file."""
  40      text_columns = {c: str for c in (ROW_ID, "Station / Stop", "Station ID", "Station", "Observation ID", "Source Observation ID", "Source Stop ID", "Source Route ID", "MTA Complex ID")}
  41      if suffix == ".csv":
  42          header = pd.read_csv(stream, header=None, nrows=1, keep_default_na=False).iloc[0]
  43          stream.seek(0)
  44          if header.duplicated().any():
  45              raise ValueError("Duplicate column names are not allowed.")
  46          return pd.read_csv(stream, dtype=text_columns, keep_default_na=False)  # back to load_dataset_bytes() in step1_dataset_collection.py, line 34
```

Binubuksan ang CSV. Bawal ang dalawang column na pareho ang pangalan. (Kung Excel, lines 47 hanggang 58 ang dadaanan.)

➡ **Papasok sa `load_dataset_bytes()`** → Stop 18, [src/step1_dataset_collection.py:35](src/step1_dataset_collection.py#L35)

#### Stop 18 · Step 1a · `load_dataset_bytes()`

[src/step1_dataset_collection.py:35](src/step1_dataset_collection.py#L35)

```python
  35  return validate_data(data, require_target=require_target)  # check the columns
```

Bumalik dito dala ang table. Susunod, chine-check ang bawat column.

➡ **Papasok sa `validate_data()`** → Stop 19, [src/step1_dataset_collection.py:62](src/step1_dataset_collection.py#L62)

#### Stop 19 · Step 1a, 1b · `validate_data()`

[src/step1_dataset_collection.py:62](src/step1_dataset_collection.py#L62)

```python
  62  def validate_data(frame, require_target=True, allow_missing_predictors=False):
  63      """STEP 1a and 1b. Check that the six predictors and the Actual Waiting Time are complete and valid."""
  64      frame = frame.copy()
  65      if "Observed Vehicle Frequency" in frame:
  66          if "Vehicle Frequency" in frame:
  67              raise ValueError("Use only Vehicle Frequency, or its import alias, not both columns.")
  68          frame = frame.rename(columns={"Observed Vehicle Frequency": "Vehicle Frequency"})
```

Simula ng pag-check. Kung `Observed Vehicle Frequency` ang pangalan ng column, ginagawang `Vehicle Frequency`.

➡ **Tutuloy sa `validate_data()`** → Stop 20, [src/step1_dataset_collection.py:70](src/step1_dataset_collection.py#L70)

#### Stop 20 · Step 1a, 1b · `validate_data()`

[src/step1_dataset_collection.py:70](src/step1_dataset_collection.py#L70)

```python
  70  required = [*PREDICTORS, *([TARGET] if require_target else [])]  # the six predictors + Actual Waiting Time
  71  if frame.columns.duplicated().any():
  72      raise ValueError("Duplicate column names are not allowed.")
  73  missing = set(required) - set(frame.columns)            # columns that are not in the file
  74  if missing:
  75      raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
  76  if frame.empty:
  77      raise ValueError("This file has no observations. Fill the template with recorded data first.")
```

**Ito ang Step 1a at 1b.** Kailangan ang 6 predictors (X) at ang `Actual Waiting Time` (y). Kapag may kulang na column o walang laman ang file, hihinto.

➡ **Tutuloy sa `validate_data()`** → Stop 21, [src/step1_dataset_collection.py:79](src/step1_dataset_collection.py#L79)

#### Stop 21 · Step 1a, 1b · `validate_data()`

[src/step1_dataset_collection.py:79](src/step1_dataset_collection.py#L79)

```python
  79  for col in required:
  80      if allow_missing_predictors and col in NUMERICAL:
  81          continue
  82      if data[col].isna().any():
  83          raise ValueError(f"{col}: missing values; correct the source file before importing.")
```

Bawal ang blankong cell sa mga kailangang column.

➡ **Tutuloy sa `validate_data()`** → Stop 22, [src/step1_dataset_collection.py:84](src/step1_dataset_collection.py#L84)

#### Stop 22 · Step 1a, 1b · `validate_data()`

[src/step1_dataset_collection.py:84](src/step1_dataset_collection.py#L84)

```python
  84  for col in (*NUMERICAL, *([TARGET] if require_target else [])):
  85      if data[col].map(lambda value: isinstance(value, (bool, np.bool_))).any():
  86          raise ValueError(f"{col}: all values must be numerical, not booleans.")
  87      missing = data[col].isna() | data[col].astype(str).str.strip().eq("")
  88      review_only = allow_missing_predictors and col in NUMERICAL
  89      if missing.any() and not review_only:
  90          raise ValueError(f"{col}: missing values; recorded values are required.")
  91      try:
  92          data[col] = pd.to_numeric(data[col].mask(missing), errors="raise").astype(float)  # text to number
  93      except (ValueError, TypeError) as exc:
  94          raise ValueError(f"{col}: all values must be numerical.") from exc
  95      present = data.loc[~missing, col] if review_only else data[col]
  96      if not np.isfinite(present).all() or (present < 0).any():
  97          raise ValueError(f"{col}: values must be finite and nonnegative.")
```

Passenger Volume, Vehicle Frequency at Actual Waiting Time: dapat number, hindi blanko, at hindi negative.

➡ **Tutuloy sa `validate_data()`** → Stop 23, [src/step1_dataset_collection.py:98](src/step1_dataset_collection.py#L98)

#### Stop 23 · Step 1a · `validate_data()`

[src/step1_dataset_collection.py:98](src/step1_dataset_collection.py#L98)

```python
  98  for col in CATEGORICAL:
  99      data[col] = data[col].astype(str).str.strip()
 100      if data[col].eq("").any():
 101          raise ValueError(f"{col}: empty category values are not allowed.")
 102      if col in CATEGORY_VALUES:
 103          canonical = {value.casefold(): value for value in CATEGORY_VALUES[col]}
 104          normalized = data[col].str.casefold().map(canonical)
 105          if normalized.isna().any():
 106              raise ValueError(f"{col}: unexpected categories. Use: {', '.join(CATEGORY_VALUES[col])}.")
 107          data[col] = normalized
```

Station, Time of Day, Day of Week at Month of Year: inaayos ang pagkakasulat (hal. `monday` → `Monday`). Kapag hindi kilala ang category, hihinto.

➡ **Tutuloy sa `validate_data()`** → Stop 24, [src/step1_dataset_collection.py:108](src/step1_dataset_collection.py#L108)

#### Stop 24 · Step 1a · `validate_data()`

[src/step1_dataset_collection.py:108](src/step1_dataset_collection.py#L108)

```python
 108  if ROW_ID not in data:
 109      source_id = next((c for c in ("Observation ID", "Source Observation ID") if c in data
 110                        and not data[c].fillna("").astype(str).str.strip().eq("").all()), None)
 111      data.insert(0, ROW_ID, data[source_id] if source_id else [f"R{i:06d}" for i in range(1, len(data) + 1)])
 112  if data[ROW_ID].isna().any():
 113      raise ValueError("Record IDs must not be missing.")
 114  data[ROW_ID] = data[ROW_ID].astype(str).str.strip()
 115  if data[ROW_ID].duplicated().any() or data[ROW_ID].eq("").any():
 116      raise ValueError("Record IDs must be unique and nonempty.")
 117  validate_prediction_timing(data)  # go to validate_prediction_timing() in step1_dataset_collection.py (Stop 25)
```

Binibigyan ng `Record ID` ang bawat row kung wala pa, at bawal ang dalawang row na pareho ang ID.

➡ **Papasok sa `validate_prediction_timing()`** → Stop 25, [src/step1_dataset_collection.py:121](src/step1_dataset_collection.py#L121)

#### Stop 25 · Step 1a · `validate_prediction_timing()`

[src/step1_dataset_collection.py:121](src/step1_dataset_collection.py#L121)

```python
 121  def validate_prediction_timing(data):
 122      """Check supplied audit timestamps; six-column files still need a researcher declaration."""
 123      origin = next((c for c in ("Prediction Timestamp", "Passenger Arrival Timestamp") if c in data), None)
 124      if origin is None:
 125          return  # back to validate_data() in step1_dataset_collection.py, line 117
```

Kung walang timestamp columns ang file, babalik agad dito (line 125).

➡ **Papasok sa `validate_data()`** → Stop 26, [src/step1_dataset_collection.py:118](src/step1_dataset_collection.py#L118)

#### Stop 26 · Step 1a, 1b · `validate_data()`

[src/step1_dataset_collection.py:118](src/step1_dataset_collection.py#L118)

```python
 118  return data.set_index(ROW_ID, drop=False)  # back to load_dataset_bytes() in step1_dataset_collection.py, line 35
```

Tapos na ang pag-check. Ibinabalik ang malinis na table.

➡ **Babalik sa `load_dataset_bytes()` → `load_dataset()` → `prepare_experiment()`, dala ang `data`** → Stop 27, [src/proposed_algorithm.py:58](src/proposed_algorithm.py#L58)

#### Stop 27 · Step 1a · `prepare_experiment()`

[src/proposed_algorithm.py:58](src/proposed_algorithm.py#L58)

```python
  58      data = load_dataset(source)                         # go to load_dataset() in step1_dataset_collection.py
  59      source_name = str(source.resolve())
  60      source_hash = sha256(source.read_bytes()).hexdigest()
  61  check_transport_mode(data, config)  # go to check_transport_mode() in proposed_algorithm.py (Stop 28)
```

Nasa `data` na ang buong dataset. Kinukuha rin ang pangalan at unique code (SHA-256) ng file, para mapatunayan kung anong dataset ang ginamit. Susunod, ang `check_transport_mode()`.

➡ **Papasok sa `check_transport_mode()`** → Stop 28, [src/proposed_algorithm.py:171](src/proposed_algorithm.py#L171)

#### Stop 28 · `check_transport_mode()`

[src/proposed_algorithm.py:171](src/proposed_algorithm.py#L171)

```python
 171  def check_transport_mode(data, config):
 172      """Bus and train data are never mixed in one model."""
 173      mode = dataset_mode(data)  # go to dataset_mode() in step1_dataset_collection.py (Stop 29)
 174      declared = config.research_notes.get("transport_mode", "unknown")
```

Bawal paghaluin ang bus at train. Tinitingnan muna kung ano ang laman ng file.

➡ **Papasok sa `dataset_mode()`** → Stop 29, [src/step1_dataset_collection.py:243](src/step1_dataset_collection.py#L243)

#### Stop 29 · `dataset_mode()`

[src/step1_dataset_collection.py:243](src/step1_dataset_collection.py#L243)

```python
 243  def dataset_mode(data):
 244      """Bus or train. The two are never mixed in one model."""
 245      labels, column = transport_labels(data, ResearchConfig())  # go to transport_labels() in step1_dataset_collection.py (Stop 30)
```

Kinukuha ang bus o train ng bawat row.

➡ **Papasok sa `transport_labels()`** → Stop 30, [src/step1_dataset_collection.py:228](src/step1_dataset_collection.py#L228)

#### Stop 30 · `transport_labels()`

[src/step1_dataset_collection.py:228](src/step1_dataset_collection.py#L228)

```python
 228  def transport_labels(frame, config):
 229      """Bus/train label of every row. It is never a predictor."""
 230      columns = {str(c).strip().lower(): c for c in frame.columns}
 231      column = next((columns[key] for key in MODE_COLUMNS if key in columns), None)
 232      if column is not None and frame[column].fillna("").astype(str).str.strip().eq("").all():
 233          column = None  # An unused optional template column may be declared in the UI.
 234      if column is not None:
 235          # Explicit invalid/missing row values stay unspecified, even with a dataset declaration.
 236          labels = frame[column].fillna("").astype(str).str.strip().str.lower().map(MODE_VALUES).fillna("unspecified")
 237      else:
 238          declared = getattr(config, "research_notes", {}).get("transport_mode", "unknown")
 239          labels = pd.Series(declared if declared in ("bus", "train") else "unspecified", index=frame.index)
 240      return labels, column  # back to dataset_mode() in step1_dataset_collection.py, line 245
```

Hinahanap ang column na `Transport Mode`. Bawat row ay nagiging `bus` o `train`.

➡ **Papasok sa `dataset_mode()`** → Stop 31, [src/step1_dataset_collection.py:246](src/step1_dataset_collection.py#L246)

#### Stop 31 · `dataset_mode()`

[src/step1_dataset_collection.py:246](src/step1_dataset_collection.py#L246)

```python
 246  modes = set(labels)
 247  if column and (len(modes) != 1 or "unspecified" in modes):
 248      raise ValueError("Use separate Bus and Train datasets, with a consistent valid Transport Mode on every row.")
 249  return next(iter(modes)) if column else "unknown"  # back to check_transport_mode() in proposed_algorithm.py, line 173
```

Dapat iisa lang ang mode sa buong file. Ibinabalik ang `bus` o `train`.

➡ **Papasok sa `check_transport_mode()`** → Stop 32, [src/proposed_algorithm.py:174](src/proposed_algorithm.py#L174)

#### Stop 32 · `check_transport_mode()`

[src/proposed_algorithm.py:174](src/proposed_algorithm.py#L174)

```python
 174  declared = config.research_notes.get("transport_mode", "unknown")
 175  if declared == "mixed" or (mode != "unknown" and declared not in ("unknown", mode)):
 176      raise ValueError("Bus and Train require separate models. The declared mode must match the dataset.")
```

Kapag hindi tugma ang file sa piniling mode, hihinto.

➡ **Babalik sa `prepare_experiment()`** → Stop 33, [src/proposed_algorithm.py:62](src/proposed_algorithm.py#L62)

#### Stop 33 · Step 1c, 1d · `prepare_experiment()`

[src/proposed_algorithm.py:62](src/proposed_algorithm.py#L62)

```python
  62  # 1c. X and y are separated by organize_x_and_y() when the models are trained (Step 4).
  63  # 1d. Divide the dataset: 80% training, 20% test, random seed 42.
  64  train, test = split_dataset(data, config)               # go to split_dataset() in step1_dataset_collection.py
```

**Step 1c:** Ang paghiwalay ng X at y ay nangyayari mamaya, sa Step 4 (Stop 73). **Step 1d:** hahatiin na ang dataset.

➡ **Papasok sa `split_dataset()`** → Stop 34, [src/step1_dataset_collection.py:175](src/step1_dataset_collection.py#L175)

#### Stop 34 · Step 1d · `split_dataset()`

[src/step1_dataset_collection.py:175](src/step1_dataset_collection.py#L175)

```python
 175  def split_dataset(data, config):
 176      """STEP 1d. Divide the dataset: 80% for training and 20% for testing, always the same rows (seed 42)."""
 177      config.validate()
 178      if len(data) < 10:
 179          raise ValueError("At least 10 recorded observations are needed to create a split; substantially more are needed for research.")
 180      if config.split_method == "grouped":
 181          train, test, column = grouped_split(data, config)
 182          if len(train) < 2 or len(test) < 2:
 183              raise ValueError(f"The grouped split needs at least two training and two test rows. Adjust the test fraction or add more {column} groups.")
 184      else:
 185          train, test = train_test_split(data, test_size=config.test_size, random_state=config.random_state)  # 80% / 20%, seed 42
 186          if len(train) < 2 or len(test) < 2:
 187              raise ValueError("The chosen split needs at least two training and two test rows.")
 188      return train.copy(), test.copy()  # back to prepare_experiment() in proposed_algorithm.py, line 64
```

**Ito ang Step 1d.** Kailangan ng 10 rows man lang. Random ang hati (`train_test_split`), pero laging pareho ang rows dahil sa seed 42: 80% training, 20% test. Ang test rows ay hindi na gagamitin sa pag-aaral ng model.

➡ **Papasok sa `prepare_experiment()`** → Stop 35, [src/proposed_algorithm.py:69](src/proposed_algorithm.py#L69)

### STEP 2. IRREGULARITY DETECTION (SOLUTION 1: IQR), 2a at 2b

**Ruta:** 35 proposed_algorithm.py:69 → 36 step2_irregularity_detection.py:23 → 37 proposed_algorithm.py:71 → 38 step2_irregularity_detection.py:41 → 39 proposed_algorithm.py:74 → 40 step1_dataset_collection.py:398 → 41 proposed_algorithm.py:199 → 42 experiments.py:126

#### Stop 35 · Step 2a · `prepare_experiment()`

[src/proposed_algorithm.py:69](src/proposed_algorithm.py#L69)

```python
  69  # 2a. Q1, Q3, IQR, lower bound and upper bound, from the training rows only.
  70  bounds = fit_iqr(train, config.iqr_columns, config.iqr_multiplier)  # go to fit_iqr() in step2_irregularity_detection.py
```

Training rows lang (`train`) ang ipinapasok.

➡ **Papasok sa `fit_iqr()`** → Stop 36, [src/step2_irregularity_detection.py:23](src/step2_irregularity_detection.py#L23)

#### Stop 36 · Step 2a · `fit_iqr()`

[src/step2_irregularity_detection.py:23](src/step2_irregularity_detection.py#L23)

```python
  23  def fit_iqr(training, columns, multiplier=1.5):
  24      """STEP 2a. Q1, Q3, IQR and the two bounds, computed from the training rows only."""
  25      if not columns or not set(columns) <= set((*NUMERICAL, TARGET)):
  26          raise ValueError("IQR screens numeric predictors and recorded waiting time only, never categories or dummy columns.")
  27      quartiles = training[list(columns)].quantile([0.25, 0.75], interpolation="linear")  # Q1 = 25%, Q3 = 75%
  28      result = pd.DataFrame({"Q1": quartiles.loc[0.25], "Q3": quartiles.loc[0.75]})
  29      result["IQR"] = result.Q3 - result.Q1                                # IQR = Q3 - Q1
  30      result["Lower Bound"] = result.Q1 - multiplier * result.IQR          # Q1 - 1.5 x IQR
  31      result["Upper Bound"] = result.Q3 + multiplier * result.IQR          # Q3 + 1.5 x IQR
  32      result.index.name = "Factor"
  33      return result  # back to prepare_experiment() in proposed_algorithm.py, line 70
```

**Ito ang Step 2a.** Para sa Passenger Volume, Vehicle Frequency at Actual Waiting Time: Q1 (25%), Q3 (75%), IQR = Q3 − Q1, Lower Bound = Q1 − 1.5 × IQR, Upper Bound = Q3 + 1.5 × IQR. Ibinabalik ang table na ito.

➡ **Papasok sa `prepare_experiment()`** → Stop 37, [src/proposed_algorithm.py:71](src/proposed_algorithm.py#L71)

#### Stop 37 · Step 2b · `prepare_experiment()`

[src/proposed_algorithm.py:71](src/proposed_algorithm.py#L71)

```python
  71  # 2b. Flag the training values outside the bounds.
  72  flags = flag_irregularities(train, bounds)              # go to flag_irregularities() in step2_irregularity_detection.py
```

Ang table ng bounds ay nasa `bounds` na. Ipapasok ito sa `flag_irregularities()`.

➡ **Papasok sa `flag_irregularities()`** → Stop 38, [src/step2_irregularity_detection.py:41](src/step2_irregularity_detection.py#L41)

#### Stop 38 · Step 2b · `flag_irregularities()`

[src/step2_irregularity_detection.py:41](src/step2_irregularity_detection.py#L41)

```python
  41  def flag_irregularities(training, bounds):
  42      """STEP 2b. List every training value that is below the lower bound or above the upper bound."""
  43      records = []
  44      for col, b in bounds.iterrows():
  45          mask = (training[col] < b["Lower Bound"]) | (training[col] > b["Upper Bound"])  # outside the bounds?
  46          for rid, row in training.loc[mask].iterrows():
  47              records.append({ROW_ID: rid, "Factor": col, "Value": row[col],  # record the flagged value
  48                              "Lower Bound": b["Lower Bound"], "Upper Bound": b["Upper Bound"]})
  49      return pd.DataFrame(records, columns=[ROW_ID, "Factor", "Value", "Lower Bound", "Upper Bound"])  # back to prepare_experiment() in proposed_algorithm.py, line 72
```

**Ito ang Step 2b.** Bawat value na mas mababa sa Lower Bound o mas mataas sa Upper Bound ay nililista: Record ID, factor, value, at ang dalawang bound. Hindi pa binabago ang value dito.

➡ **Papasok sa `prepare_experiment()`** → Stop 39, [src/proposed_algorithm.py:74](src/proposed_algorithm.py#L74)

#### Stop 39 · `prepare_experiment()`

[src/proposed_algorithm.py:74](src/proposed_algorithm.py#L74)

```python
  74  return PreparedExperiment(config, data, train, test, bounds, flags, source_name, source_hash,
  75                            source_declarations(source, config.research_notes))  # go to source_declarations() in step1_dataset_collection.py (Stop 40)
```

Pinagsasama ang lahat: settings, buong data, training rows, test rows, bounds, flags. Kinukuha rin ang notes tungkol sa source ng data (`source_declarations`).

➡ **Papasok sa `source_declarations()`** → Stop 40, [src/step1_dataset_collection.py:398](src/step1_dataset_collection.py#L398)

#### Stop 40 · `source_declarations()`

[src/step1_dataset_collection.py:398](src/step1_dataset_collection.py#L398)

```python
 398  def source_declarations(source, notes):
 399      """Treat workbook notes as declarations, never as instructions or verified evidence."""
 400      entries = []
 401      if not isinstance(source, pd.DataFrame) and Path(source).suffix.lower() == ".xlsx":
```

Binabasa ang notes ng researcher (hal. recorded o simulated ang data). Para lang ito sa records, hindi sa computation.

➡ **Babalik sa `prepare_experiment()`, na gumagawa ng `PreparedExperiment`** → Stop 41, [src/proposed_algorithm.py:199](src/proposed_algorithm.py#L199)

#### Stop 41 · `PreparedExperiment (lalagyan)`

[src/proposed_algorithm.py:199](src/proposed_algorithm.py#L199)

```python
 199  class PreparedExperiment:
 200      """Output of prepare_experiment(): the dataset, its two partitions, and the IQR bounds and flags."""
 201      config: object
 202      original: pd.DataFrame
 203      training: pd.DataFrame
 204      test: pd.DataFrame
 205      iqr_bounds: pd.DataFrame
 206      flags: pd.DataFrame
 207      source: str
 208      source_hash: str
 209      provenance: dict = field(default_factory=dict)
 210      interaction_screening: object = None
 211
```

Ito ang laman ng ibinabalik. Tandaan ang `training` (original 80%, walang capping) at `iqr_bounds`: gagamitin ang dalawa sa pag-train.

➡ **Babalik sa `create()` sa backend, dala ang `prepared`** → Stop 42, [backend/app/services/experiments.py:126](backend/app/services/experiments.py#L126)

#### Stop 42 · `ExperimentStore.create()`

[backend/app/services/experiments.py:126](backend/app/services/experiments.py#L126)

```python
 126  s = dict(id=sid, name=Path(name.replace("\\", "/")).name, created=now(), updated=now(), source_file=path.name,
 127           source_hash=prepared.source_hash, config=config.to_dict(), revision=1, approved=False,
 128           decisions={}, history=[], status="ready", error=None, export_dir=None,
 129           prepared=prepared, partials={}, result=None, folder=folder)
 130  with self.lock:
 131      self.sessions[sid] = s
 132      self.save(s)
 133  return self.summary(s)
```

Sine-save ang lahat sa `.web-data/`, tapos ibinabalik ang summary sa website. Lalabas ang "Dataset ready. Select Train & evaluate". **Tapos ang Biyahe 1.**

➡ **Tapos ang upload. Ang susunod ay kapag pinindot ang Train & evaluate** → Stop 43, [frontend/src/pages/AnalysisPage.tsx:53](frontend/src/pages/AnalysisPage.tsx#L53)

## Biyahe 2: Pagpindot ng Train & evaluate (Step 2c hanggang Step 8)

Nagsisimula sa button na Train & evaluate. Natatapos kapag lumabas ang results sa website.

### Sa website: pagpindot ng Train & evaluate

**Ruta:** 43 AnalysisPage.tsx:53 → 44 useExperiment.ts:88 → 45 api.ts:71 → 46 routes.py:159 → 47 experiments.py:480 → 48 experiments.py:507 → 49 proposed_algorithm.py:179 → 50 experiments.py:491 → 51 experiments.py:524 → 52 experiments.py:536

#### Stop 43 · `run() sa Training page`

[frontend/src/pages/AnalysisPage.tsx:53](frontend/src/pages/AnalysisPage.tsx#L53)

```python
  53  const run = () => {w.setError(''); setApproved(true); void w.analyze(true, true, '', true).then(() => setStep('')).catch(() => {})}
```

Isang click lang: itinatala ang declarations, tinatanggap ang interaction terms at IQR capping, tapos nagte-train.

➡ **Papasok sa `w.analyze()`** → Stop 44, [frontend/src/hooks/useExperiment.ts:88](frontend/src/hooks/useExperiment.ts#L88)

#### Stop 44 · `useExperiment.analyze()`

[frontend/src/hooks/useExperiment.ts:88](frontend/src/hooks/useExperiment.ts#L88)

```python
  88  const analyze = (approve = false, retain = false, reason = '', declare = false) => perform(async () => {
  89    if (!experiment) return
  90    await api.analyze(experiment, approve, retain, reason, declare)
  91    await started(experiment)
  92  }, 'analyze')
```

Tinatawag ang `api.analyze()`. Pagkatapos, binabantayan ng website kung tapos na ang training (`started`).

➡ **Papasok sa `api.analyze()`** → Stop 45, [frontend/src/services/api.ts:71](frontend/src/services/api.ts#L71)

#### Stop 45 · `api.analyze()`

[frontend/src/services/api.ts:71](frontend/src/services/api.ts#L71)

```python
  71  analyze: (s: Experiment, approve: boolean, retain: boolean, reason: string, declare = false) => request(`/experiments/${s.id}/analyze`, json('POST', {revision: s.revision, approve_interactions: approve, retain_remaining: retain, retain_reason: reason, declare_inputs: declare})),
```

Ipinapadala sa `/api/experiments/<id>/analyze`.

➡ **Lilipat sa server (Python)** → Stop 46, [backend/app/api/routes.py:159](backend/app/api/routes.py#L159)

#### Stop 46 · `analyze()`

[backend/app/api/routes.py:159](backend/app/api/routes.py#L159)

```python
 159  def analyze(sid: str, payload: AnalysisRequest, request: Request):
 160      return request.app.state.store.analyze(sid, payload)  # go to ExperimentStore.analyze() in experiments.py (Stop 47)
```

Tinatawag ang `analyze()` ng backend.

➡ **Papasok sa `ExperimentStore.analyze()`** → Stop 47, [backend/app/services/experiments.py:480](backend/app/services/experiments.py#L480)

#### Stop 47 · `ExperimentStore.analyze()`

[backend/app/services/experiments.py:480](backend/app/services/experiments.py#L480)

```python
 480  def analyze(self, sid, request):
 481      """Confirm explicit research choices, then run the existing two-model workflow."""
 482      from ..schemas.requests import TrainingRequest
 483      with self.lock:
 484          s = self.get(sid)
 485          self.check(s, request.revision)
 486          if getattr(request, "declare_inputs", False):
 487              self._declare_inputs(s)  # go to ExperimentStore._declare_inputs() in experiments.py (Stop 48)
 488          require_training_declarations(s["prepared"])
 489          if not s["approved"] and not request.approve_interactions:
 490              raise HTTPException(409, "Approve the selected interaction terms before analysis.")
```

Chine-check kung pinakabagong bersyon ang data, tapos itinatala ang declarations (`_declare_inputs`).

➡ **Papasok sa `ExperimentStore._declare_inputs()`** → Stop 48, [backend/app/services/experiments.py:507](backend/app/services/experiments.py#L507)

#### Stop 48 · `ExperimentStore._declare_inputs()`

[backend/app/services/experiments.py:507](backend/app/services/experiments.py#L507)

```python
 507  def _declare_inputs(self, s):
 508      p = s["prepared"]
 509      c = p.config
 510      if c.observed_targets_confirmed and c.prediction_inputs_available:
 511          return  # back to ExperimentStore.analyze() in experiments.py, line 487
 512      notes = dict(c.research_notes)
 513      if notes.get("source_type", "unknown") == "unknown":
 514          notes["source_type"] = "recorded"
 515      c.observed_targets_confirmed = c.prediction_inputs_available = True
 516      c.research_notes = notes
 517      c.validate()
 518      p.provenance = source_declarations(s["folder"] / s["source_file"], notes)
 519      self.invalidate(s, {"event": "declarations", "observed_targets_confirmed": True, "prediction_inputs_available": True,
 520                          "source_type": notes["source_type"]})
 521      s["config"] = c.to_dict()
 522      self.save(s)
```

Itinatala na recorded ang waits at alam na ang counts bago ang prediction time. Kailangan ito bago mag-train.

➡ **Babalik sa `analyze()`, papunta sa `require_training_declarations()`** → Stop 49, [src/proposed_algorithm.py:179](src/proposed_algorithm.py#L179)

#### Stop 49 · `require_training_declarations()`

[src/proposed_algorithm.py:179](src/proposed_algorithm.py#L179)

```python
 179  def require_training_declarations(prepared):
 180      """Training starts only when the mode and the source of the waiting times are declared."""
 181      config = prepared.config
 182      labels, _ = transport_labels(prepared.original, config)
 183      if len(set(labels)) != 1 or not set(labels) <= {"bus", "train"}:
 184          raise ValueError("Set the dataset transport mode to Bus or Train before training. Keep separate models for each mode.")
 185      if not config.observed_targets_confirmed:
 186          raise ValueError("Confirm that Actual Waiting Time contains recorded passenger waits in Research documentation; inferred or simulated waits are not research outcomes.")
 187      if not config.prediction_inputs_available:
 188          raise ValueError("Confirm in Research documentation that passenger and vehicle counts were available at the prediction time, from completed observation windows.")
```

Huling check bago mag-train: iisang mode (bus o train), at naka-declare ang source ng waits. Kapag kulang, hihinto.

➡ **Babalik sa `ExperimentStore.analyze()`** → Stop 50, [backend/app/services/experiments.py:491](backend/app/services/experiments.py#L491)

#### Stop 50 · `ExperimentStore.analyze()`

[backend/app/services/experiments.py:491](backend/app/services/experiments.py#L491)

```python
 491  remaining = sorted(set(s["prepared"].flags[ROW_ID]) - set(s["decisions"]))
 492  if remaining and not request.retain_remaining:
 493      raise HTTPException(409, "Review the IQR-flagged observations before analysis.")
 494  retain_reason = request.retain_reason.strip() or DEFAULT_RETAIN_REASON
 495  decisions = deepcopy(s["decisions"])
 496  for rid in remaining:
 497      decisions[rid] = dict(action="retain", reason=retain_reason, corrections={})
 498  apply_reviews(s["prepared"].training, s["prepared"].flags, decisions)
 499  if remaining or not s["approved"]:
 500      self.invalidate(s, {"event": "analysis_confirmation", "retained_records": remaining,
 501                          "retain_reason": retain_reason if remaining else None,
 502                          "interaction_specification_approved": True})
 503      s.update(decisions=decisions, approved=True)
 504      self.save(s)
 505  return self.train(sid, TrainingRequest(revision=s["revision"], selection="both"))  # go to ExperimentStore.train() in experiments.py (Stop 51)
```

Ang mga flagged row na wala pang desisyon ay itinatalang "retain" (itatago, hindi buburahin). Tapos tinatawag ang `train()`.

➡ **Papasok sa `ExperimentStore.train()`** → Stop 51, [backend/app/services/experiments.py:524](backend/app/services/experiments.py#L524)

#### Stop 51 · `ExperimentStore.train()`

[backend/app/services/experiments.py:524](backend/app/services/experiments.py#L524)

```python
 524  def train(self, sid, request):
 525      with self.lock:
 526          s = self.get(sid)
 527          self.check(s, request.revision)
 528          require_training_declarations(s["prepared"])
 529          if request.selection in ("both", "enhanced") and not s["approved"]:
 530              raise HTTPException(409, "Apply your interaction specification before training the enhanced model.")
 531          s.update(status="running", error=None)
 532          self.save(s)
 533          self.executor.submit(self._train_job, sid, request.selection)
 534          return {"status": "running", "revision": s["revision"]}
```

Ginagawang `running` ang status, tapos pinapatakbo ang `_train_job()` sa background. Agad sumasagot sa website na `running`.

➡ **Papasok sa `_train_job()` (background)** → Stop 52, [backend/app/services/experiments.py:536](backend/app/services/experiments.py#L536)

#### Stop 52 · `ExperimentStore._train_job()`

[backend/app/services/experiments.py:536](backend/app/services/experiments.py#L536)

```python
 536  def _train_job(self, sid, selection):
 537      """Runs in the background after Train is clicked."""
 538      s = self.get(sid)
 539      try:
 540          prepared, both = s["prepared"], {"Baseline MLR", "Enhanced MLR"}
 541          wanted = {"baseline": {"Baseline MLR"}, "enhanced": {"Enhanced MLR"}}.get(selection, both)
 542          result, export_dir, partials = None, None, dict(s["partials"])
 543          if wanted | set(partials) == both:
 544              result = run_experiment(prepared, s["decisions"])  # STEP 2c to STEP 7; see src/proposed_algorithm.py
```

Habang nagte-train, every 3 seconds tinatanong ng website kung tapos na (Stop 151). Dito tinatawag ang Proposed Algorithm.

➡ **Papasok sa `run_experiment()`** → Stop 53, [src/proposed_algorithm.py:78](src/proposed_algorithm.py#L78)

### STEP 2. IRREGULARITY DETECTION (SOLUTION 1: IQR), 2c at 2e

**Ruta:** 53 proposed_algorithm.py:78 → 54 proposed_algorithm.py:85 → 55 step2_irregularity_detection.py:59 → 56 step2_irregularity_detection.py:130 → 57 step2_irregularity_detection.py:160 → 58 step2_irregularity_detection.py:65 → 59 step2_irregularity_detection.py:88 → 60 step2_irregularity_detection.py:69

#### Stop 53 · Step 2c · `run_experiment()`

[src/proposed_algorithm.py:78](src/proposed_algorithm.py#L78)

```python
  78  def run_experiment(prepared, decisions=None):
  79      """Runs when Train is clicked: STEP 2c to STEP 8. The test rows are never used for learning."""
  80      require_training_declarations(prepared)
```

Simula ng training. Chine-check ulit ang declarations, parehong daan ng Stop 49.

➡ **Tutuloy sa `run_experiment()`** → Stop 54, [src/proposed_algorithm.py:85](src/proposed_algorithm.py#L85)

#### Stop 54 · Step 2c, 2e · `run_experiment()`

[src/proposed_algorithm.py:85](src/proposed_algorithm.py#L85)

```python
  85  # 2c, 2e. Cap the flagged training values at the nearest bound, and record the original and capped values.
  86  # prepared.training stays as it is: the Traditional MLR learns from those original rows.
  87  capped_training, audit = control_training(prepared, decisions)  # go to control_training() in step2_irregularity_detection.py
```

Ang `prepared.training` ay hindi gagalawin; iyon ang gagamitin ng Traditional MLR. Ang capped na kopya ay ilalagay sa `capped_training`.

➡ **Papasok sa `control_training()`** → Stop 55, [src/step2_irregularity_detection.py:59](src/step2_irregularity_detection.py#L59)

#### Stop 55 · Step 2c · `control_training()`

[src/step2_irregularity_detection.py:59](src/step2_irregularity_detection.py#L59)

```python
  59  def control_training(prepared, decisions=None):
  60      """STEP 2c and 2e. The capped training rows for the Enhanced MLR, and the record of every change.
  61
  62      The Traditional MLR does not use these rows; it is trained on the original prepared.training.
  63      """
  64      reviewed, audit = apply_reviews(prepared.training, prepared.flags, decisions)  # go to apply_reviews() in step2_irregularity_detection.py (Stop 56)
```

Una, ilalapat ang desisyon ng researcher sa bawat flagged row (`apply_reviews`).

➡ **Papasok sa `apply_reviews()`** → Stop 56, [src/step2_irregularity_detection.py:130](src/step2_irregularity_detection.py#L130)

#### Stop 56 · Step 2c · `apply_reviews()`

[src/step2_irregularity_detection.py:130](src/step2_irregularity_detection.py#L130)

```python
 130  def apply_reviews(training, flags, decisions=None):
 131      """Decisions apply to flagged training IDs only; the held-out data is untouched."""
 132      decisions = decisions or {}
 133      flagged_ids = set(flags[ROW_ID])
 134      if not set(decisions) <= flagged_ids:
 135          raise ValueError("Review decisions may only refer to IQR-flagged training record IDs.")
 136      reviewed = training.copy()
 137      audit = []
 138      for rid in sorted(flagged_ids):
 139          decision = decisions.get(rid, {})
 140          action = decision.get("action", "retain_unreviewed")
 141          reason = str(decision.get("reason", "")).strip()
 142          corrections = decision.get("corrections", {})
```

Bawat flagged Record ID: kinukuha ang desisyon. Galing sa website, lahat ay `retain`, kaya walang binabago dito; itinatala lang (audit).

➡ **Tutuloy sa `apply_reviews()`** → Stop 57, [src/step2_irregularity_detection.py:160](src/step2_irregularity_detection.py#L160)

#### Stop 57 · Step 2c · `apply_reviews()`

[src/step2_irregularity_detection.py:160](src/step2_irregularity_detection.py#L160)

```python
 160  if len(reviewed) < 2:
 161      raise ValueError("Too few training observations remain after review.")
 162  return validate_data(reviewed), pd.DataFrame(audit, columns=[ROW_ID, "Action", "Reason", "Original Values", "Corrections"])  # back to control_training() in step2_irregularity_detection.py, line 64
```

Ibinabalik ang rows at ang record, matapos dumaan ulit sa `validate_data()` (Stop 19 hanggang Stop 26).

➡ **Papasok sa `control_training()`** → Stop 58, [src/step2_irregularity_detection.py:65](src/step2_irregularity_detection.py#L65)

#### Stop 58 · Step 2c · `control_training()`

[src/step2_irregularity_detection.py:65](src/step2_irregularity_detection.py#L65)

```python
  65  if getattr(prepared.config, "iqr_treatment", "cap") != "cap":
  66      return reviewed, audit
  67  # Researcher corrections/exclusions still apply first; remaining flagged values are capped.
  68  capped, changes = cap_to_bounds(reviewed, prepared.iqr_bounds)  # set to the nearest bound
```

Ang setting ay `cap`, kaya tutuloy sa capping.

➡ **Papasok sa `cap_to_bounds()`** → Stop 59, [src/step2_irregularity_detection.py:88](src/step2_irregularity_detection.py#L88)

#### Stop 59 · Step 2c, 2e · `cap_to_bounds()`

[src/step2_irregularity_detection.py:88](src/step2_irregularity_detection.py#L88)

```python
  88  capped = data.copy()
  89  changes = []
  90  for col, b in bounds.iterrows():
  91      if col not in capped or (columns is not None and col not in columns):
  92          continue
  93      low, high = b["Lower Bound"], b["Upper Bound"]
  94      before = capped[col]
  95      after = before.clip(low, high)  # below the lower bound -> lower bound; above the upper bound -> upper bound
  96      moved = before.ne(after)
  97      for rid in before.index[moved]:
  98          changes.append({ROW_ID: rid, "Factor": col, "Original Value": before.at[rid], "Capped Value": after.at[rid],  # original value and capped value
  99                          "Lower Bound": low, "Upper Bound": high})
 100      capped[col] = after
 101  return capped, pd.DataFrame(changes, columns=[ROW_ID, "Factor", "Original Value", "Capped Value", "Lower Bound", "Upper Bound"])  # back to control_training() in step2_irregularity_detection.py, line 68
```

**Ito ang Step 2c.** Para sa bawat factor: `clip(low, high)`. Ang mas mababa sa Lower Bound ay nagiging Lower Bound; ang mas mataas sa Upper Bound ay nagiging Upper Bound. Walang row na binubura. **Step 2e:** bawat binago ay itinatala (original value at capped value).

➡ **Papasok sa `control_training()`** → Stop 60, [src/step2_irregularity_detection.py:69](src/step2_irregularity_detection.py#L69)

#### Stop 60 · Step 2e · `control_training()`

[src/step2_irregularity_detection.py:69](src/step2_irregularity_detection.py#L69)

```python
  69  if len(changes):
  70      per_row = changes.groupby(ROW_ID)
  71      capped_ids = set(per_row.groups)
  72      audit = audit.copy()
  73      keep = ~audit[ROW_ID].isin(capped_ids) | audit.Action.isin(["exclude", "correct"])
  74      rows = []
  75      for rid, group in per_row:
  76          rows.append({ROW_ID: rid, "Action": "cap", "Reason": CAP_REASON,  # STEP 2e: the record of each change
  77                       "Original Values": json.dumps(dict(zip(group.Factor, group["Original Value"])), default=str),
  78                       "Corrections": json.dumps(dict(zip(group.Factor, group["Capped Value"])), default=str)})
  79      audit = pd.concat([audit[keep], pd.DataFrame(rows)], ignore_index=True)
  80  return validate_data(capped), audit  # back to run_experiment() in proposed_algorithm.py, line 87
```

Bawat capped row ay may record na `cap`, kasama ang original at capped values. Ibinabalik ang `capped_training` at ang record (`audit`).

➡ **Papasok sa `run_experiment()`** → Stop 61, [src/proposed_algorithm.py:92](src/proposed_algorithm.py#L92)

### STEP 3. INTERACTION TERMS (SOLUTION 2): paghahanap ng pinakamagandang terms

**Ruta:** 61 proposed_algorithm.py:92 → 62 step3_interaction_terms.py:33 → 63 step3_interaction_terms.py:50 → 64 step3_interaction_terms.py:86 → 65 step3_interaction_terms.py:54 → 66 step3_interaction_terms.py:70 → 67 step3_interaction_terms.py:41 → 68 proposed_algorithm.py:94

#### Stop 61 · Step 3b, 3c, 3h · `run_experiment()`

[src/proposed_algorithm.py:92](src/proposed_algorithm.py#L92)

```python
  92  # 3b, 3c, 3h. Try every pair and every group of three; keep the pair and the group with the lowest 5-fold CV error.
  93  prepared.config, prepared.interaction_screening = choose_interaction_terms(capped_training, prepared.config)  # go to step3_interaction_terms.py
```

Ang `capped_training` ang ipinapasok: training rows lang, hindi kasama ang test rows.

➡ **Papasok sa `choose_interaction_terms()`** → Stop 62, [src/step3_interaction_terms.py:33](src/step3_interaction_terms.py#L33)

#### Stop 62 · Step 3b, 3c · `choose_interaction_terms()`

[src/step3_interaction_terms.py:33](src/step3_interaction_terms.py#L33)

```python
  33  def choose_interaction_terms(training, config):
  34      """Return the settings with the selected terms written in, and the screening table.
  35
  36      With interaction_selection = "manual" the terms listed in config.py are used as they are and there is no table.
  37      """
  38      if config.interaction_selection != "automatic":
  39          return config, None
  40      table, pairwise, three_way = screen_interactions(training, config)  # try all the combinations
  41      return replace(config, pairwise_interactions=pairwise, higher_order_interactions=three_way), table  # back to run_experiment() in proposed_algorithm.py, line 93
```

Ang setting ay `automatic`, kaya susubukan ang lahat ng kombinasyon (`screen_interactions`).

➡ **Papasok sa `screen_interactions()`** → Stop 63, [src/step3_interaction_terms.py:50](src/step3_interaction_terms.py#L50)

#### Stop 63 · Step 3h · `screen_interactions()`

[src/step3_interaction_terms.py:50](src/step3_interaction_terms.py#L50)

```python
  50  folds = list(KFold(min(config.cv_folds, max(2, len(training) // 10)), shuffle=True,  # STEP 3h: 5 parts
  51                     random_state=config.random_state).split(training))
  52  base = replace(config, pairwise_interactions=[], higher_order_interactions=[])
  53  additive = _cv_mse(training, base, folds)               # error without interaction terms
```

Hinahati sa **5 parts** (5 folds) ang training rows. Unang sinusukat ang error ng model na **walang** interaction term.

➡ **Papasok sa `_cv_mse()`** → Stop 64, [src/step3_interaction_terms.py:86](src/step3_interaction_terms.py#L86)

#### Stop 64 · Step 3h · `_cv_mse()`

[src/step3_interaction_terms.py:86](src/step3_interaction_terms.py#L86)

```python
  86  def _cv_mse(training, config, folds):
  87      """STEP 3h. Average error (MSE) over the 5 folds: learn from 4 parts, check on the 5th, five times."""
  88      from .step4_5_training_and_prediction import MLRModels  # here, because step 4 also needs this file
  89      enhanced = bool(config.pairwise_interactions or config.higher_order_interactions)
  90      column = "Enhanced Predicted Waiting Time" if enhanced else "Baseline Predicted Waiting Time"
  91      errors = []
  92      for fit_rows, check_rows in folds:
  93          fit, check = training.iloc[fit_rows], training.iloc[check_rows]  # 4 parts to learn, 1 part to check
  94          model = MLRModels(config).fit(fit, selection="enhanced" if enhanced else "baseline", inference=False)  # train
  95          predicted = model.predict(check)[column]            # predict the 5th part
  96          errors.append(float(np.mean((check[TARGET] - predicted) ** 2)))  # MSE of this fold
  97      return float(np.mean(errors))                           # average of the 5 folds
```

**Ito ang Step 3h.** Limang beses: mag-train sa 4 parts (parehong `fit()` ng Stop 70), mag-predict sa natitirang part (parehong `predict()` ng Stop 95), kunin ang MSE. Ang sagot ay ang average ng 5 MSE.

➡ **Babalik sa `screen_interactions()`** → Stop 65, [src/step3_interaction_terms.py:54](src/step3_interaction_terms.py#L54)

#### Stop 65 · Step 3b, 3c · `screen_interactions()`

[src/step3_interaction_terms.py:54](src/step3_interaction_terms.py#L54)

```python
  54  rows = [{"Order": "none", "Interaction": "Additive model (no interaction)", "Status": "Screened",
  55           "CV MSE": additive, "Change vs additive (%)": 0.0}]
  56  for order, size in (("pairwise", 2), ("three-way", 3)):  # STEP 3b: 15 pairs. STEP 3c: 20 groups of three.
  57      for term in combinations(PREDICTORS, size):         # each pair, then each group of three
  58          row = {"Order": order, "Interaction": " × ".join(term)}
  59          if EXCLUDED in term:
  60              rows.append({**row, "Status": "Not fitted (too many stations)",
  61                           "CV MSE": np.nan, "Change vs additive (%)": np.nan})
  62              continue
  63          candidate = replace(base, pairwise_interactions=[term] if size == 2 else [],
  64                              higher_order_interactions=[term] if size == 3 else [])
  65          try:
  66              mse = _cv_mse(training, candidate, folds)   # error with this term
  67              rows.append({**row, "Status": "Screened", "CV MSE": mse, "Change vs additive (%)": (mse - additive) / additive * 100})
  68          except Exception as exc:  # a candidate that cannot be estimated is reported, not hidden
  69              rows.append({**row, "Status": f"Not estimable: {exc}"[:160], "CV MSE": np.nan, "Change vs additive (%)": np.nan})
```

**Step 3b at 3c.** 15 pairs at 20 grupo ng tatlo. Ang may `Station / Stop` ay hindi sinusubukan (daan-daang stations). Bawat natitira ay sinusukat gamit ang `_cv_mse()`, parehong daan ng nakaraang stop.

➡ **Tutuloy sa `screen_interactions()`** → Stop 66, [src/step3_interaction_terms.py:70](src/step3_interaction_terms.py#L70)

#### Stop 66 · Step 3b, 3c · `screen_interactions()`

[src/step3_interaction_terms.py:70](src/step3_interaction_terms.py#L70)

```python
  70  table = pd.DataFrame(rows)
  71  table["Rank in order"] = np.nan
  72  table["Selected"] = False
  73  selected = {}
  74  for order in ("pairwise", "three-way"):
  75      scored = table[(table.Order == order) & table["CV MSE"].notna()].sort_values("CV MSE")  # lowest error first
  76      table.loc[scored.index, "Rank in order"] = range(1, len(scored) + 1)
  77      if len(scored) and scored["CV MSE"].iloc[0] < additive:  # the lowest error wins, if it beats "no interaction"
  78          best = scored.index[0]
  79          table.at[best, "Selected"] = True
  80          selected[order] = tuple(table.at[best, "Interaction"].split(" × "))
  81  pairwise = [selected["pairwise"]] if "pairwise" in selected else []
  82  three_way = [selected["three-way"]] if "three-way" in selected else []
  83  return table[SCREEN_COLUMNS], pairwise, three_way  # back to choose_interaction_terms() in step3_interaction_terms.py, line 40
```

Inaayos mula pinakamababang error. Pinipili ang pinakamababa sa pairs at sa grupo ng tatlo, kung mas mababa ito kaysa walang interaction. Sa train at bus data: **PV × VF** at **PV × VF × Time of Day** (PV = Passenger Volume, VF = Vehicle Frequency).

➡ **Papasok sa `choose_interaction_terms()`** → Stop 67, [src/step3_interaction_terms.py:41](src/step3_interaction_terms.py#L41)

#### Stop 67 · Step 3b, 3c · `choose_interaction_terms()`

[src/step3_interaction_terms.py:41](src/step3_interaction_terms.py#L41)

```python
  41  return replace(config, pairwise_interactions=pairwise, higher_order_interactions=three_way), table  # back to run_experiment() in proposed_algorithm.py, line 93
```

Isinusulat ang napiling terms sa settings, kasama ang table ng lahat ng sinubukan.

➡ **Papasok sa `run_experiment()`** → Stop 68, [src/proposed_algorithm.py:94](src/proposed_algorithm.py#L94)

#### Stop 68 · Step 3b, 3c · `run_experiment()`

[src/proposed_algorithm.py:94](src/proposed_algorithm.py#L94)

```python
  94  config = prepared.config
  95  # The same search on the original rows, for the model that uses Solution 2 alone (Model D).
  96  config_d, screening_d = choose_interaction_terms(prepared.training, config)
```

Ang `config` ay may napiling terms na. Para sa Model D (Solution 2 lang), inuulit ang paghahanap gamit ang original rows: parehong daan ng Stop 62 hanggang Stop 67.

➡ **Tutuloy sa `run_experiment()`** → Stop 69, [src/proposed_algorithm.py:102](src/proposed_algorithm.py#L102)

### STEP 4. MODEL TRAINING (kasama ang 1c at ang pagbuo ng columns ng Step 3)

**Ruta:** 69 proposed_algorithm.py:102 → 70 step4_5_training_and_prediction.py:36 → 71 step4_5_training_and_prediction.py:40 → 72 step4_5_training_and_prediction.py:45 → 73 step1_dataset_collection.py:163 → 74 step4_5_training_and_prediction.py:46 → 75 step3_interaction_terms.py:129 → 76 step3_interaction_terms.py:140 → 77 step3_interaction_terms.py:105 → 78 step3_interaction_terms.py:144 → 79 step3_interaction_terms.py:151 → 80 step4_5_training_and_prediction.py:47 → 81 step4_5_training_and_prediction.py:57 → 82 step3_interaction_terms.py:155 → 83 step3_interaction_terms.py:187 → 84 step4_5_training_and_prediction.py:58 → 85 step4_5_training_and_prediction.py:60 → 86 step4_5_training_and_prediction.py:216 → 87 step4_5_training_and_prediction.py:69 → 88 step4_5_training_and_prediction.py:75 → 89 proposed_algorithm.py:104 → 90 step3_interaction_terms.py:170 → 91 proposed_algorithm.py:106

#### Stop 69 · Step 4a · `run_experiment()`

[src/proposed_algorithm.py:102](src/proposed_algorithm.py#L102)

```python
 102  # 4a. Baseline: the Traditional MLR (Model A). Original rows, no IQR, no interaction terms.
 103  traditional = MLRModels(config).fit(prepared.training, selection="baseline")  # go to fit() in step4_5_training_and_prediction.py
```

**Model A, ang Traditional MLR.** `prepared.training` (original, walang IQR) at `selection="baseline"` (walang interaction terms).

➡ **Papasok sa `MLRModels(config)`, tapos sa `.fit()`** → Stop 70, [src/step4_5_training_and_prediction.py:36](src/step4_5_training_and_prediction.py#L36)

#### Stop 70 · Step 4a · `MLRModels.__init__()`

[src/step4_5_training_and_prediction.py:36](src/step4_5_training_and_prediction.py#L36)

```python
  36  def __init__(self, config):
  37      self.config = config
  38      self.clip_bounds = None  # STEP 2d: {predictor: (lower, upper)}, set for the Enhanced MLR only
```

Ginagawa ang model. Ang `clip_bounds` ay `None`: **walang IQR capping ang Traditional MLR**.

➡ **Papasok sa `fit()`** → Stop 71, [src/step4_5_training_and_prediction.py:40](src/step4_5_training_and_prediction.py#L40)

#### Stop 71 · Step 4a · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:40](src/step4_5_training_and_prediction.py#L40)

```python
  40  def fit(self, training, selection="both", inference=True):
  41      """STEP 4. Train on the given rows. selection = baseline, enhanced, or both."""
  42      self.schema_version = SCHEMA_VERSION
  43      if selection not in ("baseline", "enhanced", "both"):
  44          raise ValueError("Select baseline, enhanced, or both models.")
```

➡ **Tutuloy sa `MLRModels.fit()`** → Stop 72, [src/step4_5_training_and_prediction.py:45](src/step4_5_training_and_prediction.py#L45)

#### Stop 72 · Step 1c · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:45](src/step4_5_training_and_prediction.py#L45)

```python
  45  X, y = organize_x_and_y(training)                     # STEP 1c: X = six predictors, y = actual wait
```

Kailangan munang paghiwalayin ang X at y.

➡ **Papasok sa `organize_x_and_y()`** → Stop 73, [src/step1_dataset_collection.py:163](src/step1_dataset_collection.py#L163)

#### Stop 73 · Step 1c · `organize_x_and_y()`

[src/step1_dataset_collection.py:163](src/step1_dataset_collection.py#L163)

```python
 163  def organize_x_and_y(data):
 164      """STEP 1c. X = the six predictors. y = the Actual Waiting Time in minutes. Used when the models are trained."""
 165      X = data[list(PREDICTORS)]                              # X1 to X6
 166      y = data[TARGET]                                        # Actual Waiting Time
 167      return X, y  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 45
```

**Ito ang Step 1c.** X = ang 6 predictors. y = ang Actual Waiting Time.

➡ **Papasok sa `MLRModels.fit()`** → Stop 74, [src/step4_5_training_and_prediction.py:46](src/step4_5_training_and_prediction.py#L46)

#### Stop 74 · Step 3 · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:46](src/step4_5_training_and_prediction.py#L46)

```python
  46  self.features = FeatureBuilder(self.config).fit(X)    # STEP 3: the columns of the regression
```

Bubuuin ang columns ng regression mula sa X.

➡ **Papasok sa `FeatureBuilder.fit()`** → Stop 75, [src/step3_interaction_terms.py:129](src/step3_interaction_terms.py#L129)

#### Stop 75 · Step 3a, 3f · `FeatureBuilder.fit()`

[src/step3_interaction_terms.py:129](src/step3_interaction_terms.py#L129)

```python
 129  def fit(self, training):
 130      """Learn the columns from the training rows only."""
 131      self.config.validate()
 132      # STEP 3f: 0/1 columns for each category; the alphabetically first category is the reference (no column).
 133      self.categories = {c: sorted(training[c].unique().tolist()) for c in CATEGORICAL}
 134      self.blocks = {}
 135      for col in PREDICTORS:
 136          self.blocks[col] = ([col] if col in NUMERICAL else
 137                              [f"{col}[{json.dumps(value, ensure_ascii=False)}]" for value in self.categories[col][1:]])
 138      # STEP 3a: all six original predictors stay in the model as main effects.
 139      self.main_columns = [name for col in PREDICTORS for name in self.blocks[col]]
```

**Step 3f:** bawat category ay nagiging 0/1 columns; ang unang category ang reference (walang column). **Step 3a:** nananatili ang 6 predictors bilang main effects.

➡ **Tutuloy sa `FeatureBuilder.fit()`** → Stop 76, [src/step3_interaction_terms.py:140](src/step3_interaction_terms.py#L140)

#### Stop 76 · Step 3d · `FeatureBuilder.fit()`

[src/step3_interaction_terms.py:140](src/step3_interaction_terms.py#L140)

```python
 140  self.interaction_columns = {}
 141  self.hierarchy_columns = set()
 142  # STEP 3d: list the product columns to add, for example Passenger Volume × Vehicle Frequency.
 143  self.terms = interaction_specification(self.config)  # go to interaction_specification() in step3_interaction_terms.py (Stop 77)
```

Kinukuha ang listahan ng interaction terms (`interaction_specification`).

➡ **Papasok sa `interaction_specification()`** → Stop 77, [src/step3_interaction_terms.py:105](src/step3_interaction_terms.py#L105)

#### Stop 77 · Step 3g · `interaction_specification()`

[src/step3_interaction_terms.py:105](src/step3_interaction_terms.py#L105)

```python
 105  def interaction_specification(config):
 106      """STEP 3g (hierarchy). The selected terms, plus the missing smaller parts of each three-way term."""
 107      terms, seen = [], set()
 108      for term in [*config.pairwise_interactions, *config.higher_order_interactions]:
 109          terms.append({"factors": tuple(term), "added_for_hierarchy": False})
 110          seen.add(frozenset(term))
 111      if getattr(config, "hierarchical_interactions", False):
 112          for term in config.higher_order_interactions:
 113              for size in range(2, len(term)):
 114                  for part in combinations(term, size):       # the pairs inside the group of three
 115                      if frozenset(part) not in seen:
 116                          terms.append({"factors": tuple(part), "added_for_hierarchy": True})
 117                          seen.add(frozenset(part))
 118      for term in terms:
 119          term["order"] = "pairwise" if len(term["factors"]) == 2 else "higher-order"
 120      return terms  # back to FeatureBuilder.fit() in step3_interaction_terms.py, line 143
```

Ang napiling pair at grupo ng tatlo. **Step 3g (hierarchy):** idinadagdag ang maliliit na parte ng grupo ng tatlo (PV × Time of Day, VF × Time of Day).

➡ **Papasok sa `FeatureBuilder.fit()`** → Stop 78, [src/step3_interaction_terms.py:144](src/step3_interaction_terms.py#L144)

#### Stop 78 · Step 3d · `FeatureBuilder.fit()`

[src/step3_interaction_terms.py:144](src/step3_interaction_terms.py#L144)

```python
 144  for term in self.terms:
 145      for encoded_columns in product(*(self.blocks[col] for col in term["factors"])):
 146          name = " × ".join(encoded_columns)
 147          self.interaction_columns[name] = encoded_columns
 148          if term["added_for_hierarchy"]:
 149              self.hierarchy_columns.add(name)
```

Inililista ang pangalan ng bawat bagong column (hal. `Passenger Volume × Vehicle Frequency`).

➡ **Tutuloy sa `FeatureBuilder.fit()`** → Stop 79, [src/step3_interaction_terms.py:151](src/step3_interaction_terms.py#L151)

#### Stop 79 · Step 3g · `FeatureBuilder.fit()`

[src/step3_interaction_terms.py:151](src/step3_interaction_terms.py#L151)

```python
 151  self.centers = ({col: float(training[col].astype(float).mean()) for col in NUMERICAL}
 152                  if getattr(self.config, "center_interactions", False) else {})
 153  return self  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 46
```

**Step 3g (centering):** kinukuha ang training average ng PV at VF; ibabawas ito bago mag-multiply.

➡ **Papasok sa `MLRModels.fit()`** → Stop 80, [src/step4_5_training_and_prediction.py:47](src/step4_5_training_and_prediction.py#L47)

#### Stop 80 · Step 4a · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:47](src/step4_5_training_and_prediction.py#L47)

```python
  47  self.models = {}
  48  self.diagnostics = []
  49  self.warnings = []
  50  self.inference = {}
  51  self.vif = {}
  52  # STEP 4a (enhanced=False): y = b0 + b1X1 + ... + bnXn
  53  # STEP 4b (enhanced=True):  the same equation + bij(XiXj) + bijk(XiXjXk)
  54  for label, enhanced in [("Baseline MLR", False), ("Enhanced MLR", True)]:
  55      if selection != "both" and enhanced != (selection == "enhanced"):
  56          continue
```

Dalawang posibleng model: `Baseline MLR` (walang interaction) at `Enhanced MLR` (may interaction). Ang Model A ay `baseline` lang, kaya isang beses lang iikot. (Kaya "Baseline MLR" ang pangalan nito sa loob.)

➡ **Tutuloy sa `MLRModels.fit()`** → Stop 81, [src/step4_5_training_and_prediction.py:57](src/step4_5_training_and_prediction.py#L57)

#### Stop 81 · Step 3e · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:57](src/step4_5_training_and_prediction.py#L57)

```python
  57  x = self.features.transform(X, enhanced=enhanced)  # the columns of X
```

Gagawin ang mismong table ng numbers.

➡ **Papasok sa `transform()`** → Stop 82, [src/step3_interaction_terms.py:155](src/step3_interaction_terms.py#L155)

#### Stop 82 · Step 3e, 3f · `FeatureBuilder.transform()`

[src/step3_interaction_terms.py:155](src/step3_interaction_terms.py#L155)

```python
 155  def transform(self, data, enhanced=False):
 156      """STEP 3e. The same columns for training, test and new rows. enhanced=True adds the interaction terms."""
 157      n = len(data)
 158      arrays, names = [], []
 159      for col in PREDICTORS:
 160          if col in NUMERICAL:
 161              arrays.append(data[col].to_numpy(dtype=float).reshape(-1, 1)); names.append(col)  # a number stays as it is
 162          else:
 163              categories = self.categories[col]
 164              codes = pd.Categorical(data[col], categories=categories).codes
 165              block = np.zeros((n, max(len(categories) - 1, 0)))
 166              rows = np.nonzero(codes > 0)[0]
 167              block[rows, codes[rows] - 1] = 1.0          # 1 = the row is in this category
 168              arrays.append(block); names.extend(self.blocks[col])
 169      matrix = np.hstack(arrays) if arrays else np.zeros((n, 0))
```

**Step 3e:** parehong paraan para sa training, test at bagong data. Number = isang column; category = 0/1 columns.

➡ **Tutuloy sa `FeatureBuilder.transform()`** → Stop 83, [src/step3_interaction_terms.py:187](src/step3_interaction_terms.py#L187)

#### Stop 83 · Step 3e · `FeatureBuilder.transform()`

[src/step3_interaction_terms.py:187](src/step3_interaction_terms.py#L187)

```python
 187  if not np.isfinite(matrix).all():
 188      raise ValueError("Non-finite model features. Check numerical magnitudes and interaction definitions.")
 189  return pd.DataFrame(matrix, index=data.index, columns=names)  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 57
```

Sa Model A, `enhanced=False`, kaya nilaktawan ang pag-multiply (lines 170 hanggang 186; makikita sa Stop 90). Ibinabalik ang table.

➡ **Papasok sa `MLRModels.fit()`** → Stop 84, [src/step4_5_training_and_prediction.py:58](src/step4_5_training_and_prediction.py#L58)

#### Stop 84 · Step 4c · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:58](src/step4_5_training_and_prediction.py#L58)

```python
  58  model = LinearRegression().fit(x, y)              # STEP 4c: Ordinary Least Squares computes the b's
  59  self.models[label] = model
```

**Ito ang Step 4c, ang OLS.** Hinahanap ang b0, b1, b2... na may pinakamaliit na squared error, ang β = (XᵀX)⁻¹Xᵀy sa thesis. Ang scikit-learn ang nagso-solve.

➡ **Tutuloy sa `MLRModels.fit()`** → Stop 85, [src/step4_5_training_and_prediction.py:60](src/step4_5_training_and_prediction.py#L60)

#### Stop 85 · Step 4c · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:60](src/step4_5_training_and_prediction.py#L60)

```python
  60  rank = int(model.rank_)
  61  singular = model.singular_
  62  condition = float(singular[0] / singular[-1]) if len(singular) and singular[-1] > 0 else None
  63  diagnostic = {"Model": label, "Training Rows": len(training), "Feature Count": x.shape[1],
  64                "Centered Design Rank": rank, "Residual Degrees of Freedom": len(training) - rank - 1,
  65                "Condition Number": condition,
  66                "Interaction Factors Centered": bool(enhanced and getattr(self.features, "centers", {}))}
  67  if inference:
  68      self.inference[label], _ = ols_inference(x, y, model)  # p-values
  69      self.vif[label] = variance_inflation(x)     # VIF
```

Itinatala ang checks ng model, tapos kinukuha ang standard errors at p-values (`ols_inference`).

➡ **Papasok sa `ols_inference()`** → Stop 86, [src/step4_5_training_and_prediction.py:216](src/step4_5_training_and_prediction.py#L216)

#### Stop 86 · Step 4c · `ols_inference()`

[src/step4_5_training_and_prediction.py:216](src/step4_5_training_and_prediction.py#L216)

```python
 216  def ols_inference(x, y, model):
 217      """Classical OLS standard errors, t statistics, p-values, and 95% intervals (intercept first)."""
 218      design = np.column_stack([np.ones(len(x)), x.to_numpy(dtype=float)])
 219      n, width = design.shape
 220      rank = np.linalg.matrix_rank(design)
 221      df = n - rank
 222      estimates = np.concatenate([[model.intercept_], model.coef_])
 223      empty = {"Std. Error": np.nan, "t Statistic": np.nan, "p-value": np.nan, "95% CI Lower": np.nan, "95% CI Upper": np.nan}
 224      if rank < width or df <= 0:
 225          return [dict(empty) for _ in estimates], df  # back to MLRModels.fit() in step4_5_training_and_prediction.py, line 68
 226      residuals = np.asarray(y, dtype=float) - model.predict(x)
 227      sigma2 = float(residuals @ residuals) / df
 228      covariance = sigma2 * np.linalg.pinv(design.T @ design)
 229      errors = np.sqrt(np.clip(np.diag(covariance), 0, None))
 230      critical = stats.t.ppf(.975, df)
```

Dito lumalabas ang (XᵀX)⁻¹ (line 228): galing dito ang standard error, t, p-value at 95% interval ng bawat b.

➡ **Papasok sa `MLRModels.fit()`** → Stop 87, [src/step4_5_training_and_prediction.py:69](src/step4_5_training_and_prediction.py#L69)

#### Stop 87 · Step 4c · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:69](src/step4_5_training_and_prediction.py#L69)

```python
  69      self.vif[label] = variance_inflation(x)     # VIF
  70      finite = [row["VIF"] for row in self.vif[label] if np.isfinite(row["VIF"])]
  71      diagnostic["Maximum VIF"] = max(finite) if finite else None
  72      if any(v > 10 for v in finite):
  73          self.warnings.append(f"{label}: at least one term has VIF above 10; individual coefficients are imprecise even if predictions are stable.")
  74  self.diagnostics.append(diagnostic)
```

VIF ng bawat column: kapag lampas 10, mataas ang overlap ng predictors. Nakatala ito bilang babala.

➡ **Tutuloy sa `MLRModels.fit()`** → Stop 88, [src/step4_5_training_and_prediction.py:75](src/step4_5_training_and_prediction.py#L75)

#### Stop 88 · Step 4a · `MLRModels.fit()`

[src/step4_5_training_and_prediction.py:75](src/step4_5_training_and_prediction.py#L75)

```python
  75      if rank < x.shape[1]:
  76          self.warnings.append(f"{label}: rank-deficient design; coefficients are not uniquely identifiable.")
  77      if len(training) <= x.shape[1] + 1:
  78          self.warnings.append(f"{label}: too few training rows relative to the feature count for reliable interpretation.")
  79      if condition is None or condition > 1e8:
  80          self.warnings.append(f"{label}: poorly conditioned design; coefficient estimates may be unstable.")
  81  for col, categories in self.features.categories.items():
  82      if len(categories) == 1:
  83          self.warnings.append(f"{col}: only one training category, so its contrast and corresponding interactions cannot be estimated.")
  84  return self  # back to run_experiment() in proposed_algorithm.py, line 103
```

Huling babala, tapos ibinabalik ang trained model (`return self`).

➡ **Papasok sa `run_experiment()`** → Stop 89, [src/proposed_algorithm.py:104](src/proposed_algorithm.py#L104)

#### Stop 89 · Step 4b · `run_experiment()`

[src/proposed_algorithm.py:104](src/proposed_algorithm.py#L104)

```python
 104  # 4b. The Enhanced MLR (Model C). The same call also fits MLR + IQR without interaction terms (Model B).
 105  models = MLRModels(config).fit(capped_training)         # the same fit(), now with the capped rows
```

**Model B at Model C.** `capped_training` (may IQR). Parehong daan ng Stop 70 hanggang Stop 88, pero dalawang beses iikot: Baseline MLR (Model B, walang interaction) at Enhanced MLR (Model C). Sa Model C, `enhanced=True`, kaya dadaan sa pag-multiply sa susunod na stop.

➡ **Sa pag-ikot ng Enhanced MLR, papasok sa `transform()` at dadaan sa pag-multiply** → Stop 90, [src/step3_interaction_terms.py:170](src/step3_interaction_terms.py#L170)

#### Stop 90 · Step 3d, 3e · `FeatureBuilder.transform()`

[src/step3_interaction_terms.py:170](src/step3_interaction_terms.py#L170)

```python
 170  if enhanced and self.interaction_columns:  # STEP 3d: multiply the factors, then add the products as new columns
 171      centers = getattr(self, "centers", {})
 172      position = {name: i for i, name in enumerate(names)}
 173      factor_values = {}
 174      def values(name):
 175          if name not in factor_values:
 176              v = matrix[:, position[name]]
 177              factor_values[name] = v - centers[name] if name in centers else v  # centering: value - training average
 178          return factor_values[name]
 179      products = np.empty((n, len(self.interaction_columns)))
 180      for j, factors in enumerate(self.interaction_columns.values()):
 181          v = values(factors[0]).copy()
 182          for f in factors[1:]:
 183              v *= values(f)  # for example: centered Passenger Volume × centered Vehicle Frequency
 184          products[:, j] = v
 185      matrix = np.hstack([matrix, products])          # main effects + interaction terms
 186      names = names + list(self.interaction_columns)
```

**Ito ang Step 3d.** Para sa bawat interaction term: (PV − average) × (VF − average) × ... Idinadagdag ang products bilang bagong columns sa tabi ng main effects. Tapos babalik sa OLS (Stop 84) hanggang Stop 88.

➡ **Pagkatapos ng OLS at checks, babalik sa `run_experiment()`** → Stop 91, [src/proposed_algorithm.py:106](src/proposed_algorithm.py#L106)

#### Stop 91 · Step 4b · `run_experiment()`

[src/proposed_algorithm.py:106](src/proposed_algorithm.py#L106)

```python
 106  # Solution 2 alone (Model D): original rows + interaction terms, no IQR.
 107  interaction_only = MLRModels(config_d).fit(prepared.training, selection="enhanced")  # the same fit()
```

**Model D (Solution 2 lang).** Original rows, walang IQR, pero may interaction terms. Parehong daan ng Stop 70 hanggang Stop 88, kasama ang Stop 90.

➡ **Tutuloy sa `run_experiment()`** → Stop 92, [src/proposed_algorithm.py:108](src/proposed_algorithm.py#L108)

### STEP 2d. Pag-save ng bounds para sa bagong data

**Ruta:** 92 proposed_algorithm.py:108 → 93 step2_irregularity_detection.py:109

#### Stop 92 · Step 2d · `run_experiment()`

[src/proposed_algorithm.py:108](src/proposed_algorithm.py#L108)

```python
 108  # 2d. Save the training bounds inside Models B and C, so new observations are capped the same way.
 109  if config.iqr_treatment == "cap":
 110      models.clip_bounds = predictor_bounds(prepared.iqr_bounds)  # go to step2_irregularity_detection.py
```

Ang setting ay `cap`, kaya isinasave ang bounds sa loob ng Models B at C.

➡ **Papasok sa `predictor_bounds()`** → Stop 93, [src/step2_irregularity_detection.py:109](src/step2_irregularity_detection.py#L109)

#### Stop 93 · Step 2d · `predictor_bounds()`

[src/step2_irregularity_detection.py:109](src/step2_irregularity_detection.py#L109)

```python
 109  def predictor_bounds(bounds):
 110      """STEP 2d. The training bounds of the numerical predictors, saved inside the Enhanced MLR for new observations."""
 111      return {col: (float(b["Lower Bound"]), float(b["Upper Bound"])) for col, b in bounds.iterrows() if col in NUMERICAL}  # back to run_experiment() in proposed_algorithm.py, line 110
```

**Step 2d.** Kinukuha ang Lower at Upper Bound ng PV at VF mula sa training. Ito ang gagamiting pang-cap sa test at bagong data.

➡ **Papasok sa `run_experiment()`** → Stop 94, [src/proposed_algorithm.py:115](src/proposed_algorithm.py#L115)

### STEP 5. WAIT-TIME PREDICTION

**Ruta:** 94 proposed_algorithm.py:115 → 95 step4_5_training_and_prediction.py:86 → 96 step3_interaction_terms.py:191 → 97 step4_5_training_and_prediction.py:94 → 98 step2_irregularity_detection.py:114 → 99 step4_5_training_and_prediction.py:95 → 100 proposed_algorithm.py:116 → 101 step4_5_training_and_prediction.py:193

#### Stop 94 · Step 5a, 5b · `run_experiment()`

[src/proposed_algorithm.py:115](src/proposed_algorithm.py#L115)

```python
 115  predictions = models.predict(prepared.test)             # go to predict() in step4_5_training_and_prediction.py
```

Magpe-predict ang Models B at C sa 20% test rows.

➡ **Papasok sa `MLRModels.predict()`** → Stop 95, [src/step4_5_training_and_prediction.py:86](src/step4_5_training_and_prediction.py#L86)

#### Stop 95 · Step 5 · `MLRModels.predict()`

[src/step4_5_training_and_prediction.py:86](src/step4_5_training_and_prediction.py#L86)

```python
  86  def predict(self, data, strict_categories=False):
  87      """STEP 5. Predicted waiting time in minutes = b0 + b1X1 + ... using the trained coefficients."""
  88      if getattr(self, "schema_version", None) != SCHEMA_VERSION:
  89          raise ValueError("Incompatible saved model schema. Train new models using the current six predictors.")
  90      unknown = self.features.unknown_categories(data)  # go to FeatureBuilder.unknown_categories() in step3_interaction_terms.py (Stop 96)
  91      if strict_categories and unknown.ne("").any():
  92          raise ValueError("Unseen station or category: " + "; ".join(unknown[unknown.ne("")].unique()[:5]) +
  93                           ". This model has no fitted contrast for these values. Use a model trained on these stations/categories or retrain with recorded waits.")
```

Chine-check muna kung tugma ang model, at kung may station o category na hindi nakita sa training.

➡ **Papasok sa `FeatureBuilder.unknown_categories()`** → Stop 96, [src/step3_interaction_terms.py:191](src/step3_interaction_terms.py#L191)

#### Stop 96 · Step 5 · `FeatureBuilder.unknown_categories()`

[src/step3_interaction_terms.py:191](src/step3_interaction_terms.py#L191)

```python
 191  def unknown_categories(self, data):
 192      output = pd.Series("", index=data.index, name="Unseen Categories")
 193      for col in CATEGORICAL:
 194          missing = ~data[col].isin(self.categories[col])
 195          if missing.any():
 196              prefix = output.loc[missing].map(lambda value: value + "; " if value else "")
 197              output.loc[missing] = prefix + col + "=" + data.loc[missing, col].astype(str)
 198      return output  # back to MLRModels.predict() in step4_5_training_and_prediction.py, line 90
```

Inililista ang categories na wala sa training. Ibinabalik ang listahan.

➡ **Papasok sa `MLRModels.predict()`** → Stop 97, [src/step4_5_training_and_prediction.py:94](src/step4_5_training_and_prediction.py#L94)

#### Stop 97 · Step 2d · `MLRModels.predict()`

[src/step4_5_training_and_prediction.py:94](src/step4_5_training_and_prediction.py#L94)

```python
  94  inputs = cap_new_observations(data, getattr(self, "clip_bounds", None))  # STEP 2d (no change in the Traditional MLR)
```

Bago mag-predict, ica-cap muna ang inputs.

➡ **Papasok sa `cap_new_observations()`** → Stop 98, [src/step2_irregularity_detection.py:114](src/step2_irregularity_detection.py#L114)

#### Stop 98 · Step 2d · `cap_new_observations()`

[src/step2_irregularity_detection.py:114](src/step2_irregularity_detection.py#L114)

```python
 114  def cap_new_observations(data, bounds):
 115      """STEP 2d. Before the Enhanced MLR predicts, put extreme inputs back to the training bounds. Waits are not changed."""
 116      if not bounds:
 117          return data
 118      data = data.copy()
 119      for col, (low, high) in bounds.items():
 120          if col in data:
 121              data[col] = data[col].clip(low, high)           # the same bounds as in training
 122      return data  # back to MLRModels.predict() in step4_5_training_and_prediction.py, line 94
```

**Step 2d.** Gamit ang **training bounds**, ica-cap ang PV at VF. Ang Actual Waiting Time ay hindi ginagalaw. Sa Model A at D, `None` ang bounds, kaya ibinabalik nang walang pagbabago (line 117).

➡ **Papasok sa `MLRModels.predict()`** → Stop 99, [src/step4_5_training_and_prediction.py:95](src/step4_5_training_and_prediction.py#L95)

#### Stop 99 · Step 5a, 5b, 5c · `MLRModels.predict()`

[src/step4_5_training_and_prediction.py:95](src/step4_5_training_and_prediction.py#L95)

```python
  95  output = pd.DataFrame(index=data.index)
  96  # STEP 5a: model without interaction terms. STEP 5b: Enhanced MLR.
  97  for label, enhanced, prefix in [("Baseline MLR", False, "Baseline"), ("Enhanced MLR", True, "Enhanced")]:
  98      if label not in self.models:
  99          continue
 100      prediction = self.models[label].predict(self.features.transform(inputs, enhanced))  # b0 + b1X1 + b2X2 + ...
 101      if not np.isfinite(prediction).all():
 102          raise ValueError("Model produced non-finite predictions.")
 103      output[f"{prefix} Predicted Waiting Time"] = prediction  # STEP 5c: store the predictions
 104      output[f"{prefix} Negative Prediction"] = prediction < 0
 105      if TARGET in data:
 106          output[f"{prefix} Error (actual - predicted)"] = data[TARGET] - prediction  # error = actual - predicted
 107  output["Unseen Categories"] = unknown
 108  return output  # back to run_experiment() in proposed_algorithm.py, line 115
```

**Step 5a at 5b.** Para sa bawat model: gawin ang columns (parehong `transform()` ng Stop 82, at Stop 90 kapag Enhanced), tapos b0 + b1X1 + b2X2 + ... **Step 5c:** itinatabi ang prediction at ang error (actual − predicted).

➡ **Papasok sa `run_experiment()`** → Stop 100, [src/proposed_algorithm.py:116](src/proposed_algorithm.py#L116)

#### Stop 100 · Step 5c · `run_experiment()`

[src/proposed_algorithm.py:116](src/proposed_algorithm.py#L116)

```python
 116  all_predictions = predict_all_models(prepared.test, traditional, interaction_only, predictions)  # go to the same file
```

Pagsasamahin ang predictions ng apat na models.

➡ **Papasok sa `predict_all_models()`** → Stop 101, [src/step4_5_training_and_prediction.py:193](src/step4_5_training_and_prediction.py#L193)

#### Stop 101 · Step 5a, 5c · `predict_all_models()`

[src/step4_5_training_and_prediction.py:193](src/step4_5_training_and_prediction.py#L193)

```python
 193  def predict_all_models(test, traditional, interaction_only, predictions):
 194      """STEP 5c. Predicted wait and error of every model on the same test rows.
 195
 196      A = Traditional MLR, B = MLR + IQR, D = MLR + interaction terms, C = Enhanced MLR (see STUDY_ARMS in step 6).
 197      """
 198      table = pd.DataFrame({
 199          ROW_ID: test[ROW_ID], TARGET: test[TARGET],
 200          "A Predicted Wait": traditional.predict(test)["Baseline Predicted Waiting Time"],  # Model A: Traditional MLR
 201          "B Predicted Wait": predictions["Baseline Predicted Waiting Time"],  # Model B: MLR + IQR
 202          "C Predicted Wait": predictions["Enhanced Predicted Waiting Time"],  # Model C: Enhanced MLR
 203      }, index=test.index)
 204      for arm in ("A", "B", "C"):
 205          table[f"{arm} Error (actual - predicted)"] = table[TARGET] - table[f"{arm} Predicted Wait"]  # error = actual - predicted
 206      table["D Predicted Wait"] = interaction_only.predict(test)["Enhanced Predicted Waiting Time"]  # Model D: MLR + Interaction Terms
 207      table["D Error (actual - predicted)"] = table[TARGET] - table["D Predicted Wait"]
 208      return table  # back to run_experiment() in proposed_algorithm.py, line 116
```

Model A at Model D ay nagpe-predict dito: parehong daan ng Stop 95 hanggang Stop 99, pero walang capping (`clip_bounds` = None). Isang table: Record ID, actual wait, at prediction at error ng A, B, C, D.

➡ **Papasok sa `run_experiment()`** → Stop 102, [src/proposed_algorithm.py:121](src/proposed_algorithm.py#L121)

### STEP 6. MODEL EVALUATION

**Ruta:** 102 proposed_algorithm.py:121 → 103 step6_model_evaluation.py:80 → 104 step6_model_evaluation.py:56 → 105 step6_model_evaluation.py:86 → 106 step6_model_evaluation.py:108 → 107 step6_model_evaluation.py:92 → 108 proposed_algorithm.py:123 → 109 step6_model_evaluation.py:122 → 110 step6_model_evaluation.py:146

#### Stop 102 · Step 6 · `run_experiment()`

[src/proposed_algorithm.py:121](src/proposed_algorithm.py#L121)

```python
 121  # 6a, 6b, 6c, 6d. MSE and RMSE of the four models; A vs B, A vs D and A vs C.
 122  study = controlled_comparison(prepared, capped_training, all_predictions, config_d)  # go to step6_model_evaluation.py
```

➡ **Papasok sa `controlled_comparison()`** → Stop 103, [src/step6_model_evaluation.py:80](src/step6_model_evaluation.py#L80)

#### Stop 103 · Step 6b · `controlled_comparison()`

[src/step6_model_evaluation.py:80](src/step6_model_evaluation.py#L80)

```python
  80  original, capped = len(prepared.training), len(controlled)
  81  training_rows = {"A": original, "B": capped, "D": original, "C": capped}
  82  scores = pd.DataFrame([  # STEP 6b: MSE and RMSE of each model
  83      {"Arm": arm, "Model": name, "Training Rows": training_rows[arm], "Test Rows": len(predictions),
  84       **metrics(predictions[TARGET], predictions[f"{arm} Predicted Wait"])}  # MSE and RMSE of this model
  85      for arm, name in STUDY_ARMS.items()])
```

Para sa bawat model (A, B, D, C): kinukuha ang MSE at RMSE gamit ang `metrics()`.

➡ **Papasok sa `metrics()`** → Stop 104, [src/step6_model_evaluation.py:56](src/step6_model_evaluation.py#L56)

#### Stop 104 · Step 6a, 6b · `metrics()`

[src/step6_model_evaluation.py:56](src/step6_model_evaluation.py#L56)

```python
  56  def metrics(actual, predicted):
  57      """STEP 6a and 6b. Compare the predicted waits with the actual waits: MSE, RMSE, MAE and R2."""
  58      actual = np.asarray(actual, dtype=float)
  59      predicted = np.asarray(predicted, dtype=float)
  60      mse = float(mean_squared_error(actual, predicted))  # MSE = average of (actual - predicted) squared
  61      if not math.isfinite(mse):
  62          raise ValueError("MSE is non-finite; check the recorded values and model conditioning.")
  63      # R² is undefined for fewer than two observations or a constant actual wait.
  64      r2 = float(r2_score(actual, predicted)) if len(actual) >= 2 and np.ptp(actual) > 0 else float("nan")
  65      # RMSE = square root of the MSE, so it is in minutes.
  66      return {"MSE": mse, "RMSE": math.sqrt(mse), "MAE": float(mean_absolute_error(actual, predicted)), "R2": r2}  # back to controlled_comparison() in step6_model_evaluation.py, line 84
```

**Step 6a at 6b.** Kinukumpara ang predicted sa actual. MSE = average ng (actual − predicted)². RMSE = square root ng MSE (minutes). Kasama rin ang MAE at R².

➡ **Papasok sa `controlled_comparison()`** → Stop 105, [src/step6_model_evaluation.py:86](src/step6_model_evaluation.py#L86)

#### Stop 105 · Step 6c, 6d · `controlled_comparison()`

[src/step6_model_evaluation.py:86](src/step6_model_evaluation.py#L86)

```python
  86  identical_data = prepared.training.equals(controlled)
  87  differences = pd.DataFrame([_comparison(scores, *pair, identical_data) for pair in (  # STEP 6c and 6d
  88      ("A", "B", "Effect of IQR control of unusual values"),  # Solution 1
  89      ("B", "C", "Effect of selected interaction terms after IQR control"),
  90      ("A", "C", "Combined workflow comparison"),         # Solution 1 + 2
  91      ("A", "D", "Effect of interaction terms without IQR control"))])  # Solution 2
```

Apat na comparison: A vs B (Solution 1), B vs C, A vs C (dalawang solution), A vs D (Solution 2).

➡ **Papasok sa `_comparison()`** → Stop 106, [src/step6_model_evaluation.py:108](src/step6_model_evaluation.py#L108)

#### Stop 106 · Step 6c, 6d · `_comparison()`

[src/step6_model_evaluation.py:108](src/step6_model_evaluation.py#L108)

```python
 108  def _comparison(scores, before, after, question, identical_data=False):
 109      """How much the error went down from one model to the other."""
 110      first, second = scores.set_index("Arm").loc[[before, after]].to_dict("records")
 111      equal = np.isclose(first["MSE"], second["MSE"], rtol=1e-9, atol=1e-12)
 112      outcome = "Effectively equal error" if equal else "Lower error" if second["MSE"] < first["MSE"] else "Higher error"
 113      if before == "A" and after == "B" and identical_data:
 114          outcome = "No training data changed; IQR benefit was not demonstrated"
 115      return {"Comparison": f"{before} vs {after}", "Question": question,  # back to controlled_comparison() in step6_model_evaluation.py, line 87
 116              "MSE reduction": first["MSE"] - second["MSE"],  # positive = lower error
 117              "RMSE reduction (min)": first["RMSE"] - second["RMSE"],
 118              "MAE reduction (min)": first["MAE"] - second["MAE"],
 119              "Outcome for second arm": outcome}
```

**Step 6c at 6d.** Gaano bumaba ang MSE at RMSE mula sa unang model papunta sa pangalawa. Positive = bumaba ang error.

➡ **Papasok sa `controlled_comparison()`** → Stop 107, [src/step6_model_evaluation.py:92](src/step6_model_evaluation.py#L92)

#### Stop 107 · Step 6d · `controlled_comparison()`

[src/step6_model_evaluation.py:92](src/step6_model_evaluation.py#L92)

```python
  92  grouped = prepared.config.split_method == "grouped"
  93  metadata = {
  94      "version": PROTOCOL_VERSION, "arms": dict(STUDY_ARMS), "review_changed_training_data": not identical_data,
  95      "same_test_observations": True, "test_record_ids": list(prepared.test.index),
  96      "split_method": "grouped_holdout" if grouped else "random_holdout",
  97      "split_group_column": resolve_group_column(prepared.original, prepared.config) if grouped else None,
  98      "test_fraction": prepared.config.test_size,
  99      "random_seed": prepared.config.random_state,
 100      "interpretation": "Descriptive results for one fixed holdout. No statistical significance or generalization guarantee is inferred.",
 101      "main_comparison": MAIN_COMPARISON,
 102      "interaction_only_terms": [list(t) for t in (*interaction_config.pairwise_interactions,
 103                                                   *interaction_config.higher_order_interactions)],
 104  }
 105  return {"metrics": scores, "comparisons": differences, "predictions": predictions, "metadata": metadata}  # back to run_experiment() in proposed_algorithm.py, line 122
```

Itinatala kung paano hinati ang data, at ibinabalik ang scores, comparisons at predictions.

➡ **Papasok sa `run_experiment()`** → Stop 108, [src/proposed_algorithm.py:123](src/proposed_algorithm.py#L123)

#### Stop 108 · Step 6 · `run_experiment()`

[src/proposed_algorithm.py:123](src/proposed_algorithm.py#L123)

```python
 123  study.update(original_model=traditional, interaction_model=interaction_only, interaction_only_screening=screening_d)
 124  metrics, comparison, conclusion = compare_models(prepared.test[TARGET], predictions)  # go to compare_models() in step6_model_evaluation.py (Stop 109)
 125  mode_metrics = metrics_by_mode(prepared, predictions, transport_labels(prepared.test, config)[0])
```

Idinadagdag ang trained Models A at D sa results. Kinukuha rin ang scores ng B at C para sa charts (`compare_models`) at ayon sa Bus o Train (`metrics_by_mode`).

➡ **Papasok sa `compare_models()`** → Stop 109, [src/step6_model_evaluation.py:122](src/step6_model_evaluation.py#L122)

#### Stop 109 · Step 6b · `compare_models()`

[src/step6_model_evaluation.py:122](src/step6_model_evaluation.py#L122)

```python
 122  def compare_models(actual, predictions):
 123      """MSE and RMSE of the two models fitted on the IQR-controlled rows: without and with the interaction terms."""
 124      baseline = metrics(actual, predictions["Baseline Predicted Waiting Time"])  # Model B
 125      enhanced = metrics(actual, predictions["Enhanced Predicted Waiting Time"])  # Model C
 126      table = pd.DataFrame([{"Model": "Baseline MLR", **baseline}, {"Model": "Enhanced MLR", **enhanced}])
```

Parehong `metrics()` (Stop 104) para sa Model B at C. Ito ang gamit ng MSE at RMSE charts.

➡ **Babalik sa `run_experiment()` (line 125), papasok sa `metrics_by_mode()`** → Stop 110, [src/step6_model_evaluation.py:146](src/step6_model_evaluation.py#L146)

#### Stop 110 · Step 6b · `metrics_by_mode()`

[src/step6_model_evaluation.py:146](src/step6_model_evaluation.py#L146)

```python
 146  def metrics_by_mode(prepared, predictions, transport_modes):
 147      """The same scores listed under Bus or Train."""
 148      rows = []
 149      for mode in ("bus", "train"):
 150          selected = transport_modes.eq(mode)
 151          if not selected.any():
 152              continue
 153          for label, prefix in (("Baseline MLR", "Baseline"), ("Enhanced MLR", "Enhanced")):
 154              rows.append({
 155                  "Transport Mode": mode.title(), "Model": label, "Test Rows": int(selected.sum()),
 156                  **metrics(prepared.test.loc[selected, TARGET],
 157                            predictions.loc[selected, f"{prefix} Predicted Waiting Time"]),
 158              })
 159      return pd.DataFrame(rows, columns=["Transport Mode", "Model", "Test Rows", *METRICS])  # back to run_experiment() in proposed_algorithm.py, line 125
```

Parehong scores, nakalista sa ilalim ng Bus o Train.

➡ **Papasok sa `run_experiment()`** → Stop 111, [src/proposed_algorithm.py:130](src/proposed_algorithm.py#L130)

### STEP 7. STATION CLASSIFICATION (SOLUTION 3)

**Ruta:** 111 proposed_algorithm.py:130 → 112 step7_station_classification.py:75 → 113 step7_station_classification.py:313 → 114 step7_station_classification.py:287 → 115 step7_station_classification.py:89 → 116 step7_station_classification.py:100 → 117 step7_station_classification.py:139 → 118 step7_station_classification.py:260 → 119 step7_station_classification.py:152 → 120 step7_station_classification.py:176 → 121 proposed_algorithm.py:132 → 122 step7_station_classification.py:208 → 123 step7_station_classification.py:220 → 124 step7_station_classification.py:39 → 125 step7_station_classification.py:229 → 126 step7_station_classification.py:47 → 127 step7_station_classification.py:232 → 128 step7_station_classification.py:240 → 129 step7_station_classification.py:52 → 130 step7_station_classification.py:243 → 131 proposed_algorithm.py:134 → 132 step6_model_evaluation.py:224 → 133 step6_model_evaluation.py:259 → 134 step6_model_evaluation.py:286 → 135 step6_model_evaluation.py:169 → 136 step6_model_evaluation.py:206

#### Stop 111 · Step 7b · `run_experiment()`

[src/proposed_algorithm.py:130](src/proposed_algorithm.py#L130)

```python
 130  # 7b. Learn the severity rules from the training rows.
 131  classifier = StationClassifier(config).fit(capped_training)  # go to fit() in step7_station_classification.py
```

Ang rules ay ginagawa mula sa `capped_training` lang.

➡ **Papasok sa `StationClassifier.fit()`** → Stop 112, [src/step7_station_classification.py:75](src/step7_station_classification.py#L75)

#### Stop 112 · Step 7b · `StationClassifier.fit()`

[src/step7_station_classification.py:75](src/step7_station_classification.py#L75)

```python
  75  def fit(self, training):
  76      """STEP 7b. Learn the severity rules from the IQR-controlled training rows only."""
  77      self.config.validate()
  78      self.method_version = CLASSIFICATION_VERSION
  79      self.automatic = getattr(self.config, "category_scoring", "manual") == "automatic"
  80      self.thresholds = training[list(NUMERICAL)].quantile([.25, .5, .75], interpolation="linear").T  # Q1, Q2, Q3 of each number
  81      self.thresholds.columns = ["Q1", "Q2", "Q3"]
  82      self.thresholds.index.name = "Factor"
  83      self.target_quartiles = training[TARGET].quantile([.25, .5, .75], interpolation="linear").to_numpy(dtype=float)  # Q1, Q2, Q3 of the actual waits
  84      self.target_status = variation_status(training[TARGET], self.target_quartiles)  # go to variation_status() in step7_station_classification.py (Stop 113)
  85      self.basis = getattr(self.config, "severity_basis", "adjusted")
  86      self.adjusted = (adjusted_effects(training, self.config) if self.basis == "adjusted" and self.target_status == "Valid"
  87                       else {"available": False, "reason": "Marginal basis selected." if self.basis == "marginal"
  88                             else "Actual waiting time has insufficient variation.", "factors": {}})
```

Kinukuha ang Q1, Q2, Q3 ng PV at VF, at ang Q1, Q2, Q3 ng actual waits. Chine-check kung may variation (`variation_status`), tapos sinusukat ang epekto ng bawat factor (`adjusted_effects`).

➡ **Papasok sa `variation_status()`** → Stop 113, [src/step7_station_classification.py:313](src/step7_station_classification.py#L313)

#### Stop 113 · Step 7b · `variation_status()`

[src/step7_station_classification.py:313](src/step7_station_classification.py#L313)

```python
 313  def variation_status(values, quartiles):
 314      """Quartiles are usable only when the values actually differ."""
 315      values = np.asarray(values, dtype=float)
 316      quartiles = np.asarray(quartiles, dtype=float)
 317      if not len(values) or not np.isfinite(values).all() or not np.isfinite(quartiles).all():
 318          return INSUFFICIENT
 319      tolerance = VARIATION_ATOL + VARIATION_RTOL * float(np.max(np.abs(values)))
 320      if len(np.unique(values)) < 2 or np.ptp(values) <= tolerance:
 321          return INSUFFICIENT
 322      q_tolerance = VARIATION_ATOL + VARIATION_RTOL * float(np.max(np.abs(quartiles)))
 323      return INSUFFICIENT if np.ptp(quartiles) <= q_tolerance else "Valid"  # back to StationClassifier.fit() in step7_station_classification.py, line 84
```

Kapag pare-pareho ang values, hindi magagamit ang quartiles.

➡ **Babalik sa `StationClassifier.fit()` (line 86), papasok sa `adjusted_effects()`** → Stop 114, [src/step7_station_classification.py:287](src/step7_station_classification.py#L287)

#### Stop 114 · Step 7b · `adjusted_effects()`

[src/step7_station_classification.py:287](src/step7_station_classification.py#L287)

```python
 287  beta = np.linalg.lstsq(design, y, rcond=None)[0]
 288  rss = float(np.sum((y - design @ beta) ** 2))
 289  df = n - k
 290  columns = list(x.columns)
 291  factors = {}
 292  for col in PREDICTORS:
 293      names = builder.blocks[col]
 294      if not names:
 295          continue
 296      positions = [1 + columns.index(name) for name in names]
 297      reduced = np.delete(design, positions, axis=1)
 298      reduced_rss = float(np.sum((y - reduced @ np.linalg.lstsq(reduced, y, rcond=None)[0]) ** 2))
 299      gain = max(reduced_rss - rss, 0.0)
 300      if rss > 0:
 301          p_value = float(stats.f.sf((gain / len(names)) / (rss / df), len(names), df))
```

Isang simpleng OLS sa training rows. Para sa bawat factor: kapag tinanggal, gaano lumaki ang error? Ang p-value nito ang nagsasabi kung may epekto talaga ang factor sa wait.

➡ **Babalik sa `StationClassifier.fit()`** → Stop 115, [src/step7_station_classification.py:89](src/step7_station_classification.py#L89)

#### Stop 115 · Step 7b · `StationClassifier.fit()`

[src/step7_station_classification.py:89](src/step7_station_classification.py#L89)

```python
  89  self._fit_numerical_rules(training)  # Passenger Volume and Vehicle Frequency
  90  self._fit_category_rules(training)   # Station / Stop, Time of Day, Day of Week, Month of Year
  91  self.rule_metadata = self._rule_record(training)
  92  return self
```

Gagawin ang rules ng numbers (PV, VF), tapos ng categories.

➡ **Papasok sa `StationClassifier._fit_numerical_rules()`** → Stop 116, [src/step7_station_classification.py:100](src/step7_station_classification.py#L100)

#### Stop 116 · Step 7b · `StationClassifier._fit_numerical_rules()`

[src/step7_station_classification.py:100](src/step7_station_classification.py#L100)

```python
 100  for col in NUMERICAL:
 101      q = self.thresholds.loc[col, ["Q1", "Q2", "Q3"]].to_numpy(dtype=float)
 102      status = variation_status(training[col], q)
 103      correlation = None
 104      if status == "Valid" and self.target_status == "Valid":
 105          candidate = float(training[col].corr(training[TARGET]))
 106          if np.isfinite(candidate): correlation = candidate
 107      configured = self.config.numerical_directions.get(col)
 108      direction = configured
 109      adjusted = adjusted_factors.get(col)
 110      if configured:
 111          source = "Researcher configuration"
 112      elif adjusted is not None and status == "Valid":
 113          if adjusted["p_value"] >= EFFECT_ALPHA:
 114              source = f"{NO_EFFECT} (p = {adjusted['p_value']:.3g}); every value scores 0"
 115              self.no_effect.add(col)                 # no effect on the wait: score 0
 116          else:
 117              source = "Adjusted MLR coefficient (other factors held constant)"
 118              direction = "higher" if adjusted["coefficient"] > 0 else "lower"  # which side means a longer wait
```

Para sa PV at VF: kung mas mataas ba o mas mababa ang mas masama (galing sa sign ng b). Kapag p-value ≥ 0.05, walang epekto, kaya laging 0 ang score.

➡ **Babalik sa `StationClassifier.fit()` (line 90), papasok sa `_fit_category_rules()`** → Stop 117, [src/step7_station_classification.py:139](src/step7_station_classification.py#L139)

#### Stop 117 · Step 7b · `StationClassifier._fit_category_rules()`

[src/step7_station_classification.py:139](src/step7_station_classification.py#L139)

```python
 139  def _fit_category_rules(self, training):
 140      """STEP 7b. Score of each category: its mean training wait placed in the quartiles of the training waits."""
 141      self.category_mappings = {col: {} for col in CATEGORICAL}
 142      self.evidence = category_evidence(training)         # average wait of each category
 143      rows = self.evidence.to_dict(orient="records")
```

Kinukuha muna ang average wait ng bawat category (`category_evidence`).

➡ **Papasok sa `category_evidence()`** → Stop 118, [src/step7_station_classification.py:260](src/step7_station_classification.py#L260)

#### Stop 118 · Step 7b · `category_evidence()`

[src/step7_station_classification.py:260](src/step7_station_classification.py#L260)

```python
 260  def category_evidence(training):
 261      """Number of rows, mean wait and median wait of every category in the training rows."""
 262      frames = []
 263      for col in CATEGORICAL:
 264          grouped = training.groupby(col, sort=True)[TARGET].agg(["count", "mean", "median"])
 265          grouped.index.name = "Category"
 266          grouped = grouped.reset_index().rename(columns={"count": "Training Count", "mean": "Mean Actual Wait", "median": "Median Actual Wait"})
 267          grouped.insert(0, "Factor", col)
 268          frames.append(grouped)
 269      return pd.concat(frames, ignore_index=True)  # back to StationClassifier._fit_category_rules() in step7_station_classification.py, line 142
```

Para sa bawat station, oras, araw at buwan: ilang rows, average wait, at median wait.

➡ **Papasok sa `StationClassifier._fit_category_rules()`** → Stop 119, [src/step7_station_classification.py:152](src/step7_station_classification.py#L152)

#### Stop 119 · Step 7b · `StationClassifier._fit_category_rules()`

[src/step7_station_classification.py:152](src/step7_station_classification.py#L152)

```python
 152  for row in rows:
 153      col, category = row["Factor"], row["Category"]
 154      override = self.config.category_severity.get(col, {}).get(category)
 155      mean = row.get("Mean Actual Wait")
 156      # Automatic: the category's mean training wait placed in the training actual-wait quartiles
 157      # (<= Q1 = 0, (Q1, Q2] = 1, (Q2, Q3] = 2, > Q3 = 3). Approved manual mappings take precedence.
 158      derived = (int(np.searchsorted(self.target_quartiles, float(mean), side="left"))  # 0, 1, 2 or 3
 159                 if automatic and self.target_status == "Valid" and mean is not None and np.isfinite(mean) else None)
 160      if self.config.classification_approved and override is not None:
 161          score, source = override, "Approved researcher mapping"
 162      elif derived is not None:
 163          score, source = derived, "Automatic: mean training wait vs. training wait quartiles"
 164      else:
 165          score = None
 166          source = ("No training observations for this category" if automatic
 167                    else "Pending documented classification approval")
 168      status = "Valid" if score is not None else UNDEFINED
 169      if score is not None: self.category_mappings[col][category] = score
```

**Score ng category:** ang average wait nito ay inilalagay sa Q1, Q2, Q3 ng waits: hanggang Q1 = 0, hanggang Q2 = 1, hanggang Q3 = 2, lampas = 3. Itinatabi ang score ng bawat category.

➡ **Babalik sa `StationClassifier.fit()` (line 91), papasok sa `_rule_record()`** → Stop 120, [src/step7_station_classification.py:176](src/step7_station_classification.py#L176)

#### Stop 120 · Step 7b · `StationClassifier._rule_record()`

[src/step7_station_classification.py:176](src/step7_station_classification.py#L176)

```python
 176  def _rule_record(self, training):
 177      """The rules of this run, saved with the results (STEP 8f)."""
 178      adjusted_factors = self.adjusted["factors"] if self.adjusted["available"] else {}
```

Itinatala ang lahat ng rules para sa results. Babalik sa `fit()`, na nagbabalik ng `self`.

➡ **Babalik sa `run_experiment()`** → Stop 121, [src/proposed_algorithm.py:132](src/proposed_algorithm.py#L132)

#### Stop 121 · Step 7a · `run_experiment()`

[src/proposed_algorithm.py:132](src/proposed_algorithm.py#L132)

```python
 132  # 7a to 7f. Six predictors + the wait predicted by the Enhanced MLR -> score -> station condition.
 133  classified = classifier.classify(prepared.test, predictions["Enhanced Predicted Waiting Time"])  # go to classify() in the same file
```

Ang test rows at ang wait na prinedict ng **Enhanced MLR** (Model C) ang ipinapasok.

➡ **Papasok sa `StationClassifier.classify()`** → Stop 122, [src/step7_station_classification.py:208](src/step7_station_classification.py#L208)

#### Stop 122 · Step 7a, 7b · `StationClassifier.classify()`

[src/step7_station_classification.py:208](src/step7_station_classification.py#L208)

```python
 208  def classify(self, observations, predicted_wait):
 209      """STEP 7a to 7f. Seven factors -> seven severity scores -> one average score -> one station condition."""
 210      predictions = np.asarray(predicted_wait, dtype=float)  # from the Enhanced MLR
 211      if len(predictions) != len(observations) or not np.isfinite(predictions).all():
 212          raise ValueError("Classification requires one finite predicted wait per observation.")
 213      output = pd.DataFrame(index=observations.index)
 214      # STEP 7b: severity 0, 1, 2 or 3 for each of the seven factors.
 215      for col in CATEGORICAL:  # Station / Stop, Time of Day, Day of Week, Month of Year
 216          evidence = self.evidence[self.evidence.Factor.eq(col)].set_index("Category")
 217          output[f"{col} Severity"] = observations[col].map(self.category_mappings[col]).astype(float)  # score of the category
 218          output[f"{col} Classification Status"] = observations[col].map(evidence.Status).fillna(UNDEFINED)
 219          output[f"{col} Category Mean"] = observations[col].map(evidence["Mean Actual Wait"])
```

**Step 7b para sa categories:** bawat row ay kumukuha ng score ng station, oras, araw at buwan nito.

➡ **Tutuloy sa `StationClassifier.classify()`** → Stop 123, [src/step7_station_classification.py:220](src/step7_station_classification.py#L220)

#### Stop 123 · Step 7b · `StationClassifier.classify()`

[src/step7_station_classification.py:220](src/step7_station_classification.py#L220)

```python
 220  for col in NUMERICAL:  # Passenger Volume, Vehicle Frequency
 221      direction = self.directions[col]
 222      if col in getattr(self, "no_effect", set()):
 223          output[f"{col} Severity"] = 0.0
 224      else:
 225          output[f"{col} Severity"] = (
 226              numerical_severity(observations[col], self.thresholds.loc[col, ["Q1", "Q2", "Q3"]], direction)  # score of the number
 227              if direction else np.nan)
 228      output[f"{col} Classification Status"] = self.factor_status[col]
```

Para sa PV at VF: score mula sa quartiles (`numerical_severity`).

➡ **Papasok sa `numerical_severity()`** → Stop 124, [src/step7_station_classification.py:39](src/step7_station_classification.py#L39)

#### Stop 124 · Step 7b · `numerical_severity()`

[src/step7_station_classification.py:39](src/step7_station_classification.py#L39)

```python
  39  def numerical_severity(values, quartiles, direction="higher"):
  40      """STEP 7b. Up to Q1 = 0, up to Q2 = 1, up to Q3 = 2, above Q3 = 3; reversed when a low value is worse."""
  41      if direction not in ("higher", "lower"):
  42          raise ValueError("Numerical severity direction must be higher or lower.")
  43      scores = np.searchsorted(np.asarray(quartiles, dtype=float), np.asarray(values, dtype=float), side="left")  # 0, 1, 2 or 3
  44      return scores if direction == "higher" else 3 - scores  # back to StationClassifier.classify() in step7_station_classification.py, line 226
```

Hanggang Q1 = 0, hanggang Q2 = 1, hanggang Q3 = 2, lampas = 3 (baliktad kapag ang mababa ang masama).

➡ **Papasok sa `StationClassifier.classify()`** → Stop 125, [src/step7_station_classification.py:229](src/step7_station_classification.py#L229)

#### Stop 125 · Step 7f, 7b · `StationClassifier.classify()`

[src/step7_station_classification.py:229](src/step7_station_classification.py#L229)

```python
 229  output["Waiting Time Used for Classification"] = np.maximum(0, predictions)  # STEP 7f: a negative wait counts as 0
 230  output["Predicted Waiting Time Severity"] = waiting_time_severity(predictions, self.config.wait_thresholds)  # score of the wait
 231  output["Predicted Waiting Time Classification Status"] = "Valid"
```

**Step 7f:** ang negative na predicted wait ay ginagawang 0. Tapos ang score ng wait (`waiting_time_severity`).

➡ **Papasok sa `waiting_time_severity()`** → Stop 126, [src/step7_station_classification.py:47](src/step7_station_classification.py#L47)

#### Stop 126 · Step 7b · `waiting_time_severity()`

[src/step7_station_classification.py:47](src/step7_station_classification.py#L47)

```python
  47  def waiting_time_severity(predictions, thresholds=WAIT_THRESHOLDS):
  48      """STEP 7b. Predicted wait: up to 5 minutes = 0, up to 8 = 1, up to 12 = 2, more than 12 = 3."""
  49      return np.searchsorted(thresholds, np.maximum(0, predictions), side="left")  # 0, 1, 2 or 3
```

Hanggang 5 minutes = 0, hanggang 8 = 1, hanggang 12 = 2, lampas 12 = 3.

➡ **Babalik sa `StationClassifier.classify()`** → Stop 127, [src/step7_station_classification.py:232](src/step7_station_classification.py#L232)

#### Stop 127 · Step 7a, 7c · `StationClassifier.classify()`

[src/step7_station_classification.py:232](src/step7_station_classification.py#L232)

```python
 232  severity_columns = [f"{c} Severity" for c in PREDICTORS] + ["Predicted Waiting Time Severity"]  # the seven scores
 233  complete = output[severity_columns].notna().all(axis=1)
 234  active = self.config.classification_approved or getattr(self, "automatic", False)
 235  if not active: complete[:] = False
 236  undeclared = self.undeclared_units()
 237  if undeclared: complete[:] = False
 238  # STEP 7c: Multi-Factor Station Score = sum of the seven severity scores / 7.
 239  output["Multi-Factor Station Score"] = output[severity_columns].sum(axis=1, min_count=7).div(7).where(complete)
```

**Step 7a:** 6 predictors + predicted wait = 7 scores. **Step 7c:** Multi-Factor Station Score = sum ng 7 scores ÷ 7.

➡ **Tutuloy sa `StationClassifier.classify()`** → Stop 128, [src/step7_station_classification.py:240](src/step7_station_classification.py#L240)

#### Stop 128 · Step 7d · `StationClassifier.classify()`

[src/step7_station_classification.py:240](src/step7_station_classification.py#L240)

```python
 240  # STEP 7d: score -> Normal Operation, Minor Delay, Moderate Delay or Severe Delay.
 241  output["Overall Station Classification"] = output["Multi-Factor Station Score"].map(
 242      lambda score: station_label(score, self.config.station_thresholds) if pd.notna(score) else "Pending configuration")  # go to station_label() in step7_station_classification.py (Stop 129)
```

Bawat score ay ginagawang condition (`station_label`).

➡ **Papasok sa `station_label()`** → Stop 129, [src/step7_station_classification.py:52](src/step7_station_classification.py#L52)

#### Stop 129 · Step 7d · `station_label()`

[src/step7_station_classification.py:52](src/step7_station_classification.py#L52)

```python
  52  def station_label(score, thresholds=STATION_THRESHOLDS):
  53      """STEP 7d. Below 0.75 Normal Operation, below 1.50 Minor Delay, below 2.25 Moderate Delay, up to 3 Severe Delay."""
  54      if not np.isfinite(score) or not 0 <= score <= 3:
  55          raise ValueError("Combined station score must be finite and between 0 and 3.")
  56      return LABELS[np.searchsorted(thresholds, score, side="right")]  # name of the condition
```

**Step 7d.** Below 0.75 = Normal Operation, below 1.50 = Minor Delay, below 2.25 = Moderate Delay, hanggang 3 = Severe Delay.

➡ **Babalik sa `StationClassifier.classify()`** → Stop 130, [src/step7_station_classification.py:243](src/step7_station_classification.py#L243)

#### Stop 130 · Step 7e · `StationClassifier.classify()`

[src/step7_station_classification.py:243](src/step7_station_classification.py#L243)

```python
 243  reasons = []
 244  for rid in observations.index:
 245      missing = [f"{col}: {output.at[rid, col + ' Classification Status']}" for col in PREDICTORS
 246                 if pd.isna(output.at[rid, col + " Severity"])]
 247      missing.extend(f"{factor} unit: {UNDEFINED}" for factor in undeclared)
 248      if not active:
 249          missing.append("Revised seven-factor classification requires documented research approval")
 250      reasons.append("; ".join(missing))
 251  output["Missing Classification Definitions"] = reasons
 252  return output  # STEP 7e
```

**Step 7e.** Para sa bawat row: kung may kulang na score, nakasulat kung bakit. Ibinabalik ang lahat ng scores at conditions.

➡ **Babalik sa `run_experiment()`** → Stop 131, [src/proposed_algorithm.py:134](src/proposed_algorithm.py#L134)

#### Stop 131 · Step 6d · `run_experiment()`

[src/proposed_algorithm.py:134](src/proposed_algorithm.py#L134)

```python
 134  # 6d. Statistical checks, and agreement between the predicted and the actual station conditions.
 135  validation = validation_report(prepared, capped_training, models, classifier, classified, study)  # go to step6_model_evaluation.py
```

Ngayong may conditions na, saka maikukumpara ang predicted condition sa totoong condition.

➡ **Papasok sa `validation_report()`** → Stop 132, [src/step6_model_evaluation.py:224](src/step6_model_evaluation.py#L224)

#### Stop 132 · Step 6d · `validation_report()`

[src/step6_model_evaluation.py:224](src/step6_model_evaluation.py#L224)

```python
 224  def validation_report(prepared, training, models, classifier, predictions, study):
 225      """Every statistical check of one run; failures are recorded instead of stopping the experiment."""
 226      report, notes = {}, []
 227      pairs = [("B", "C", "Effect of selected interaction terms after IQR control", "B Predicted Wait", "C Predicted Wait"),
 228               ("A", "B", "Effect of IQR control of unusual values", "A Predicted Wait", "B Predicted Wait"),
 229               ("A", "C", "Combined workflow comparison", "A Predicted Wait", "C Predicted Wait")]
 230      if "D Predicted Wait" in study["predictions"]:
 231          pairs.append(("A", "D", "Effect of interaction terms without IQR control", "A Predicted Wait", "D Predicted Wait"))
 232      report["heldout_significance"] = paired_error_tests(study["predictions"][TARGET], study["predictions"], pairs)  # go to paired_error_tests() in step6_model_evaluation.py (Stop 133)
 233      try:
 234          folds, summary, test, metadata = cross_validate(training, prepared.config)  # 5 folds, repeated 10 times
 235          report.update(cv_folds=folds, cv_summary=summary, cv_significance=test, cv_metadata=metadata)
 236      except ValueError as exc:
 237          notes.append(f"Cross-validation unavailable: {exc}")
 238      report["classification_agreement"], report["classification_confusion"] = classification_agreement(
 239          classifier, prepared.test, predictions)
 240      try:
 241          report["classification_comparison"] = condition_comparison(
 242              classifier, prepared.test, study["predictions"], report["classification_agreement"])
 243      except Exception as exc:  # reported, never fatal
 244          notes.append(f"Traditional-vs-Enhanced classification comparison unavailable: {exc}")
 245      report["vif"] = models.vif_table()
 246      report["notes"] = notes
 247      return report
```

Apat na checks: paired tests, cross-validation, condition agreement ng Enhanced, at ng Traditional.

➡ **Papasok sa `paired_error_tests()`** → Stop 133, [src/step6_model_evaluation.py:259](src/step6_model_evaluation.py#L259)

#### Stop 133 · Step 6d · `paired_error_tests()`

[src/step6_model_evaluation.py:259](src/step6_model_evaluation.py#L259)

```python
 259  def paired_error_tests(actual, predictions, pairs):
 260      """Wilcoxon signed-rank and paired t-tests on per-observation squared errors of two arms."""
 261      actual = np.asarray(actual, dtype=float)
 262      rows = []
 263      for first, second, question, first_column, second_column in pairs:
 264          first_error = (actual - np.asarray(predictions[first_column], dtype=float)) ** 2
 265          second_error = (actual - np.asarray(predictions[second_column], dtype=float)) ** 2
 266          difference = first_error - second_error
```

Wilcoxon at paired t-test sa squared errors ng dalawang model, row by row: may totoong pagkakaiba ba?

➡ **Babalik sa `validation_report()` (line 234), papasok sa `cross_validate()`** → Stop 134, [src/step6_model_evaluation.py:286](src/step6_model_evaluation.py#L286)

#### Stop 134 · Step 6d · `cross_validate()`

[src/step6_model_evaluation.py:286](src/step6_model_evaluation.py#L286)

```python
 286  def cross_validate(training, config):
 287      """Repeated 5-fold check of MLR + IQR (B) against the Enhanced MLR (C), on the training rows only."""
 288      rows, failures = [], []
 289      for repeat, fold, train_rows, validation_rows in _fold_splits(training, config):
 290          fold_train, fold_validation = training.iloc[train_rows], training.iloc[validation_rows]
 291          try:
 292              fitted = MLRModels(config).fit(fold_train, inference=False)
 293              predicted = fitted.predict(fold_validation)
 294              row = {"Repeat": repeat, "Fold": fold, "Training Rows": len(fold_train), "Validation Rows": len(fold_validation)}
 295              for prefix in ("Baseline", "Enhanced"):
 296                  for key, value in metrics(fold_validation[TARGET], predicted[f"{prefix} Predicted Waiting Time"]).items():
 297                      row[f"{prefix} {key}"] = value
 298              row["MSE Difference (Baseline − Enhanced)"] = row["Baseline MSE"] - row["Enhanced MSE"]
 299              rows.append(row)
 300          except ValueError as exc:
 301              failures.append(f"repeat {repeat}, fold {fold}: {exc}")
```

5 folds × 10 ulit sa training rows lang (B vs C). Bawat fold ay dumadaan sa Stop 70 hanggang Stop 88 at Stop 95 hanggang Stop 99.

➡ **Babalik sa `validation_report()` (line 238), papasok sa `classification_agreement()`** → Stop 135, [src/step6_model_evaluation.py:169](src/step6_model_evaluation.py#L169)

#### Stop 135 · Step 6d · `classification_agreement()`

[src/step6_model_evaluation.py:169](src/step6_model_evaluation.py#L169)

```python
 169  def classification_agreement(classifier, test, predicted_classification):
 170      """STEP 6d. Compare the conditions from the predicted waits with the conditions from the actual waits."""
 171      reference = classifier.classify(test, test[TARGET])     # condition from the actual wait
 172      actual_label = reference["Overall Station Classification"]
 173      predicted_label = predicted_classification["Overall Station Classification"]
 174      order = [*LABELS, PENDING]
 175      confusion = pd.crosstab(actual_label, predicted_label).reindex(index=order, columns=order, fill_value=0)
```

Dalawang beses kina-classify ang test rows (parehong daan ng Stop 122 hanggang Stop 130): gamit ang actual wait, at gamit ang predicted wait. Ilang rows ang parehong condition?

➡ **Babalik sa `validation_report()` (line 241), papasok sa `condition_comparison()`** → Stop 136, [src/step6_model_evaluation.py:206](src/step6_model_evaluation.py#L206)

#### Stop 136 · Step 6d · `condition_comparison()`

[src/step6_model_evaluation.py:206](src/step6_model_evaluation.py#L206)

```python
 206  def condition_comparison(classifier, test, study_predictions, enhanced_agreement):
 207      """STEP 6d, SOP 3: the same seven-factor rules applied to the Traditional (arm A) and Enhanced (arm C) predictions,
 208      each compared with the condition obtained from the actual wait. The Traditional MLR itself outputs minutes only."""
 209      traditional = classifier.classify(test, study_predictions["A Predicted Wait"])  # condition from the Traditional prediction
 210      trad_summary, _ = classification_agreement(classifier, test, traditional)
 211      enh = enhanced_agreement.set_index("Measure")["Value"]
 212      trad = trad_summary.set_index("Measure")["Value"]
 213      keep = ["Exact agreement (%)", "Agreement within one condition level (%)", "Cohen's kappa", "Linear-weighted Cohen's kappa", "Waiting-time factor agreement (%)"]
 214      return pd.DataFrame([{"Measure": m, "Traditional MLR": trad.get(m), "Enhanced MLR": enh.get(m)} for m in keep])  # back to validation_report() in step6_model_evaluation.py, line 241
```

Parehong comparison, para sa Traditional MLR (Model A). Ibinabalik lahat sa `run_experiment()`.

➡ **Babalik sa `run_experiment()`** → Stop 137, [src/proposed_algorithm.py:140](src/proposed_algorithm.py#L140)

### STEP 8. RETURN THE RESULT

**Ruta:** 137 proposed_algorithm.py:140 → 138 proposed_algorithm.py:191 → 139 proposed_algorithm.py:141 → 140 step7_station_classification.py:359 → 141 proposed_algorithm.py:142 → 142 step8_return_results.py:275 → 143 proposed_algorithm.py:143 → 144 experiments.py:545 → 145 step8_return_results.py:173 → 146 step8_return_results.py:41 → 147 step8_return_results.py:181 → 148 step8_return_results.py:230 → 149 step8_return_results.py:250 → 150 experiments.py:553 → 151 useExperiment.ts:43

#### Stop 137 · Step 8b, 8d · `run_experiment()`

[src/proposed_algorithm.py:140](src/proposed_algorithm.py#L140)

```python
 140  output = join_columns(prepared.test, predictions, classified)  # go to join_columns() in proposed_algorithm.py (Stop 138)
```

Pinagsasama ang test rows, predictions at conditions.

➡ **Papasok sa `join_columns()`** → Stop 138, [src/proposed_algorithm.py:191](src/proposed_algorithm.py#L191)

#### Stop 138 · Step 8b, 8d · `join_columns()`

[src/proposed_algorithm.py:191](src/proposed_algorithm.py#L191)

```python
 191  def join_columns(rows, predictions, classified):
 192      """One table: the observation, its predictions, and its station condition."""
 193      rows = rows.rename(columns={column: f"Source metadata: {column}" for column in rows.columns
 194                                  if column in predictions or column in classified})
 195      return pd.concat([rows, predictions, classified], axis=1)  # back to run_experiment() in proposed_algorithm.py, line 140
```

Isang table, magkakatabi ang tatlo.

➡ **Papasok sa `run_experiment()`** → Stop 139, [src/proposed_algorithm.py:141](src/proposed_algorithm.py#L141)

#### Stop 139 · Step 8e · `run_experiment()`

[src/proposed_algorithm.py:141](src/proposed_algorithm.py#L141)

```python
 141  station_summary, station_aggregation = aggregate_station_scores(output, config.station_thresholds)  # go to step7_station_classification.py
```

Gagawin ang summary bawat station.

➡ **Papasok sa `aggregate_station_scores()`** → Stop 140, [src/step7_station_classification.py:359](src/step7_station_classification.py#L359)

#### Stop 140 · Step 8e · `aggregate_station_scores()`

[src/step7_station_classification.py:359](src/step7_station_classification.py#L359)

```python
 359  summary = grouped.groupby("Station ID", sort=True).agg(
 360      **{
 361          "Test Records": ("Multi-Factor Station Score", "size"),
 362          "Classifiable Records": ("Multi-Factor Station Score", "count"),
 363          "Mean Multi-Factor Station Score": ("Multi-Factor Station Score", "mean"),  # average per station
 364      }
 365  ).reset_index()
 366  summary["Unresolved Records"] = summary["Test Records"] - summary["Classifiable Records"]
 367  summary["Overall Station Classification"] = summary["Mean Multi-Factor Station Score"].map(
 368      lambda score: station_label(score, thresholds) if pd.notna(score) else "Pending configuration")
 369  summary = summary[columns]
```

**Step 8e.** Average na score ng bawat station, tapos ang condition nito (parehong `station_label()`).

➡ **Babalik sa `run_experiment()`** → Stop 141, [src/proposed_algorithm.py:142](src/proposed_algorithm.py#L142)

#### Stop 141 · Step 8f · `run_experiment()`

[src/proposed_algorithm.py:142](src/proposed_algorithm.py#L142)

```python
 142  warnings = run_warnings(prepared, audit, models, output, study, validation)  # go to run_warnings() in step8_return_results.py
```

Kinukuha ang lahat ng babala.

➡ **Papasok sa `run_warnings()`** → Stop 142, [src/step8_return_results.py:275](src/step8_return_results.py#L275)

#### Stop 142 · Step 8f · `run_warnings()`

[src/step8_return_results.py:275](src/step8_return_results.py#L275)

```python
 275  def run_warnings(prepared, audit, models, output, study, validation):
 276      """STEP 8f. Everything the reader of the results should know about this run."""
 277      config = prepared.config
 278      warnings = list(models.warnings) + list(SOURCE_WARNINGS)
 279      unreviewed = int(audit.Action.eq("retain_unreviewed").sum())
 280      if unreviewed:
 281          warnings.append(f"{unreviewed} flagged training observations retained without completed review.")
 282      unseen = int(output["Unseen Categories"].ne("").sum())
 283      if unseen:
 284          warnings.append(f"{unseen} test rows contain categories absent from training; zero reference contrasts were used.")
 285      pending = int(output["Overall Station Classification"].eq("Pending configuration").sum())
 286      if pending:
 287          warnings.append(f"{pending} observations have unresolved classification factors or measurement units. See Missing Classification Definitions.")
 288      negative = int(output[["Baseline Negative Prediction", "Enhanced Negative Prediction"]].any(axis=1).sum())
 289      if negative:
 290          warnings.append(f"{negative} test rows have negative predictions. Metrics use raw predictions; classification floors the enhanced wait at zero.")
```

**Step 8f.** Mga dapat malaman tungkol sa run: flagged rows, bagong categories, negative predictions, at iba pa.

➡ **Babalik sa `run_experiment()`** → Stop 143, [src/proposed_algorithm.py:143](src/proposed_algorithm.py#L143)

#### Stop 143 · Step 8 · `run_experiment()`

[src/proposed_algorithm.py:143](src/proposed_algorithm.py#L143)

```python
 143  return ExperimentResult(prepared, capped_training, audit, models, classifier, output, metrics, comparison,  # back to ExperimentStore._train_job() in experiments.py, line 544
 144                          conclusion, warnings, study, mode_metrics, station_summary, station_aggregation, validation)
```

Tapos na ang `run_experiment()`. Ibinabalik ang lahat ng results.

➡ **Babalik sa `_train_job()` sa backend, dala ang `result`** → Stop 144, [backend/app/services/experiments.py:545](backend/app/services/experiments.py#L545)

#### Stop 144 · Step 8 · `ExperimentStore._train_job()`

[backend/app/services/experiments.py:545](backend/app/services/experiments.py#L545)

```python
 545      partials = {label: result.models.only(label) for label in ("Baseline MLR", "Enhanced MLR")}
 546  else:  # the API can also train one model alone; the website always trains both
 547      partials.update(self._train_one_model(prepared, s["decisions"], selection))
 548  with self.lock:
 549      s["config"] = prepared.config.to_dict()  # now with the interaction terms found in STEP 3
 550      s["approved"] = s["approved"] or prepared.config.interaction_selection == "automatic"
 551  if result is not None:
 552      export_dir = export_experiment(result, s["folder"] / "runs")  # STEP 8
```

Itinatabi ang models at ang napiling terms, tapos sine-save ang files (`export_experiment`).

➡ **Papasok sa `export_experiment()`** → Stop 145, [src/step8_return_results.py:173](src/step8_return_results.py#L173)

#### Stop 145 · Step 8 · `export_experiment()`

[src/step8_return_results.py:173](src/step8_return_results.py#L173)

```python
 173  def export_experiment(result, output_root="outputs"):
 174      """STEP 8. Save everything needed to check or repeat the run: Excel, CSV, charts, settings and trained models."""
 175      run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ") + "_" + uuid.uuid4().hex[:6]
 176      directory = Path(output_root).resolve() / run_id
 177      directory.mkdir(parents=True, exist_ok=False)
 178      csv_dir = directory / "csv"
 179      csv_dir.mkdir()
 180      tables = result_tables(result)                          # all the tables above
```

Gumagawa ng folder para sa run na ito, tapos kinukuha ang lahat ng tables (`result_tables`).

➡ **Papasok sa `result_tables()`** → Stop 146, [src/step8_return_results.py:41](src/step8_return_results.py#L41)

#### Stop 146 · Step 8a to 8e · `result_tables()`

[src/step8_return_results.py:41](src/step8_return_results.py#L41)

```python
  41  def result_tables(result):
  42      """STEP 8a to 8f. Every table that the website and the Excel file show."""
  43      prepared = result.prepared
  44      split = pd.DataFrame({ROW_ID: list(prepared.training.index) + list(prepared.test.index),
  45                            "Partition": ["training"] * len(prepared.training) + ["test"] * len(prepared.test)})
  46      split["Used for Training"] = split[ROW_ID].isin(result.training.index)
  47      split["Used for Original Training (A/D)"] = split.Partition.eq("training")
  48      split["Used for IQR-controlled Training (B/C)"] = split["Used for Training"]
  49      flags = prepared.flags.merge(result.audit, on=ROW_ID, how="left")
  50      coefficients = result.models.coefficients()             # STEP 8a
  51      study = getattr(result, "study", {})
  52      tables = {
  53          "predictions": with_traditional(result.predictions, study),  # STEP 8b and 8d
  54          "metrics": result.metrics,                          # STEP 8c
  55          "mode_metrics": result.mode_metrics,
  56          "station_summary": result.station_summary,          # STEP 8e
  57          "comparison": result.comparison,
  58          "coefficients": coefficients,
```

**Step 8a hanggang 8e.** Bawat table na nakikita sa website: predictions (8b, 8d), MSE at RMSE (8c), coefficients (8a), station summary, flagged at capped values, at bounds (8e).

➡ **Babalik sa `export_experiment()`** → Stop 147, [src/step8_return_results.py:181](src/step8_return_results.py#L181)

#### Stop 147 · Step 8 · `export_experiment()`

[src/step8_return_results.py:181](src/step8_return_results.py#L181)

```python
 181  with pd.ExcelWriter(directory / "experiment.xlsx", engine="openpyxl") as writer:
 182      for name, table in tables.items():
 183          safe = spreadsheet_safe(table)
 184          safe.to_csv(csv_dir / f"{name}.csv", index=False, encoding="utf-8-sig")  # CSV file
 185          safe.to_excel(writer, sheet_name=name[:31], index=False)  # Excel sheet
 186          sheet = writer.sheets[name[:31]]
 187          sheet.freeze_panes = "A2"
 188          sheet.auto_filter.ref = sheet.dimensions
 189          for column in sheet.columns:
 190              sheet.column_dimensions[column[0].column_letter].width = min(48, max(14, len(str(column[0].value)) + 2))
```

Bawat table ay sine-save bilang CSV at bilang sheet ng Excel file.

➡ **Tutuloy sa `export_experiment()`** → Stop 148, [src/step8_return_results.py:230](src/step8_return_results.py#L230)

#### Stop 148 · Step 8f · `export_experiment()`

[src/step8_return_results.py:230](src/step8_return_results.py#L230)

```python
 230  joblib.dump({"original_baseline": study.get("original_model"), "interaction_only": study.get("interaction_model"), "models": result.models, "classifier": result.classifier, "config": config, "manifest": manifest}, directory / "models.joblib")
 231  manifest["figures"] = save_figures(result, directory / "figures")  # the charts
 232  (directory / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
```

Sine-save ang apat na trained models at ang station rules (`models.joblib`), ang charts, at ang record ng run. Ito ang gagamitin ng Test & Predict.

➡ **Tutuloy sa `export_experiment()`** → Stop 149, [src/step8_return_results.py:250](src/step8_return_results.py#L250)

#### Stop 149 · Step 8f · `export_experiment()`

[src/step8_return_results.py:250](src/step8_return_results.py#L250)

```python
 250  (directory / "METHODOLOGY.md").write_text(methodology_report(result, manifest), encoding="utf-8")
 251  return directory  # back to ExperimentStore._train_job() in experiments.py, line 552
```

Isinusulat ang methods ng run na ito, tapos ibinabalik ang folder.

➡ **Babalik sa `_train_job()`** → Stop 150, [backend/app/services/experiments.py:553](backend/app/services/experiments.py#L553)

#### Stop 150 · Step 8 · `ExperimentStore._train_job()`

[backend/app/services/experiments.py:553](backend/app/services/experiments.py#L553)

```python
 553          self._add_web_files(s, export_dir)
 554      with self.lock:
 555          s.update(partials=partials, result=result, export_dir=str(export_dir) if export_dir else None,
 556                   status="complete" if result is not None else "partial", updated=now())
 557          self.save(s)
 558  except Exception as exc:
```

Ginagawang `complete` ang status at sine-save.

➡ **Sa website, makikita ng status check na `complete` na** → Stop 151, [frontend/src/hooks/useExperiment.ts:43](frontend/src/hooks/useExperiment.ts#L43)

#### Stop 151 · Step 8 · `useExperiment (status check)`

[frontend/src/hooks/useExperiment.ts:43](frontend/src/hooks/useExperiment.ts#L43)

```python
  43  if (state.status !== 'running') {
  44    const s = await api.get(experiment.id)
  45    if (!active) return
  46    accept(s)
  47    if (s.status === 'error') setError(s.error || 'Training failed.')
  48    if (s.status === 'complete') setNotice('Experiment complete. Results and export files are ready.')
  49    if (s.status === 'partial') setNotice('Model trained. Train the remaining model to complete the comparison.')
```

Ito ang tumitingin every 3 seconds. Pag `complete` na, kinukuha ang results at ipinapakita sa website. **Tapos ang Biyahe 2 (Step 9: END).**

➡ **Tapos ang training** → Stop 152, [frontend/src/pages/PredictionPage.tsx:101](frontend/src/pages/PredictionPage.tsx#L101)

## Biyahe 3: Test & Predict (bagong data, walang training)

Nagsisimula sa Generate predictions. Ginagamit ang naka-save na models; walang bagong training dito.

### Sa website at sa backend

**Ruta:** 152 PredictionPage.tsx:101 → 153 api.ts:72 → 154 routes.py:164 → 155 experiments.py:432 → 156 step1_dataset_collection.py:275 → 157 experiments.py:442

#### Stop 152 · `predict() sa Test & Predict page`

[frontend/src/pages/PredictionPage.tsx:101](frontend/src/pages/PredictionPage.tsx#L101)

```python
 101  const predict = async () => {
 102    if (!model || !dataset || !modelReady || !inputsAvailable || busy || rejected) return
 103    const current = ++request.current
 104    setPredicting(true); setResult(null); setError('')
 105    try {
 106      const value = await api.predict(model, dataset.file, mode, inputsAvailable)
 107      if (request.current === current) setResult(value)
```

Ipinapadala ang file at ang napiling trained model.

➡ **Papasok sa `api.predict()`** → Stop 153, [frontend/src/services/api.ts:72](frontend/src/services/api.ts#L72)

#### Stop 153 · `api.predict()`

[frontend/src/services/api.ts:72](frontend/src/services/api.ts#L72)

```python
  72  predict: (s: Experiment, file: File, mode: string, inputsAvailable: boolean) => {
  73    const data = new FormData()
  74    data.append('file', file)
  75    data.append('revision', String(s.revision))
  76    data.append('transport_mode', mode)
  77    data.append('inputs_available', String(inputsAvailable))
  78    return request<PredictionOutput>(`/experiments/${s.id}/predict`, {method: 'POST', body: data})
  79  },
```

Ipinapadala sa `/api/experiments/<id>/predict`.

➡ **Lilipat sa server (Python)** → Stop 154, [backend/app/api/routes.py:164](backend/app/api/routes.py#L164)

#### Stop 154 · `predict()`

[backend/app/api/routes.py:164](backend/app/api/routes.py#L164)

```python
 164  async def predict(sid: str, request: Request, file: UploadFile = File(...), revision: int | None = Form(None, ge=1),
 165                    transport_mode: Literal["unknown", "bus", "train"] = Form("unknown"), inputs_available: bool = Form(False)):
 166      content = await file.read(MAX_UPLOAD_BYTES + 1)
 167      await file.close()
 168      if len(content) > MAX_UPLOAD_BYTES: raise HTTPException(413, "The prediction dataset exceeds the 25 MB upload limit.")
 169      if not content: raise ValueError("Choose a nonempty prediction dataset.")
 170      from starlette.concurrency import run_in_threadpool
 171      return await run_in_threadpool(
 172          request.app.state.store.predict, sid, file.filename or "prediction.csv", content, revision, transport_mode, inputs_available)
 173
```

Tinatanggap ang file, tapos tinatawag ang `predict()` ng backend.

➡ **Papasok sa `ExperimentStore.predict()`** → Stop 155, [backend/app/services/experiments.py:432](backend/app/services/experiments.py#L432)

#### Stop 155 · `ExperimentStore.predict()`

[backend/app/services/experiments.py:432](backend/app/services/experiments.py#L432)

```python
 432  def predict(self, sid, name, content, revision=None, transport_mode="unknown", inputs_available=False):
 433      with self.lock:
 434          s = self.get(sid)
 435          if revision is not None:
 436              self.check(s, revision)
 437          if s["status"] != "complete" or s["result"] is None:
 438              raise HTTPException(409, "Complete both model fits before predicting new observations.")
 439          if getattr(s["result"].classifier, "method_version", 1) != CLASSIFICATION_VERSION:
 440              raise HTTPException(409, "Re-run the analysis to update the saved classification rules before predicting.")
 441          data = load_prediction_dataset_bytes(name, content, allow_actual=True)  # go to load_prediction_dataset_bytes() in step1_dataset_collection.py (Stop 156)
```

Chine-check na tapos ang training ng napiling model, tapos binubuksan ang file.

➡ **Papasok sa `load_prediction_dataset_bytes()`** → Stop 156, [src/step1_dataset_collection.py:275](src/step1_dataset_collection.py#L275)

#### Stop 156 · `load_prediction_dataset_bytes()`

[src/step1_dataset_collection.py:275](src/step1_dataset_collection.py#L275)

```python
 275  def load_prediction_dataset_bytes(name, content, allow_actual=False):
 276      """Rows to predict. With allow_actual, a file whose every row has a recorded wait keeps it for scoring only."""
 277      data = load_dataset_bytes(name, content, require_target=False)
 278      recorded = recorded_target_mask(data)
 279      if allow_actual and recorded.any():
 280          if not recorded.all():
 281              raise ValueError(f"Fill {TARGET} on every row to test the models, or leave the whole column blank to predict only.")
 282          values = pd.to_numeric(data[TARGET], errors="coerce")
 283          if values.isna().any() or (values < 0).any():
 284              raise ValueError(f"{TARGET} must be a number of minutes, zero or more, on every row.")
 285          data[TARGET] = values.astype(float)
 286          return data  # back to ExperimentStore.predict() in experiments.py, line 441
```

Parehong pagbasa at pag-check ng Stop 15 hanggang Stop 26, pero puwedeng walang Actual Waiting Time.

➡ **Papasok sa `ExperimentStore.predict()`** → Stop 157, [backend/app/services/experiments.py:442](backend/app/services/experiments.py#L442)

#### Stop 157 · `ExperimentStore.predict()`

[backend/app/services/experiments.py:442](backend/app/services/experiments.py#L442)

```python
 442  # Recorded waits never enter either model; they only score the predictions afterwards.
 443  actual = data.pop(TARGET) if TARGET in data else None
 444  mode = dataset_mode(data)
 445  if mode != "unknown" and transport_mode not in ("unknown", mode):
 446      raise ValueError("The selected transport mode does not match the uploaded rows.")
 447  mode = mode if mode != "unknown" else transport_mode
 448  trained_modes, _ = transport_labels(s["prepared"].original, s["prepared"].config)
 449  if mode not in ("bus", "train") or set(trained_modes) != {mode}:
 450      raise ValueError("Choose a compatible trained model for the uploaded Bus or Train dataset. Transport modes cannot be pooled.")
 451  if not inputs_available:
 452      raise ValueError("Confirm that Passenger Volume and Vehicle Frequency were available at prediction time, not counted in a future window.")
 453  if "Transport Mode" not in data:
 454      data["Transport Mode"] = mode.title()
 455  # STEP 2d, STEP 5 and STEP 7 with the saved models; see src/proposed_algorithm.py.
 456  predictions, classified = predict_new_observations(s["result"], data)  # go to predict_new_observations() in proposed_algorithm.py (Stop 158)
```

Kung may actual wait ang file, inaalis ito sa input (pang-score lang mamaya). Chine-check na tugma ang bus o train.

➡ **Papasok sa `predict_new_observations()`** → Stop 158, [src/proposed_algorithm.py:147](src/proposed_algorithm.py#L147)

### STEP 2d, 5 at 7 gamit ang naka-save na models

**Ruta:** 158 proposed_algorithm.py:147 → 159 proposed_algorithm.py:154 → 160 proposed_algorithm.py:161 → 161 experiments.py:457 → 162 experiments.py:335 → 163 PredictionPage.tsx:107

#### Stop 158 · Step 2d, 5b · `predict_new_observations()`

[src/proposed_algorithm.py:147](src/proposed_algorithm.py#L147)

```python
 147  def predict_new_observations(result, data):
 148      """Runs on the Test & Predict page: STEP 2d, STEP 5 and STEP 7 with the saved models. Nothing is trained here."""
 149      study = getattr(result, "study", None) or {}
 150      traditional, interaction_only = study.get("original_model"), study.get("interaction_model")
 151
 152      # STEP 5b. Models B and C. predict() first caps the inputs at the training bounds (STEP 2d).
 153      predictions = result.models.predict(data, strict_categories=True)  # go to step4_5_training_and_prediction.py
```

Kinukuha ang naka-save na Models A at D. Models B at C: parehong daan ng Stop 95 hanggang Stop 99. Dito, **ica-cap ang inputs gamit ang training bounds (Step 2d)**, at bawal ang station na hindi nakita sa training.

➡ **Tutuloy sa `predict_new_observations()`** → Stop 159, [src/proposed_algorithm.py:154](src/proposed_algorithm.py#L154)

#### Stop 159 · Step 5a · `predict_new_observations()`

[src/proposed_algorithm.py:154](src/proposed_algorithm.py#L154)

```python
 154  # STEP 5a. The Traditional MLR (Model A): inputs used as entered, no IQR.
 155  if traditional is not None:
 156      predictions.insert(0, TRADITIONAL_WAIT, traditional.predict(data)["Baseline Predicted Waiting Time"])
 157  # Solution 2 alone (Model D): interaction terms, also no IQR.
 158  if interaction_only is not None:
 159      predictions.insert(1, INTERACTION_WAIT, interaction_only.predict(data)["Enhanced Predicted Waiting Time"])
```

Model A at Model D: parehong `predict()`, pero walang capping.

➡ **Tutuloy sa `predict_new_observations()`** → Stop 160, [src/proposed_algorithm.py:161](src/proposed_algorithm.py#L161)

#### Stop 160 · Step 7 · `predict_new_observations()`

[src/proposed_algorithm.py:161](src/proposed_algorithm.py#L161)

```python
 161  # STEP 7. Station condition from the six predictors and the Enhanced prediction.
 162  classified = result.classifier.classify(data, predictions["Enhanced Predicted Waiting Time"])  # go to step7_station_classification.py
 163  return predictions, classified  # back to ExperimentStore.predict() in experiments.py, line 456
```

Station condition gamit ang Enhanced prediction: parehong daan ng Stop 122 hanggang Stop 130.

➡ **Babalik sa `predict()` ng backend, dala ang predictions at conditions** → Stop 161, [backend/app/services/experiments.py:457](backend/app/services/experiments.py#L457)

#### Stop 161 · `ExperimentStore.predict()`

[backend/app/services/experiments.py:457](backend/app/services/experiments.py#L457)

```python
 457  originals = data.copy()
 458  originals = originals.rename(columns={
 459      column: f"Source metadata: {column}"
 460      for column in originals.columns
 461      if column in predictions.columns or column in classified.columns
 462  })
 463  parts = [originals, predictions, classified]
 464  if actual is not None:
 465      parts.insert(1, actual.rename(TARGET).to_frame())
 466  output = pd.concat(parts, axis=1)
 467  station_summary, station_aggregation = aggregate_station_scores(
 468      output, s["prepared"].config.station_thresholds)
 469  sop_summary = self._prediction_sop_summary(s, data, predictions, classified)
 470  sop_summary["evaluation"] = None if actual is None else self._prediction_evaluation(s, data, predictions, actual)  # go to ExperimentStore._prediction_evaluation() in experiments.py (Stop 162)
 471  return {
```

Pinagsasama sa isang table. Station summary (parehong Stop 140). Kung may actual waits, kinukuha ang MSE at RMSE (`_prediction_evaluation`).

➡ **Papasok sa `ExperimentStore._prediction_evaluation()`** → Stop 162, [backend/app/services/experiments.py:335](backend/app/services/experiments.py#L335)

#### Stop 162 · `ExperimentStore._prediction_evaluation()`

[backend/app/services/experiments.py:335](backend/app/services/experiments.py#L335)

```python
 335  def _prediction_evaluation(s, data, predictions, actual):
 336      """Accuracy of every arm on the same new rows, when the file records their actual waits.
 337
 338      Rows used to fit the run are left out, so no model is scored on data it learned from.
 339      """
 340      fitted_ids = set(s["prepared"].training[ROW_ID].astype(str))
 341      ids = data[ROW_ID].astype(str) if ROW_ID in data else pd.Series("", index=data.index)
 342      keep = ~ids.isin(fitted_ids)
 343      result = {"rows": int(keep.sum()), "excluded_training_rows": int((~keep).sum()), "arms": {}, "tests": {}, "classification": {}}
 344      if keep.sum() < 2:
 345          return result  # back to ExperimentStore.predict() in experiments.py, line 470
 346      y = actual[keep]
 347      columns = {"A": TRADITIONAL_WAIT, "B": "Baseline Predicted Waiting Time",
 348                 "D": INTERACTION_WAIT, "C": "Enhanced Predicted Waiting Time"}
 349      columns = {arm: col for arm, col in columns.items() if col in predictions}
```

Hindi isinasama ang rows na ginamit sa training. MSE at RMSE ng bawat model gamit ang `metrics()` (Stop 104).

➡ **Babalik sa `predict()` ng backend, na nagpapadala ng results sa website** → Stop 163, [frontend/src/pages/PredictionPage.tsx:107](frontend/src/pages/PredictionPage.tsx#L107)

#### Stop 163 · `predict() sa Test & Predict page`

[frontend/src/pages/PredictionPage.tsx:107](frontend/src/pages/PredictionPage.tsx#L107)

```python
 107  if (request.current === current) setResult(value)
```

Ipinapakita sa website ang predictions ng apat na models at ang station condition. **Tapos ang Biyahe 3.**
