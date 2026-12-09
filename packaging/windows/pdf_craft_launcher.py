"""PyInstaller entry point for the pdf-craft command line tool.

It does three things the plain ``python -m pdf_craft_tool`` flow does not need:

1. pdf-craft starts helper processes with ``sys.executable -m <module>``. In a
   frozen build ``sys.executable`` is this program, so those calls are routed to
   the requested module here instead of reaching the argument parser.
2. The bundled Poppler tools (``poppler`` folder next to the program) are put on
   PATH, so users do not have to install Poppler themselves.
3. ``.env`` is read from the folder that holds the program, not from a source
   checkout.
"""

from __future__ import annotations

import multiprocessing
import os
import runpy
import sys
from pathlib import Path

_INTERNAL_MODULES = frozenset({
    "pdf_craft._process_worker",
    "pdf_craft._windows_process_wrapper",
})

_POPPLER_CANDIDATES = (
    ("poppler", "Library", "bin"),
    ("poppler", "bin"),
    ("poppler",),
)


def _app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def _run_internal_module() -> bool:
    """Handle ``<this program> -m <internal module> ...`` helper invocations."""
    argv = sys.argv
    if len(argv) >= 3 and argv[1] == "-m" and argv[2] in _INTERNAL_MODULES:
        module = argv[2]
        sys.argv = [module, *argv[3:]]
        runpy.run_module(module, run_name="__main__", alter_sys=True)
        return True
    return False


def _prepare_environment(app_dir: Path) -> None:
    os.environ.setdefault("PYTHONUTF8", "1")
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")
    for parts in _POPPLER_CANDIDATES:
        folder = app_dir.joinpath(*parts)
        if (folder / "pdfinfo.exe").is_file() or (folder / "pdfinfo").is_file():
            os.environ["PATH"] = str(folder) + os.pathsep + os.environ.get("PATH", "")
            break


def main() -> int:
    if _run_internal_module():
        return 0
    app_dir = _app_dir()
    _prepare_environment(app_dir)

    from pdf_craft_tool import cli

    # The CLI looks for .env relative to its own source file; point it at the
    # folder that holds the program instead.
    cli._project_root = lambda: app_dir  # type: ignore[attr-defined]  # pylint: disable=protected-access
    return cli.main()


if __name__ == "__main__":
    multiprocessing.freeze_support()
    raise SystemExit(main())
