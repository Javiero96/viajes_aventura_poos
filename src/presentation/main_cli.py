from datetime import date
import getpass
from typing import List, Tuple
from persistence.connection import get_engine
from persistence.seed_data import seed_initial_data
from service.auth_service import AuthService
from service.destination_service import DestinationService
from service.travel_service import TravelService


class MainCLI:
    """Unified Presentation layer (CLI) with Login, Admin, and Client menus."""

    def __init__(
        self,
        auth_service: AuthService = None,
        destination_service: DestinationService = None,
        travel_service: TravelService = None,
    ):
        self.auth = auth_service if auth_service is not None else AuthService()
        self.dest_service = (
            destination_service if destination_service is not None else DestinationService()
        )
        self.travel_service = (
            travel_service if travel_service is not None else TravelService(self.auth)
        )

    def run(self) -> None:
        while True:
            if self.auth.current_user is None:
                should_exit = self._show_public_menu()
                if should_exit:
                    break
            elif self.auth.current_user.role == "ADMIN":
                self._show_admin_menu()
            else:
                self._show_client_menu()

    # =========================================================================
    # PUBLIC MENU (LOGIN / REGISTER)
    # =========================================================================
    def _show_public_menu(self) -> bool:
        print("\n" + "=" * 58)
        print(f" VIAJES AVENTURA - SISTEMA INTEGRADO [{get_engine().upper()}]")
        print("=" * 58)
        print("1. Iniciar sesión")
        print("2. Registrarse como nuevo cliente")
        print("3. Ver destinos disponibles (consulta pública)")
        print("4. Ver paquetes y salidas disponibles (consulta pública)")
        print("5. Inicializar datos base del sistema")
        print("0. Salir")

        option = input("\nSeleccione una opción: ").strip()

        try:
            if option == "1":
                self._handle_login()
            elif option == "2":
                self._handle_register_client()
            elif option == "3":
                self._handle_list_destinations(include_retired=False)
            elif option == "4":
                self._handle_list_departures()
            elif option == "5":
                seed_initial_data()
                print("[OK] Datos base verificados/cargados correctamente.")
            elif option == "0":
                print("Saliendo de Viajes Aventura. ¡Hasta pronto!")
                return True
            else:
                print("[ERROR] Opción inválida. Elija entre 0 y 5.")
        except (ValueError, PermissionError) as err:
            print(f"[AVISO] {err}")
        except Exception as ex:
            print(f"[ERROR INESPERADO] {ex}")

        return False

    def _handle_login(self) -> None:
        print("\n--- Iniciar Sesión ---")
        email = input("Correo electrónico: ").strip()
        password = getpass.getpass("Contraseña (oculta al escribir): ").strip()
        user = self.auth.login(email, password)
        print(f"[OK] Sesión iniciada como {user.full_name} (Rol: {user.role}).")

    def _handle_register_client(self) -> None:
        print("\n--- Registro de Nuevo Cliente ---")
        full_name = input("Nombre completo: ")
        email = input("Correo electrónico: ")
        phone = input("Teléfono (opcional): ")
        password = getpass.getpass("Contraseña (mínimo 6 caracteres, oculta al escribir): ")
        confirm_password = getpass.getpass("Confirme su contraseña: ")

        if password != confirm_password:
            raise ValueError("Las contraseñas ingresadas no coinciden.")

        user = self.auth.register_client(full_name, email, password, phone)
        print(f"[OK] Cuenta creada exitosamente para {user.full_name}. Ya puede iniciar sesión.")

    # =========================================================================
    # ADMIN MENU
    # =========================================================================
    def _show_admin_menu(self) -> None:
        user = self.auth.current_user
        print("\n" + "=" * 58)
        print(f" PANEL ADMINISTRADOR - {user.full_name} [{get_engine().upper()}]")
        print("=" * 58)
        print("1. [Destinos] Registrar nuevo destino")
        print("2. [Destinos] Listar todos los destinos (activos y retirados)")
        print("3. [Destinos] Modificar destino")
        print("4. [Destinos] Eliminar o retirar destino")
        print("5. [Paquetes] Crear paquete turístico con itinerario")
        print("6. [Paquetes] Programar nueva salida (fechas, precio y cupos)")
        print("7. [Paquetes] Listar salidas programadas")
        print("8. [Reservas] Consultar todas las reservas y pasajeros")
        print("9. [Seguimiento] Actualizar avance de etapa de un pasajero")
        print("0. Cerrar sesión")

        option = input("\nSeleccione una opción: ").strip()

        try:
            if option == "1":
                self._handle_create_destination()
            elif option == "2":
                self._handle_list_destinations(include_retired=True)
            elif option == "3":
                self._handle_update_destination()
            elif option == "4":
                self._handle_delete_or_retire_destination()
            elif option == "5":
                self._handle_create_package()
            elif option == "6":
                self._handle_schedule_departure()
            elif option == "7":
                self._handle_list_departures()
            elif option == "8":
                self._handle_list_bookings(is_admin=True)
            elif option == "9":
                self._handle_update_stage_progress()
            elif option == "0":
                self.auth.logout()
                print("[OK] Sesión cerrada.")
            else:
                print("[ERROR] Opción inválida. Elija entre 0 y 9.")
        except (ValueError, PermissionError) as err:
            print(f"[AVISO] {err}")
        except Exception as ex:
            print(f"[ERROR INESPERADO] {ex}")

    # =========================================================================
    # CLIENT MENU
    # =========================================================================
    def _show_client_menu(self) -> None:
        user = self.auth.current_user
        print("\n" + "=" * 58)
        print(f" PORTAL CLIENTE - {user.full_name} [{get_engine().upper()}]")
        print("=" * 58)
        print("1. Consultar destinos disponibles")
        print("2. Consultar paquetes y salidas disponibles")
        print("3. Realizar una reserva")
        print("4. Consultar mis reservas y pasajeros")
        print("5. Consultar avance de etapas de mi viaje")
        print("0. Cerrar sesión")

        option = input("\nSeleccione una opción: ").strip()

        try:
            if option == "1":
                self._handle_list_destinations(include_retired=False)
            elif option == "2":
                self._handle_list_departures()
            elif option == "3":
                self._handle_create_booking()
            elif option == "4":
                self._handle_list_bookings(is_admin=False)
            elif option == "5":
                self._handle_view_booking_progress()
            elif option == "0":
                self.auth.logout()
                print("[OK] Sesión cerrada.")
            else:
                print("[ERROR] Opción inválida. Elija entre 0 y 5.")
        except (ValueError, PermissionError) as err:
            print(f"[AVISO] {err}")
        except Exception as ex:
            print(f"[ERROR INESPERADO] {ex}")

    # =========================================================================
    # SHARED & SPECIFIC HANDLERS
    # =========================================================================
    def _handle_create_destination(self) -> None:
        self.auth.require_admin()
        print("\n--- Registrar Nuevo Destino ---")
        name = input("Nombre del destino: ")
        country = input("País: ")
        description = input("Descripción (opcional): ")
        base_cost = self._read_float("Costo base: ")
        created = self.dest_service.register_destination(name, country, base_cost, description)
        print(f"[OK] Destino registrado -> {created}")

    def _handle_list_destinations(self, include_retired: bool) -> None:
        title = "Catálogo Completo de Destinos" if include_retired else "Destinos Disponibles"
        print(f"\n--- {title} ---")
        destinations = self.dest_service.list_destinations(include_retired=include_retired)
        if not destinations:
            print("No hay destinos registrados.")
            return
        for d in destinations:
            desc = f" | {d.description}" if d.description else ""
            print(f"  {d}{desc}")

    def _handle_update_destination(self) -> None:
        self.auth.require_admin()
        print("\n--- Modificar Destino ---")
        dest_id = self._read_int("ID del destino a modificar: ")
        current = self.dest_service.find_destination(dest_id)
        print(f"Actual: {current}")

        name = input(f"Nuevo nombre [{current.name}]: ").strip() or current.name
        country = input(f"Nuevo país [{current.country}]: ").strip() or current.country
        description = (
            input(f"Nueva descripción [{current.description or ''}]: ").strip()
            or (current.description or "")
        )
        raw_cost = input(f"Nuevo costo base [{current.base_cost}]: ").strip()
        base_cost = current.base_cost if raw_cost == "" else self._parse_float(raw_cost)

        updated = self.dest_service.update_destination(dest_id, name, country, base_cost, description)
        print(f"[OK] Destino actualizado -> {updated}")

    def _handle_delete_or_retire_destination(self) -> None:
        self.auth.require_admin()
        print("\n--- Eliminar o Retirar Destino ---")
        dest_id = self._read_int("ID del destino a eliminar/retirar: ")
        action, dest = self.dest_service.remove_or_retire_destination(dest_id)
        if action == "RETIRED":
            print(
                f"[OK] '{dest.name}' participa en paquetes existentes, por lo que fue RETIRADO "
                "(baja lógica) para conservar el historial."
            )
        else:
            print(f"[OK] '{dest.name}' no tenía historial asociado y fue ELIMINADO.")

    def _handle_create_package(self) -> None:
        self.auth.require_admin()
        print("\n--- Crear Paquete Turístico ---")
        self._handle_list_destinations(include_retired=False)
        name = input("\nNombre del paquete: ")
        description = input("Descripción del paquete: ")

        count = self._read_int("¿Cuántos destinos tendrá el itinerario? (mínimo 2): ")
        if count < 2:
            raise ValueError("Un paquete debe tener al menos 2 destinos.")

        stops_input: List[Tuple[int, int, int]] = []
        for idx in range(1, count + 1):
            print(f"  Etapa #{idx}:")
            dest_id = self._read_int("    ID del destino: ")
            stay_days = self._read_int("    Días de estadía: ")
            stops_input.append((dest_id, idx, stay_days))

        pkg = self.travel_service.create_package(name, description, stops_input)
        print(f"[OK] Paquete creado exitosamente -> {pkg}")
        print(f"     Costo base referencial sugerido: ${pkg.calculate_suggested_cost():,.2f}")

    def _handle_schedule_departure(self) -> None:
        self.auth.require_admin()
        print("\n--- Programar Salida de Paquete ---")
        packages = self.travel_service.package_dao.get_all_packages()
        if not packages:
            print("No hay paquetes creados. Cree un paquete primero.")
            return
        for p in packages:
            print(f"  {p}")

        pkg_id = self._read_int("\nID del paquete a ofertar: ")
        start_str = input("Fecha de inicio (YYYY-MM-DD): ").strip()
        end_str = input("Fecha de término (YYYY-MM-DD): ").strip()
        try:
            start_dt = date.fromisoformat(start_str)
            end_dt = date.fromisoformat(end_str)
        except ValueError:
            raise ValueError("Formato de fecha inválido. Use YYYY-MM-DD (ej. 2026-08-10).")

        price = self._read_float("Precio oferta por persona: ")
        spots = self._read_int("Cupos totales disponibles: ")

        departure = self.travel_service.schedule_departure(pkg_id, start_dt, end_dt, price, spots)
        print(f"[OK] Salida publicada -> {departure}")

    def _handle_list_departures(self) -> None:
        print("\n--- Paquetes y Salidas Programadas ---")
        departures = self.travel_service.list_departures()
        if not departures:
            print("No hay salidas programadas actualmente.")
            return
        for dep in departures:
            print(f"\n  {dep}")
            stops_text = " -> ".join(
                f"{s.visit_order}. {s.destination.name} ({s.stay_days}d)"
                for s in dep.package.get_itinerary()
            )
            print(f"     Itinerario: {stops_text}")

    def _handle_create_booking(self) -> None:
        self.auth.require_client()
        print("\n--- Realizar Nueva Reserva ---")
        self._handle_list_departures()
        dep_id = self._read_int("\nIngrese el ID de la salida que desea reservar: ")
        qty = self._read_int("¿Para cuántos pasajeros desea reservar?: ")
        if qty < 1:
            raise ValueError("Debe registrar al menos 1 pasajero.")

        passengers_data: List[Tuple[str, str]] = []
        for i in range(1, qty + 1):
            print(f"  Datos del Pasajero #{i}:")
            p_name = input("    Nombre completo: ")
            p_doc = input("    RUT / Pasaporte / Documento: ")
            passengers_data.append((p_name, p_doc))

        booking = self.travel_service.create_booking(dep_id, passengers_data)
        print(f"\n[OK] ¡Reserva confirmada! -> {booking}")

    def _handle_list_bookings(self, is_admin: bool) -> None:
        title = "Todas las Reservas del Sistema" if is_admin else "Mis Reservas e Historial"
        print(f"\n--- {title} ---")
        bookings = self.travel_service.list_my_bookings()
        if not bookings:
            print("No se encontraron reservas registradas.")
            return
        for b in bookings:
            print(f"\n  {b}")
            for p in b.passengers:
                masked_doc = self._mask_document(p.identity_document)
                print(f"     - Pasajero ID: {p.id} | {p.full_name} (Doc: {masked_doc})")

    def _handle_view_booking_progress(self) -> None:
        print("\n--- Consultar Avance de Etapas del Viaje ---")
        self._handle_list_bookings(is_admin=False)
        booking_id = self._read_int("\nIngrese el ID de la reserva para ver su avance: ")
        progress_list = self.travel_service.get_booking_progress(booking_id)
        if not progress_list:
            print("No hay registros de avance para esta reserva.")
            return
        print(f"\nDetalle de avance para Reserva #{booking_id}:")
        for sp in progress_list:
            print(f"  * {sp}")

    def _handle_update_stage_progress(self) -> None:
        self.auth.require_admin()
        print("\n--- Actualizar Avance de Viaje (Administrador) ---")
        self._handle_list_bookings(is_admin=True)
        booking_id = self._read_int("\nIngrese el ID de la reserva a gestionar: ")
        progress_list = self.travel_service.get_booking_progress(booking_id)
        if not progress_list:
            print("No hay etapas registradas para esta reserva.")
            return

        print("\nEtapas actuales por pasajero:")
        for sp in progress_list:
            print(
                f"  [Pasajero ID: {sp.passenger.id} | Etapa ID: {sp.stop.id}] "
                f"{sp.passenger.full_name} -> {sp.stop.destination.name} ({sp.stage_status})"
            )

        passenger_id = self._read_int("\nID del pasajero: ")
        stop_id = self._read_int("ID de la etapa (Etapa ID): ")
        new_status = input("Nuevo estado (PENDING / IN_PROGRESS / COMPLETED): ").strip().upper()

        self.travel_service.update_passenger_stage(passenger_id, stop_id, new_status)
        print("[OK] Avance de etapa actualizado correctamente.")

    # =========================================================================
    # INPUT & PRIVACY HELPERS
    # =========================================================================
    @staticmethod
    def _mask_document(doc: str) -> str:
        """Masks sensitive identity documents on screen, showing only the last 4 characters."""
        clean = doc.strip()
        if len(clean) <= 4:
            return "****"
        return "*" * (len(clean) - 4) + clean[-4:]

    @staticmethod
    def _read_int(prompt: str) -> int:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            raise ValueError("Debe ingresar un número entero válido.")

    @staticmethod
    def _read_float(prompt: str) -> float:
        raw = input(prompt).strip()
        return MainCLI._parse_float(raw)

    @staticmethod
    def _parse_float(raw: str) -> float:
        try:
            return float(raw)
        except ValueError:
            raise ValueError("Debe ingresar un valor numérico válido.")