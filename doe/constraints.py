"""Hard constraints for candidate operating points and DWSIM records."""

from config.design_config import CONTINUOUS_RANGES, STAGE_CONFIGURATIONS


def validate_candidate(row):
    errors = []

    # Continuous operating ranges
    for name, (xmin, xmax, _) in CONTINUOUS_RANGES.items():
        if name not in row:
            errors.append(f"Missing continuous variable: {name}")
            continue

        value = float(row[name])

        if not xmin <= value <= xmax:
            errors.append(
                f"{name}={value} outside [{xmin},{xmax}]"
            )

    # Binary feed composition
    try:
        benzene = float(row["feed_benzene_fraction"])
        toluene = float(row["feed_toluene_fraction"])
    except (KeyError, TypeError, ValueError):
        errors.append("Invalid or missing feed composition.")
    else:
        if abs((benzene + toluene) - 1.0) > 1e-12:
            errors.append("Feed composition does not sum to 1.")

    # Discrete structural configuration
    configuration_id = row.get("configuration_id")

    if configuration_id not in STAGE_CONFIGURATIONS:
        errors.append(
            f"Unknown discrete configuration: {configuration_id}"
        )
    else:
        expected = STAGE_CONFIGURATIONS[configuration_id]

        try:
            num_stages = int(row["num_stages"])
            feed_stage = int(row["feed_stage"])
        except (KeyError, TypeError, ValueError):
            errors.append(
                "Invalid or missing num_stages/feed_stage."
            )
        else:
            # Configuration identity must determine both structural values.
            if num_stages != expected["num_stages"]:
                errors.append(
                    f"num_stages={num_stages} does not match "
                    f"{configuration_id}={expected['num_stages']}."
                )

            if feed_stage != expected["feed_stage"]:
                errors.append(
                    f"feed_stage={feed_stage} does not match "
                    f"{configuration_id}={expected['feed_stage']}."
                )

            # Structural coupling: NF = N/2.
            if feed_stage * 2 != num_stages:
                errors.append(
                    "Feed stage is not exactly 50% of total stages."
                )

    return len(errors) == 0, errors


def validate_manifest(rows):
    errors = []
    seen = set()

    for row in rows:
        run_key = row.get("run_id")

        if not run_key:
            errors.append("Missing run_id.")
            continue

        if run_key in seen:
            errors.append(f"Duplicate run_id: {run_key}")

        seen.add(run_key)

        ok, row_errors = validate_candidate(row)

        if not ok:
            errors.extend(
                f"{run_key}: {error}"
                for error in row_errors
            )

    return errors