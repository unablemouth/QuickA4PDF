#!/usr/bin/env python3
"""
QuickA4PDF — Offline Desktop & CLI PDF A4 Merger & Compressor

Features:
- Merge PDFs in custom order with drag & drop (files or folders)
- Live WYSIWYG A4 preview with per-document and per-page rotation
- Unified A4 sizing (Portrait / Auto / Landscape, proportional fit)
- Multi-level compression (default: 110 DPI strong compression)
- Auto-open exported PDF
- Multi-language UI (15 languages: zh_CN, zh_TW, en, ar, fr, es, pt, de, ru, ja, ko, hi, bn, ur, id)

Usage:
1. GUI mode (default):
   python merge_pdf_a4.py
2. CLI mode:
   python merge_pdf_a4.py -o merged.pdf --quality strong --orientation portrait --lang en a.pdf b.pdf
"""

from __future__ import annotations

import argparse
import ctypes
import os
import queue
import sys
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Sequence

import pymupdf

from i18n import LANGUAGES, detect_system_lang, tr


COMPRESSION_PRESETS: dict[str, dict] = {
    "lossless": {
        "label_key": "preset_lossless",
        "rewrite": False,
    },
    "medium": {
        "label_key": "preset_medium",
        "rewrite": True,
        "dpi_threshold": 180,
        "dpi_target": 150,
        "quality": 75,
        "set_to_gray": False,
    },
    "strong": {
        "label_key": "preset_strong",
        "rewrite": True,
        "dpi_threshold": 130,
        "dpi_target": 110,
        "quality": 55,
        "set_to_gray": False,
    },
    "extreme": {
        "label_key": "preset_extreme",
        "rewrite": True,
        "dpi_threshold": 120,
        "dpi_target": 100,
        "quality": 50,
        "set_to_gray": True,
    },
}

ORIENTATION_PRESETS: dict[str, str] = {
    "portrait": "ori_portrait",
    "auto": "ori_auto",
    "landscape": "ori_landscape",
}


@dataclass
class PdfItem:
    path: str
    page_count: int = 0
    size_bytes: int = 0
    doc_rotation: int = 0  # Clockwise degrees: 0 / 90 / 180 / 270
    page_rotations: dict[int, int] = field(default_factory=dict)  # Extra clockwise degrees per page

    def get_page_clockwise_rotation(self, page_idx: int) -> int:
        return (self.doc_rotation + self.page_rotations.get(page_idx, 0)) % 360

    def has_custom_rotation(self) -> bool:
        return self.doc_rotation % 360 != 0 or any(v % 360 != 0 for v in self.page_rotations.values())


def format_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0 or unit == "GB":
            return f"{size:.2f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{num_bytes} B"


def resolve_a4_rect(src_rect: pymupdf.Rect, clockwise_deg: int, orientation: str) -> pymupdf.Rect:
    a4_portrait = pymupdf.paper_rect("a4")
    a4_landscape = pymupdf.paper_rect("a4-l")

    if orientation == "landscape":
        return a4_landscape
    if orientation == "portrait":
        return a4_portrait

    # auto: use effective width/height after rotation
    if clockwise_deg % 180 == 90:
        eff_w, eff_h = src_rect.height, src_rect.width
    else:
        eff_w, eff_h = src_rect.width, src_rect.height
    return a4_landscape if eff_w > eff_h else a4_portrait


def add_page_as_a4(
    out_doc: pymupdf.Document,
    src_doc: pymupdf.Document,
    page_idx: int,
    clockwise_deg: int,
    orientation: str,
) -> pymupdf.Page:
    src_page = src_doc[page_idx]
    target_rect = resolve_a4_rect(src_page.rect, clockwise_deg, orientation)
    new_page = out_doc.new_page(width=target_rect.width, height=target_rect.height)
    # PyMuPDF show_pdf_page uses counter-clockwise rotation, so convert clockwise degrees
    ccw_rotate = (-clockwise_deg) % 360
    new_page.show_pdf_page(
        target_rect,
        src_doc,
        page_idx,
        rotate=ccw_rotate,
        keep_proportion=True,
    )
    return new_page


def merge_and_compress_pdfs(
    input_items: Sequence[str | PdfItem],
    output_file: str,
    quality: str = "strong",
    orientation: str = "portrait",
    progress_cb: Callable[[str], None] | None = None,
    lang: str = "zh_CN",
) -> dict:
    if not input_items:
        raise ValueError(tr(lang, "err_no_inputs"))
    if quality not in COMPRESSION_PRESETS:
        raise ValueError(tr(lang, "err_bad_quality", value=quality))
    if orientation not in ORIENTATION_PRESETS:
        raise ValueError(tr(lang, "err_bad_orientation", value=orientation))

    items: list[PdfItem] = [
        item if isinstance(item, PdfItem) else PdfItem(path=item)
        for item in input_items
    ]

    total_input_bytes = sum(os.path.getsize(it.path) for it in items)
    total_pages = 0

    out_doc = pymupdf.open()
    try:
        for file_idx, item in enumerate(items, start=1):
            filename = os.path.basename(item.path)
            if progress_cb:
                progress_cb(
                    tr(lang, "status_processing_file", idx=file_idx, total=len(items), name=filename)
                )

            with pymupdf.open(item.path) as src_doc:
                if src_doc.is_encrypted and not src_doc.authenticate(""):
                    raise ValueError(tr(lang, "err_encrypted", name=filename))

                for page_idx in range(len(src_doc)):
                    cw_deg = item.get_page_clockwise_rotation(page_idx)
                    add_page_as_a4(out_doc, src_doc, page_idx, cw_deg, orientation)
                    total_pages += 1

        preset = COMPRESSION_PRESETS[quality]
        if preset["rewrite"]:
            if progress_cb:
                progress_cb(tr(lang, "status_compressing_images"))
            out_doc.rewrite_images(
                dpi_threshold=preset["dpi_threshold"],
                dpi_target=preset["dpi_target"],
                quality=preset["quality"],
                lossless=False,
                set_to_gray=preset["set_to_gray"],
            )

        if progress_cb:
            progress_cb(tr(lang, "status_optimizing_fonts"))
        try:
            out_doc.subset_fonts()
        except Exception:
            pass

        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        out_doc.save(
            str(output_path),
            garbage=4,
            deflate=True,
            deflate_images=True,
            deflate_fonts=True,
            clean=True,
        )
    finally:
        out_doc.close()

    output_bytes = os.path.getsize(output_file)
    ratio = (1.0 - output_bytes / total_input_bytes) * 100 if total_input_bytes > 0 else 0.0
    return {
        "files": len(items),
        "pages": total_pages,
        "input_bytes": total_input_bytes,
        "output_bytes": output_bytes,
        "reduction_pct": ratio,
        "output_file": str(Path(output_file).resolve()),
    }


def _enable_windows_file_drop(
    root,
    on_drop: Callable[[list[str]], None],
) -> Callable[[], None] | None:
    """Enable native Win32 WM_DROPFILES drag-and-drop without external Tcl extensions.

    IMPORTANT: Never call Tkinter methods inside WndProc (which would trigger a GIL
    re-entrancy crash in Python 3.14). Push paths into a pure-Python queue and
    consume them safely on the Tk mainloop via `root.after`.
    """
    if sys.platform != "win32":
        return None

    try:
        user32 = ctypes.windll.user32
        shell32 = ctypes.windll.shell32

        GWLP_WNDPROC = -4
        WM_DROPFILES = 0x0233
        WM_COPYDATA = 0x004A
        WM_COPYGLOBALDATA = 0x0049
        MSGFLT_ALLOW = 1

        LRESULT = ctypes.c_ssize_t
        HWND = ctypes.c_void_p
        UINT = ctypes.c_uint
        WPARAM = ctypes.c_size_t
        LPARAM = ctypes.c_ssize_t

        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, HWND, UINT, WPARAM, LPARAM)

        user32.GetParent.argtypes = [HWND]
        user32.GetParent.restype = HWND

        set_wnd_proc = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
        set_wnd_proc.argtypes = [HWND, ctypes.c_int, ctypes.c_void_p]
        set_wnd_proc.restype = ctypes.c_void_p

        user32.CallWindowProcW.argtypes = [ctypes.c_void_p, HWND, UINT, WPARAM, LPARAM]
        user32.CallWindowProcW.restype = LRESULT

        shell32.DragAcceptFiles.argtypes = [HWND, ctypes.c_bool]
        shell32.DragAcceptFiles.restype = None

        shell32.DragQueryFileW.argtypes = [ctypes.c_void_p, UINT, ctypes.c_wchar_p, UINT]
        shell32.DragQueryFileW.restype = UINT

        shell32.DragFinish.argtypes = [ctypes.c_void_p]
        shell32.DragFinish.restype = None

        root.update_idletasks()
        hwnd = user32.GetParent(root.winfo_id()) or root.winfo_id()

        try:
            user32.ChangeWindowMessageFilterEx.argtypes = [
                HWND, UINT, ctypes.c_uint, ctypes.c_void_p
            ]
            user32.ChangeWindowMessageFilterEx.restype = ctypes.c_bool
            for msg_id in (WM_DROPFILES, WM_COPYDATA, WM_COPYGLOBALDATA):
                user32.ChangeWindowMessageFilterEx(hwnd, msg_id, MSGFLT_ALLOW, None)
        except Exception:
            pass

        shell32.DragAcceptFiles(hwnd, True)

        drop_queue: queue.SimpleQueue[list[str]] = queue.SimpleQueue()
        old_wnd_proc = None

        def _wnd_proc(h_wnd, msg, w_param, l_param):
            if msg == WM_DROPFILES:
                hdrop = ctypes.c_void_p(w_param)
                try:
                    count = shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)
                    dropped: list[str] = []
                    for i in range(count):
                        length = shell32.DragQueryFileW(hdrop, i, None, 0)
                        buf = ctypes.create_unicode_buffer(length + 1)
                        shell32.DragQueryFileW(hdrop, i, buf, length + 1)
                        if buf.value:
                            dropped.append(buf.value)
                finally:
                    shell32.DragFinish(hdrop)

                if dropped:
                    drop_queue.put(dropped)
                return 0
            return user32.CallWindowProcW(old_wnd_proc, h_wnd, msg, w_param, l_param)

        new_proc_cb = WNDPROC(_wnd_proc)
        new_proc_ptr = ctypes.cast(new_proc_cb, ctypes.c_void_p)
        old_wnd_proc = set_wnd_proc(hwnd, GWLP_WNDPROC, new_proc_ptr)
        root._dnd_wndproc_ref = new_proc_cb
        root._dnd_old_wndproc = old_wnd_proc

        poll_state = {"after_id": None, "stopped": False}

        def _poll_drops() -> None:
            if poll_state["stopped"]:
                return
            try:
                while not drop_queue.empty():
                    batch = drop_queue.get_nowait()
                    on_drop(batch)
            finally:
                if not poll_state["stopped"]:
                    try:
                        if root.winfo_exists():
                            poll_state["after_id"] = root.after(80, _poll_drops)
                    except Exception:
                        pass

        poll_state["after_id"] = root.after(80, _poll_drops)

        def cleanup() -> None:
            poll_state["stopped"] = True
            if poll_state["after_id"] is not None:
                try:
                    root.after_cancel(poll_state["after_id"])
                except Exception:
                    pass
            try:
                shell32.DragAcceptFiles(hwnd, False)
                if old_wnd_proc:
                    set_wnd_proc(hwnd, GWLP_WNDPROC, old_wnd_proc)
            except Exception:
                pass

        return cleanup
    except Exception:
        return None


def launch_gui(initial_lang: str | None = None) -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from PIL import Image, ImageTk

    lang_state = {
        "code": initial_lang if initial_lang in LANGUAGES else detect_system_lang(),
        "dnd_enabled": False,
        "status_key": "status_ready_no_dnd",
    }

    def t(key: str, **kwargs) -> str:
        return tr(lang_state["code"], key, **kwargs)

    def get_ui_font(size: int = 9, bold: bool = False) -> tuple:
        code = lang_state["code"]
        if code in ("zh_CN", "zh_TW"):
            family = "Microsoft YaHei UI"
        elif code == "ja":
            family = "Yu Gothic UI"
        elif code == "ko":
            family = "Malgun Gothic"
        else:
            family = "Segoe UI"
        return (family, size, "bold") if bold else (family, size)

    root = tk.Tk()
    root.title(f"QuickA4PDF — {t('app_title')}")
    root.geometry("1120x720")
    root.minsize(940, 620)

    items: list[PdfItem] = []
    preview_state = {
        "file_index": -1,
        "page_index": 0,
        "photo": None,
    }
    doc_cache: dict[str, pymupdf.Document] = {}

    def get_cached_doc(path: str) -> pymupdf.Document:
        doc = doc_cache.get(path)
        if doc is None or doc.is_closed:
            doc = pymupdf.open(path)
            if doc.is_encrypted and not doc.authenticate(""):
                doc.close()
                raise ValueError(t("err_encrypted", name=os.path.basename(path)))
            doc_cache[path] = doc
        return doc

    def close_cached_docs() -> None:
        for doc in list(doc_cache.values()):
            try:
                if not doc.is_closed:
                    doc.close()
            except Exception:
                pass
        doc_cache.clear()

    dnd_cleanup_ref: list[Callable[[], None] | None] = [None]

    def on_close() -> None:
        if dnd_cleanup_ref[0] is not None:
            dnd_cleanup_ref[0]()
        close_cached_docs()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    main_frame = ttk.Frame(root, padding=12)
    main_frame.pack(fill=tk.BOTH, expand=True)

    # ===== Top bar: Language switcher =====
    top_bar = ttk.Frame(main_frame)
    top_bar.pack(fill=tk.X, pady=(0, 6))

    lang_codes = list(LANGUAGES.keys())
    lang_names = [LANGUAGES[c] for c in lang_codes]
    lang_var = tk.StringVar(value=LANGUAGES[lang_state["code"]])

    lang_cb = ttk.Combobox(
        top_bar,
        textvariable=lang_var,
        values=lang_names,
        state="readonly",
        width=18,
    )
    lang_cb.pack(side=tk.RIGHT)
    lang_lbl = ttk.Label(top_bar, text=t("language_label"))
    lang_lbl.pack(side=tk.RIGHT, padx=(0, 6))

    # ===== Upper section: Left file list + Right live preview =====
    paned = ttk.Panedwindow(main_frame, orient=tk.HORIZONTAL)
    paned.pack(fill=tk.BOTH, expand=True)

    # ---------- Left: File list & ordering ----------
    left_frame = ttk.Frame(paned, padding=(0, 0, 8, 0))
    paned.add(left_frame, weight=3)

    step1_lbl = ttk.Label(
        left_frame,
        text=t("step1_title"),
        font=get_ui_font(9, bold=True),
    )
    step1_lbl.pack(anchor=tk.W, pady=(0, 6))

    list_area = ttk.Frame(left_frame)
    list_area.pack(fill=tk.BOTH, expand=True)

    list_box_wrap = ttk.Frame(list_area)
    list_box_wrap.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    scrollbar_y = ttk.Scrollbar(list_box_wrap, orient=tk.VERTICAL)
    listbox = tk.Listbox(
        list_box_wrap,
        selectmode=tk.EXTENDED,
        yscrollcommand=scrollbar_y.set,
        font=get_ui_font(9),
        activestyle="dotbox",
        exportselection=False,
    )
    scrollbar_y.config(command=listbox.yview)
    listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

    btn_frame = ttk.Frame(list_area, padding=(8, 0, 0, 0))
    btn_frame.pack(side=tk.RIGHT, fill=tk.Y)

    summary_var = tk.StringVar(value=t("summary_empty"))
    ttk.Label(left_frame, textvariable=summary_var, foreground="#555555").pack(
        anchor=tk.W, pady=(5, 0)
    )

    # ---------- Right: Live A4 preview & rotation controls ----------
    right_frame = ttk.LabelFrame(paned, text=t("preview_title"), padding=8)
    paned.add(right_frame, weight=2)

    preview_info_var = tk.StringVar(value=t("preview_placeholder_info"))
    ttk.Label(right_frame, textvariable=preview_info_var, foreground="#444444").pack(
        anchor=tk.W, pady=(0, 6)
    )

    preview_canvas = tk.Canvas(
        right_frame,
        bg="#E8EAED",
        highlightthickness=1,
        highlightbackground="#CCCCCC",
    )
    preview_canvas.pack(fill=tk.BOTH, expand=True)

    nav_frame = ttk.Frame(right_frame)
    nav_frame.pack(fill=tk.X, pady=(8, 4))

    prev_page_btn = ttk.Button(nav_frame, text=t("prev_page"), padding=(10, 3))
    prev_page_btn.pack(side=tk.LEFT)

    page_label_var = tk.StringVar(value=t("page_counter", current=0, total=0))
    ttk.Label(nav_frame, textvariable=page_label_var, anchor=tk.CENTER).pack(
        side=tk.LEFT, fill=tk.X, expand=True
    )

    next_page_btn = ttk.Button(nav_frame, text=t("next_page"), padding=(10, 3))
    next_page_btn.pack(side=tk.RIGHT)

    # Row 1: rotation scope (Whole PDF vs This Page)
    scope_frame = ttk.Frame(right_frame)
    scope_frame.pack(fill=tk.X, pady=(4, 2))

    rot_scope_var = tk.StringVar(value="doc")
    rb_doc = ttk.Radiobutton(scope_frame, text=t("scope_doc"), variable=rot_scope_var, value="doc")
    rb_doc.pack(side=tk.LEFT, padx=(0, 12))
    rb_page = ttk.Radiobutton(scope_frame, text=t("scope_page"), variable=rot_scope_var, value="page")
    rb_page.pack(side=tk.LEFT)

    # Row 2: 4 auto-sized rotation buttons (no fixed width clipping in any language)
    rot_frame = ttk.Frame(right_frame)
    rot_frame.pack(fill=tk.X, pady=(2, 0))

    rot_left_btn = ttk.Button(rot_frame, text=t("rot_left_short"), padding=(6, 3))
    rot_right_btn = ttk.Button(rot_frame, text=t("rot_right_short"), padding=(6, 3))
    rot_180_btn = ttk.Button(rot_frame, text=t("rot_180_short"), padding=(6, 3))
    rot_reset_btn = ttk.Button(rot_frame, text=t("rot_reset_short"), padding=(6, 3))
    for col_idx, b in enumerate((rot_left_btn, rot_right_btn, rot_180_btn, rot_reset_btn)):
        b.grid(row=0, column=col_idx, sticky=tk.EW, padx=2)
        rot_frame.columnconfigure(col_idx, weight=1)

    # ===== Lower section: Global A4 & compression settings (2 full-width rows) =====
    opt_frame = ttk.LabelFrame(main_frame, text=t("step2_title"), padding=10)
    opt_frame.pack(fill=tk.X, pady=(10, 10))

    orientation_keys = list(ORIENTATION_PRESETS.keys())
    quality_keys = list(COMPRESSION_PRESETS.keys())

    ori_lbl = ttk.Label(opt_frame, text=t("label_orientation"))
    ori_lbl.grid(row=0, column=0, sticky=tk.W, pady=3)
    orientation_var = tk.StringVar()
    orientation_cb = ttk.Combobox(
        opt_frame,
        textvariable=orientation_var,
        values=[t(ORIENTATION_PRESETS[k]) for k in orientation_keys],
        state="readonly",
    )
    orientation_cb.current(0)
    orientation_cb.grid(row=0, column=1, sticky=tk.EW, padx=(8, 0), pady=3)

    qual_lbl = ttk.Label(opt_frame, text=t("label_quality"))
    qual_lbl.grid(row=1, column=0, sticky=tk.W, pady=3)
    quality_var = tk.StringVar()
    quality_cb = ttk.Combobox(
        opt_frame,
        textvariable=quality_var,
        values=[t(COMPRESSION_PRESETS[k]["label_key"]) for k in quality_keys],
        state="readonly",
    )
    quality_cb.current(quality_keys.index("strong"))
    quality_cb.grid(row=1, column=1, sticky=tk.EW, padx=(8, 0), pady=3)
    opt_frame.columnconfigure(1, weight=1)

    # ===== Bottom bar: Status, auto-open checkbox & export button =====
    bottom_frame = ttk.Frame(main_frame)
    bottom_frame.pack(fill=tk.X)

    status_var = tk.StringVar(value=t("status_ready_dnd"))
    ttk.Label(bottom_frame, textvariable=status_var).pack(side=tk.LEFT, fill=tk.X, expand=True)

    run_btn = ttk.Button(bottom_frame, text=t("btn_export"), padding=(14, 5))
    run_btn.pack(side=tk.RIGHT)

    auto_open_var = tk.BooleanVar(value=True)
    auto_open_chk = ttk.Checkbutton(
        bottom_frame,
        text=t("chk_auto_open"),
        variable=auto_open_var,
    )
    auto_open_chk.pack(side=tk.RIGHT, padx=(8, 12))

    # ===== Core interactive logic =====
    def current_orientation_key() -> str:
        idx = orientation_cb.current()
        return orientation_keys[idx] if 0 <= idx < len(orientation_keys) else "portrait"

    def current_quality_key() -> str:
        idx = quality_cb.current()
        return quality_keys[idx] if 0 <= idx < len(quality_keys) else "strong"

    def update_summary() -> None:
        if not items:
            summary_var.set(t("summary_empty"))
            return
        total_b = sum(it.size_bytes for it in items)
        total_p = sum(it.page_count for it in items)
        summary_var.set(
            t("summary_files", files=len(items), pages=total_p, size=format_size(total_b))
        )

    def format_item_row(idx: int, item: PdfItem) -> str:
        tags = []
        if item.doc_rotation % 360 != 0:
            tags.append(t("row_tag_doc_rot", deg=item.doc_rotation))
        custom_pages = sum(1 for v in item.page_rotations.values() if v % 360 != 0)
        if custom_pages:
            tags.append(t("row_tag_page_rot", count=custom_pages))
        tag_str = f"  [{', '.join(tags)}]" if tags else ""
        pages_str = t("row_unit_pages", pages=item.page_count)
        return (
            f"{idx:02d}. {os.path.basename(item.path)}  "
            f"({pages_str}, {format_size(item.size_bytes)}){tag_str}"
        )

    def refresh_listbox(select_indices: list[int] | None = None, keep_page: bool = False) -> None:
        listbox.delete(0, tk.END)
        for idx, item in enumerate(items, start=1):
            listbox.insert(tk.END, format_item_row(idx, item))
        if select_indices:
            valid = [i for i in select_indices if 0 <= i < len(items)]
            for i in valid:
                listbox.selection_set(i)
            if valid:
                listbox.see(valid[0])
                set_preview_target(valid[0], keep_page=keep_page)
            else:
                set_preview_target(-1)
        elif items and preview_state["file_index"] >= len(items):
            set_preview_target(len(items) - 1, keep_page=False)
        elif not items:
            set_preview_target(-1)
        update_summary()

    def render_preview() -> None:
        preview_canvas.delete("all")
        f_idx = preview_state["file_index"]
        if not (0 <= f_idx < len(items)):
            preview_info_var.set(t("preview_placeholder_info"))
            page_label_var.set(t("page_counter", current=0, total=0))
            preview_canvas.create_text(
                max(preview_canvas.winfo_width() // 2, 160),
                max(preview_canvas.winfo_height() // 2, 160),
                text=t("preview_placeholder_canvas"),
                fill="#777777",
                font=get_ui_font(11),
                justify=tk.CENTER,
            )
            return

        item = items[f_idx]
        p_idx = max(0, min(preview_state["page_index"], item.page_count - 1))
        preview_state["page_index"] = p_idx

        cw_w = max(preview_canvas.winfo_width(), 240)
        cw_h = max(preview_canvas.winfo_height(), 280)
        ori_key = current_orientation_key()

        try:
            src_doc = get_cached_doc(item.path)
            cw_deg = item.get_page_clockwise_rotation(p_idx)

            tmp_doc = pymupdf.open()
            try:
                a4_page = add_page_as_a4(tmp_doc, src_doc, p_idx, cw_deg, ori_key)
                a4_rect = a4_page.rect

                avail_w = max(cw_w - 28, 120)
                avail_h = max(cw_h - 28, 120)
                scale = min(avail_w / a4_rect.width, avail_h / a4_rect.height)
                mat = pymupdf.Matrix(scale, scale)
                pix = a4_page.get_pixmap(matrix=mat, alpha=False)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            finally:
                tmp_doc.close()

            photo = ImageTk.PhotoImage(img)
            preview_state["photo"] = photo

            cx, cy = cw_w // 2, cw_h // 2
            x0 = cx - pix.width // 2
            y0 = cy - pix.height // 2

            preview_canvas.create_rectangle(
                x0 + 4, y0 + 4, x0 + pix.width + 4, y0 + pix.height + 4,
                fill="#C4C7CC", outline="",
            )
            preview_canvas.create_image(cx, cy, image=photo, anchor=tk.CENTER)
            preview_canvas.create_rectangle(
                x0, y0, x0 + pix.width, y0 + pix.height,
                outline="#888888", width=1,
            )

            a4_dir = (
                t("a4_landscape_short")
                if a4_rect.width > a4_rect.height
                else t("a4_portrait_short")
            )
            preview_info_var.set(
                t("preview_info", name=os.path.basename(item.path), deg=cw_deg, a4_dir=a4_dir)
            )
            page_label_var.set(t("page_counter", current=p_idx + 1, total=item.page_count))
        except Exception as exc:
            preview_info_var.set(t("preview_failed", error=exc))
            page_label_var.set(t("page_counter", current=0, total=0))

    def set_preview_target(file_idx: int, keep_page: bool = True) -> None:
        if file_idx != preview_state["file_index"] or not keep_page:
            preview_state["file_index"] = file_idx
            preview_state["page_index"] = 0
        render_preview()

    def add_paths(raw_paths: Sequence[str]) -> None:
        pdf_paths: list[str] = []
        skipped_non_pdf = 0
        for p in raw_paths:
            if os.path.isdir(p):
                for entry in sorted(os.listdir(p)):
                    full = os.path.join(p, entry)
                    if os.path.isfile(full) and entry.lower().endswith(".pdf"):
                        pdf_paths.append(full)
            elif os.path.isfile(p):
                if p.lower().endswith(".pdf"):
                    pdf_paths.append(p)
                else:
                    skipped_non_pdf += 1

        if not pdf_paths:
            if skipped_non_pdf:
                messagebox.showinfo(t("title_info"), t("msg_only_pdf"))
            return

        errors: list[str] = []
        start_idx = len(items)
        for path in pdf_paths:
            try:
                doc = get_cached_doc(path)
                items.append(
                    PdfItem(
                        path=path,
                        page_count=len(doc),
                        size_bytes=os.path.getsize(path),
                    )
                )
            except Exception as exc:
                errors.append(f"{os.path.basename(path)}: {exc}")

        if len(items) > start_idx:
            refresh_listbox([start_idx])
            lang_state["status_key"] = ""
            status_var.set(t("status_added", count=len(items) - start_idx))

        if errors:
            messagebox.showwarning(t("title_partial_error"), "\n".join(errors))

    def add_files_dialog() -> None:
        chosen = filedialog.askopenfilenames(
            title=t("dialog_select_title"),
            filetypes=[(t("filetype_pdf"), "*.pdf"), (t("filetype_all"), "*.*")],
        )
        if chosen:
            add_paths(chosen)

    def move_up() -> None:
        selected = list(listbox.curselection())
        if not selected or selected[0] == 0:
            return
        new_selected = []
        for idx in selected:
            items[idx - 1], items[idx] = items[idx], items[idx - 1]
            new_selected.append(idx - 1)
        refresh_listbox(new_selected)

    def move_down() -> None:
        selected = list(listbox.curselection())
        if not selected or selected[-1] == len(items) - 1:
            return
        new_selected = []
        for idx in reversed(selected):
            items[idx + 1], items[idx] = items[idx], items[idx + 1]
            new_selected.append(idx + 1)
        refresh_listbox(list(reversed(new_selected)))

    def move_top() -> None:
        selected = list(listbox.curselection())
        if not selected:
            return
        picked = [items[i] for i in selected]
        rest = [it for i, it in enumerate(items) if i not in selected]
        items[:] = picked + rest
        refresh_listbox(list(range(len(picked))))

    def rotate_selected(delta_cw: int, reset: bool = False) -> None:
        selected = list(listbox.curselection())
        if not selected and 0 <= preview_state["file_index"] < len(items):
            selected = [preview_state["file_index"]]
        if not selected:
            return

        scope = rot_scope_var.get()
        if scope == "page":
            f_idx = preview_state["file_index"]
            if not (0 <= f_idx < len(items)):
                f_idx = selected[0]
            item = items[f_idx]
            p_idx = preview_state["page_index"]
            if reset:
                item.page_rotations.pop(p_idx, None)
            else:
                cur = item.page_rotations.get(p_idx, 0)
                new_val = (cur + delta_cw) % 360
                if new_val == 0:
                    item.page_rotations.pop(p_idx, None)
                else:
                    item.page_rotations[p_idx] = new_val
            listbox.delete(f_idx)
            listbox.insert(f_idx, format_item_row(f_idx + 1, item))
            listbox.selection_set(f_idx)
        else:
            for idx in selected:
                item = items[idx]
                if reset:
                    item.doc_rotation = 0
                    item.page_rotations.clear()
                else:
                    item.doc_rotation = (item.doc_rotation + delta_cw) % 360
                listbox.delete(idx)
                listbox.insert(idx, format_item_row(idx + 1, item))
                listbox.selection_set(idx)

        render_preview()

    def remove_selected() -> None:
        selected = list(listbox.curselection())
        if not selected:
            return
        removed_paths = [items[idx].path for idx in selected]
        for idx in reversed(selected):
            del items[idx]
        remaining_paths = {it.path for it in items}
        for path in removed_paths:
            if path not in remaining_paths:
                doc = doc_cache.pop(path, None)
                if doc is not None and not doc.is_closed:
                    try:
                        doc.close()
                    except Exception:
                        pass
        next_sel = [min(selected[0], len(items) - 1)] if items else []
        refresh_listbox(next_sel)

    def clear_all() -> None:
        items.clear()
        close_cached_docs()
        refresh_listbox([])

    def on_list_select(_event=None) -> None:
        selected = list(listbox.curselection())
        if selected:
            set_preview_target(selected[0], keep_page=False)

    def change_page(delta: int) -> None:
        f_idx = preview_state["file_index"]
        if not (0 <= f_idx < len(items)):
            return
        item = items[f_idx]
        new_p = preview_state["page_index"] + delta
        if 0 <= new_p < item.page_count:
            preview_state["page_index"] = new_p
            render_preview()

    # Left action buttons (keep references for live language switching)
    left_buttons: list[tuple[str, ttk.Button]] = []
    for key, cmd in [
        ("btn_add", add_files_dialog),
        ("btn_up", move_up),
        ("btn_down", move_down),
        ("btn_top", move_top),
        ("btn_rot_left", lambda: rotate_selected(-90)),
        ("btn_rot_right", lambda: rotate_selected(90)),
        ("btn_remove", remove_selected),
        ("btn_clear", clear_all),
    ]:
        btn = ttk.Button(btn_frame, text=t(key), command=cmd, padding=(10, 4))
        btn.pack(fill=tk.X, pady=3)
        left_buttons.append((key, btn))

    prev_page_btn.config(command=lambda: change_page(-1))
    next_page_btn.config(command=lambda: change_page(1))
    rot_left_btn.config(command=lambda: rotate_selected(-90))
    rot_right_btn.config(command=lambda: rotate_selected(90))
    rot_180_btn.config(command=lambda: rotate_selected(180))
    rot_reset_btn.config(command=lambda: rotate_selected(0, reset=True))

    def apply_language(new_code: str) -> None:
        if new_code not in LANGUAGES:
            return
        lang_state["code"] = new_code
        root.title(f"QuickA4PDF — {t('app_title')}")
        step1_lbl.config(text=t("step1_title"), font=get_ui_font(9, bold=True))
        listbox.config(font=get_ui_font(9))
        lang_lbl.config(text=t("language_label"))
        right_frame.config(text=t("preview_title"))
        prev_page_btn.config(text=t("prev_page"))
        next_page_btn.config(text=t("next_page"))
        rb_doc.config(text=t("scope_doc"))
        rb_page.config(text=t("scope_page"))
        rot_left_btn.config(text=t("rot_left_short"))
        rot_right_btn.config(text=t("rot_right_short"))
        rot_180_btn.config(text=t("rot_180_short"))
        rot_reset_btn.config(text=t("rot_reset_short"))
        opt_frame.config(text=t("step2_title"))
        ori_lbl.config(text=t("label_orientation"))
        qual_lbl.config(text=t("label_quality"))
        auto_open_chk.config(text=t("chk_auto_open"))
        run_btn.config(text=t("btn_export"))

        for key, btn in left_buttons:
            btn.config(text=t(key))

        # Preserve combobox selections while updating localized strings
        ori_idx = max(0, orientation_cb.current())
        qual_idx = max(0, quality_cb.current())
        orientation_cb.config(values=[t(ORIENTATION_PRESETS[k]) for k in orientation_keys])
        orientation_cb.current(ori_idx)
        quality_cb.config(values=[t(COMPRESSION_PRESETS[k]["label_key"]) for k in quality_keys])
        quality_cb.current(qual_idx)

        if lang_state["status_key"]:
            status_var.set(t(lang_state["status_key"]))

        cur_sel = list(listbox.curselection())
        refresh_listbox(cur_sel, keep_page=True)
        render_preview()

    def on_lang_selected(_event=None) -> None:
        idx = lang_cb.current()
        if 0 <= idx < len(lang_codes):
            apply_language(lang_codes[idx])

    lang_cb.bind("<<ComboboxSelected>>", on_lang_selected)
    listbox.bind("<<ListboxSelect>>", on_list_select)
    orientation_cb.bind("<<ComboboxSelected>>", lambda _e: render_preview())

    resize_job = {"id": None}

    def on_canvas_resize(_event=None) -> None:
        if resize_job["id"] is not None:
            root.after_cancel(resize_job["id"])
        resize_job["id"] = root.after(80, render_preview)

    preview_canvas.bind("<Configure>", on_canvas_resize)

    def start_merge() -> None:
        if not items:
            messagebox.showwarning(t("title_info"), t("msg_add_first"))
            return

        default_dir = os.path.dirname(items[0].path)
        out_path = filedialog.asksaveasfilename(
            title=t("dialog_save_title"),
            initialdir=default_dir,
            initialfile=t("dialog_default_filename"),
            defaultextension=".pdf",
            filetypes=[(t("filetype_pdf"), "*.pdf")],
        )
        if not out_path:
            return

        resolved_out = os.path.abspath(out_path)
        if any(os.path.abspath(it.path) == resolved_out for it in items):
            messagebox.showerror(t("title_error"), t("msg_same_output"))
            return

        ori_key = current_orientation_key()
        qual_key = current_quality_key()
        active_lang = lang_state["code"]
        snapshot = [
            PdfItem(
                path=it.path,
                page_count=it.page_count,
                size_bytes=it.size_bytes,
                doc_rotation=it.doc_rotation,
                page_rotations=dict(it.page_rotations),
            )
            for it in items
        ]

        run_btn.config(state=tk.DISABLED)
        lang_state["status_key"] = "status_starting"
        status_var.set(t("status_starting"))

        def worker() -> None:
            try:
                stats = merge_and_compress_pdfs(
                    input_items=snapshot,
                    output_file=out_path,
                    quality=qual_key,
                    orientation=ori_key,
                    progress_cb=lambda msg: root.after(0, status_var.set, msg),
                    lang=active_lang,
                )

                def on_success() -> None:
                    run_btn.config(state=tk.NORMAL)
                    lang_state["status_key"] = "status_done"
                    status_var.set(t("status_done"))
                    if auto_open_var.get():
                        try:
                            if sys.platform == "win32":
                                os.startfile(stats["output_file"])
                            else:
                                import webbrowser
                                webbrowser.open(Path(stats["output_file"]).as_uri())
                        except Exception:
                            pass
                    msg = t(
                        "msg_done_detail",
                        files=stats["files"],
                        pages=stats["pages"],
                        in_size=format_size(stats["input_bytes"]),
                        out_size=format_size(stats["output_bytes"]),
                        delta=-stats["reduction_pct"],
                        path=stats["output_file"],
                    )
                    messagebox.showinfo(t("title_done"), msg)

                root.after(0, on_success)
            except Exception as exc:
                def on_error() -> None:
                    run_btn.config(state=tk.NORMAL)
                    lang_state["status_key"] = "status_failed"
                    status_var.set(t("status_failed"))
                    messagebox.showerror(t("title_failed"), str(exc))

                root.after(0, on_error)

        threading.Thread(target=worker, daemon=True).start()

    run_btn.config(command=start_merge)

    # Enable native Windows drag & drop
    dnd_cleanup = _enable_windows_file_drop(root, add_paths)
    dnd_cleanup_ref[0] = dnd_cleanup
    lang_state["dnd_enabled"] = dnd_cleanup is not None
    lang_state["status_key"] = "status_ready_dnd" if dnd_cleanup is not None else "status_ready_no_dnd"
    status_var.set(t(lang_state["status_key"]))

    root.after(50, render_preview)
    try:
        root.mainloop()
    finally:
        if dnd_cleanup_ref[0] is not None:
            dnd_cleanup_ref[0]()
        close_cached_docs()


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Merge PDFs in custom order, unify to A4, rotate, and compress. Run without args for GUI."
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        help="Input PDF file paths in desired merge order",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="merged_a4.pdf",
        help="Output PDF path (default: merged_a4.pdf)",
    )
    parser.add_argument(
        "-q",
        "--quality",
        choices=list(COMPRESSION_PRESETS.keys()),
        default="strong",
        help="Compression preset: lossless / medium / strong (default, 110 DPI) / extreme",
    )
    parser.add_argument(
        "--orientation",
        choices=list(ORIENTATION_PRESETS.keys()),
        default="portrait",
        help="A4 orientation: portrait (default) / auto / landscape",
    )
    parser.add_argument(
        "--lang",
        choices=list(LANGUAGES.keys()),
        default=None,
        help="UI/CLI language (15 supported: zh_CN, zh_TW, en, ar, fr, es, pt, de, ru, ja, ko, hi, bn, ur, id; default: auto-detect)",
    )
    return parser.parse_args(argv)


def _safe_print(msg: str) -> None:
    if sys.stdout is None:
        return
    try:
        print(msg)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    lang = args.lang or detect_system_lang()
    if not args.inputs:
        launch_gui(initial_lang=lang)
        return 0

    stats = merge_and_compress_pdfs(
        input_items=args.inputs,
        output_file=args.output,
        quality=args.quality,
        orientation=args.orientation,
        progress_cb=_safe_print,
        lang=lang,
    )
    _safe_print(
        tr(
            lang,
            "cli_done",
            files=stats["files"],
            pages=stats["pages"],
            path=stats["output_file"],
            in_size=format_size(stats["input_bytes"]),
            out_size=format_size(stats["output_bytes"]),
            reduction=stats["reduction_pct"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
