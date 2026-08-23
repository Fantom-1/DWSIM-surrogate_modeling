"""
Deterministic DWSIM execution runner.

One DOE row -> one fresh DWSIM flowsheet -> one calculation -> one result.

Structural configurations are represented by saved DWSIM templates.
The runner never changes the number of stages or feed stage at runtime.

The runner:
- uses repository-relative project paths;
- obtains DWSIM installation from DWSIM_DIR;
- uses CLR reflection for DWSIM simulation-object methods/properties;
- explicitly marshals System.Double, System.Int32 and System.Double[];
- never modifies or saves the source flowsheet;
- keeps the study feed fixed at 100 kmol/h;
- verifies reflux realization after every calculation.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path


# ============================================================================
# PROJECT PATHS
# ============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]


# ============================================================================
# PROJECT CONFIGURATION
# ============================================================================

from config.design_config import (
    CONTINUOUS_RANGES,
    STAGE_CONFIGURATIONS,
)


CONFIGURATION_FLOWSHEETS = {
    configuration_id: (
        PROJECT_ROOT
        / "dwsim"
        / f"BT_Distillation_{configuration_id}_Converged.dwxmz"
    )
    for configuration_id in STAGE_CONFIGURATIONS
}


# ============================================================================
# DWSIM INSTALLATION
# ============================================================================

DWSIM_DIR = os.environ.get("DWSIM_DIR")

if not DWSIM_DIR:
    raise RuntimeError(
        "DWSIM_DIR is not set.\n"
        "Set DWSIM_DIR to the local DWSIM installation directory."
    )

DWSIM_DIR = Path(
    DWSIM_DIR
).expanduser().resolve()

if not DWSIM_DIR.is_dir():
    raise RuntimeError(
        f"DWSIM_DIR does not exist:\n{DWSIM_DIR}"
    )

THERMOCS_DIR = DWSIM_DIR / "ThermoCS"

if not THERMOCS_DIR.is_dir():
    raise RuntimeError(
        f"ThermoCS directory does not exist:\n{THERMOCS_DIR}"
    )

for directory in (
    DWSIM_DIR,
    THERMOCS_DIR,
):
    directory = str(directory)

    if directory not in os.environ.get("PATH", ""):
        os.environ["PATH"] = (
            directory
            + os.pathsep
            + os.environ.get("PATH", "")
        )

    if directory not in sys.path:
        sys.path.insert(0, directory)


# ============================================================================
# PYTHONNET / CLR
# ============================================================================

try:
    import clr
except ImportError as exc:
    raise RuntimeError(
        "pythonnet is required. Install with:\n"
        "python -m pip install pythonnet"
    ) from exc


from System import (
    Array,
    Boolean,
    Double,
    Int32,
    Object,
    String,
)


clr.AddReference("DWSIM.Automation")

from DWSIM.Automation import Automation3


# ============================================================================
# STUDY CONSTANTS
# ============================================================================

TAGS = {
    "feed": "Feed",
    "column": "Column",
    "distillate": "3",
    "bottoms": "4",
}

FEED_FLOW_KMOL_H = 100.0

KELVIN_OFFSET = 273.15
PA_PER_BAR = 100000.0

KMOL_H_TO_MOL_S = 1000.0 / 3600.0

BENZENE_INDEX = 0
TOLUENE_INDEX = 1

REFLUX_TOLERANCE = 1e-8


# ============================================================================
# CLR MARSHALLING
# ============================================================================

def clr_double(value):
    return Double(float(value))


def clr_int(value):
    return Int32(int(value))


def clr_double_array(values):
    return Array[Double](
        [float(v) for v in values]
    )


def marshal_clr_argument(value):
    if value is None:
        return None

    if isinstance(value, str):
        return String(value)

    if isinstance(value, bool):
        return Boolean(value)

    if isinstance(value, int):
        return Int32(value)

    if isinstance(value, float):
        return Double(value)

    if hasattr(value, "GetType"):
        return value

    return value


# ============================================================================
# REFLECTION HELPERS
# ============================================================================

def _runtime_type(obj):
    return obj.GetType()


def _find_method(obj, name, argument_count):
    runtime_type = _runtime_type(obj)

    matches = [
        method
        for method in runtime_type.GetMethods()
        if method.Name == name
        and len(method.GetParameters()) == argument_count
    ]

    if not matches:
        raise RuntimeError(
            f"No CLR method '{name}' with "
            f"{argument_count} argument(s) found on "
            f"{runtime_type.FullName}"
        )

    if len(matches) > 1:
        return matches

    return matches[0]


def invoke_method(obj, name, *args):
    args = tuple(
        marshal_clr_argument(arg)
        for arg in args
    )

    methods = _find_method(
        obj,
        name,
        len(args),
    )

    if not isinstance(methods, list):
        methods = [methods]

    runtime_type = _runtime_type(obj)

    for method in methods:

        parameters = method.GetParameters()

        compatible = True

        for parameter, argument in zip(
            parameters,
            args,
        ):

            expected = parameter.ParameterType

            if argument is None:
                continue

            actual = argument.GetType()

            if not expected.IsAssignableFrom(actual):

                if expected != actual:
                    compatible = False
                    break

        if compatible:
            try:
                return method.Invoke(
                    obj,
                    Array[Object](
                        list(args)
                    ),
                )

            except Exception as exc:
                raise RuntimeError(
                    f"Failed invoking '{name}' on "
                    f"{runtime_type.FullName}:\n"
                    f"{exc}"
                ) from exc

    signatures = []

    for method in methods:
        params = method.GetParameters()

        signatures.append(
            "("
            + ", ".join(
                str(p.ParameterType.FullName)
                for p in params
            )
            + ")"
        )

    raise TypeError(
        f"No compatible overload of '{name}' "
        f"on {runtime_type.FullName}.\n"
        f"Available overloads: "
        + " | ".join(signatures)
    )


def get_property(obj, name):
    runtime_type = _runtime_type(obj)

    prop = runtime_type.GetProperty(name)

    if prop is None:
        raise RuntimeError(
            f"Property '{name}' not found on "
            f"{runtime_type.FullName}"
        )

    if not prop.CanRead:
        raise RuntimeError(
            f"Property '{name}' is not readable on "
            f"{runtime_type.FullName}"
        )

    return prop.GetValue(
        obj,
        None,
    )


def set_property(obj, name, value):
    runtime_type = _runtime_type(obj)

    prop = runtime_type.GetProperty(name)

    if prop is None:
        raise RuntimeError(
            f"Property '{name}' not found on "
            f"{runtime_type.FullName}"
        )

    if not prop.CanWrite:
        raise RuntimeError(
            f"Property '{name}' is not writable on "
            f"{runtime_type.FullName}"
        )

    expected = prop.PropertyType

    if not hasattr(value, "GetType"):
        value = marshal_clr_argument(value)

    actual = value.GetType()

    if expected != actual:

        if expected == Double:
            value = clr_double(value)

        elif expected == Int32:
            value = clr_int(value)

        else:
            raise TypeError(
                f"Property '{name}' expects "
                f"{expected.FullName}, received "
                f"{actual.FullName}"
            )

    prop.SetValue(
        obj,
        value,
        None,
    )


# ============================================================================
# OBJECT ACCESS
# ============================================================================

def get_object(flowsheet, tag):
    obj = flowsheet.GetFlowsheetSimulationObject(tag)

    if obj is None:
        raise RuntimeError(
            f"DWSIM object not found: {tag}"
        )

    return obj


# ============================================================================
# INPUT VALIDATION
# ============================================================================

def validate_input_row(row):
    required = [
        "run_id",
        "feed_temperature_C",
        "feed_pressure_bar",
        "feed_benzene_fraction",
        "reflux_ratio",
        "bottoms_rate_kmol_h",
        "configuration_id",
        "num_stages",
        "feed_stage",
    ]

    missing = [
        field
        for field in required
        if field not in row
    ]

    if missing:
        raise ValueError(
            "DOE row missing fields: "
            + ", ".join(missing)
        )

    configuration_id = str(
        row["configuration_id"]
    )

    if configuration_id not in STAGE_CONFIGURATIONS:
        raise ValueError(
            f"Unknown configuration: {configuration_id}"
        )

    expected = STAGE_CONFIGURATIONS[
        configuration_id
    ]

    expected_n = int(
        expected["num_stages"]
    )

    expected_nf = int(
        expected["feed_stage"]
    )

    n = int(row["num_stages"])
    nf = int(row["feed_stage"])

    if n != expected_n:
        raise ValueError(
            f"{configuration_id}: "
            f"N={n}, expected {expected_n}"
        )

    if nf != expected_nf:
        raise ValueError(
            f"{configuration_id}: "
            f"NF={nf}, expected {expected_nf}"
        )

    if nf * 2 != n:
        raise ValueError(
            f"{configuration_id}: "
            f"feed stage {nf} is not N/2 for N={n}"
        )

    for name, (
        xmin,
        xmax,
        _unit,
    ) in CONTINUOUS_RANGES.items():

        if name not in row:
            raise ValueError(
                f"DOE row missing field: {name}"
            )

        value = float(row[name])

        if not xmin <= value <= xmax:
            raise ValueError(
                f"{name}={value} outside "
                f"[{xmin},{xmax}]"
            )


# ============================================================================
# INPUT APPLICATION
# ============================================================================

def set_inputs(flowsheet, row):

    validate_input_row(row)

    feed = get_object(
        flowsheet,
        TAGS["feed"],
    )

    column = get_object(
        flowsheet,
        TAGS["column"],
    )

    # ------------------------------------------------------------------------
    # Feed temperature
    # ------------------------------------------------------------------------

    temperature_K = (
        float(row["feed_temperature_C"])
        + KELVIN_OFFSET
    )

    invoke_method(
        feed,
        "SetTemperature",
        clr_double(temperature_K),
    )

    # ------------------------------------------------------------------------
    # Feed pressure
    # ------------------------------------------------------------------------

    pressure_Pa = (
        float(row["feed_pressure_bar"])
        * PA_PER_BAR
    )

    invoke_method(
        feed,
        "SetPressure",
        clr_double(pressure_Pa),
    )

    # ------------------------------------------------------------------------
    # Fixed feed flow
    # ------------------------------------------------------------------------

    feed_mol_s = (
        FEED_FLOW_KMOL_H
        * KMOL_H_TO_MOL_S
    )

    invoke_method(
        feed,
        "SetMolarFlow",
        clr_double(feed_mol_s),
    )

    # ------------------------------------------------------------------------
    # Binary feed composition
    # ------------------------------------------------------------------------

    z_benzene = float(
        row["feed_benzene_fraction"]
    )

    z_toluene = 1.0 - z_benzene

    invoke_method(
        feed,
        "SetOverallMolarComposition",
        clr_double_array(
            [
                z_benzene,
                z_toluene,
            ]
        ),
    )

    # ------------------------------------------------------------------------
    # Structural configuration
    # ------------------------------------------------------------------------

    configuration_id = str(
        row["configuration_id"]
    )

    expected_num_stages = int(
        row["num_stages"]
    )

    expected_feed_stage = int(
        row["feed_stage"]
    )

    actual_num_stages = int(
        get_property(
            column,
            "NumberOfStages",
        )
    )

    if actual_num_stages != expected_num_stages:
        raise RuntimeError(
            f"Configuration {configuration_id} requires "
            f"{expected_num_stages} stages, but the loaded "
            f"flowsheet contains {actual_num_stages}."
        )

    actual_feed_stage = int(
        invoke_method(
            column,
            "GetStreamFeedStageIndex",
            feed,
        )
    )

    if actual_feed_stage != expected_feed_stage:
        raise RuntimeError(
            f"Configuration {configuration_id} requires feed "
            f"stage {expected_feed_stage}, but the loaded "
            f"flowsheet has feed stage {actual_feed_stage}."
        )

    # ------------------------------------------------------------------------
    # Reflux specification
    # ------------------------------------------------------------------------

    specs = get_property(
        column,
        "Specs",
    )

    reflux_spec = specs["C"]

    requested_reflux = float(
        row["reflux_ratio"]
    )

    set_property(
        reflux_spec,
        "SpecValue",
        clr_double(requested_reflux),
    )

    # ------------------------------------------------------------------------
    # Bottoms specification
    # ------------------------------------------------------------------------

    reboiler_spec = specs["R"]

    set_property(
        reboiler_spec,
        "SpecValue",
        clr_double(
            float(row["bottoms_rate_kmol_h"])
        ),
    )


# ============================================================================
# OUTPUT EXTRACTION
# ============================================================================

def _automation_exception_text(exceptions):
    if exceptions is None:
        return ""

    try:
        return " | ".join(
            str(x)
            for x in exceptions
        )
    except Exception:
        return str(exceptions)


def extract_results(
    flowsheet,
    row,
    automation_exceptions=None,
):
    feed = get_object(
        flowsheet,
        TAGS["feed"],
    )

    distillate = get_object(
        flowsheet,
        TAGS["distillate"],
    )

    bottoms = get_object(
        flowsheet,
        TAGS["bottoms"],
    )

    column = get_object(
        flowsheet,
        TAGS["column"],
    )

    feed_temperature = float(
        invoke_method(
            feed,
            "GetTemperature",
        )
    )

    feed_pressure = float(
        invoke_method(
            feed,
            "GetPressure",
        )
    )

    feed_flow = (
        float(
            invoke_method(
                feed,
                "GetMolarFlow",
            )
        )
        * 3.6
    )

    feed_composition = list(
        invoke_method(
            feed,
            "GetOverallComposition",
        )
    )

    distillate_flow = (
        float(
            invoke_method(
                distillate,
                "GetMolarFlow",
            )
        )
        * 3.6
    )

    bottoms_flow = (
        float(
            invoke_method(
                bottoms,
                "GetMolarFlow",
            )
        )
        * 3.6
    )

    distillate_composition = list(
        invoke_method(
            distillate,
            "GetOverallComposition",
        )
    )

    bottoms_composition = list(
        invoke_method(
            bottoms,
            "GetOverallComposition",
        )
    )

    absolute_balance_error = abs(
        feed_flow
        - distillate_flow
        - bottoms_flow
    )

    relative_balance_error = (
        absolute_balance_error
        / max(
            abs(feed_flow),
            1e-12,
        )
    )

    requested_reflux = float(
        row["reflux_ratio"]
    )

    realized_reflux = float(
        get_property(
            column,
            "RefluxRatio",
        )
    )

    reflux_realization_error = abs(
        realized_reflux
        - requested_reflux
    )

    result = {
        "input_run_id": str(
            row["run_id"]
        ),

        "timestamp_utc": (
            datetime.now(timezone.utc)
            .isoformat()
        ),

        # --------------------------------------------------------------------
        # Input provenance
        # --------------------------------------------------------------------

        "input_feed_temperature_C": float(
            row["feed_temperature_C"]
        ),

        "input_feed_pressure_bar": float(
            row["feed_pressure_bar"]
        ),

        "input_feed_flow_kmol_h": (
            FEED_FLOW_KMOL_H
        ),

        "input_feed_benzene_fraction": float(
            row["feed_benzene_fraction"]
        ),

        "input_feed_toluene_fraction": (
            1.0
            - float(
                row["feed_benzene_fraction"]
            )
        ),

        "input_reflux_ratio": requested_reflux,

        "input_bottoms_rate_kmol_h": float(
            row["bottoms_rate_kmol_h"]
        ),

        "input_configuration_id": str(
            row["configuration_id"]
        ),

        "input_num_stages": int(
            row["num_stages"]
        ),

        "input_feed_stage": int(
            row["feed_stage"]
        ),

        # --------------------------------------------------------------------
        # DWSIM status
        # --------------------------------------------------------------------

        "converged": bool(
            get_property(
                flowsheet,
                "Solved",
            )
        ),

        "flowsheet_error": str(
            get_property(
                flowsheet,
                "ErrorMessage",
            )
            or ""
        ),

        "column_error": str(
            get_property(
                column,
                "ErrorMessage",
            )
            or ""
        ),

        "automation_exception_count": (
            0
            if automation_exceptions is None
            else len(automation_exceptions)
        ),

        "automation_exceptions": (
            _automation_exception_text(
                automation_exceptions
            )
        ),

        # --------------------------------------------------------------------
        # Feed
        # --------------------------------------------------------------------

        "feed_temperature_C_actual": (
            feed_temperature
            - KELVIN_OFFSET
        ),

        "feed_pressure_bar_actual": (
            feed_pressure
            / PA_PER_BAR
        ),

        "feed_flow_kmol_h_actual": (
            feed_flow
        ),

        "feed_benzene_fraction_actual": (
            float(
                feed_composition[
                    BENZENE_INDEX
                ]
            )
        ),

        "feed_toluene_fraction_actual": (
            float(
                feed_composition[
                    TOLUENE_INDEX
                ]
            )
        ),

        # --------------------------------------------------------------------
        # Distillate
        # --------------------------------------------------------------------

        "distillate_temperature_C": (
            float(
                invoke_method(
                    distillate,
                    "GetTemperature",
                )
            )
            - KELVIN_OFFSET
        ),

        "distillate_pressure_bar": (
            float(
                invoke_method(
                    distillate,
                    "GetPressure",
                )
            )
            / PA_PER_BAR
        ),

        "distillate_flow_kmol_h": (
            distillate_flow
        ),

        "distillate_benzene_purity": (
            float(
                distillate_composition[
                    BENZENE_INDEX
                ]
            )
        ),

        "distillate_toluene_fraction": (
            float(
                distillate_composition[
                    TOLUENE_INDEX
                ]
            )
        ),

        # --------------------------------------------------------------------
        # Bottoms
        # --------------------------------------------------------------------

        "bottoms_temperature_C": (
            float(
                invoke_method(
                    bottoms,
                    "GetTemperature",
                )
            )
            - KELVIN_OFFSET
        ),

        "bottoms_pressure_bar": (
            float(
                invoke_method(
                    bottoms,
                    "GetPressure",
                )
            )
            / PA_PER_BAR
        ),

        "bottoms_flow_kmol_h": (
            bottoms_flow
        ),

        "bottoms_benzene_purity": (
            float(
                bottoms_composition[
                    BENZENE_INDEX
                ]
            )
        ),

        "bottoms_toluene_fraction": (
            float(
                bottoms_composition[
                    TOLUENE_INDEX
                ]
            )
        ),

        # --------------------------------------------------------------------
        # Column
        # --------------------------------------------------------------------

        "num_stages_actual": int(
            get_property(
                column,
                "NumberOfStages",
            )
        ),

        "feed_stage_actual": int(
            invoke_method(
                column,
                "GetStreamFeedStageIndex",
                feed,
            )
        ),

        "reflux_ratio_actual": realized_reflux,

        "reflux_realization_error": (
            reflux_realization_error
        ),

        "column_pressure_drop_Pa": float(
            get_property(
                column,
                "ColumnPressureDrop",
            )
        ),

        "condenser_duty_kW": float(
            get_property(
                column,
                "CondenserDuty",
            )
        ),

        "reboiler_duty_kW": float(
            get_property(
                column,
                "ReboilerDuty",
            )
        ),

        "condenser_type": str(
            get_property(
                column,
                "CondenserType",
            )
        ),

        # --------------------------------------------------------------------
        # Material balance QC
        # --------------------------------------------------------------------

        "absolute_material_balance_error_kmol_h": (
            absolute_balance_error
        ),

        "relative_material_balance_error": (
            relative_balance_error
        ),
    }

    return result


# ============================================================================
# SINGLE CASE EXECUTION
# ============================================================================

def run_case(
    row,
    flowsheet_path=None,
    timeout_seconds=120,
):
    """
    Execute exactly one DOE point on a fresh configuration template.

    The configuration_id selects the saved structural flowsheet.

    The runner does NOT dynamically change:
        - number of stages
        - feed stage

    It only applies the operating variables to the selected template.
    """

    validate_input_row(row)

    if flowsheet_path is None:

        configuration_id = str(
            row["configuration_id"]
        )

        try:
            flowsheet_path = (
                CONFIGURATION_FLOWSHEETS[
                    configuration_id
                ]
            )

        except KeyError as exc:
            raise ValueError(
                f"Unknown configuration_id: "
                f"{configuration_id}"
            ) from exc

    flowsheet_path = (
        Path(flowsheet_path)
        .expanduser()
        .resolve()
    )

    if not flowsheet_path.is_file():
        raise FileNotFoundError(
            f"Flowsheet not found:\n"
            f"{flowsheet_path}"
        )

    automation = Automation3()
    flowsheet = None

    try:

        flowsheet = automation.LoadFlowsheet(
            str(flowsheet_path)
        )

        set_inputs(
            flowsheet,
            row,
        )

        automation_exceptions = (
            automation.CalculateFlowsheet3(
                flowsheet,
                int(timeout_seconds),
            )
        )

        requested_reflux = float(
            row["reflux_ratio"]
        )

        column = get_object(
            flowsheet,
            TAGS["column"],
        )

        realized_reflux = float(
            get_property(
                column,
                "RefluxRatio",
            )
        )

        reflux_realization_error = abs(
            realized_reflux
            - requested_reflux
        )

        if reflux_realization_error > REFLUX_TOLERANCE:
            raise RuntimeError(
                "Reflux specification mismatch: "
                f"requested={requested_reflux:.12g}, "
                f"realized={realized_reflux:.12g}, "
                f"error={reflux_realization_error:.3e}"
            )

        return extract_results(
            flowsheet,
            row,
            automation_exceptions,
        )

    finally:

        try:
            automation.ReleaseResources()

        except Exception:
            pass