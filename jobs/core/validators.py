from jobs.core.types import WorkPlaceType

def safe_value(value):
    return value if value else "N/A"

def work_model_validator(input: str):
     match input:
        case WorkPlaceType.HYBRID:
            output = "Híbrido"
            return output
        case WorkPlaceType.ON_SITE:
            output = "Presencial"
            return output
        case WorkPlaceType.REMOTE:
            output = "Home Office"
            return output
        case _:
            output = "Indefinido"
            return output
