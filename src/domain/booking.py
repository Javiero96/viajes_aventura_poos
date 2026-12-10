from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from domain.package_departure import PackageDeparture
    from domain.passenger import Passenger
    from domain.user import User


class Booking:
    """Domain class representing a client's Booking for a specific PackageDeparture."""

    VALID_STATUSES = ("CONFIRMED", "IN_PROGRESS", "COMPLETED", "CANCELLED")

    def __init__(
        self,
        user: "User",
        departure: "PackageDeparture",
        contracted_unit_price: Optional[float] = None,
        booking_date: Optional[datetime] = None,
        status: str = "CONFIRMED",
        passengers: Optional[List["Passenger"]] = None,
        total_paid: Optional[float] = None,
        id: Optional[int] = None,
    ):
        self.id: Optional[int] = id
        self.user: "User" = user
        self.departure: "PackageDeparture" = departure
        self.booking_date: datetime = booking_date if booking_date is not None else datetime.now()
        self.contracted_unit_price: float = (
            float(contracted_unit_price)
            if contracted_unit_price is not None
            else float(departure.offer_price)
        )
        self.status: str = status.upper()
        self.passengers: List["Passenger"] = passengers if passengers is not None else []
        self.total_paid: float = (
            float(total_paid) if total_paid is not None else self.calculate_total()
        )

    def validate(self) -> None:
        if self.user is None:
            raise ValueError("La reserva debe pertenecer a un usuario válido.")
        if self.departure is None:
            raise ValueError("La reserva debe estar asociada a una salida programada.")
        if len(self.passengers) < 1:
            raise ValueError("La reserva debe incluir al menos un pasajero.")
        if self.contracted_unit_price <= 0:
            raise ValueError("El precio unitario contratado debe ser mayor a cero.")
        if self.status not in self.VALID_STATUSES:
            raise ValueError(f"Estado de reserva inválido: '{self.status}'.")
        for passenger in self.passengers:
            passenger.validate()

    def add_passenger(self, passenger: "Passenger") -> None:
        passenger.validate()
        self.passengers.append(passenger)
        self.total_paid = self.calculate_total()

    def calculate_total(self) -> float:
        return round(self.contracted_unit_price * len(self.passengers), 2)

    def cancel(self) -> None:
        if self.status == "COMPLETED":
            raise ValueError("No se puede cancelar una reserva que ya está finalizada.")
        if self.status == "CANCELLED":
            raise ValueError("La reserva ya se encuentra cancelada.")
        self.departure.release_spots(len(self.passengers))
        self.status = "CANCELLED"

    def __str__(self) -> str:
        return (
            f"Reserva ID: {self.id} | Cliente: {self.user.full_name} | "
            f"Paquete: {self.departure.package.name} ({self.departure.start_date}) | "
            f"Pasajeros: {len(self.passengers)} | Total: ${self.total_paid:,.2f} | Estado: {self.status}"
        )   