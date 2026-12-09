# pdf-craft (Windows)

`pdf-craft.exe` is the `pdf_craft_tool` command line tool with Python, its
dependencies and Poppler bundled. Keep the whole folder together; the exe
needs the files next to it.

## Setup

1. Copy `.env.template` to `.env` (same folder as `pdf-craft.exe`).
2. Fill in the keys for the OCR backend you use. The cloud backends
   (`deepseek-ocr-official`, `*-vendor`) work on any PC. The `*-local`
   backends need an NVIDIA GPU, CUDA PyTorch and model files, which are not
   bundled.

## Use

```bat
pdf-craft.exe --help
pdf-craft.exe pdf convert book.pdf --ocr-mode deepseek-ocr-official --format epub
pdf-craft.exe pdf convert book.pdf --ocr-mode deepseek-ocr-official --format markdown --pages 1,2,3
```

Results go to `pdf-craft-output\` in the current folder.

## Rebuild

```powershell
powershell -ExecutionPolicy Bypass -File packaging\windows\build_windows.ps1
```
