from typing import List, Tuple
from domain.destination import Destination
from persistence.destination_dao import DestinationDAO


class DestinationService:
    """Service layer coordinating business rules and persistence for Destinations."""

    def __init__(self, dao: DestinationDAO = None):
        self.dao = dao if dao is not None else DestinationDAO()

    def register_destination(
        self, name: str, country: str, base_cost: float, description: str = ""
    ) -> Destination:
        destination = Destination(
            name=name.strip(),
            country=country.strip(),
            base_cost=base_cost,
            description=description.strip() if description else None,
            active=True,
        )
        destination.validate()

        existing = self.dao.get_by_name_and_country(destination.name, destination.country)
        if existing is not None:
            if not existing.active:
                raise ValueError(
                    f"El destino '{destination.name}, {destination.country}' ya existe como retirado (ID={existing.id})."
                )
            raise ValueError(
                f"El destino '{destination.name}, {destination.country}' ya se encuentra registrado (ID={existing.id})."
            )

        return self.dao.create(destination)

    def list_destinations(self, include_retired: bool = False) -> List[Destination]:
        return self.dao.get_all(only_active=not include_retired)

    def find_destination(self, destination_id: int) -> Destination:
        destination = self.dao.get_by_id(destination_id)
        if destination is None:
            raise ValueError(f"No se encontró ningún destino con el ID {destination_id}.")
        return destination

    def update_destination(
        self,
        destination_id: int,
        name: str,
        country: str,
        base_cost: float,
        description: str = "",
    ) -> Destination:
        destination = self.find_destination(destination_id)

        existing = self.dao.get_by_name_and_country(name, country)
        if existing is not None and existing.id != destination_id:
            raise ValueError(
                f"Ya existe otro destino llamado '{name}' en '{country}' (ID={existing.id})."
            )

        destination.update_details(
            name=name.strip(),
            country=country.strip(),
            base_cost=base_cost,
            description=description.strip() if description else None,
        )
        self.dao.update(destination)
        return destination

    def remove_or_retire_destination(self, destination_id: int) -> Tuple[str, Destination]:
        """
        Applies Hito 1 policy:
        - If associated with packages/trips -> Soft-delete (retire) to preserve history.
        - If no packages associated -> Physical delete.
        """
        destination = self.find_destination(destination_id)

        if self.dao.has_associated_packages(destination_id):
            if not destination.active:
                raise ValueError(f"El destino '{destination.name}' ya se encuentra retirado.")
            destination.retire()
            self.dao.update(destination)
            return ("RETIRED", destination)

        self.dao.delete_physical(destination_id)
        return ("DELETED", destination)