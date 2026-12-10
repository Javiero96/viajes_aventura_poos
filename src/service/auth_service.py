from typing import Optional
from domain.user import User
from persistence.user_dao import UserDAO


class AuthService:
    """Handles user registration, secure login, and role-based permission checks."""

    def __init__(self, user_dao: UserDAO = None):
        self.user_dao = user_dao if user_dao is not None else UserDAO()
        self.current_user: Optional[User] = None

    def register_client(self, full_name: str, email: str, plain_password: str, phone: str = "") -> User:
        if self.user_dao.get_by_email(email) is not None:
            raise ValueError(f"El correo '{email}' ya se encuentra registrado.")

        password_hash = User.hash_password(plain_password)
        user = User(
            full_name=full_name.strip(),
            email=email.strip().lower(),
            password_hash=password_hash,
            role="CLIENT",
            phone=phone.strip() if phone else None,
        )
        user.validate()
        return self.user_dao.create(user)

    def login(self, email: str, plain_password: str) -> User:
        user = self.user_dao.get_by_email(email)
        if user is None or not user.authenticate(plain_password):
            raise ValueError("Credenciales inválidas. Verifique su correo y contraseña.")
        self.current_user = user
        return user

    def logout(self) -> None:
        self.current_user = None

    def require_authenticated(self) -> User:
        if self.current_user is None:
            raise PermissionError("Debe iniciar sesión para realizar esta acción.")
        return self.current_user

    def require_admin(self) -> User:
        user = self.require_authenticated()
        if user.role != "ADMIN":
            raise PermissionError("Acceso denegado: esta acción requiere permisos de ADMINISTRADOR.")
        return user

    def require_client(self) -> User:
        user = self.require_authenticated()
        if user.role != "CLIENT":
            raise PermissionError("Acceso denegado: esta acción es exclusiva para CLIENTES.")
        return user