from typing import Optional
import bcrypt


class User:
    """Domain class representing a system User (Admin or Client)."""

    VALID_ROLES = ("ADMIN", "CLIENT")

    def __init__(
        self,
        full_name: str,
        email: str,
        password_hash: str,
        role: str = "CLIENT",
        phone: Optional[str] = None,
        id: Optional[int] = None,
    ):
        self.id: Optional[int] = id
        self.full_name: str = full_name
        self.email: str = email
        self.phone: Optional[str] = phone
        self.password_hash: str = password_hash
        self.role: str = role.upper()

    def validate(self) -> None:
        if not self.full_name or not self.full_name.strip():
            raise ValueError("El nombre del usuario no puede estar vacío.")
        if len(self.full_name) > 100:
            raise ValueError("El nombre del usuario no puede superar los 100 caracteres.")
        if not self.email or "@" not in self.email:
            raise ValueError("Debe ingresar un correo electrónico válido.")
        if len(self.email) > 120:
            raise ValueError("El correo electrónico no puede superar los 120 caracteres.")
        if not self.password_hash or not self.password_hash.strip():
            raise ValueError("La contraseña encriptada no puede estar vacía.")
        if self.role not in self.VALID_ROLES:
            raise ValueError(f"Rol inválido '{self.role}'. Debe ser ADMIN o CLIENT.")

    @staticmethod
    def hash_password(plain_password: str) -> str:
        """Generates a secure bcrypt hash from a plain text password."""
        if not plain_password or len(plain_password) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    def authenticate(self, plain_password: str) -> bool:
        """Verifies a plain password against the stored bcrypt hash."""
        if not plain_password or not self.password_hash:
            return False
        try:
            return bcrypt.checkpw(
                plain_password.encode("utf-8"),
                self.password_hash.encode("utf-8"),
            )
        except ValueError:
            return False

    def __str__(self) -> str:
        return f"ID: {self.id} | {self.full_name} | Rol: {self.role}"