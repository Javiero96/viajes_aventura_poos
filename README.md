# Viajes Aventura — Sistema de Gestión Turística

Sistema de gestión integral para la agencia de viajes **"Viajes Aventura"**, desarrollado en Python bajo una arquitectura limpia de cuatro capas con persistencia dual (**SQLite** y **MySQL**), autenticación segura y control de acceso basado en roles (`ADMIN` y `CLIENT`).

---

## Características Principales

* **Hito 1 — Gestión de Destinos:** CRUD completo de destinos turísticos con validación de datos y política de **baja lógica (retiro)** cuando un destino participa en paquetes existentes, preservando el historial de viajes anteriores.
* **Hito 2 — Paquetes Turísticos y Salidas:** Creación de paquetes combinando al menos dos destinos en orden de visita, junto con la programación de múltiples fechas de salida con precios y cupos independientes.
* **Hito 3 — Reservas, Pasajeros y Seguimiento:** Reserva transaccional con verificación y descuento de cupos, congelamiento del precio contratado, registro individual de pasajeros y seguimiento por etapas del itinerario (`PENDING`, `IN_PROGRESS`, `COMPLETED`).
* **Seguridad y Roles:** Encriptación de contraseñas mediante `PBKDF2-HMAC-SHA256` con *salt* aleatorio y validación de permisos por rol en la capa de servicio.

---

## Arquitectura del Proyecto

El código fuente sigue la separación de responsabilidades por capas (identificadores en inglés y mensajes de interfaz en español):

```text
viajes-aventura/
├── domain/                  # Entidades de dominio y reglas de negocio
│   ├── user.py
│   ├── destination.py
│   ├── itinerary_stop.py
│   ├── travel_package.py
│   ├── package_departure.py
│   ├── booking.py
│   ├── passenger.py
│   └── stage_progress.py
├── persistence/             # Conexión dual, DDL de tablas, DAOs y semillas
│   ├── connection.py
│   ├── database_setup.py
│   ├── destination_dao.py
│   ├── user_dao.py
│   ├── package_dao.py
│   ├── booking_dao.py
│   └── seed_data.py
├── service/                 # Casos de uso, permisos y coordinación transaccional
│   ├── auth_service.py
│   ├── destination_service.py
│   └── travel_service.py
├── presentation/            # Interfaz de consola (CLI) y manejo de entradas
│   └── main_cli.py
├── main.py                  # Punto de entrada principal
├── requirements.txt         # Dependencias del proyecto
├── .env.example             # Plantilla de variables de entorno
└── README.md                # Documentación de ejecución
```

---

## Requisitos Previos

* **Python 3.10** o superior.
* **MySQL Server 8.0+** (opcional, solo si se desea ejecutar con el motor MySQL; SQLite funciona de forma nativa sin instalación adicional).

---

## Instalación y Configuración

1. **Clonar el repositorio:**
   ```bash
   git clone <URL_DE_TU_REPOSITORIO>
   cd viajes-aventura
   ```

2. **Crear y activar un entorno virtual (recomendado):**
   ```bash
   python -m venv venv
   # En Windows:
   venv\Scripts\activate
   # En Linux / macOS:
   source venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno:**
   Copia el archivo `.env.example` y renómbralo a `.env`:
   ```bash
   cp .env.example .env
   ```

### Opción A: Ejecutar con SQLite (Por defecto)
Edita tu archivo `.env` con los siguientes valores:
```env
DB_ENGINE=sqlite
DB_NAME=viajes_aventura.db
```

### Opción B: Ejecutar con MySQL
Asegúrate de tener activo el servicio de MySQL y configura tu archivo `.env` con tus credenciales locales (el sistema creará automáticamente la base de datos y las tablas si no existen):
```env
DB_ENGINE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_contraseña
DB_NAME=viajes_aventura_db
```

---

## Ejecución del Sistema

Para iniciar la aplicación, ejecuta:

```bash
python main.py
```

Al iniciar por primera vez, el sistema ejecutará automáticamente `seed_initial_data()`, creando las tablas necesarias y cargando datos de prueba idempotentes (si reinicias el programa, los cambios realizados se mantienen y los datos semilla no se duplican).

---

## Credenciales de Prueba (Datos Semilla)

| Rol | Correo Electrónico | Contraseña | Datos Precargados Asociados |
| :--- | :--- | :--- | :--- |
| **Administrador** | `admin@viajesaventura.cl` | `admin123` | Acceso total a destinos, paquetes, salidas y seguimiento de etapas. |
| **Cliente** | `ana@cliente.cl` | `ana123` | Reserva confirmada para 2 pasajeros en el paquete *"Travesía Andina"* (salida de 3 cupos, quedando 1 disponible). |

---

## Flujo de Comprobación Recomendado

1. **Verificar datos iniciales:** Iniciar sesión como **Cliente (`ana@cliente.cl`)** y consultar *"Mis reservas y pasajeros"* y *"Avance de etapas de mi viaje"*.
2. **Probar control de cupos:** Registrar un nuevo cliente desde el menú público, iniciar sesión e intentar reservar 2 cupos en la salida de *"Travesía Andina"* (el sistema rechazará la solicitud porque solo queda 1 cupo disponible) y luego reservar 1 cupo con éxito.
3. **Probar gestión y seguimiento:** Iniciar sesión como **Administrador (`admin@viajesaventura.cl`)**, registrar o retirar un destino, crear un nuevo paquete y actualizar el avance de etapas de una reserva.
4. **Verificar persistencia:** Cerrar el programa (`opción 0`), volver a ejecutar `python main.py` y comprobar que todas las reservas y avances registrados siguen almacenados en la base de datos.

---

## Equipo de Desarrollo

* **[Javier Oyarzún]** — Desarrollo de Dominio, Persistencia Dual y Semillas, Servicios, Autenticación, Interfaz CLI y Modelado UML/BPMN.