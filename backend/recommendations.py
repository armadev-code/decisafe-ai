from backend.acoustics import calculate_noise_dose


def assess_exposure(decibel: float, duration_minutes: float) -> dict:

    dose = calculate_noise_dose(decibel, duration_minutes)

    if dose >= 100:
        status = "Reference limit reached"
        recommendation = (
            "Reduce noise exposure and move to a quieter "
            "area when safe to do so."
        )

    elif dose >= 50:
        status = "Elevated exposure"
        recommendation = (
            "Limit further exposure and take breaks "
            "in a quieter environment."
        )

    else:
        status = "Below reference dose"
        recommendation = (
            "Monitor your exposure and avoid unnecessary "
            "time in noisy environments."
        )

    return {
        "noise_level_dba": decibel,
        "duration_minutes": duration_minutes,
        "exposure_dose": round(dose, 2),
        "status": status,
        "recommendation": recommendation
    }


if __name__ == "__main__":

    result = assess_exposure(94, 30)

    for key, value in result.items():
        print(f"{key}: {value}")