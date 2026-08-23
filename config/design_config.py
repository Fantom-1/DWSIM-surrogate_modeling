"""Single source of truth for the DWSIM surrogate DOE."""

PROJECT_VERSION = "0.2"


# ============================================================================
# CONTINUOUS DESIGN VARIABLES
# ============================================================================

CONTINUOUS_RANGES = {
    "feed_temperature_C": (
        60.0,
        100.0,
        "degC",
    ),

    "feed_pressure_bar": (
        0.8,
        1.2,
        "bar",
    ),

    "feed_benzene_fraction": (
        0.40,
        0.60,
        "mole_fraction",
    ),

    "reflux_ratio": (
        1.50,
        2.50,
        "dimensionless",
    ),

    "bottoms_rate_kmol_h": (
        25.0,
        50.0,
        "kmol/h",
    ),
}


# ============================================================================
# DISCRETE STRUCTURAL CONFIGURATIONS
# ============================================================================

STAGE_CONFIGURATIONS = {
    "C01": {
        "num_stages": 10,
        "feed_stage": 5,
    },

    "C02": {
        "num_stages": 12,
        "feed_stage": 6,
    },

    "C03": {
        "num_stages": 14,
        "feed_stage": 7,
    },

    "C04": {
        "num_stages": 16,
        "feed_stage": 8,
    },

    "C05": {
        "num_stages": 18,
        "feed_stage": 9,
    },

    "C06": {
        "num_stages": 20,
        "feed_stage": 10,
    },
}


# ============================================================================
# SOBOL DESIGN
# ============================================================================

SOBOL_DIMENSIONS = 6

SOBOL_SCRAMBLE = True


# ============================================================================
# REPRODUCIBILITY
# ============================================================================

SOBOL_SEED_PILOT = 20260819

SOBOL_SEED_DEVELOPMENT = 20260817

SOBOL_SEED_VALIDATION = 20260818


# ============================================================================
# DATASET SIZES
# ============================================================================

PILOT_SIZE = 125

DEVELOPMENT_SIZE = 500

INDEPENDENT_VALIDATION_SIZE = 125


# ============================================================================
# CANDIDATE POOL
# ============================================================================

PILOT_POOL_SIZE = 512


# ============================================================================
# COMPONENTS
# ============================================================================

BENZENE_COMPONENT = "Benzene"

TOLUENE_COMPONENT = "Toluene"