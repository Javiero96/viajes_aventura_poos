from service.destination_service import DestinationService
from persistence.connection import get_engine


class DestinationCLI:
    """Presentation layer (CLI) for Destination CRUD operations."""

    def __init__(self, service: DestinationService = None):
        self.service = service if service is not None else DestinationService()

    def run(self) -> None:
        while True:
            print("\n" + "=" * 56)
            print(f" VIAJES AVENTURA - GESTIÓN DE DESTINOS [{get_engine().upper()}]")
            print("=" * 56)
            print("1. Registrar nuevo destino")
            print("2. Listar destinos disponibles")
            print("3. Listar todos los destinos (incluyendo retirados)")
            print("4. Modificar destino")
            print("5. Eliminar o retirar destino")
            print("6. Cargar destinos de ejemplo (Santiago, Buenos Aires, Mendoza)")
            print("0. Salir")

            option = input("\nSeleccione una opción: ").strip()

            try:
                if option == "1":
                    self._handle_create()
                elif option == "2":
                    self._handle_list(include_retired=False)
                elif option == "3":
                    self._handle_list(include_retired=True)
                elif option == "4":
                    self._handle_update()
                elif option == "5":
                    self._handle_delete_or_retire()
                elif option == "6":
                    self._handle_seed_samples()
                elif option == "0":
                    print("Saliendo de Viajes Aventura. ¡Hasta pronto!")
                    break
                else:
                    print("[ERROR] Opción inválida. Por favor elija entre 0 y 6.")
            except ValueError as ve:
                print(f"[ERROR DE VALIDACIÓN] {ve}")
            except Exception as ex:
                print(f"[ERROR INESPERADO] {ex}")

    def _handle_create(self) -> None:
        print("\n--- Registrar Nuevo Destino ---")
        name = input("Nombre del destino: ")
        country = input("País: ")
        description = input("Descripción (opcional): ")
        raw_cost = input("Costo base: ").strip()

        try:
            base_cost = float(raw_cost)
        except ValueError:
            raise ValueError("El costo base debe ser un valor numérico válido.")

        created = self.service.register_destination(name, country, base_cost, description)
        print(f"[OK] Destino registrado exitosamente -> {created}")

    def _handle_list(self, include_retired: bool) -> None:
        title = "Todos los Destinos" if include_retired else "Destinos Disponibles"
        print(f"\n--- {title} ---")
        destinations = self.service.list_destinations(include_retired=include_retired)
        if not destinations:
            print("No se encontraron destinos registrados.")
            return
        for dest in destinations:
            desc_text = f" | Desc: {dest.description}" if dest.description else ""
            print(f"  {dest}{desc_text}")

    def _handle_update(self) -> None:
        print("\n--- Modificar Destino ---")
        dest_id = self._read_int("Ingrese el ID del destino a modificar: ")
        current = self.service.find_destination(dest_id)
        print(f"Datos actuales: {current}")

        name = input(f"Nuevo nombre [{current.name}]: ").strip() or current.name
        country = input(f"Nuevo país [{current.country}]: ").strip() or current.country
        description = (
            input(f"Nueva descripción [{current.description or ''}]: ").strip()
            or (current.description or "")
        )
        raw_cost = input(f"Nuevo costo base [{current.base_cost}]: ").strip()

        if raw_cost == "":
            base_cost = current.base_cost
        else:
            try:
                base_cost = float(raw_cost)
            except ValueError:
                raise ValueError("El costo base debe ser un valor numérico válido.")

        updated = self.service.update_destination(dest_id, name, country, base_cost, description)
        print(f"[OK] Destino actualizado -> {updated}")

    def _handle_delete_or_retire(self) -> None:
        print("\n--- Eliminar o Retirar Destino ---")
        dest_id = self._read_int("Ingrese el ID del destino a eliminar/retirar: ")
        action, destination = self.service.remove_or_retire_destination(dest_id)
        if action == "RETIRED":
            print(
                f"[OK] El destino '{destination.name}' tiene paquetes asociados, "
                "por lo que fue RETIRADO (baja lógica) para conservar el historial de viajes."
            )
        else:
            print(
                f"[OK] El destino '{destination.name}' no tenía historial asociado y fue ELIMINADO."
            )

    def _handle_seed_samples(self) -> None:
        samples = [
            ("Santiago", "Chile", 150.0, "Capital y puerta de entrada a los Andes"),
            ("Buenos Aires", "Argentina", 180.0, "Tango, cultura y gastronomía"),
            ("Mendoza", "Argentina", 160.0, "Ruta del vino al pie de la cordillera"),
        ]
        for name, country, cost, desc in samples:
            try:
                created = self.service.register_destination(name, country, cost, desc)
                print(f"[OK] Agregado -> {created}")
            except ValueError as e:
                print(f"[OMITIDO] {e}")

    @staticmethod
    def _read_int(prompt: str) -> int:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            raise ValueError("El ID debe ser un número entero válido.")