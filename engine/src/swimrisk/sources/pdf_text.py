"""Extract the text of a PDF in a separate, limited process (docs/STANDARDS.md 4.2).

PDFs come from the internet and PDF readers have had security flaws, so the reading happens in a child process with a
memory cap and a time limit. If it misbehaves, only the child dies. Run directly, this module prints a PDF's text.
"""

from __future__ import annotations

import resource
import subprocess
import sys
from pathlib import Path

MAX_BYTES = 50_000_000
TIMEOUT_SECONDS = 120
MEMORY_BYTES = 2_000_000_000


class PdfError(ValueError):
    """The PDF could not be read safely."""


def _limit_child() -> None:  # pragma: no cover (runs in the child process)
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_BYTES, MEMORY_BYTES))


def extract_text(path: Path, timeout: float = TIMEOUT_SECONDS) -> str:
    """The text of every page, pages separated by newlines."""
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise PdfError(f"{path.name} is {size} bytes; refusing more than {MAX_BYTES}")
    if not path.read_bytes()[:1024].lstrip().startswith(b"%PDF"):
        raise PdfError(f"{path.name} is not a PDF")
    try:
        done = subprocess.run(  # noqa: S603 (fixed command: this interpreter and this module; the path is an argument)
            [sys.executable, "-I", "-m", "swimrisk.sources.pdf_text", str(path)],
            capture_output=True,
            timeout=timeout,
            check=False,
            preexec_fn=_limit_child,
        )
    except subprocess.TimeoutExpired as exc:
        raise PdfError(f"{path.name}: reading took longer than {timeout} s") from exc
    if done.returncode != 0:
        raise PdfError(f"{path.name}: reader failed: {done.stderr.decode(errors='replace')[-500:]}")
    return done.stdout.decode("utf-8")


def _main() -> None:  # pragma: no cover (runs in the child process)
    import pdfplumber  # noqa: PLC0415 (imported only inside the limited child)

    with pdfplumber.open(sys.argv[1]) as pdf:
        sys.stdout.write("\n".join(page.extract_text() or "" for page in pdf.pages))


if __name__ == "__main__":  # pragma: no cover
    _main()
