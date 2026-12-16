import math


def calculate_exposure_time(decibel: float) -> float:
    """Calculate the NIOSH reference exposure time in minutes."""

    if not math.isfinite(decibel) or decibel < 80:
        raise ValueError("Expected a sound level of at least 80 dBA.")

    exposure_time = 480 / (2 ** ((decibel - 85) / 3))

    return exposure_time



def calculate_noise_dose(
    decibel: float,
    duration_minutes: float
) -> float:
    """Calculate the noise exposure dose as a percentage."""

    if not math.isfinite(duration_minutes) or duration_minutes < 0:
        raise ValueError("Duration must be a non-negative number.")

    exposure_time = calculate_exposure_time(decibel)

    noise_dose = (duration_minutes / exposure_time) * 100

    return noise_dose


def estimate_sound_level(
    decibel: float,
    current_distance: float,
    target_distance: float
) -> float:
    """Estimate sound level for a point source in a free field."""

    if not math.isfinite(decibel):
        raise ValueError("Sound level must be finite.")

    for distance in (current_distance, target_distance):
        if not math.isfinite(distance) or distance <= 0:
            raise ValueError("Distances must be positive numbers.")

    estimated_level = decibel - 20 * math.log10(
        target_distance / current_distance
    )

    return estimated_level



if __name__ == "__main__":
    print("Exposure time:", calculate_exposure_time(94))
    print("Noise dose:", calculate_noise_dose(94, 30))
    print("Estimated sound level:", round(estimate_sound_level(100, 2, 4), 2))