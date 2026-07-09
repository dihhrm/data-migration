from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PatientDTO:
    external_id: str
    identifier: str
    first_name: str
    surname: str
    gender: str
    birth_date: datetime | None
    phone: str
    address: str


@dataclass(frozen=True)
class ObservationDTO:
    external_id: str
    status: str
    category: str
    patient: PatientDTO
    date_time: datetime | None
    interpretation: str
    note: str
