"""Generate reproducible Sobol candidates and balanced discrete configurations."""

from collections import Counter

from scipy.stats import qmc

from config.design_config import (
    SOBOL_DIMENSIONS,
    SOBOL_SCRAMBLE,
    SOBOL_SEED_PILOT,
    STAGE_CONFIGURATIONS,
)
from doe.constraints import validate_candidate
from doe.mapper import map_sobol_point


def generate_sobol_pool(n_candidates, seed):
    """Generate a reproducible Sobol candidate pool."""

    if n_candidates <= 0:
        raise ValueError("Sobol pool size must be positive.")

    sampler = qmc.Sobol(
        d=SOBOL_DIMENSIONS,
        scramble=SOBOL_SCRAMBLE,
        seed=seed,
    )

    # random_base2 is preferred for Sobol balance.
    m = n_candidates.bit_length() - 1

    if 2 ** m != n_candidates:
        raise ValueError(
            "Sobol pool size must be a power of two."
        )

    return sampler.random_base2(m=m)


def calculate_configuration_quotas(total_size):
    """Calculate deterministic near-balanced quotas.

    The first configurations in the central configuration ordering receive
    one additional point when total_size is not exactly divisible by the
    number of configurations.

    Example:
        125 points / 6 configurations
        -> 21, 21, 21, 21, 21, 20
    """

    configuration_ids = list(STAGE_CONFIGURATIONS.keys())
    n_configurations = len(configuration_ids)

    if n_configurations == 0:
        raise RuntimeError(
            "No stage configurations are defined."
        )

    if total_size <= 0:
        raise ValueError(
            "total_size must be positive."
        )

    base = total_size // n_configurations
    remainder = total_size % n_configurations

    quotas = {}

    for index, configuration_id in enumerate(configuration_ids):
        quotas[configuration_id] = (
            base + 1
            if index < remainder
            else base
        )

    return quotas


def select_balanced(rows, quotas):
    """Select deterministic valid Sobol points for each configuration.

    The selected rows remain actual points from the generated Sobol sequence.
    No normalized coordinate is rounded, shifted, or otherwise modified.

    Selection is deterministic:
      1. group valid candidates by configuration;
      2. take the required number from each configuration in Sobol order;
      3. restore global Sobol ordering.
    """

    buckets = {}

    for row in rows:
        configuration_id = row["configuration_id"]
        buckets.setdefault(configuration_id, []).append(row)

    missing = []

    for configuration_id, required in quotas.items():
        available = len(
            buckets.get(configuration_id, [])
        )

        if available < required:
            missing.append(
                f"{configuration_id}: "
                f"required={required}, available={available}"
            )

    if missing:
        raise RuntimeError(
            "Insufficient valid Sobol candidates for balanced "
            "configuration selection:\n"
            + "\n".join(missing)
            + "\nIncrease the candidate pool."
        )

    selected = []

    for configuration_id, required in quotas.items():
        selected.extend(
            buckets[configuration_id][:required]
        )

    # Preserve the original Sobol sequence ordering after balanced selection.
    selected.sort(
        key=lambda row: row["sobol_index"]
    )

    return selected


def generate_balanced_design(
    total_size,
    seed,
    pool_size,
):
    """Generate a reproducible, near-balanced Sobol DOE."""

    quotas = calculate_configuration_quotas(
        total_size
    )

    raw_points = generate_sobol_pool(
        pool_size,
        seed,
    )

    rows = []

    for i, point in enumerate(raw_points):
        mapped = map_sobol_point(point)

        mapped["sobol_index"] = i
        mapped["run_id"] = f"DOE-{i:04d}"

        ok, errors = validate_candidate(
            mapped
        )

        mapped["constraint_valid"] = ok
        mapped["constraint_errors"] = (
            "; ".join(errors)
        )

        if ok:
            rows.append(mapped)

    selected = select_balanced(
        rows,
        quotas,
    )

    # Assign clean sequential IDs only after selection.
    for j, row in enumerate(
        selected,
        start=1,
    ):
        row["run_id"] = f"DOE-{j:04d}"

    return selected


if __name__ == "__main__":
    design = generate_balanced_design(
        total_size=125,
        seed=SOBOL_SEED_PILOT,
        pool_size=512,
    )

    counts = Counter(
        row["configuration_id"]
        for row in design
    )

    print("Generated:", len(design))
    print("Configuration counts:", dict(counts))