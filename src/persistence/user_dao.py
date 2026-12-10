from typing import Optional
from domain.user import User
from persistence.connection import open_connection, sql_placeholder


class UserDAO:
    """Data Access Object for User authentication and registration."""

    def create(self, user: User) -> User:
        ph = sql_placeholder()
        query = f"""
            INSERT INTO users (full_name, email, phone, password_hash, role)
            VALUES ({ph}, {ph}, {ph}, {ph}, {ph})
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                query,
                (user.full_name, user.email.lower(), user.phone, user.password_hash, user.role),
            )
            connection.commit()
            user.id = cursor.lastrowid
            return user
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    def get_by_email(self, email: str) -> Optional[User]:
        ph = sql_placeholder()
        query = f"""
            SELECT user_id, full_name, email, phone, password_hash, role
            FROM users
            WHERE LOWER(email) = LOWER({ph})
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query, (email.strip(),))
            row = cursor.fetchone()
            return self._row_to_entity(row) if row else None
        finally:
            cursor.close()
            connection.close()

    def get_by_id(self, user_id: int) -> Optional[User]:
        ph = sql_placeholder()
        query = f"""
            SELECT user_id, full_name, email, phone, password_hash, role
            FROM users
            WHERE user_id = {ph}
        """
        connection = open_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(query, (user_id,))
            row = cursor.fetchone()
            return self._row_to_entity(row) if row else None
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def _row_to_entity(row) -> User:
        return User(
            id=row[0],
            full_name=row[1],
            email=row[2],
            phone=row[3],
            password_hash=row[4],
            role=row[5],
        )