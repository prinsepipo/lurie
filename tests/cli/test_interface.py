from unittest.mock import AsyncMock, MagicMock, patch

from lurie.cli.interface import run_cli


def test_quit_command_exits_cleanly():
    with (
        patch("builtins.input", side_effect=["/quit"]),
        patch("builtins.print") as mock_print,
        patch("lurie.cli.interface.ChromaVectorStore"),
        patch("lurie.cli.interface.OllamaEmbedder"),
        patch("lurie.cli.interface.Retriever"),
        patch("lurie.cli.interface.JikanClient"),
    ):
        run_cli()

    printed = " ".join(str(c) for c in mock_print.call_args_list)
    assert "Goodbye" in printed


def test_empty_input_is_ignored():
    with (
        patch("builtins.input", side_effect=["", "/quit"]),
        patch("builtins.print"),
        patch("lurie.cli.interface.ChromaVectorStore"),
        patch("lurie.cli.interface.OllamaEmbedder"),
        patch("lurie.cli.interface.Retriever"),
        patch("lurie.cli.interface.JikanClient"),
        patch("lurie.cli.interface.agent") as mock_agent,
    ):
        run_cli()

    mock_agent.run_sync.assert_not_called()


def test_keyboard_interrupt_exits_cleanly():
    with (
        patch("builtins.input", side_effect=KeyboardInterrupt),
        patch("builtins.print") as mock_print,
        patch("lurie.cli.interface.ChromaVectorStore"),
        patch("lurie.cli.interface.OllamaEmbedder"),
        patch("lurie.cli.interface.Retriever"),
        patch("lurie.cli.interface.JikanClient"),
    ):
        run_cli()

    printed = " ".join(str(c) for c in mock_print.call_args_list)
    assert "Goodbye" in printed


def test_agent_response_is_printed():
    mock_result = MagicMock()
    mock_result.output = "Naruto is a ninja anime."

    with (
        patch("builtins.input", side_effect=["What is Naruto?", "/quit"]),
        patch("builtins.print") as mock_print,
        patch("lurie.cli.interface.ChromaVectorStore"),
        patch("lurie.cli.interface.OllamaEmbedder"),
        patch("lurie.cli.interface.Retriever"),
        patch("lurie.cli.interface.JikanClient"),
        patch("lurie.cli.interface.agent") as mock_agent,
    ):
        mock_agent.run = AsyncMock(return_value=mock_result)
        run_cli()

    printed = " ".join(str(c) for c in mock_print.call_args_list)
    assert "Naruto is a ninja anime." in printed


def test_debug_mode_calls_setup_tracing(monkeypatch):
    monkeypatch.setenv("LURIE_DEBUG", "1")
    with (
        patch("builtins.input", side_effect=KeyboardInterrupt),
        patch("builtins.print"),
        patch("lurie.cli.interface.ChromaVectorStore"),
        patch("lurie.cli.interface.OllamaEmbedder"),
        patch("lurie.cli.interface.Retriever"),
        patch("lurie.cli.interface.JikanClient"),
        patch("lurie.cli.interface.setup_tracing") as mock_setup,
    ):
        run_cli()

    mock_setup.assert_called_once()


def test_debug_mode_off_by_default(monkeypatch):
    monkeypatch.delenv("LURIE_DEBUG", raising=False)
    with (
        patch("builtins.input", side_effect=KeyboardInterrupt),
        patch("builtins.print"),
        patch("lurie.cli.interface.ChromaVectorStore"),
        patch("lurie.cli.interface.OllamaEmbedder"),
        patch("lurie.cli.interface.Retriever"),
        patch("lurie.cli.interface.JikanClient"),
        patch("lurie.cli.interface.setup_tracing") as mock_setup,
    ):
        run_cli()

    mock_setup.assert_not_called()
