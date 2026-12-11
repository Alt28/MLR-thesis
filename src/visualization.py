"""Exportable Matplotlib figures; no invented observations or performance values."""
from pathlib import Path
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from .config import TARGET, LABELS, ROW_ID

# The stored "Baseline" columns are arm B: the additive model after the IQR control.
MODEL_NAMES = {"Baseline": "MLR + IQR", "Enhanced": "Enhanced MLR"}

BLUE = "#2563a6"
TEAL = "#0b877c"


def new_chart(title, xlabel="", ylabel=""):
    figure = Figure(figsize=(8, 5), layout="constrained")
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    axis.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", alpha=.18)
    axis.set_axisbelow(True)
    return figure, axis


def iter_figures(result, dark=False):
    """Yield (name, figure) one at a time so only one rendered figure is held in memory."""
    for name, figure in _build_figures(result, dark):
        if dark: _darken(figure)
        yield name, figure


def create_figures(result, dark=False):
    return dict(iter_figures(result, dark))


def _build_figures(result, dark):
    p = result.predictions
    blue, teal = ("#8dacf0", "#72d9b7") if dark else (BLUE, TEAL)
    for prefix, color in [("Baseline", blue), ("Enhanced", teal)]:
        figure, ax = new_chart(f"Actual vs {MODEL_NAMES[prefix]} predicted wait", "Actual waiting time (minutes)", "Raw predicted waiting time (minutes)")
        y = p[f"{prefix} Predicted Waiting Time"]
        ax.scatter(p[TARGET], y, color=color, alpha=.7, s=27)
        lo, hi = min(p[TARGET].min(), y.min()), max(p[TARGET].max(), y.max())
        if lo == hi: hi = lo + 1
        ax.plot([lo, hi], [lo, hi], color="#777777", linestyle="--", label="Perfect agreement")
        ax.legend(frameon=False)
        yield f"actual_vs_{prefix.lower()}", figure
    for prefix, color in [("Baseline", blue), ("Enhanced", teal)]:
        figure, ax = new_chart(f"Residuals vs {MODEL_NAMES[prefix]} predicted wait", "Raw predicted waiting time (minutes)", "Residual: actual − predicted (minutes)")
        ax.scatter(p[f"{prefix} Predicted Waiting Time"], p[f"{prefix} Error (actual - predicted)"], color=color, alpha=.7, s=27)
        ax.axhline(0, color="#777777", linestyle="--", label="Zero residual")
        ax.legend(frameon=False)
        yield f"residuals_{prefix.lower()}", figure
    for metric, unit in [("MSE", "minutes squared"), ("RMSE", "minutes")]:
        figure, ax = new_chart(f"Held-out {metric} comparison", ylabel=f"{metric} ({unit})")
        study = getattr(result, "study", {}) or {}
        if study:  # Traditional (A), Solution 1 alone (B), Solution 2 alone (D), both solutions (C)
            labels = {"A": "Traditional MLR", "B": "MLR + IQR", "D": "MLR + Interaction\nTerms", "C": "Enhanced MLR"}
            shades = {"A": "#9aa5b1" if dark else "#7b8794", "B": blue, "D": "#a58bd6" if dark else "#7a5bb5", "C": teal}
            scores = study["metrics"].set_index("Arm")[metric]
            arms = [arm for arm in labels if arm in scores]
            names, values, colors = [labels[arm] for arm in arms], scores.loc[arms], [shades[arm] for arm in arms]
        else:
            names, values, colors = ["MLR + IQR", "Enhanced MLR"], result.metrics[metric], [blue, teal]
        bars = ax.bar(names, values, color=colors, width=.55)
        ax.bar_label(bars, fmt="%.4g", padding=4)
        ax.margins(y=.18)
        yield metric.lower(), figure
    figure, ax = new_chart("Station classifications on held-out observations", ylabel="Observation count")
    categories = [*LABELS, "Pending configuration"]
    counts = p["Overall Station Classification"].value_counts().reindex(categories, fill_value=0)
    bars = ax.bar([x.replace(" ", "\n", 1) for x in categories], counts, color=[teal, "#d6b353", "#d48947", "#bd5555", "#9da5b0"])
    ax.bar_label(bars, padding=3)
    ax.margins(y=.15)
    yield "station_classifications", figure
    validation = getattr(result, "validation", {}) or {}
    folds = validation.get("cv_folds")
    if folds is not None and len(folds):
        figure, ax = new_chart(f"Cross-validation MSE across {len(folds)} folds (IQR-controlled training data)", ylabel="Validation MSE (minutes squared)")
        boxes = ax.boxplot([folds["Baseline MSE"], folds["Enhanced MSE"]], patch_artist=True, widths=.5)
        ax.set_xticks([1, 2], ["MLR + IQR (no interactions)", "Enhanced MLR"])
        for box, color in zip(boxes["boxes"], [blue, teal]):
            box.set(facecolor=color, alpha=.55)
        yield "cv_mse", figure
    confusion = validation.get("classification_confusion")
    if confusion is not None and len(confusion):
        figure = Figure(figsize=(8, 6), layout="constrained")
        FigureCanvasAgg(figure)
        ax = figure.subplots()
        values = confusion.drop(columns=confusion.columns[0]).to_numpy()
        names = [*LABELS, "Pending configuration"]
        ax.imshow(values, cmap="Blues")
        ax.set_xticks(range(len(names)), [n.replace(" ", "\n", 1) for n in names], fontsize=8)
        ax.set_yticks(range(len(names)), names, fontsize=8)
        ax.set(title="Station condition: actual-wait label vs predicted-wait label",
               xlabel="Label using Enhanced MLR predicted wait", ylabel="Label using actual wait")
        peak = values.max() if values.size else 0
        for (row, col), count in np.ndenumerate(values):
            ax.text(col, row, str(count), ha="center", va="center", gid="cell-count",
                    color="white" if peak and count > peak / 2 else "#1f2933")
        yield "classification_agreement", figure
    figure, ax = new_chart("IQR screening of original training observations", ylabel="Unique observation count")
    flagged = result.prepared.flags[ROW_ID].nunique()
    bars = ax.bar(["Not flagged", "Flagged for review"], [len(result.prepared.training) - flagged, flagged], color=[teal, "#c18446"])
    ax.bar_label(bars, padding=3)
    ax.margins(y=.15)
    yield "iqr_screening", figure
    x = result.models.features.transform(result.training, enhanced=True)
    coefficient_rows = result.models.coefficients()
    interaction_rows = coefficient_rows[(coefficient_rows.Model == "Enhanced MLR") & coefficient_rows.Type.isin(["pairwise", "higher-order"])
                                        & ~coefficient_rows["Added for Hierarchy"].astype(bool)]
    for number, (_, row) in enumerate(interaction_rows.iterrows(), 1):
        figure, ax = new_chart(f"Interaction term {number}: fitted contribution", "Observed training interaction product", "Term contribution to wait (minutes)")
        ax.scatter(x[row.Term], x[row.Term] * row.Coefficient, color=teal, s=24, alpha=.65)
        figure.text(.5, .015, row.Term + "\nOne fitted term only; not a causal effect or total predicted wait.", ha="center", fontsize=8, wrap=True)
        figure.get_layout_engine().set(rect=(0, .1, 1, .9))
        yield f"interaction_{number:02d}", figure


def _darken(figure):
    from matplotlib.text import Text
    figure.set_facecolor("#161d26")
    for ax in figure.axes:
        ax.set_facecolor("#161d26")
        ax.tick_params(colors="#a1b0bf")
        for spine in ax.spines.values(): spine.set_color("#526174")
        ax.grid(axis="y", color="#91a4b8", alpha=.15)
    for text in figure.findobj(match=Text):
        if text.get_gid() != "cell-count": text.set_color("#dce6f0")


def save_figures(result, directory, dark=False):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    names = []
    for name, figure in iter_figures(result, dark=dark):
        path = directory / f"{name}.png"
        figure.savefig(path, dpi=180)
        names.append(path.name)
        figure.clear()
        del figure  # release the rendered canvas before building the next figure
    return names
