from datetime import date
from domain.booking import Booking
from domain.destination import Destination
from domain.package_departure import PackageDeparture
from domain.passenger import Passenger
from domain.travel_package import TravelPackage
from domain.user import User
from persistence.booking_dao import BookingDAO
from persistence.database_setup import create_database_and_tables
from persistence.destination_dao import DestinationDAO
from persistence.package_dao import PackageDAO
from persistence.user_dao import UserDAO


def seed_initial_data() -> None:
    """Populates the database with reproducible test data for Viajes Aventura."""
    create_database_and_tables()

    user_dao = UserDAO()
    dest_dao = DestinationDAO()
    pkg_dao = PackageDAO()
    booking_dao = BookingDAO()

    # 1. Seed Users (Admin + Client Ana from PDF)
    admin = user_dao.get_by_email("admin@viajesaventura.cl")
    if admin is None:
        admin = user_dao.create(
            User(
                full_name="Administrador General",
                email="admin@viajesaventura.cl",
                password_hash=User.hash_password("admin123"),
                role="ADMIN",
                phone="+56911111111",
            )
        )

    ana = user_dao.get_by_email("ana@cliente.cl")
    if ana is None:
        ana = user_dao.create(
            User(
                full_name="Ana Pérez",
                email="ana@cliente.cl",
                password_hash=User.hash_password("ana123"),
                role="CLIENT",
                phone="+56922222222",
            )
        )

    # 2. Seed Destinations (Hito 1: Santiago, Buenos Aires, Mendoza)
    sample_destinations = [
        ("Santiago", "Chile", "Capital y puerta de entrada a los Andes", 150.0),
        ("Buenos Aires", "Argentina", "Tango, cultura y gastronomía", 180.0),
        ("Mendoza", "Argentina", "Ruta del vino al pie de la cordillera", 160.0),
    ]
    created_dests = {}
    for name, country, desc, cost in sample_destinations:
        existing = dest_dao.get_by_name_and_country(name, country)
        if existing is None:
            existing = dest_dao.create(
                Destination(name=name, country=country, description=desc, base_cost=cost)
            )
        created_dests[name] = existing

    # 3. Seed Package + Departure (Hito 2)
    if not pkg_dao.get_all_packages():
        pkg = TravelPackage(
            name="Travesía Andina",
            description="Circuito turístico conectando Santiago, Mendoza y Buenos Aires",
        )
        pkg.add_stop(created_dests["Santiago"], visit_order=1, stay_days=2)
        pkg.add_stop(created_dests["Mendoza"], visit_order=2, stay_days=3)
        pkg.add_stop(created_dests["Buenos Aires"], visit_order=3, stay_days=3)
        pkg.validate_itinerary()
        pkg = pkg_dao.create_package_with_stops(pkg)

        # Departure with 3 spots (matches PDF capacity challenge)
        departure = PackageDeparture(
            package=pkg,
            start_date=date(2026, 7, 15),
            end_date=date(2026, 7, 23),
            offer_price=450.0,
            total_spots=3,
        )
        departure.validate()
        departure = pkg_dao.create_departure(departure)

        # 4. Seed Ana's Booking for 2 passengers + initial stage progress (Hito 3)
        booking = Booking(user=ana, departure=departure)
        booking.add_passenger(Passenger(full_name="Ana Pérez", identity_document="18.456.789-0"))
        booking.add_passenger(Passenger(full_name="Carlos Muñoz", identity_document="19.123.456-K"))
        booking.validate()
        booking = booking_dao.create_booking_transaction(booking)

        # Mark first stop as COMPLETED for Ana's passengers as demo progress
        first_stop = pkg.get_itinerary()[0]
        for p in booking.passengers:
            booking_dao.update_stage_progress(p.id, first_stop.id, "COMPLETED")


if __name__ == "__main__":
    seed_initial_data()
    print("Semillas cargadas exitosamente.")
    print("Credenciales de prueba:")
    print("  ADMIN   -> admin@viajesaventura.cl / admin123")
    print("  CLIENTE -> ana@cliente.cl / ana123")