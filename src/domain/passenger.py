from typing import Optional


class Passenger:
    """Domain class representing an individual Passenger within a Booking."""

    def __init__(
        self,
        full_name: str,
        identity_document: str,
        booking_id: Optional[int] = None,
        id: Optional[int] = None,
    ):
        self.id: Optional[int] = id
        self.booking_id: Optional[int] = booking_id
        self.full_name: str = full_name
        self.identity_document: str = identity_document

    def validate(self) -> None:
        if not self.full_name or not self.full_name.strip():
            raise ValueError("El nombre del pasajero no puede estar vacío.")
        if len(self.full_name) > 120:
            raise ValueError("El nombre del pasajero no puede superar los 120 caracteres.")
        if not self.identity_document or not self.identity_document.strip():
            raise ValueError("El documento de identidad del pasajero es obligatorio.")
        if len(self.identity_document) > 30:
            raise ValueError("El documento de identidad no puede superar los 30 caracteres.")

    def __str__(self) -> str:
        return f"Pasajero ID: {self.id} | {self.full_name} (Doc: {self.identity_document})"