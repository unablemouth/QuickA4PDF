# PDF A4 Merger & Compressor

> A fast, lightweight, **100% offline** desktop & CLI tool to merge PDFs in custom order, unify all pages to A4, rotate pages with live preview, and compress file size — with multi-language UI support.
>
> 一款轻量、快速、**纯本地离线运行**的 PDF 处理工具：支持拖拽排序合并、实时 A4 预览、整份/单页方向旋转、统一 A4 尺寸、智能压缩并自动打开，内置 5 国语言实时切换。

---

## ✨ Features / 核心功能

- **Drag & Drop Import / 拖放导入**：Drag single/multiple PDF files or entire folders directly into the window (native Win32 `WM_DROPFILES`, no extra Tcl extensions required).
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
  - **Strong (110 DPI, Default)**: Great balance of clarity and small size for scans, email, and chat apps.
  - **Extreme (100 DPI Grayscale)**: Smallest possible file size.
  - Vector text remains crisp and searchable!
- **Auto-Open Exported PDF / 导出后自动打开**：Opens the merged PDF automatically upon completion (toggleable).
- **Multi-Language UI / 多国语言实时切换**：Auto-detects OS language and supports live switching between **简体中文 / 繁體中文 / English / 日本語 / 한국어**.
- **GUI & CLI Modes / 图形界面 + 命令行双模式**：Double-click for GUI or pass arguments for batch scripting.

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
| `--lang` | `zh_CN`, `zh_TW`, `en`, `ja`, `ko` | auto-detect | UI / CLI language |

---

## 📦 Build Standalone Windows `.exe` / 打包独立绿色版

Build a portable single-file `.exe` that runs on any 64-bit Windows PC without Python installed:

```bash
pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed ^
  --exclude-module numpy --exclude-module scipy --exclude-module matplotlib ^
  --name "PDF合并A4压缩工具" merge_pdf_a4.py
```

The standalone executable will be created at `dist/PDF合并A4压缩工具.exe`.

---

## 🌍 Adding a New Language / 新增语言

All translations live in [i18n.py](i18n.py). To add a new language:
1. Add your language code & display name to `LANGUAGES`.
2. Add the corresponding dictionary entry in `TRANSLATIONS`.
3. Optionally map its OS locale/LCID in `detect_system_lang()`.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
