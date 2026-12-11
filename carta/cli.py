from __future__ import annotations

import argparse
from dataclasses import dataclass
from mimetypes import guess_type
from pathlib import Path

from carta import Document, From, convert



extension_mapping = {
    "1": "man",
    "2": "man",
    "3": "man",
    "4": "man",
    "5": "man",
    "6": "man",
    "7": "man",
    "8": "man",
    "9": "man",
    "adoc": "asciidoc",
    "asciidoc": "asciidoc",
    "csv": "csv",
    "dbk": "docbook",
    "docbook": "docbook",
    "docx": "docx",
    "dokuwiki": "dokuwiki",
    "epub": "epub",
    "htm": "html5",
    "html": "html5",
    "ipynb": "ipynb",
    "jira": "jira",
    "json": "json",
    "latex": "latex",
    "ltx": "latex",
    "man": "man",
    "markdown": "gfm",
    "md": "gfm",
    "mdown": "gfm",
    "mdwn": "gfm",
    "mediawiki": "mediawiki",
    "mkd": "gfm",
    "mkdn": "gfm",
    "mmd": "markdown_mmd",
    "native": "native",
    "odt": "odt",
    "opml": "opml",
    "org": "org",
    "rest": "rst",
    "rst": "rst",
    "rtf": "rtf",
    "tab": "tsv",
    "tex": "latex",
    "text": "plain",
    "tsv": "tsv",
    "txt": "plain",
    "typ": "typst",
    "wiki": "mediawiki",
}


def get_paths() -> tuple[Path, Path]:
    parser = argparse.ArgumentParser(description="cartaPy CLI")
    parser.add_argument(
        "input_file",
        type=Path,
        metavar="input-file",
        help="Path to the input file to be converted",
    )
    parser.add_argument(
        "output_file",
        type=Path,
        metavar="output-file",
        help="Path to the output file where the converted content will be saved",
    )

    args = parser.parse_args()
    cwd = Path.cwd().resolve()
    return cwd/args.input_file, cwd/args.output_file


@dataclass
class MIME:
    filetype: str
    subtype: str
    encoding: str|None

    @classmethod
    def guess(cls, filepath: str | Path) -> MIME:
        file_format = guess_type(filepath)
        mime_type, encoding = file_format
        if mime_type is None:
            raise ValueError(f"Could not determine the MIME type for file: {filepath}")
        # if encoding is None:
        #     encoding = "utf-8"
        filetype, subtype = mime_type.split("/")
        return cls(filetype, subtype, encoding)

    def __str__(self):
        return f"{self.filetype}/{self.subtype}"



class Converter:
    def __init__(self, input_file: Path, output_file:Path):
        self.input_file = input_file
        self.output_file = output_file

    def guess_types(self):
        self.input_format = MIME.guess(self.input_file)
        self.output_format = MIME.guess(self.output_file)

        return self.input_format, self.output_format

    def read_file(self) -> Document:
        with open(self.input_file, "rb") as f:
            content = f.read()

        if self.input_format.filetype == "text":
            try:
                self.document = convert(content.decode("utf-8"))
            except UnicodeDecodeError:
                raise ValueError(f"Failed to decode {self.input_file.name}; text files must be UTF-8 encoded.")
        else:
            self.document = convert(content)

        return self.document

    def do_conversion(self) -> str|bytes:
        try:
            from_obj: From = getattr(self.document, f"from_{self.input_format.subtype}")
        except AttributeError:
            raise ValueError(f"Conversion from {self.input_format} is not supported.")
        try:
            self.output: str|bytes = getattr(from_obj, f"to_{self.output_format.subtype}")()
        except AttributeError:
            raise ValueError(f"Conversion to {self.output_format} is not supported.")

        return self.output

    def write_output(self):
        if isinstance(self.output, bytes):
            self.output_file.write_bytes(self.output)
        else:
            self.output_file.write_text(self.output, encoding="utf-8")

    def run(self):
        self.guess_types()
        self.read_file()
        self.do_conversion()
        self.write_output()


def main():
    Converter(*get_paths()).run()