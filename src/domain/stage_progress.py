from datetime import datetime
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from domain.itinerary_stop import ItineraryStop
    from domain.passenger import Passenger


class StageProgress:
    """Domain class tracking a Passenger's progress across each ItineraryStop."""

    VALID_STATUSES = ("PENDING", "IN_PROGRESS", "COMPLETED")

    def __init__(
        self,
        passenger: "Passenger",
        stop: "ItineraryStop",
        stage_status: str = "PENDING",
        updated_at: Optional[datetime] = None,
    ):
        self.passenger: "Passenger" = passenger
        self.stop: "ItineraryStop" = stop
        self.stage_status: str = stage_status.upper()
        self.updated_at: Optional[datetime] = updated_at

    def validate(self) -> None:
        if self.passenger is None:
            raise ValueError("El avance debe estar asociado a un pasajero.")
        if self.stop is None:
            raise ValueError("El avance debe estar asociado a una etapa del itinerario.")
        if self.stage_status not in self.VALID_STATUSES:
            raise ValueError(f"Estado de etapa inválido: '{self.stage_status}'.")

    def mark_in_progress(self) -> None:
        self.stage_status = "IN_PROGRESS"
        self.updated_at = datetime.now()

    def mark_completed(self) -> None:
        self.stage_status = "COMPLETED"
        self.updated_at = datetime.now()

    def __str__(self) -> str:
        fecha = self.updated_at.strftime("%Y-%m-%d %H:%M") if self.updated_at else "Sin actualizar"
        return (
            f"Pasajero: {self.passenger.full_name} | Etapa {self.stop.visit_order} "
            f"({self.stop.destination.name}) -> {self.stage_status} [{fecha}]"
        )