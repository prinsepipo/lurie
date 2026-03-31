import phoenix as px
from phoenix.otel import register


def setup_tracing(project_name: str = "lurie") -> None:
    """Start Phoenix UI server and register it as the global OTel tracer provider.

    Called once at CLI startup when LURIE_DEBUG=1 is set.
    Phoenix runs in-process for the duration of the CLI session.
    """
    session = px.launch_app()
    register(project_name=project_name, auto_instrument=True)
    print(f"[lurie] Phoenix UI: {session.url}")
