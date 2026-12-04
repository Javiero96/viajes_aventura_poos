from typing import Optional


class Destination:
    """Domain class representing a tourist Destination."""

    def __init__(
        self,
        name: str,
        country: str,
        base_cost: float,
        description: Optional[str] = None,
        active: bool = True,
        id: Optional[int] = None,
    ):
        self.id: Optional[int] = id
        self.name: str = name
        self.country: str = country
        self.description: Optional[str] = description
        self.base_cost: float = float(base_cost)
        self.active: bool = bool(active)

    def validate(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("El nombre del destino no puede estar vacío.")
        if len(self.name) > 100:
            raise ValueError("El nombre del destino no puede superar los 100 caracteres.")
        if not self.country or not self.country.strip():
            raise ValueError("El país no puede estar vacío.")
        if len(self.country) > 80:
            raise ValueError("El país no puede superar los 80 caracteres.")
        if self.base_cost < 0:
            raise ValueError("El costo base no puede ser negativo.")

    def update_details(
        self,
        name: str,
        country: str,
        base_cost: float,
        description: Optional[str] = None,
    ) -> None:
        self.name = name
        self.country = country
        self.base_cost = float(base_cost)
        self.description = description
        self.validate()

    def retire(self) -> None:
        """Soft-deletes the destination so historical packages remain intact."""
        self.active = False

    def activate(self) -> None:
        self.active = True

    def __str__(self) -> str:
        status = "Activo" if self.active else "Retirado"
        return (
            f"ID: {self.id} | {self.name} ({self.country}) | "
            f"Costo base: ${self.base_cost:,.2f} | Estado: {status}"
        )