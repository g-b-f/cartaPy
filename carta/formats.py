formats = {
    "commonmark",
    "commonmark_x",
    "markdown",
    "gfm",
    "markdown_strict",
    "markdown_mmd",
    "markdown_phpextra",
    "json",
    "native",
    "html",
    "html5",
    "html4",
    "plain",
    "csv",
    "tsv",
    "opml",
    "rst",
    "ipynb",
    "mediawiki",
    "dokuwiki",
    "jira",
    "man",
    "latex",
    "org",
    "rtf",
    "docx",
    "epub",
    "epub3",
    "epub2",
    "odt",
    "typst",
    "asciidoc",
    "beamer",
    "revealjs",
    "docbook"
}

format_mapping_extras = {
    "github_markdown": "gfm",
    "markdown_github": "gfm",
    "jupyter": "ipynb",
    "jupyter_notebook": "ipynb",
    "restructured_text": "rst",
    "multimarkdown": "markdown_mmd",
    "open_document_text": "odt"
}

epub_formats = {"epub", "epub2", "epub3"}
docx_formats = {"docx"}
odt_formats = {"odt"}
binary_formats = epub_formats | docx_formats | odt_formats

input_only_formats = {"html5", "csv", "tsv"}
output_only_formats = {"epub2", "epub3"}
