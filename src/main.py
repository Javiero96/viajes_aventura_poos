from persistence.database_setup import create_database_and_tables
from presentation.destination_cli import DestinationCLI


def main():
    create_database_and_tables()
    app = DestinationCLI()
    app.run()


if __name__ == "__main__":
    main()