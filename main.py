from dotenv import load_dotenv

load_dotenv()

from lurie.cli.interface import run_cli


def main() -> None:
    run_cli()


if __name__ == "__main__":
    main()
