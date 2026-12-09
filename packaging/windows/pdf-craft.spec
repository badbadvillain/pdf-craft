# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for the pdf-craft command line tool (one-folder build).
#
#   pyinstaller --noconfirm --clean packaging/windows/pdf-craft.spec
#
# One-folder is deliberate: pdf-craft re-launches its own executable for
# isolated worker processes, which a one-file build would unpack again each time.

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve().parents[1]
# pdf_craft_tool is not part of the installed package, so make it importable.
sys.path.insert(0, str(ROOT))

# pdf_craft loads its workers with importlib at runtime, so every submodule and
# its data files (the *.jinja prompts) must be collected explicitly.
PACKAGES = [
    "pdf_craft",
    "pdf_craft_tool",
    "doc_page_extractor",
    "epub_generator",
    "resource_segmentation",
    "tiktoken",
    "tiktoken_ext",
    "reportlab",
    "json_repair",
    # Packages with their own data files that PyInstaller does not detect.
    "latex2mathml",
    "mathml2latex",
    "pylatexenc",
    "markdownify",
]

datas, binaries, hiddenimports = [], [], []
for package in PACKAGES:
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

a = Analysis(
    [str(ROOT / "packaging" / "windows" / "pdf_craft_launcher.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "pytest", "pylint", "pyright", "ruff"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pdf-craft",
    debug=False,
    strip=False,
    upx=False,
    console=True,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="pdf-craft",
)
