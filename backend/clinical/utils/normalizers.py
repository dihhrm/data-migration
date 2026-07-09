from datetime import datetime, timezone
from clinical.dtos.fhir_dtos import ObservationDTO, PatientDTO


# These helpers can be extracted for a better code struct inside utils folder as while the code grows, but to keep simple the implementation I let them here with normalizers
def parse_date(date: str | None) -> datetime | None:
    if not date:
        return None
    return datetime.fromisoformat(date.replace("Z", "+00:00"))


def format_address(address: dict | None) -> str:
    if address is None:
        return ""
    return (
        ", ".join(
            filter(
                None,
                [
                    " ".join(address.get("line", [])),
                    address.get("city"),
                    address.get("state"),
                    address.get("postalCode"),
                    address.get("country"),
                ],
            )
        )
        or ""
    )


def normalize_patient(raw_data: dict) -> PatientDTO:
    identifier = (raw_data.get("identifier") or [{}])[0]
    name = (raw_data.get("name") or [{}])[0]
    phone = (
        next(
            (
                t["value"]
                for t in raw_data.get("telecom", [])
                if t.get("system") == "phone"
            ),
            None,
        )
        or ""
    )
    address = (raw_data.get("address") or [{}])[0]

    return PatientDTO(
        external_id=raw_data.get("id", ""),
        identifier=identifier.get("value", ""),
        first_name=" ".join(name.get("given", [])),
        surname=name.get("family", ""),
        gender=raw_data.get("gender", ""),
        birth_date=parse_date(raw_data.get("birthDate")),
        phone=phone,
        address=format_address(address),
    )


def normalize_observation(raw_data: dict, patient: PatientDTO) -> ObservationDTO:
    category = (
        (raw_data.get("category") or [{}])[0].get("coding", [{}])[0].get("code", "")
    )
    code = raw_data.get("code") or {}
    interpretation = (code.get("coding") or [{}])[0].get("display", "")
    note = code.get("text", "")

    return ObservationDTO(
        external_id=raw_data.get("id", ""),
        status=raw_data.get("status", ""),
        category=category,
        patient=patient,
        date_time=parse_date(raw_data.get("effectiveDateTime")),
        interpretation=interpretation,
        note=note,
    )
