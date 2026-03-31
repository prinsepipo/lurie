from unittest.mock import MagicMock, call, patch

from lurie.observability import setup_tracing


def test_setup_tracing_launches_phoenix_and_registers(capsys):
    mock_session = MagicMock()
    mock_session.url = "http://localhost:6006"
    with (
        patch(
            "lurie.observability.px.launch_app", return_value=mock_session
        ) as mock_launch,
        patch("lurie.observability.register") as mock_register,
    ):
        setup_tracing()

    mock_launch.assert_called_once()
    mock_register.assert_called_once_with(project_name="lurie", auto_instrument=True)
    captured = capsys.readouterr()
    assert "http://localhost:6006" in captured.out


def test_setup_tracing_custom_project_name():
    with (
        patch("lurie.observability.px.launch_app"),
        patch("lurie.observability.register") as mock_register,
    ):
        setup_tracing(project_name="test-project")

    mock_register.assert_called_once_with(
        project_name="test-project", auto_instrument=True
    )
