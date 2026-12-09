from datetime import datetime
from typing import List, Optional
from domain.booking import Booking
from domain.passenger import Passenger
from domain.stage_progress import StageProgress
from persistence.connection import open_connection, sql_placeholder
from persistence.package_dao import PackageDAO
from persistence.user_dao import UserDAO


class BookingDAO:
    """Transactional DAO for Bookings, Passengers, Spot updates, and StageProgress."""

    def __init__(self):
        self.user_dao = UserDAO()
        self.package_dao = PackageDAO()

    def create_booking_transaction(self, booking: Booking) -> Booking:
        """
        Atomically:
        1. Deducts spots from package_departures (verifying availability)
        2. Inserts booking
        3. Inserts passengers
        4. Creates initial 'PENDING' stage_progress rows for every passenger and stop
        """
        ph = sql_placeholder()
        connection = open_connection()
        cursor = connection.cursor()
        try:
            # Re-check current available spots inside the transaction
            cursor.execute(
                f"SELECT available_spots FROM package_departures WHERE departure_id = {ph}",
                (booking.departure.id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("La salida seleccionada ya no existe.")
            current_spots = int(row[0])
            needed = len(booking.passengers)
            if current_spots < needed:
                raise ValueError(
                    f"No hay cupos suficientes. Solicitados: {needed}, Disponibles: {current_spots}."
                )

            new_spots = current_spots - needed
            cursor.execute(
                f"UPDATE package_departures SET available_spots = {ph} WHERE departure_id = {ph}",
                (new_spots, booking.departure.id),
            )
            booking.departure.available_spots = new_spots

            booking_date_str = booking.booking_date.strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute(
                f"""
                INSERT INTO bookings (user_id, departure_id, booking_date, contracted_unit_price, total_paid, status)
                VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph})
                """,
                (
                    booking.user.id,
                    booking.departure.id,
                    booking_date_str,
                    booking.contracted_unit_price,
                    booking.total_paid,
                    booking.status,
                ),
            )
            booking.id = cursor.lastrowid

            stops = booking.departure.package.get_itinerary()
            for passenger in booking.passengers:
                cursor.execute(
                    f"""
                    INSERT INTO passengers (booking_id, full_name, identity_document)
                    VALUES ({ph}, {ph}, {ph})
                    """,
                    (booking.id, passenger.full_name, passenger.identity_document),
                )
                passenger.id = cursor.lastrowid
                passenger.booking_id = booking.id

                for stop in stops:
                    cursor.execute(
                        f"""
                        INSERT INTO stage_progress (passenger_id, package_destination_id, stage_status, updated_at)
                        VALUES ({ph}, {ph}, {ph}, {ph})
                        """,
                        (passenger.id, stop.id, "PENDING", booking_date_str),
                    )

            connection.commit()
            return booking
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    def get_bookings_by_user(self, user_id: int) -> List[Booking]:
        ph = sql_placeholder()
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"SELECT booking_id FROM bookings WHERE user_id = {ph} ORDER BY booking_date DESC",
                (user_id,),
            )
            ids = [r[0] for r in cursor.fetchall()]
        finally:
            cursor.close()
            connection.close()

        return [self.get_booking_by_id(bid) for bid in ids if self.get_booking_by_id(bid) is not None]

    def get_all_bookings(self) -> List[Booking]:
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT booking_id FROM bookings ORDER BY booking_date DESC")
            ids = [r[0] for r in cursor.fetchall()]
        finally:
            cursor.close()
            connection.close()

        return [self.get_booking_by_id(bid) for bid in ids if self.get_booking_by_id(bid) is not None]

    def get_booking_by_id(self, booking_id: int) -> Optional[Booking]:
        ph = sql_placeholder()
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"""
                SELECT booking_id, user_id, departure_id, booking_date, contracted_unit_price, total_paid, status
                FROM bookings WHERE booking_id = {ph}
                """,
                (booking_id,),
            )
            row = cursor.fetchone()
            if not row:
                return None

            user = self.user_dao.get_by_id(row[1])
            departure = self.package_dao.get_departure_by_id(row[2])

            cursor.execute(
                f"SELECT passenger_id, full_name, identity_document FROM passengers WHERE booking_id = {ph}",
                (booking_id,),
            )
            passengers = [
                Passenger(id=p[0], booking_id=booking_id, full_name=p[1], identity_document=p[2])
                for p in cursor.fetchall()
            ]

            b_date = row[3] if isinstance(row[3], datetime) else datetime.fromisoformat(str(row[3]))
            return Booking(
                id=row[0],
                user=user,
                departure=departure,
                booking_date=b_date,
                contracted_unit_price=float(row[4]),
                total_paid=float(row[5]),
                status=row[6],
                passengers=passengers,
            )
        finally:
            cursor.close()
            connection.close()

    def get_progress_by_booking(self, booking_id: int) -> List[StageProgress]:
        booking = self.get_booking_by_id(booking_id)
        if not booking:
            return []

        stop_map = {s.id: s for s in booking.departure.package.get_itinerary()}
        passenger_map = {p.id: p for p in booking.passengers}

        ph = sql_placeholder()
        connection = open_connection()
        cursor = connection.cursor()
        try:
            results: List[StageProgress] = []
            for p_id, passenger in passenger_map.items():
                cursor.execute(
                    f"""
                    SELECT package_destination_id, stage_status, updated_at
                    FROM stage_progress
                    WHERE passenger_id = {ph}
                    """,
                    (p_id,),
                )
                for r in cursor.fetchall():
                    stop = stop_map.get(r[0])
                    if stop:
                        upd = (
                            r[2]
                            if isinstance(r[2], datetime)
                            else (datetime.fromisoformat(str(r[2])) if r[2] else None)
                        )
                        results.append(
                            StageProgress(passenger=passenger, stop=stop, stage_status=r[1], updated_at=upd)
                        )
            results.sort(key=lambda sp: (sp.passenger.id, sp.stop.visit_order))
            return results
        finally:
            cursor.close()
            connection.close()

    def update_stage_progress(
        self, passenger_id: int, package_destination_id: int, new_status: str
    ) -> bool:
        ph = sql_placeholder()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"""
                UPDATE stage_progress
                SET stage_status = {ph}, updated_at = {ph}
                WHERE passenger_id = {ph} AND package_destination_id = {ph}
                """,
                (new_status.upper(), now_str, passenger_id, package_destination_id),
            )
            updated = cursor.rowcount > 0

            # Auto-update booking status based on stage completion
            cursor.execute(
                f"SELECT booking_id FROM passengers WHERE passenger_id = {ph}", (passenger_id,)
            )
            p_row = cursor.fetchone()
            if p_row:
                booking_id = p_row[0]
                cursor.execute(
                    f"""
                    SELECT sp.stage_status
                    FROM stage_progress sp
                    INNER JOIN passengers p ON sp.passenger_id = p.passenger_id
                    WHERE p.booking_id = {ph}
                    """,
                    (booking_id,),
                )
                all_statuses = [s[0] for s in cursor.fetchall()]
                if all_statuses and all(st == "COMPLETED" for st in all_statuses):
                    cursor.execute(
                        f"UPDATE bookings SET status = 'COMPLETED' WHERE booking_id = {ph}",
                        (booking_id,),
                    )
                elif any(st in ("IN_PROGRESS", "COMPLETED") for st in all_statuses):
                    cursor.execute(
                        f"UPDATE bookings SET status = 'IN_PROGRESS' WHERE booking_id = {ph}",
                        (booking_id,),
                    )

            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()