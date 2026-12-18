from backend.acoustics import (
    calculate_noise_dose,
    estimate_sound_level
)

def assess_exposure(decibel: float, duration_minutes: float) -> dict:

    # Handle levels below the occupational dose threshold
    if decibel < 80:
        return {
            "noise_level_dba": decibel,
            "duration_minutes": duration_minutes,
            "exposure_dose": None,
            "status": "Below dose threshold",
            "recommendation": (
                "The sound level is below the 80 dBA threshold "
                "used in this occupational exposure model. "
                "No dose estimate is provided."
            )
        }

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


def get_sound_recommendation(
    sound_class: str,
    decibel: float = None,
    dose: float = None
) -> str:

    source_advice = SOUND_RECOMMENDATIONS.get(
        sound_class,
        "The sound source is uncertain. "
        "Monitor your surroundings."
    )

    # Preserve important emergency guidance
    if sound_class in ["gun_shot", "siren"]:
        return source_advice

    if decibel is None:
        return source_advice

    # Below occupational dose threshold
    if decibel < 80:
        return (
            "This estimated level is below the dose threshold. "
            "Reassess if the noise becomes louder or conditions change. "
            "Short measurements may miss sudden peaks."
        )

    # High exposure
    if dose is not None and dose >= 100:
        return (
            "The reference dose has been reached. "
            "Reduce further exposure when safe. "
            + source_advice
        )

    # Elevated exposure
    if dose is not None and dose >= 50:
        return (
            "Your accumulated exposure is elevated. "
            "Limit additional exposure. "
            + source_advice
        )

    # Lower exposure
    return (
        "Continue monitoring your exposure. "
        + source_advice
    )

def get_distance_recommendation(
    decibel: float,
    current_distance: float,
    environment: str
) -> dict:

    if environment != "outdoor":
        return {
            "environment": environment,
            "estimates": [],
            "recommendation": (
                "Sound reflections may affect distance estimates. "
                "Move to a quieter location when safe and measure again."
            )
        }

    estimates = []

    for multiplier in [2, 3, 4]:

        target_distance = current_distance * multiplier

        estimated_level = estimate_sound_level(
            decibel,
            current_distance,
            target_distance
        )

        estimates.append({
            "distance_meters": round(target_distance, 2),
            "estimated_dba": round(estimated_level, 2)
        })

    return {
        "environment": environment,
        "estimates": estimates,
        "recommendation": (
            "These estimates assume a single point source "
            "in an ideal open environment. "
            "Increase your distance when safe and measure again."
        )
    }


if __name__ == "__main__":

    result = assess_exposure(94, 30)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("\nSound recommendations:")

    print("Drilling:", get_sound_recommendation("drilling"))
    print("Music:", get_sound_recommendation("street_music"))
    print("Unknown:", get_sound_recommendation("unknown"))



    print("\nOutdoor distance analysis:")

    outdoor_result = get_distance_recommendation(
        100, 2, "outdoor"
    )

    for item in outdoor_result["estimates"]:
        print(item)

    print(outdoor_result["recommendation"])

    print("\nIndoor distance analysis:")

    indoor_result = get_distance_recommendation(
        100, 2, "indoor"
    )

    print(indoor_result["recommendation"])