# QuickA4PDF

> **PDF A4 Merger · Reorder · Rotate · Preview · Compress** (15-Language Offline Desktop & CLI Tool)

---

## 📖 Project Introduction / 项目简介

### English
**QuickA4PDF** is a fast, lightweight, **100% offline** desktop and CLI tool built with Python and PyMuPDF. It lets you drag and drop multiple PDFs (or entire folders), arrange them in your preferred order, preview every page live on an A4 canvas, rotate entire documents or individual pages, unify all pages to standard A4 without distortion, and compress file sizes (default 110 DPI) while keeping vector text sharp and searchable — all locally with zero cloud uploads. It includes a **15-language UI** with automatic OS language detection and instant live switching, and can be packaged into a single portable Windows `.exe` requiring no Python installation.

### 简体中文
**QuickA4PDF** 是一款轻量、快速、**100% 纯本地离线运行**的 PDF A4 合并压缩工具，基于 Python + PyMuPDF 开发。支持直接拖入多个 PDF 文件或整个文件夹、自由调整合并顺序、所见即所得实时预览 A4 排版效果、对整份 PDF 或单页进行 90°/180° 方向旋转、无拉伸统一缩放至标准 A4 尺寸，并进行多档智能压缩（默认 110 DPI 强力压缩，大幅瘦身同时保持矢量文字高清可选中），导出后自动打开。内置 **15 国语言界面**，自动识别系统语言并支持实时切换，也可打包为单文件绿色 `.exe` 拷到任意 Windows 电脑直接使用，无需安装 Python，全程不上传任何隐私文件。

---

## 🌍 Supported Languages / 支持的 15 种语言

| Code | Language | Code | Language | Code | Language |
| --- | --- | --- | --- | --- | --- |
| `zh_CN` | 简体中文 | `zh_TW` | 繁體中文 | `en` | English |
| `ar` | العربية (Arabic) | `fr` | Français (French) | `es` | Español (Spanish) |
| `pt` | Português (Portuguese) | `de` | Deutsch (German) | `ru` | Русский (Russian) |
| `ja` | 日本語 (Japanese) | `ko` | 한국어 (Korean) | `hi` | हिन्दी (Hindi) |
| `bn` | বাংলা (Bengali) | `ur` | اردو (Urdu) | `id` | Bahasa Indonesia |

---

## ✨ Features / 核心功能

- **Drag & Drop Import / 拖放导入**：Drag single/multiple PDF files or entire folders directly into the window (native Win32 `WM_DROPFILES`, zero extra Tcl extensions).
- **Custom Ordering / 自由排序**：Move files up, down, or to the top before merging.
- **Live WYSIWYG A4 Preview / 实时 A4 预览**：Preview the exact A4 output page by page before exporting.
- **Flexible Rotation / 灵活调整方向**：Rotate the **whole PDF** or **individual pages** (90° L / 90° R / 180° / Reset).
- **Unified A4 Sizing / 统一 A4 尺寸**：
  - All A4 Portrait (proportional fit & centered, no stretching)
  - Auto A4 Portrait / Landscape (matches each page's aspect ratio)
  - All A4 Landscape
- **Smart Compression / 多档智能压缩**：
  - **Lossless**: Clean redundant objects & compress streams only.
  - **Balanced (150 DPI)**: Sharper images with solid size reduction.
  - **Strong (110 DPI, Default)**: Best balance of clarity and small size for scans, email, and chat apps.
  - **Extreme (100 DPI Grayscale)**: Smallest possible file size.
- **Auto-Open Exported PDF / 导出后自动打开**：Automatically opens the output PDF upon completion (toggleable).
- **GUI & CLI Modes / 图形界面 + 命令行双模式**：Double-click for GUI or pass arguments for batch automation.

---

## 🚀 Quick Start / 快速开始

### 1. Install Dependencies / 安装依赖
Requires **Python 3.10+**:

```bash
pip install -r requirements.txt
```

### 2. Run GUI / 启动图形界面

```bash
python merge_pdf_a4.py
```

Or specify a language explicitly:

```bash
python merge_pdf_a4.py --lang en
```

### 3. Run CLI / 命令行批量模式

```bash
python merge_pdf_a4.py -o merged.pdf -q strong --orientation portrait --lang en file1.pdf file2.pdf file3.pdf
```

| Option | Values | Default | Description |
| --- | --- | --- | --- |
| `-o`, `--output` | file path | `merged_a4.pdf` | Output PDF file path |
| `-q`, `--quality` | `lossless`, `medium`, `strong`, `extreme` | `strong` (110 DPI) | Compression preset |
| `--orientation` | `portrait`, `auto`, `landscape` | `portrait` | Target A4 page orientation |
| `--lang` | `zh_CN`, `zh_TW`, `en`, `ar`, `fr`, `es`, `pt`, `de`, `ru`, `ja`, `ko`, `hi`, `bn`, `ur`, `id` | auto-detect | UI / CLI language |

---

## 📦 Build Standalone Windows `.exe` / 打包独立绿色版

Build a portable single-file `.exe` that runs on any 64-bit Windows PC without Python installed:

```bash
pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed ^
  --exclude-module numpy --exclude-module scipy --exclude-module matplotlib ^
  --name "QuickA4PDF" merge_pdf_a4.py
```

The standalone executable will be created at `dist/QuickA4PDF.exe`.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
