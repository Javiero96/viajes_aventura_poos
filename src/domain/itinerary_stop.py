from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from domain.destination import Destination


class ItineraryStop:
    """Domain class representing an ordered stop within a TravelPackage."""

    def __init__(
        self,
        destination: "Destination",
        visit_order: int,
        stay_days: int = 1,
        package_id: Optional[int] = None,
        id: Optional[int] = None,
    ):
        self.id: Optional[int] = id
        self.package_id: Optional[int] = package_id
        self.destination: "Destination" = destination
        self.visit_order: int = int(visit_order)
        self.stay_days: int = int(stay_days)

    def validate(self) -> None:
        if self.destination is None:
            raise ValueError("La etapa del itinerario debe tener un destino asociado.")
        if not self.destination.active:
            raise ValueError(f"El destino '{self.destination.name}' está retirado y no puede agregarse.")
        if self.visit_order < 1:
            raise ValueError("El orden de visita debe ser mayor o igual a 1.")
        if self.stay_days < 1:
            raise ValueError("Los días de estadía deben ser al menos 1.")

    def change_order(self, new_order: int) -> None:
        if new_order < 1:
            raise ValueError("El nuevo orden de visita debe ser al menos 1.")
        self.visit_order = int(new_order)

    def __str__(self) -> str:
        return f"Etapa {self.visit_order}: {self.destination.name} ({self.stay_days} días)"