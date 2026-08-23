"""Map normalized Sobol coordinates to physical DWSIM inputs."""

from config.design_config import CONTINUOUS_RANGES, STAGE_CONFIGURATIONS


def linear_map(u: float, xmin: float, xmax: float) -> float:
    if not 0.0 <= u < 1.0:
        raise ValueError(f"Normalized coordinate must be in [0,1): {u}")
    return xmin + u * (xmax - xmin)


def map_continuous(u):
    names = [
        "feed_temperature_C",
        "feed_pressure_bar",
        "feed_benzene_fraction",
        "reflux_ratio",
        "bottoms_rate_kmol_h",
    ]

    mapped = {}

    for name, coord in zip(names, u[:5]):
        xmin, xmax, _ = CONTINUOUS_RANGES[name]
        mapped[name] = linear_map(float(coord), xmin, xmax)

    mapped["feed_toluene_fraction"] = (
        1.0 - mapped["feed_benzene_fraction"]
    )

    return mapped


def map_stage_coordinate(u_stage: float):
    """Map one normalized Sobol coordinate to a discrete coupled configuration.

    The stage count is never treated as a continuous variable and is never
    rounded. The normalized coordinate selects one configuration interval.
    """

    if not 0.0 <= u_stage < 1.0:
        raise ValueError(
            f"Stage coordinate must be in [0,1): {u_stage}"
        )

    configuration_ids = list(STAGE_CONFIGURATIONS.keys())
    n_configurations = len(configuration_ids)

    index = min(
        int(u_stage * n_configurations),
        n_configurations - 1,
    )

    configuration_id = configuration_ids[index]
    configuration = STAGE_CONFIGURATIONS[configuration_id]

    return (
        configuration_id,
        configuration["num_stages"],
        configuration["feed_stage"],
    )


def map_sobol_point(point):
    """Return one complete mapped operating point."""

    point = list(point)

    if len(point) != 6:
        raise ValueError("Expected a 6-dimensional Sobol point.")

    mapped = map_continuous(point[:5])

    (
        configuration_id,
        num_stages,
        feed_stage,
    ) = map_stage_coordinate(point[5])

    mapped.update({
        "configuration_id": configuration_id,
        "num_stages": num_stages,
        "feed_stage": feed_stage,
        "sobol_u_temperature": float(point[0]),
        "sobol_u_pressure": float(point[1]),
        "sobol_u_benzene": float(point[2]),
        "sobol_u_reflux": float(point[3]),
        "sobol_u_bottoms": float(point[4]),
        "sobol_u_stage": float(point[5]),
    })

    return mapped