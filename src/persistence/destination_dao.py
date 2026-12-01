from typing import List, Optional
from domain.destination import Destination
from persistence.connection import open_connection, sql_placeholder


class DestinationDAO:
    """Data Access Object for managing Destination persistence in SQLite and MySQL."""

    def create(self, destination: Destination) -> Destination:
        ph = sql_placeholder()
        query = f"""
            INSERT INTO destinations (name, country, description, base_cost, active)
            VALUES ({ph}, {ph}, {ph}, {ph}, {ph})
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                query,
                (
                    destination.name,
                    destination.country,
                    destination.description,
                    destination.base_cost,
                    1 if destination.active else 0,
                ),
            )
            connection.commit()
            destination.id = cursor.lastrowid
            return destination
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    def get_by_id(self, destination_id: int) -> Optional[Destination]:
        ph = sql_placeholder()
        query = f"""
            SELECT destination_id, name, country, description, base_cost, active
            FROM destinations
            WHERE destination_id = {ph}
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query, (destination_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return self._row_to_entity(row)
        finally:
            cursor.close()
            connection.close()

    def get_by_name_and_country(self, name: str, country: str) -> Optional[Destination]:
        ph = sql_placeholder()
        query = f"""
            SELECT destination_id, name, country, description, base_cost, active
            FROM destinations
            WHERE LOWER(name) = LOWER({ph}) AND LOWER(country) = LOWER({ph})
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query, (name.strip(), country.strip()))
            row = cursor.fetchone()
            if row is None:
                return None
            return self._row_to_entity(row)
        finally:
            cursor.close()
            connection.close()

    def get_all(self, only_active: bool = True) -> List[Destination]:
        query = """
            SELECT destination_id, name, country, description, base_cost, active
            FROM destinations
        """
        if only_active:
            query += " WHERE active = 1"
        query += " ORDER BY destination_id ASC"

        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            return [self._row_to_entity(row) for row in rows]
        finally:
            cursor.close()
            connection.close()

    def update(self, destination: Destination) -> bool:
        ph = sql_placeholder()
        query = f"""
            UPDATE destinations
            SET name = {ph}, country = {ph}, description = {ph}, base_cost = {ph}, active = {ph}
            WHERE destination_id = {ph}
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                query,
                (
                    destination.name,
                    destination.country,
                    destination.description,
                    destination.base_cost,
                    1 if destination.active else 0,
                    destination.id,
                ),
            )
            connection.commit()
            return cursor.rowcount > 0
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    def has_associated_packages(self, destination_id: int) -> bool:
        """Checks if the destination is used in any package itinerary (Hito 1 rule)."""
        ph = sql_placeholder()
        query = f"""
            SELECT COUNT(*)
            FROM package_destinations
            WHERE destination_id = {ph}
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query, (destination_id,))
            count = cursor.fetchone()[0]
            return count > 0
        finally:
            cursor.close()
            connection.close()

    def delete_physical(self, destination_id: int) -> bool:
        ph = sql_placeholder()
        query = f"DELETE FROM destinations WHERE destination_id = {ph}"
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query, (destination_id,))
            connection.commit()
            return cursor.rowcount > 0
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def _row_to_entity(row) -> Destination:
        return Destination(
            id=row[0],
            name=row[1],
            country=row[2],
            description=row[3],
            base_cost=float(row[4]),
            active=bool(row[5]),
        )