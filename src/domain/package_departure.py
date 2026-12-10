from datetime import date
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from domain.travel_package import TravelPackage


class PackageDeparture:
    """Domain class representing a scheduled Departure/Offer for a TravelPackage."""

    def __init__(
        self,
        package: "TravelPackage",
        start_date: date,
        end_date: date,
        offer_price: float,
        total_spots: int,
        available_spots: Optional[int] = None,
        id: Optional[int] = None,
    ):
        self.id: Optional[int] = id
        self.package: "TravelPackage" = package
        self.start_date: date = start_date
        self.end_date: date = end_date
        self.offer_price: float = float(offer_price)
        self.total_spots: int = int(total_spots)
        self.available_spots: int = (
            int(available_spots) if available_spots is not None else int(total_spots)
        )

    def validate(self) -> None:
        if self.package is None:
            raise ValueError("La salida debe estar asociada a un paquete turístico.")
        if self.end_date < self.start_date:
            raise ValueError("La fecha de término no puede ser anterior a la fecha de inicio.")
        if self.offer_price <= 0:
            raise ValueError("El precio de la oferta debe ser mayor a cero.")
        if self.total_spots <= 0:
            raise ValueError("Los cupos totales deben ser mayores a cero.")
        if self.available_spots < 0 or self.available_spots > self.total_spots:
            raise ValueError("Los cupos disponibles deben estar entre 0 y los cupos totales.")

    def has_spots(self, requested_spots: int) -> bool:
        return requested_spots > 0 and self.available_spots >= requested_spots

    def reserve_spots(self, quantity: int) -> None:
        if not self.has_spots(quantity):
            raise ValueError(
                f"Cupos insuficientes. Solicitados: {quantity}, Disponibles: {self.available_spots}."
            )
        self.available_spots -= quantity

    def release_spots(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("La cantidad de cupos a liberar debe ser positiva.")
        if self.available_spots + quantity > self.total_spots:
            raise ValueError("No se puede superar la capacidad total de cupos.")
        self.available_spots += quantity

    def __str__(self) -> str:
        return (
            f"Salida ID: {self.id} | Paquete: {self.package.name} | "
            f"Fechas: {self.start_date} al {self.end_date} | "
            f"Precio: ${self.offer_price:,.2f} | Cupos: {self.available_spots}/{self.total_spots}"
        )