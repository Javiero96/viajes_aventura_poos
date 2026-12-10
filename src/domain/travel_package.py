from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from domain.destination import Destination
    from domain.itinerary_stop import ItineraryStop


class TravelPackage:
    """Domain class representing a Travel Package composed of ordered destinations."""

    def __init__(
        self,
        name: str,
        description: Optional[str] = None,
        active: bool = True,
        stops: Optional[List["ItineraryStop"]] = None,
        id: Optional[int] = None,
    ):
        self.id: Optional[int] = id
        self.name: str = name
        self.description: Optional[str] = description
        self.active: bool = bool(active)
        self.stops: List["ItineraryStop"] = stops if stops is not None else []

    def validate(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("El nombre del paquete no puede estar vacío.")
        if len(self.name) > 120:
            raise ValueError("El nombre del paquete no puede superar los 120 caracteres.")

    def validate_itinerary(self) -> None:
        if len(self.stops) < 2:
            raise ValueError("Un paquete turístico debe combinar al menos 2 destinos.")

        orders = set()
        dest_ids = set()
        for stop in self.stops:
            stop.validate()
            if stop.visit_order in orders:
                raise ValueError(f"El orden de visita {stop.visit_order} está duplicado en el itinerario.")
            orders.add(stop.visit_order)

            if stop.destination.id is not None:
                if stop.destination.id in dest_ids:
                    raise ValueError(f"El destino '{stop.destination.name}' está repetido en el paquete.")
                dest_ids.add(stop.destination.id)

    def add_stop(self, destination: "Destination", visit_order: int, stay_days: int = 1) -> None:
        from domain.itinerary_stop import ItineraryStop

        stop = ItineraryStop(
            destination=destination,
            visit_order=visit_order,
            stay_days=stay_days,
            package_id=self.id,
        )
        stop.validate()
        self.stops.append(stop)
        self.stops.sort(key=lambda s: s.visit_order)

    def get_itinerary(self) -> List["ItineraryStop"]:
        return sorted(self.stops, key=lambda s: s.visit_order)

    def calculate_suggested_cost(self) -> float:
        return sum(stop.destination.base_cost for stop in self.stops)

    def __str__(self) -> str:
        ruta = " -> ".join(s.destination.name for s in self.get_itinerary()) or "Sin etapas"
        return f"ID: {self.id} | Paquete: {self.name} | Ruta: [{ruta}]"