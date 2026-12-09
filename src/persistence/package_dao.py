from datetime import date, datetime
from typing import List, Optional
from domain.destination import Destination
from domain.itinerary_stop import ItineraryStop
from domain.package_departure import PackageDeparture
from domain.travel_package import TravelPackage
from persistence.connection import open_connection, sql_placeholder


class PackageDAO:
    """Data Access Object for TravelPackage, ItineraryStops, and PackageDepartures."""

    def create_package_with_stops(self, package: TravelPackage) -> TravelPackage:
        ph = sql_placeholder()
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"INSERT INTO packages (name, description, active) VALUES ({ph}, {ph}, {ph})",
                (package.name, package.description, 1 if package.active else 0),
            )
            package.id = cursor.lastrowid

            for stop in package.get_itinerary():
                cursor.execute(
                    f"""
                    INSERT INTO package_destinations (package_id, destination_id, visit_order, stay_days)
                    VALUES ({ph}, {ph}, {ph}, {ph})
                    """,
                    (package.id, stop.destination.id, stop.visit_order, stop.stay_days),
                )
                stop.id = cursor.lastrowid
                stop.package_id = package.id

            connection.commit()
            return package
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    def get_package_by_id(self, package_id: int) -> Optional[TravelPackage]:
        ph = sql_placeholder()
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"SELECT package_id, name, description, active FROM packages WHERE package_id = {ph}",
                (package_id,),
            )
            pkg_row = cursor.fetchone()
            if not pkg_row:
                return None

            cursor.execute(
                f"""
                SELECT pd.package_destination_id, pd.visit_order, pd.stay_days,
                       d.destination_id, d.name, d.country, d.description, d.base_cost, d.active
                FROM package_destinations pd
                INNER JOIN destinations d ON pd.destination_id = d.destination_id
                WHERE pd.package_id = {ph}
                ORDER BY pd.visit_order ASC
                """,
                (package_id,),
            )
            stops = []
            for r in cursor.fetchall():
                dest = Destination(
                    id=r[3], name=r[4], country=r[5], description=r[6], base_cost=float(r[7]), active=bool(r[8])
                )
                stops.append(
                    ItineraryStop(id=r[0], package_id=package_id, destination=dest, visit_order=r[1], stay_days=r[2])
                )

            return TravelPackage(
                id=pkg_row[0], name=pkg_row[1], description=pkg_row[2], active=bool(pkg_row[3]), stops=stops
            )
        finally:
            cursor.close()
            connection.close()

    def get_all_packages(self) -> List[TravelPackage]:
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT package_id FROM packages WHERE active = 1 ORDER BY package_id ASC")
            ids = [row[0] for row in cursor.fetchall()]
        finally:
            cursor.close()
            connection.close()

        return [self.get_package_by_id(pid) for pid in ids if self.get_package_by_id(pid) is not None]

    def create_departure(self, departure: PackageDeparture) -> PackageDeparture:
        ph = sql_placeholder()
        query = f"""
            INSERT INTO package_departures (package_id, start_date, end_date, offer_price, total_spots, available_spots)
            VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph})
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                query,
                (
                    departure.package.id,
                    str(departure.start_date),
                    str(departure.end_date),
                    departure.offer_price,
                    departure.total_spots,
                    departure.available_spots,
                ),
            )
            connection.commit()
            departure.id = cursor.lastrowid
            return departure
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    def get_departure_by_id(self, departure_id: int) -> Optional[PackageDeparture]:
        ph = sql_placeholder()
        query = f"""
            SELECT departure_id, package_id, start_date, end_date, offer_price, total_spots, available_spots
            FROM package_departures
            WHERE departure_id = {ph}
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query, (departure_id,))
            row = cursor.fetchone()
            if not row:
                return None
            package = self.get_package_by_id(row[1])
            return PackageDeparture(
                id=row[0],
                package=package,
                start_date=self._parse_date(row[2]),
                end_date=self._parse_date(row[3]),
                offer_price=float(row[4]),
                total_spots=int(row[5]),
                available_spots=int(row[6]),
            )
        finally:
            cursor.close()
            connection.close()

    def get_available_departures(self) -> List[PackageDeparture]:
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT departure_id FROM package_departures ORDER BY start_date ASC")
            ids = [r[0] for r in cursor.fetchall()]
        finally:
            cursor.close()
            connection.close()

        return [self.get_departure_by_id(did) for did in ids if self.get_departure_by_id(did) is not None]

    @staticmethod
    def _parse_date(value) -> date:
        if isinstance(value, date) and not isinstance(value, datetime):
            return value
        if isinstance(value, datetime):
            return value.date()
        return date.fromisoformat(str(value)[:10])