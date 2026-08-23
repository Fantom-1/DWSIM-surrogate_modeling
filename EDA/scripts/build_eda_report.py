"""Execute the EDA notebooks and build a reusable Markdown report."""

from __future__ import annotations

import html
import json
import re
import unicodedata
from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor


PROJECT_ROOT = Path(__file__).resolve().parents[2]
EDA_ROOT = PROJECT_ROOT / "EDA"
NOTEBOOK_ROOT = EDA_ROOT / "notebooks"
FIGURE_ROOT = EDA_ROOT / "figures"
REPORT_PATH = EDA_ROOT / "EDA_REPORT.md"
ML_ARTIFACT_DIR = PROJECT_ROOT / "data" / "clean" / "ml_ready"
ML_ARTIFACT_MANIFEST = ML_ARTIFACT_DIR / "ml_artifact_manifest.json"

SECTION_INTERPRETATIONS = {
    "imports and dataset path": "Crux: This establishes the analysis population and confirms that the raw development results and DOE manifest are aligned before any conclusions are drawn.",
    "load the raw development dataset": "Crux: The raw table is the source of truth here. No scaling, filtering, or feature engineering should happen until the row count and schema are understood.",
    "first structural inspection": "Crux: Shape, column names, and sample rows reveal whether the dataset is structurally usable and whether values are stored under the expected roles.",
    "group the columns by role": "Crux: Separating requested inputs, actual simulator conditions, targets, and QC fields prevents leakage and makes later feature selection defensible.",
    "missing-value audit": "Crux: Missing values can invalidate correlations, models, and physical checks. A clean result means downstream statistics are not silently based on different row subsets.",
    "duplicate and identifier audit": "Crux: Duplicate DOE points or unstable identifiers can overweight individual simulations and make train/test results look better than they really are.",
    "dwsim convergence and execution qc": "Crux: Only converged, correctly extracted simulations should support surrogate training. Failure counts and execution exceptions are data-quality gates, not ordinary features.",
    "requested input vs actual dwsim condition": "Crux: Small requested-versus-actual differences indicate faithful input application; large differences would mean the model is learning simulator behavior at conditions different from the DOE design.",
    "composition closure": "Crux: Component fractions should close to the expected total. Closure failures point to extraction or flowsheet-state problems rather than unusual process behavior.",
    "material balance": "Crux: A tight balance-error distribution supports physical credibility. The tails matter because a small number of bad runs can distort target relationships and outlier decisions.",
    "structural configuration audit": "Crux: The discrete column configurations must remain coupled and valid. This audit verifies that stage counts and feed stages represent real flowsheet regimes.",
    "basic target statistics": "Crux: Range, spread, skewness, and missingness determine whether targets need transformation, robust metrics, or special handling before modeling.",
    "univariate input statistics": "Crux: These statistics summarize scale and spread, but they do not prove multidimensional coverage. They are a first check for truncation, skew, or unexpected constants.",
    "input distributions": "Crux: Broad, non-degenerate histograms support one-dimensional coverage. Clustering or empty regions are warning signs, while a flat histogram alone is not proof of a good DOE.",
    "boundary coverage": "Crux: Observed limits close to intended limits show that the DOE reaches its design envelope. Large gaps at either boundary reduce confidence near operating constraints.",
    "pairwise input relationships": "Crux: Low Pearson and Spearman magnitudes indicate that continuous inputs were not accidentally coupled. Strong values would make individual effects harder to identify.",
    "pairwise scatter matrix": "Crux: The visual test is for holes, clusters, curves, and boundary concentrations that correlation coefficients can miss.",
    "configuration counts": "Crux: Similar counts across configurations reduce structural imbalance and ensure that no single flowsheet regime dominates the surrogate dataset.",
    "configuration-conditioned pairwise coverage": "Crux: Aggregate coverage can hide a weak regime. Each configuration should retain broad continuous-input coverage so the model does not extrapolate inside one structure.",
    "target descriptive statistics": "Crux: Target scale and tail behavior determine whether separate preprocessing or robust validation is needed for purity and energy-duty outputs.",
    "target distributions": "Crux: These plots expose skew, multimodality, clipping, or suspicious spikes that summary statistics can hide.",
    "target boxplots": "Crux: Boxplot flags are screening signals, not deletion rules. A physical extreme must be checked against convergence and balances before it is treated as an error.",
    "target-target relationships": "Crux: Strong target coupling may justify multi-output modeling, while weak coupling supports independent target models.",
    "pearson input-target dependence": "Crux: Pearson highlights linear effects. A large magnitude is useful screening evidence, but it does not establish causality or capture nonlinear monotonic effects.",
    "spearman input-target dependence": "Crux: Spearman reveals monotonic relationships that are not linear. Comparing it with Pearson helps distinguish curvature from noise.",
    "mutual information": "Crux: Mutual information screens for nonlinear dependence missed by correlations. It is useful for prioritization, not a substitute for cross-validated feature selection.",
    "relationship plots for each input-target pair": "Crux: Each scatter plot shows the actual response geometry, including saturation, heteroscedasticity, clusters, and physically implausible points.",
    "configuration-conditioned target distributions": "Crux: Differences between configuration distributions show whether structure changes the target baseline and therefore must be represented explicitly in the model.",
    "focused interaction analysis": "Crux: Color-conditioned plots test whether one operating variable changes the effect of another. This is the visual evidence for interaction terms or richer models.",
    "physical bounds": "Crux: Bound checks distinguish physically impossible values from merely unusual values and provide the first filter for simulation credibility.",
    "actual-vs-requested reflux audit": "Crux: Reflux tracking is especially important because it directly affects separation and duty. A mismatch can create an apparent model relationship that is really an automation defect.",
    "statistical outlier screening": "Crux: Statistical flags identify candidates for review. They should be cross-checked with physical constraints, convergence, and configuration before any row is removed.",
    "inspect flagged rows": "Crux: Row-level inspection is where statistical suspicion becomes an engineering decision: retain valid extremes, quarantine bad simulations, and document the reason.",
    "configuration-wise physical behavior": "Crux: Consistent physical behavior within each configuration supports using the configuration as a structural feature rather than treating it as an arbitrary label.",
    "physics-reference comparison": "Crux: Reference-case comparisons provide an engineering sanity check on automated results and help separate model-data issues from expected process variation.",
    "define the baseline feature set": "Crux: The baseline should contain only variables available at prediction time and directly tied to the approved DOE inputs.",
    "structural representations": "Crux: Comparing numerical stage count, categorical configuration, and their combination tests whether structure is better treated as ordered, nominal, or both.",
    "candidate derived features": "Crux: Derived features are useful only when they add information without duplicating inputs or leaking simulator outcomes into training.",
    "candidate extra dwsim-state features": "Crux: Extra simulator-state variables may improve accuracy, but they must be available in the intended deployment workflow and must not encode the target after the fact.",
    "explicit leakage audit": "Crux: This is a deployment constraint. Any feature unavailable before the simulation runs belongs to analysis or diagnostics, not to the predictive input matrix.",
    "current baseline ml-ready matrix": "Crux: The final matrix defines the reproducible starting point for modeling. Its row alignment with targets is as important as its column selection.",
    "final pre-training checklist": "Crux: Training should begin only after schema, alignment, leakage, missingness, and physical-QC decisions are explicit and reproducible.",
}


def slug(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", normalized.lower()).strip("_") or "figure"


def section_title(markdown: str) -> str:
    headings = re.findall(r"^#{1,6}\s+(.+?)\s*$", markdown, flags=re.MULTILINE)
    return headings[-1] if headings else "analysis"


def interpretation_for(section: str) -> str:
    normalized = section.strip().lower()
    if normalized in SECTION_INTERPRETATIONS:
        return SECTION_INTERPRETATIONS[normalized]
    for key, interpretation in SECTION_INTERPRETATIONS.items():
        if key in normalized or normalized in key:
            return interpretation
    return "Crux: Read the result against the question stated in this section and record whether it supports the DOE, physical-QC, or ML-readiness decision being made."


def output_markdown(output: dict) -> str:
    output_type = output.get("output_type")
    if output_type == "stream":
        text = "".join(output.get("text", [])).strip()
        return f"\n```text\n{text}\n```\n" if text else ""

    data = output.get("data", {})
    if "text/html" in data:
        html_table = "".join(data["text/html"])
        if "<table" in html_table:
            return f"\n{html_table}\n"

    if "text/plain" in data:
        text = "".join(data["text/plain"]).strip()
        if text and text not in {"<Figure size ...>", "<Figure>"}:
            return f"\n```text\n{text}\n```\n"
    return ""


def ml_artifact_summary() -> list[str]:
    """Return a reproducible inventory of the finalized ML-ready artifacts."""
    if not ML_ARTIFACT_MANIFEST.is_file():
        return [
            "## ML-Ready Artifact Inventory",
            "",
            f"The artifact manifest was not found at `{ML_ARTIFACT_MANIFEST.relative_to(PROJECT_ROOT).as_posix()}`.",
            "",
        ]

    manifest = json.loads(ML_ARTIFACT_MANIFEST.read_text(encoding="utf-8"))
    source_path = PROJECT_ROOT / Path(manifest["source_dataset"])
    artifact_names = [
        ("Clean development table", "clean_artifact"),
        ("Baseline feature matrix", "baseline_artifact"),
        ("Engineered feature matrix", "engineered_artifact"),
        ("Target matrix", "target_artifact"),
    ]
    lines = [
        "## ML-Ready Artifact Inventory",
        "",
        "The EDA decisions are materialized in the following versioned development artifacts. Paths are relative to the project root.",
        "",
        f"- Source dataset: `{source_path.relative_to(PROJECT_ROOT).as_posix()}` ({manifest['rows']} rows)",
    ]
    for label, manifest_key in artifact_names:
        artifact_path = ML_ARTIFACT_DIR / manifest[manifest_key]
        relative_path = artifact_path.relative_to(PROJECT_ROOT).as_posix()
        shape = "missing"
        if artifact_path.is_file():
            import pandas as pd

            frame = pd.read_csv(artifact_path, nrows=0)
            row_count = sum(1 for _ in artifact_path.open(encoding="utf-8")) - 1
            shape = f"{row_count} rows x {len(frame.columns)} columns"
        lines.append(f"- {label}: `{relative_path}` ({shape})")

    lines.extend([
        "",
        "### Baseline features",
        "",
        *[f"- `{feature}`" for feature in manifest["baseline_features"]],
        "",
        "### Engineered features",
        "",
        *[f"- `{feature}`" for feature in manifest["engineered_features"]],
        "",
        "### Targets",
        "",
        *[f"- `{target}`" for target in manifest["targets"]],
        "",
        "### Integrity checks",
        "",
        *[f"- `{name}`: `{value}`" for name, value in manifest["integrity_checks"].items()],
        "",
        f"Generated UTC: `{manifest['generated_utc']}`. Independent validation data used: `{manifest['validation_dataset_used']}`.",
        "",
    ])
    return lines


def helper_source(figure_dir: Path) -> str:
    return f"""
from pathlib import Path as _FigurePath
import re as _FigureRe
import unicodedata as _FigureUnicode

_EDA_FIGURE_DIR = _FigurePath(r"{figure_dir}")
_EDA_FIGURE_DIR.mkdir(parents=True, exist_ok=True)
_EDA_SAVED_FIGURES = set()

def _eda_slug(value):
    value = _FigureUnicode.normalize("NFKD", str(value)).encode("ascii", "ignore").decode()
    return _FigureRe.sub(r"[^a-zA-Z0-9]+", "_", value).strip("_").lower() or "figure"

def save_and_show(section, cell_number):
    for figure_number in list(plt.get_fignums()):
        figure = plt.figure(figure_number)
        if id(figure) in _EDA_SAVED_FIGURES:
            continue
        title = ""
        if figure._suptitle is not None:
            title = figure._suptitle.get_text()
        if not title:
            for axis in figure.axes:
                if axis.get_title():
                    title = axis.get_title()
                    break
        filename = "{{notebook_slug}}_" + _eda_slug(section) + f"_cell{{cell_number:02d}}_" + _eda_slug(title or section) + ".png"
        destination = _EDA_FIGURE_DIR / filename
        suffix = 2
        while destination.exists():
            destination = destination.with_name(destination.stem + f"_{{suffix}}" + destination.suffix)
            suffix += 1
        figure.savefig(destination, dpi=180, bbox_inches="tight")
        _EDA_SAVED_FIGURES.add(id(figure))
""".replace("{notebook_slug}", "__NOTEBOOK_SLUG__")


def execute_notebook(notebook_path: Path) -> tuple[dict, list[Path]]:
    notebook = nbformat.read(notebook_path, as_version=4)
    notebook_slug = slug(notebook_path.stem)
    helper = helper_source(FIGURE_ROOT).replace("__NOTEBOOK_SLUG__", notebook_slug)
    transformed_cells = [nbformat.v4.new_code_cell(helper)]

    current_section = "analysis"
    for cell_number, cell in enumerate(notebook.cells, start=1):
        if cell.cell_type == "markdown":
            current_section = section_title("".join(cell.source))
            transformed_cells.append(cell)
            continue
        if cell.cell_type == "code":
            source = "".join(cell.source)
            source = source.replace('"Input_configuration_id"', '"input_configuration_id"')
            source = source.replace(
                "plt.show()",
                f"save_and_show({current_section!r}, {cell_number})\nplt.show()",
            )
            transformed_cell = nbformat.v4.new_code_cell(source)
            transformed_cell.metadata["source_cell_number"] = cell_number
            transformed_cells.append(transformed_cell)
        else:
            transformed_cells.append(cell)

    executable = nbformat.v4.new_notebook(
        cells=transformed_cells,
        metadata=notebook.metadata,
        nbformat=notebook.nbformat,
        nbformat_minor=notebook.nbformat_minor,
    )
    processor = ExecutePreprocessor(timeout=900, kernel_name="python3")
    processor.preprocess(executable, {"metadata": {"path": str(notebook_path.parent)}})
    figures = sorted(FIGURE_ROOT.glob(f"{notebook_slug}_*.png"))
    return executable, figures


def build_report() -> None:
    FIGURE_ROOT.mkdir(parents=True, exist_ok=True)
    for old_figure in FIGURE_ROOT.glob("*.png"):
        old_figure.unlink()

    report_parts = [
        "# DWSIM Surrogate Modeling — Exploratory Data Analysis Report",
        "",
        "> Generated from the EDA notebooks in `EDA/notebooks/`. Figures are saved as standalone PNG files for reuse in presentations and future analysis.",
        "",
        "## Contents",
        "",
        "1. Data Loading and Audit",
        "2. Input Space and DOE EDA",
        "3. Output and Relationship EDA",
        "4. Physics, Outliers and EDA Decisions",
        "5. Feature Engineering and ML Readiness",
        "",
    ]
    report_parts.extend(ml_artifact_summary())

    total_figures = 0
    for notebook_path in sorted(NOTEBOOK_ROOT.glob("*.ipynb")):
        executable, figures = execute_notebook(notebook_path)
        total_figures += len(figures)
        notebook_slug = slug(notebook_path.stem)
        figures_by_cell = {}
        for figure in figures:
            match = re.search(r"_cell(\d+)_", figure.name)
            if match:
                figures_by_cell.setdefault(int(match.group(1)), []).append(figure)
        report_parts.extend([f"## {notebook_path.stem.replace('_', ' ')}", ""])

        current_section = "analysis"
        interpreted_sections = set()
        for cell in executable["cells"]:
            if cell.cell_type == "markdown":
                text = "".join(cell.source).strip()
                if text and not text.startswith("# DWSIM Surrogate Modeling"):
                    report_parts.extend([text, ""])
                    current_section = section_title(text)
            elif cell.cell_type == "code":
                evidence_added = False
                for output in cell.get("outputs", []):
                    rendered = output_markdown(output)
                    if rendered:
                        report_parts.extend([rendered, ""])
                        evidence_added = True

                source_cell_number = cell.metadata.get("source_cell_number")
                cell_figures = figures_by_cell.get(source_cell_number, [])
                for figure in cell_figures:
                    alt_text = html.escape(figure.stem.replace("_", " ").title())
                    report_parts.extend([
                        f"#### Figure: {alt_text}",
                        "",
                        f"![{alt_text}](figures/{figure.name})",
                        "",
                    ])
                    evidence_added = True

                if evidence_added and current_section not in interpreted_sections:
                    report_parts.extend([
                        "**Crux of this analysis:**",
                        "",
                        interpretation_for(current_section),
                        "",
                    ])
                    interpreted_sections.add(current_section)

    report_parts.extend([
        "## Figure Inventory",
        "",
        f"The report build produced **{total_figures} standalone figures** in `EDA/figures/`. Each figure is placed beside the table or analysis step that produced it above. Filenames include the source notebook, analysis section, cell number, and plot title where available.",
        "",
        "## Reproduction",
        "",
        "```powershell",
        "python EDA/scripts/build_eda_report.py",
        "```",
        "",
    ])
    REPORT_PATH.write_text("\n".join(report_parts), encoding="utf-8")
    print(f"Wrote {REPORT_PATH}")
    print(f"Saved {total_figures} figures to {FIGURE_ROOT}")


if __name__ == "__main__":
    build_report()