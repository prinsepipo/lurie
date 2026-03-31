import sys

from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    if "--cli" in sys.argv:
        from lurie.cli.interface import run_cli

        run_cli()
    else:
        import os
        import threading
        import webbrowser

        import uvicorn

        from lurie.web.app import init_deps

        init_deps()

        if os.getenv("LURIE_DEBUG"):
            from lurie.observability import setup_tracing

            setup_tracing()

        threading.Timer(1.0, lambda: webbrowser.open("http://localhost:8000")).start()
        uvicorn.run("lurie.web.app:app", host="localhost", port=8000)


if __name__ == "__main__":
    main()
