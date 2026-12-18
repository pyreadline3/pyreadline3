"""Sphinx configuration for the pyreadline3 documentation."""

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

from packaging.version import Version

# -- Project information ------------------------------------------------------

project = "pyreadline3"
author = "Bassem Girgis"
copyright = "2020-2026 Bassem Girgis"

try:
    _installed = Version(_dist_version("pyreadline3"))
except PackageNotFoundError as exc:  # pragma: no cover
    raise RuntimeError(
        "pyreadline3 must be installed to build the documentation; "
        "run `make install` first."
    ) from exc

# The package version is derived from the git tags. A build of a release tag
# shows that version. Any other build, such as the one of the main branch, is
# labeled as the development version, because a derived version such as
# 3.5.7.dev3+g1a2b3c4 reads like a release which does not exist.
if _installed.is_devrelease or _installed.local:
    release = "dev"
    version = "dev"
    _title_version = "(development version)"
else:
    release = str(_installed)
    version = f"{_installed.major}.{_installed.minor}"
    _title_version = release

# -- General configuration ----------------------------------------------------

extensions = [
    "sphinx.ext.extlinks",
    "sphinx.ext.intersphinx",
]

# Short links to GitHub, for example :issue:`47` in the changelog.
_github = "https://github.com/pyreadline3/pyreadline3"
extlinks = {
    "issue": (f"{_github}/issues/%s", "issue %s"),
    "pr": (f"{_github}/pull/%s", "pull request %s"),
    "release": (f"{_github}/releases/tag/v%s", "Release %s on GitHub"),
    "user": ("https://github.com/%s", "@%s"),
}

source_suffix = {".rst": "restructuredtext"}
master_doc = "index"
language = "en"
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# Report every broken cross-reference.
nitpicky = True

intersphinx_mapping = {"python": ("https://docs.python.org/3", None)}

# -- Options for HTML output --------------------------------------------------

# Furo follows the system color scheme and lets the reader switch between the
# light and dark themes.
html_theme = "furo"
html_title = f"pyreadline3 {_title_version}"
html_static_path = ["_static"]
html_logo = "_static/logo.svg"
html_favicon = "_static/logo.svg"
html_theme_options = {
    "source_repository": "https://github.com/pyreadline3/pyreadline3/",
    "source_branch": "master",
    "source_directory": "docs/",
}
pygments_style = "default"
pygments_dark_style = "monokai"
