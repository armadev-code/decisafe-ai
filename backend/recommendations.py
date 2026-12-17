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

SOUND_RECOMMENDATIONS = {
    "air_conditioner": (
        "Increase your distance from the unit and "
        "report unusually loud operation for maintenance."
    ),

    "car_horn": (
        "Move away from heavy traffic when safe "
        "and avoid prolonged roadside exposure."
    ),

    "children_playing": (
        "Consider moving to a quieter area if the "
        "environment becomes excessively loud."
    ),

    "dog_bark": (
        "Increase your distance from the sound source "
        "when safe and avoid prolonged exposure."
    ),

    "drilling": (
        "Keep a safe distance from drilling equipment "
        "and use appropriate hearing protection."
    ),

    "engine_idling": (
        "Avoid standing unnecessarily close to "
        "running engines."
    ),

    "gun_shot": (
        "If you suspect gunfire, prioritize immediate "
        "personal safety and follow emergency guidance."
    ),

    "jackhammer": (
        "Stay outside designated construction zones "
        "and use appropriate hearing protection."
    ),

    "siren": (
        "Maintain awareness of emergency vehicles "
        "and move away from the noise when safe."
    ),

    "street_music": (
        "Move farther away from loudspeakers "
        "and take regular listening breaks."
    )
}


def get_sound_recommendation(sound_class: str) -> str:

    return SOUND_RECOMMENDATIONS.get(
        sound_class,
        "The sound source is uncertain. Reduce exposure "
        "to excessive noise when safe."
    )


if __name__ == "__main__":

    result = assess_exposure(94, 30)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("\nSound recommendations:")

    print("Drilling:", get_sound_recommendation("drilling"))
    print("Music:", get_sound_recommendation("street_music"))
    print("Unknown:", get_sound_recommendation("unknown"))