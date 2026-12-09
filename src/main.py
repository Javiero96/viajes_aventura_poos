from persistence.seed_data import seed_initial_data
from presentation.main_cli import MainCLI


def main() -> None:
    # Initializes tables and loads sample data if not already present
    seed_initial_data()

    app = MainCLI()
    app.run()


if __name__ == "__main__":
    main()