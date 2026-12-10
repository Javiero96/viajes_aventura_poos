from datetime import date
from typing import List, Tuple
from domain.booking import Booking
from domain.package_departure import PackageDeparture
from domain.passenger import Passenger
from domain.stage_progress import StageProgress
from domain.travel_package import TravelPackage
from persistence.booking_dao import BookingDAO
from persistence.destination_dao import DestinationDAO
from persistence.package_dao import PackageDAO
from service.auth_service import AuthService


class TravelService:
    """Integrated service for Packages, Departures, Bookings, and Stage Progress."""

    def __init__(
        self,
        auth_service: AuthService,
        destination_dao: DestinationDAO = None,
        package_dao: PackageDAO = None,
        booking_dao: BookingDAO = None,
    ):
        self.auth = auth_service
        self.destination_dao = destination_dao or DestinationDAO()
        self.package_dao = package_dao or PackageDAO()
        self.booking_dao = booking_dao or BookingDAO()

    # --- ADMIN: Packages & Departures ---
    def create_package(
        self, name: str, description: str, stops_input: List[Tuple[int, int, int]]
    ) -> TravelPackage:
        """stops_input: list of tuples (destination_id, visit_order, stay_days)."""
        self.auth.require_admin()
        package = TravelPackage(name=name.strip(), description=description.strip() if description else None)
        package.validate()

        for dest_id, order, days in stops_input:
            dest = self.destination_dao.get_by_id(dest_id)
            if dest is None:
                raise ValueError(f"El destino con ID {dest_id} no existe.")
            package.add_stop(dest, order, days)

        package.validate_itinerary()
        return self.package_dao.create_package_with_stops(package)

    def schedule_departure(
        self, package_id: int, start_date: date, end_date: date, offer_price: float, total_spots: int
    ) -> PackageDeparture:
        self.auth.require_admin()
        package = self.package_dao.get_package_by_id(package_id)
        if package is None:
            raise ValueError(f"No se encontró el paquete con ID {package_id}.")

        departure = PackageDeparture(
            package=package,
            start_date=start_date,
            end_date=end_date,
            offer_price=offer_price,
            total_spots=total_spots,
        )
        departure.validate()
        return self.package_dao.create_departure(departure)

    def list_departures(self) -> List[PackageDeparture]:
        return self.package_dao.get_available_departures()

    # --- CLIENT: Bookings & History ---
    def create_booking(self, departure_id: int, passengers_data: List[Tuple[str, str]]) -> Booking:
        """passengers_data: list of tuples (full_name, identity_document)."""
        client = self.auth.require_client()
        departure = self.package_dao.get_departure_by_id(departure_id)
        if departure is None:
            raise ValueError(f"No se encontró la salida con ID {departure_id}.")

        booking = Booking(user=client, departure=departure)
        for full_name, doc in passengers_data:
            booking.add_passenger(Passenger(full_name=full_name.strip(), identity_document=doc.strip()))

        booking.validate()
        departure.reserve_spots(len(booking.passengers))
        return self.booking_dao.create_booking_transaction(booking)

    def list_my_bookings(self) -> List[Booking]:
        user = self.auth.require_authenticated()
        if user.role == "ADMIN":
            return self.booking_dao.get_all_bookings()
        return self.booking_dao.get_bookings_by_user(user.id)

    def get_booking_progress(self, booking_id: int) -> List[StageProgress]:
        user = self.auth.require_authenticated()
        booking = self.booking_dao.get_booking_by_id(booking_id)
        if booking is None:
            raise ValueError(f"No existe la reserva con ID {booking_id}.")
        if user.role != "ADMIN" and booking.user.id != user.id:
            raise PermissionError("No tiene permisos para ver el avance de una reserva de otro cliente.")
        return self.booking_dao.get_progress_by_booking(booking_id)

    # --- ADMIN: Stage Progress Tracking ---
    def update_passenger_stage(
        self, passenger_id: int, package_destination_id: int, new_status: str
    ) -> None:
        self.auth.require_admin()
        if new_status.upper() not in StageProgress.VALID_STATUSES:
            raise ValueError("Estado inválido. Use PENDING, IN_PROGRESS o COMPLETED.")
        ok = self.booking_dao.update_stage_progress(passenger_id, package_destination_id, new_status)
        if not ok:
            raise ValueError("No se encontró el registro de avance para ese pasajero y etapa.")