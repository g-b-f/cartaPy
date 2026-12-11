import sys
from pathlib import Path

import pytest

from carta.cli import MIME, Converter, main, extension_mapping
from carta.formats import formats


class TestFormats:
    def test_all_init_formats_present_in_cli(self):
        skipped = {"beamer", "markdown", "commonmark", "revealjs", "html"}
        for format in formats:
            fmt = format.split("_")[0]  # e.g. "markdown_strict" -> "markdown"
            if fmt in skipped:  # covered by gfm
                continue
            if fmt[-1].isdigit():  # e.g. "epub2", "epub3"
                continue
            assert fmt in set(extension_mapping.values()), f"{fmt} is missing from carta.cli.extension_mapping"
        
class TestMIME:
    def test_mime_guess_and_string_representation(self):
        mime = MIME.guess(Path("document.html.gz"))

        assert mime == MIME("text", "html", "gzip")
        assert str(mime) == "text/html"

    def test_mime_guess_rejects_unknown_type(self):
        with pytest.raises(ValueError, match="Could not determine the MIME type"):
            MIME.guess("document")


class TestConverter:
    def test_guess_types_sets_input_and_output_formats(self, tmp_path: Path):
        converter = Converter(tmp_path / "input.html", tmp_path / "output.csv")
        input_format = MIME("text", "html", None)
        output_format = MIME("text", "csv", None)

        assert converter.guess_types() == (input_format, output_format)
        assert converter.input_format == input_format
        assert converter.output_format == output_format

    @pytest.mark.parametrize(
        ("filename", "content", "is_bytes"),
        [("input.html", b"<p>Hello</p>", False), ("input.png", b"\x89PNG\r\n\x1a\n", True)],
    )
    def test_read_file_preserves_text_or_binary(
        self, tmp_path: Path, filename: str, content: bytes, *, is_bytes: bool
    ):
        input_file = tmp_path / filename
        input_file.write_bytes(content)
        converter = Converter(input_file, tmp_path / "output.html")
        converter.guess_types()

        assert converter.read_file().is_bytes is is_bytes


@pytest.mark.parametrize("path_kind", ["relative", "absolute"])
def test_main_converts_utf8_markdown(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, path_kind: str):
    input_file = tmp_path / "input file.md"
    output_file = tmp_path / "output file.html"
    input_file.write_text("*Café*", encoding="utf-8")
    if path_kind == "relative":
        monkeypatch.chdir(tmp_path)
        paths = (input_file.name, output_file.name)
    else:
        cwd = tmp_path / "cwd"
        cwd.mkdir()
        monkeypatch.chdir(cwd)
        paths = (str(input_file), str(output_file))
    monkeypatch.setattr(sys, "argv", ["convert", *paths])

    main()

    assert output_file.read_text(encoding="utf-8") == "<p><em>Café</em></p>"


def test_main_writes_binary_png(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    input_file = tmp_path / "input.md"
    output_file = tmp_path / "output.png"
    input_file.write_text("Hello", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["convert", str(input_file), str(output_file)])

    main()

    png = output_file.read_bytes()
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    assert png.endswith(b"IEND\xaeB`\x82")


@pytest.mark.parametrize(
    ("args", "exit_code", "message"),
    [
        pytest.param(["--help"], 0, "cartaPy CLI", id="help"),
        pytest.param([], 2, "input-file, output-file", id="no-paths"),
        pytest.param(["input.md"], 2, "output-file", id="no-output-path"),
    ],
)
def test_main_handles_help_and_missing_arguments(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    args: list[str],
    exit_code: int,
    message: str,
):
    monkeypatch.setattr(sys, "argv", ["convert", *args])

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == exit_code
    captured = capsys.readouterr()
    assert message in (captured.err if exit_code else captured.out)


@pytest.mark.parametrize(
    ("input_name", "content", "output_name", "message"),
    [
        ("input.md", b"\xff", "output.html", "text files must be UTF-8 encoded"),
        ("input.png", b"\x89PNG\r\n\x1a\n", "output.html", "Conversion from image/png is not supported"),
        ("input.md", b"hello", "output.gif", "Conversion to image/gif is not supported"),
    ],
)
def test_main_rejects_invalid_conversion_without_writing_output(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    input_name: str,
    content: bytes,
    output_name: str,
    message: str,
):
    input_file = tmp_path / input_name
    output_file = tmp_path / output_name
    input_file.write_bytes(content)
    monkeypatch.setattr(sys, "argv", ["convert", str(input_file), str(output_file)])

    with pytest.raises(ValueError, match=message):
        main()

    assert not output_file.exists()

