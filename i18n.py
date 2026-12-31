"""Multi-language (i18n) support for PDF A4 Merger & Compressor."""

from __future__ import annotations

import ctypes
import locale
import os
import sys

LANGUAGES: dict[str, str] = {
    "zh_CN": "简体中文",
    "zh_TW": "繁體中文",
    "en": "English",
    "ja": "日本語",
    "ko": "한국어",
}

TRANSLATIONS: dict[str, dict[str, str]] = {
    "zh_CN": {
        "app_title": "PDF 合并 · 排序 · 方向调整 · 预览 · A4 压缩工具",
        "language_label": "语言 / Language:",
        "step1_title": "1. 拖放 PDF（或文件夹）到窗口，或点击添加并调整顺序：",
        "step2_title": "2. 全局 A4 页面与压缩设置",
        "preview_title": "实时 A4 效果预览（所见即所得）",
        "preview_placeholder_info": "选中左侧任意 PDF 查看预览",
        "preview_placeholder_canvas": "将 PDF 拖入窗口\n或点击左侧「＋ 添加 PDF」",
        "preview_failed": "预览失败：{error}",
        "preview_info": "{name}  |  当前旋转：{deg}°  |  输出：{a4_dir}",
        "a4_portrait_short": "A4 竖版",
        "a4_landscape_short": "A4 横版",
        "page_counter": "第 {current} / {total} 页",
        "prev_page": "◀ 上一页",
        "next_page": "下一页 ▶",
        "scope_doc": "整份PDF",
        "scope_page": "仅当前页",
        "rot_left_short": "↺ 左转90°",
        "rot_right_short": "↻ 右转90°",
        "rot_180_short": "⇅ 180°",
        "rot_reset_short": "重置",
        "btn_add": "＋ 添加 PDF...",
        "btn_up": "↑ 上移",
        "btn_down": "↓ 下移",
        "btn_top": "⤒ 移到最前",
        "btn_rot_left": "↺ 左转 90°",
        "btn_rot_right": "↻ 右转 90°",
        "btn_remove": "✕ 移除选中",
        "btn_clear": "清空列表",
        "summary_empty": "支持直接把 PDF 拖进窗口 · 当前共 0 个文件",
        "summary_files": "当前共 {files} 个文件，合计 {pages} 页，总大小 {size}",
        "row_unit_pages": "{pages}页",
        "row_tag_doc_rot": "整份旋转{deg}°",
        "row_tag_page_rot": "{count}页单独旋转",
        "label_orientation": "A4 页面方向：",
        "label_quality": "压缩强度：",
        "chk_auto_open": "压缩后自动打开",
        "btn_export": "开始合并并压缩导出...",
        "status_ready_dnd": "就绪（可直接拖拽 PDF 文件或文件夹到此窗口）",
        "status_ready_no_dnd": "就绪（点击「＋ 添加 PDF...」添加文件）",
        "status_added": "已添加 {count} 个 PDF 文件",
        "status_starting": "开始处理...",
        "status_processing_file": "正在处理 ({idx}/{total}): {name}",
        "status_compressing_images": "正在压缩图片...",
        "status_optimizing_fonts": "正在优化字体并写入文件...",
        "status_done": "完成！",
        "status_failed": "处理失败",
        "dialog_select_title": "选择要合并的 PDF 文件",
        "dialog_save_title": "保存合并后的 PDF",
        "dialog_default_filename": "合并结果_A4_压缩.pdf",
        "filetype_pdf": "PDF 文件",
        "filetype_all": "所有文件",
        "title_info": "提示",
        "title_warning": "警告",
        "title_error": "错误",
        "title_partial_error": "部分文件无法读取",
        "title_done": "处理完成",
        "title_failed": "处理失败",
        "msg_only_pdf": "仅支持 PDF 文件，已忽略非 PDF 文件。",
        "msg_add_first": "请先拖入或添加至少一个 PDF 文件。",
        "msg_same_output": "输出文件路径不能与任意输入文件相同，请另选文件名。",
        "msg_done_detail": (
            "合并与压缩完成！\n\n"
            "合并文件数：{files} 个（共 {pages} 页，已统一为 A4）\n"
            "原始总大小：{in_size}\n"
            "输出文件大小：{out_size}（体积变化：{delta:+.1f}%）\n"
            "保存位置：\n{path}"
        ),
        "err_no_inputs": "请至少添加一个 PDF 文件。",
        "err_bad_quality": "不支持的压缩档位: {value}",
        "err_bad_orientation": "不支持的页面方向: {value}",
        "err_encrypted": "文件已加密，无法读取: {name}",
        "preset_lossless": "轻度无损（仅清理冗余，不降画质）",
        "preset_medium": "均衡压缩（150 DPI，画质更清晰）",
        "preset_strong": "强力压缩（默认推荐：110 DPI，体积小且清晰）",
        "preset_extreme": "极限压缩（100 DPI 灰度，体积最小）",
        "ori_portrait": "全部统一为 A4 竖版（等比缩放居中，不拉伸）",
        "ori_auto": "自动适配 A4 横/竖版（宽页用横版，竖页用竖版）",
        "ori_landscape": "全部统一为 A4 横版（等比缩放居中，不拉伸）",
        "cli_done": (
            "\n完成！共合并 {files} 个文件 / {pages} 页 -> {path}\n"
            "大小：{in_size} -> {out_size}（减少 {reduction:.1f}%）"
        ),
    },
    "zh_TW": {
        "app_title": "PDF 合併 · 排序 · 方向調整 · 預覽 · A4 壓縮工具",
        "language_label": "語言 / Language:",
        "step1_title": "1. 拖放 PDF（或資料夾）到視窗，或點擊新增並調整順序：",
        "step2_title": "2. 全域 A4 頁面與壓縮設定",
        "preview_title": "即時 A4 效果預覽（所見即所得）",
        "preview_placeholder_info": "選取左側任意 PDF 檢視預覽",
        "preview_placeholder_canvas": "將 PDF 拖入視窗\n或點擊左側「＋ 新增 PDF」",
        "preview_failed": "預覽失敗：{error}",
        "preview_info": "{name}  |  目前旋轉：{deg}°  |  輸出：{a4_dir}",
        "a4_portrait_short": "A4 直向",
        "a4_landscape_short": "A4 橫向",
        "page_counter": "第 {current} / {total} 頁",
        "prev_page": "◀ 上一頁",
        "next_page": "下一頁 ▶",
        "scope_doc": "整份PDF",
        "scope_page": "僅目前頁",
        "rot_left_short": "↺ 左轉90°",
        "rot_right_short": "↻ 右轉90°",
        "rot_180_short": "⇅ 180°",
        "rot_reset_short": "重設",
        "btn_add": "＋ 新增 PDF...",
        "btn_up": "↑ 上移",
        "btn_down": "↓ 下移",
        "btn_top": "⤒ 移到最前",
        "btn_rot_left": "↺ 左轉 90°",
        "btn_rot_right": "↻ 右轉 90°",
        "btn_remove": "✕ 移除選取",
        "btn_clear": "清空清單",
        "summary_empty": "支援直接將 PDF 拖進視窗 · 目前共 0 個檔案",
        "summary_files": "目前共 {files} 個檔案，合計 {pages} 頁，總大小 {size}",
        "row_unit_pages": "{pages}頁",
        "row_tag_doc_rot": "整份旋轉{deg}°",
        "row_tag_page_rot": "{count}頁單獨旋轉",
        "label_orientation": "A4 頁面方向：",
        "label_quality": "壓縮強度：",
        "chk_auto_open": "壓縮後自動開啟",
        "btn_export": "開始合併並壓縮匯出...",
        "status_ready_dnd": "就緒（可直接拖曳 PDF 檔案或資料夾到此視窗）",
        "status_ready_no_dnd": "就緒（點擊「＋ 新增 PDF...」新增檔案）",
        "status_added": "已新增 {count} 個 PDF 檔案",
        "status_starting": "開始處理...",
        "status_processing_file": "正在處理 ({idx}/{total}): {name}",
        "status_compressing_images": "正在壓縮圖片...",
        "status_optimizing_fonts": "正在最佳化字型並寫入檔案...",
        "status_done": "完成！",
        "status_failed": "處理失敗",
        "dialog_select_title": "選擇要合併的 PDF 檔案",
        "dialog_save_title": "儲存合併後的 PDF",
        "dialog_default_filename": "合併結果_A4_壓縮.pdf",
        "filetype_pdf": "PDF 檔案",
        "filetype_all": "所有檔案",
        "title_info": "提示",
        "title_warning": "警告",
        "title_error": "錯誤",
        "title_partial_error": "部分檔案無法讀取",
        "title_done": "處理完成",
        "title_failed": "處理失敗",
        "msg_only_pdf": "僅支援 PDF 檔案，已忽略非 PDF 檔案。",
        "msg_add_first": "請先拖入或新增至少一個 PDF 檔案。",
        "msg_same_output": "輸出檔案路徑不能與任意輸入檔案相同，請另選檔名。",
        "msg_done_detail": (
            "合併與壓縮完成！\n\n"
            "合併檔案數：{files} 個（共 {pages} 頁，已統一為 A4）\n"
            "原始總大小：{in_size}\n"
            "輸出檔案大小：{out_size}（體積變化：{delta:+.1f}%）\n"
            "儲存位置：\n{path}"
        ),
        "err_no_inputs": "請至少新增一個 PDF 檔案。",
        "err_bad_quality": "不支援的壓縮檔位: {value}",
        "err_bad_orientation": "不支援的頁面方向: {value}",
        "err_encrypted": "檔案已加密，無法讀取: {name}",
        "preset_lossless": "輕度無損（僅清理冗餘，不降畫質）",
        "preset_medium": "均衡壓縮（150 DPI，畫質更清晰）",
        "preset_strong": "強力壓縮（預設推薦：110 DPI，體積小且清晰）",
        "preset_extreme": "極限壓縮（100 DPI 灰階，體積最小）",
        "ori_portrait": "全部統一為 A4 直向（等比縮放置中，不拉伸）",
        "ori_auto": "自動適配 A4 橫/直向（寬頁用橫向，直頁用直向）",
        "ori_landscape": "全部統一為 A4 橫向（等比縮放置中，不拉伸）",
        "cli_done": (
            "\n完成！共合併 {files} 個檔案 / {pages} 頁 -> {path}\n"
            "大小：{in_size} -> {out_size}（減少 {reduction:.1f}%）"
        ),
    },
    "en": {
        "app_title": "PDF A4 Merger · Reorder · Rotate · Preview · Compress",
        "language_label": "Language:",
        "step1_title": "1. Drag & drop PDFs (or folders) here, or add and reorder:",
        "step2_title": "2. Global A4 Page & Compression Settings",
        "preview_title": "Live A4 Preview (WYSIWYG)",
        "preview_placeholder_info": "Select any PDF on the left to preview",
        "preview_placeholder_canvas": "Drag & drop PDF files here\nor click '+ Add PDF...' on the left",
        "preview_failed": "Preview failed: {error}",
        "preview_info": "{name}  |  Rotation: {deg}°  |  Output: {a4_dir}",
        "a4_portrait_short": "A4 Portrait",
        "a4_landscape_short": "A4 Landscape",
        "page_counter": "Page {current} / {total}",
        "prev_page": "◀ Prev",
        "next_page": "Next ▶",
        "scope_doc": "Whole PDF",
        "scope_page": "This Page",
        "rot_left_short": "↺ 90° L",
        "rot_right_short": "↻ 90° R",
        "rot_180_short": "⇅ 180°",
        "rot_reset_short": "Reset",
        "btn_add": "+ Add PDF...",
        "btn_up": "↑ Move Up",
        "btn_down": "↓ Move Down",
        "btn_top": "⤒ Move Top",
        "btn_rot_left": "↺ Rotate 90° L",
        "btn_rot_right": "↻ Rotate 90° R",
        "btn_remove": "✕ Remove",
        "btn_clear": "Clear All",
        "summary_empty": "Drag & drop PDFs into this window · 0 files",
        "summary_files": "{files} files, {pages} pages total, {size}",
        "row_unit_pages": "{pages}p",
        "row_tag_doc_rot": "PDF {deg}°",
        "row_tag_page_rot": "{count}p rotated",
        "label_orientation": "A4 Orientation:",
        "label_quality": "Compression:",
        "chk_auto_open": "Open after export",
        "btn_export": "Merge & Compress PDF...",
        "status_ready_dnd": "Ready (drag & drop PDF files or folders into this window)",
        "status_ready_no_dnd": "Ready (click '+ Add PDF...' to add files)",
        "status_added": "Added {count} PDF file(s)",
        "status_starting": "Starting...",
        "status_processing_file": "Processing ({idx}/{total}): {name}",
        "status_compressing_images": "Compressing images...",
        "status_optimizing_fonts": "Optimizing fonts & saving...",
        "status_done": "Done!",
        "status_failed": "Failed",
        "dialog_select_title": "Select PDF Files to Merge",
        "dialog_save_title": "Save Merged PDF As",
        "dialog_default_filename": "merged_A4_compressed.pdf",
        "filetype_pdf": "PDF Files",
        "filetype_all": "All Files",
        "title_info": "Info",
        "title_warning": "Warning",
        "title_error": "Error",
        "title_partial_error": "Some Files Could Not Be Read",
        "title_done": "Completed",
        "title_failed": "Export Failed",
        "msg_only_pdf": "Only PDF files are supported. Non-PDF files were ignored.",
        "msg_add_first": "Please drag in or add at least one PDF file first.",
        "msg_same_output": "Output path cannot overwrite an input file. Please choose another filename.",
        "msg_done_detail": (
            "Merge & compression complete!\n\n"
            "Files merged: {files} ({pages} pages, unified to A4)\n"
            "Original total size: {in_size}\n"
            "Output file size: {out_size} (Change: {delta:+.1f}%)\n"
            "Saved to:\n{path}"
        ),
        "err_no_inputs": "Please provide at least one PDF file.",
        "err_bad_quality": "Unsupported compression preset: {value}",
        "err_bad_orientation": "Unsupported orientation mode: {value}",
        "err_encrypted": "Encrypted PDF cannot be read: {name}",
        "preset_lossless": "Lossless (clean metadata & streams only)",
        "preset_medium": "Balanced (150 DPI, sharper images)",
        "preset_strong": "Strong (Default: 110 DPI, small & clear)",
        "preset_extreme": "Extreme (100 DPI Grayscale, smallest size)",
        "ori_portrait": "All A4 Portrait (fit proportionally, centered)",
        "ori_auto": "Auto A4 Portrait / Landscape (match page aspect)",
        "ori_landscape": "All A4 Landscape (fit proportionally, centered)",
        "cli_done": (
            "\nDone! Merged {files} file(s) / {pages} page(s) -> {path}\n"
            "Size: {in_size} -> {out_size} ({reduction:.1f}% smaller)"
        ),
    },
    "ja": {
        "app_title": "PDF 結合 · 並び替え · 回転 · プレビュー · A4 圧縮ツール",
        "language_label": "言語 / Language:",
        "step1_title": "1. PDF（またはフォルダ）をドラッグ＆ドロップ、または追加して並び替え：",
        "step2_title": "2. 全体の A4 用紙と圧縮設定",
        "preview_title": "リアルタイム A4 プレビュー（出力イメージ）",
        "preview_placeholder_info": "左側の PDF を選択するとプレビューを表示します",
        "preview_placeholder_canvas": "PDF をここにドラッグ＆ドロップ\nまたは左の「＋ PDF を追加」をクリック",
        "preview_failed": "プレビュー失敗：{error}",
        "preview_info": "{name}  |  回転：{deg}°  |  出力：{a4_dir}",
        "a4_portrait_short": "A4 縦",
        "a4_landscape_short": "A4 横",
        "page_counter": "{current} / {total} ページ",
        "prev_page": "◀ 前へ",
        "next_page": "次へ ▶",
        "scope_doc": "PDF全体",
        "scope_page": "現在のページ",
        "rot_left_short": "↺ 左90°",
        "rot_right_short": "↻ 右90°",
        "rot_180_short": "⇅ 180°",
        "rot_reset_short": "リセット",
        "btn_add": "＋ PDF を追加...",
        "btn_up": "↑ 上へ",
        "btn_down": "↓ 下へ",
        "btn_top": "⤒ 先頭へ",
        "btn_rot_left": "↺ 左に90°回転",
        "btn_rot_right": "↻ 右に90°回転",
        "btn_remove": "✕ 選択を削除",
        "btn_clear": "すべてクリア",
        "summary_empty": "PDF のドラッグ＆ドロップ対応 · 現在 0 件",
        "summary_files": "合計 {files} ファイル、{pages} ページ、{size}",
        "row_unit_pages": "{pages}頁",
        "row_tag_doc_rot": "全体{deg}°回転",
        "row_tag_page_rot": "{count}頁個別回転",
        "label_orientation": "A4 の向き：",
        "label_quality": "圧縮レベル：",
        "chk_auto_open": "保存後に自動で開く",
        "btn_export": "結合して圧縮保存...",
        "status_ready_dnd": "準備完了（PDF ファイルまたはフォルダをドラッグ＆ドロップできます）",
        "status_ready_no_dnd": "準備完了（「＋ PDF を追加...」から追加してください）",
        "status_added": "{count} 件の PDF を追加しました",
        "status_starting": "処理を開始しています...",
        "status_processing_file": "処理中 ({idx}/{total}): {name}",
        "status_compressing_images": "画像を圧縮しています...",
        "status_optimizing_fonts": "フォントを最適化して保存中...",
        "status_done": "完了しました！",
        "status_failed": "処理に失敗しました",
        "dialog_select_title": "結合する PDF ファイルを選択",
        "dialog_save_title": "結合後の PDF を保存",
        "dialog_default_filename": "結合結果_A4_圧縮.pdf",
        "filetype_pdf": "PDF ファイル",
        "filetype_all": "すべてのファイル",
        "title_info": "お知らせ",
        "title_warning": "警告",
        "title_error": "エラー",
        "title_partial_error": "読み込めないファイルがありました",
        "title_done": "完了",
        "title_failed": "エラー",
        "msg_only_pdf": "PDF ファイルのみ対応しています。対象外のファイルは無視しました。",
        "msg_add_first": "先に PDF ファイルを 1 つ以上追加してください。",
        "msg_same_output": "入力ファイルと同じパスには上書きできません。別のファイル名を指定してください。",
        "msg_done_detail": (
            "結合と圧縮が完了しました！\n\n"
            "結合ファイル数：{files} 件（合計 {pages} ページ、A4 統一）\n"
            "元の合計サイズ：{in_size}\n"
            "出力サイズ：{out_size}（変化：{delta:+.1f}%）\n"
            "保存先：\n{path}"
        ),
        "err_no_inputs": "PDF ファイルを 1 つ以上指定してください。",
        "err_bad_quality": "未対応の圧縮レベル: {value}",
        "err_bad_orientation": "未対応の向き設定: {value}",
        "err_encrypted": "暗号化された PDF は読み込めません: {name}",
        "preset_lossless": "ロスレス（構造の最適化のみ・画質維持）",
        "preset_medium": "バランス（150 DPI・高画質）",
        "preset_strong": "強圧縮（標準推奨：110 DPI・軽量かつ鮮明）",
        "preset_extreme": "最大圧縮（100 DPI グレースケール・最小サイズ）",
        "ori_portrait": "すべて A4 縦に統一（縦横比維持・中央配置）",
        "ori_auto": "A4 縦/横を自動判別（ページ比率に合わせる）",
        "ori_landscape": "すべて A4 横に統一（縦横比維持・中央配置）",
        "cli_done": (
            "\n完了！{files} ファイル / {pages} ページを結合 -> {path}\n"
            "サイズ：{in_size} -> {out_size}（{reduction:.1f}% 削減）"
        ),
    },
    "ko": {
        "app_title": "PDF 병합 · 순서 정렬 · 회전 · 미리보기 · A4 압축 도구",
        "language_label": "언어 / Language:",
        "step1_title": "1. PDF(또는 폴더)를 창으로 끌어다 놓거나 추가 후 순서를 조정하세요:",
        "step2_title": "2. 전체 A4 용지 및 압축 설정",
        "preview_title": "실시간 A4 미리보기 (WYSIWYG)",
        "preview_placeholder_info": "왼쪽에서 PDF를 선택하면 미리보기가 표시됩니다",
        "preview_placeholder_canvas": "PDF 파일을 여기로 끌어다 놓거나\n왼쪽의 '＋ PDF 추가...'를 클릭하세요",
        "preview_failed": "미리보기 실패: {error}",
        "preview_info": "{name}  |  회전: {deg}°  |  출력: {a4_dir}",
        "a4_portrait_short": "A4 세로",
        "a4_landscape_short": "A4 가로",
        "page_counter": "{current} / {total} 페이지",
        "prev_page": "◀ 이전",
        "next_page": "다음 ▶",
        "scope_doc": "전체 PDF",
        "scope_page": "현재 페이지",
        "rot_left_short": "↺ 왼쪽90°",
        "rot_right_short": "↻ 오른쪽90°",
        "rot_180_short": "⇅ 180°",
        "rot_reset_short": "초기화",
        "btn_add": "＋ PDF 추가...",
        "btn_up": "↑ 위로",
        "btn_down": "↓ 아래로",
        "btn_top": "⤒ 맨 위로",
        "btn_rot_left": "↺ 왼쪽 90° 회전",
        "btn_rot_right": "↻ 오른쪽 90° 회전",
        "btn_remove": "✕ 선택 삭제",
        "btn_clear": "목록 비우기",
        "summary_empty": "PDF 드래그 앤 드롭 지원 · 현재 0개 파일",
        "summary_files": "총 {files}개 파일, {pages}페이지, 전체 크기 {size}",
        "row_unit_pages": "{pages}쪽",
        "row_tag_doc_rot": "전체 {deg}° 회전",
        "row_tag_page_rot": "{count}쪽 개별 회전",
        "label_orientation": "A4 용지 방향:",
        "label_quality": "압축 강도:",
        "chk_auto_open": "압축 후 자동 열기",
        "btn_export": "병합 및 압축 저장...",
        "status_ready_dnd": "준비됨 (PDF 파일이나 폴더를 이 창으로 끌어다 놓으세요)",
        "status_ready_no_dnd": "준비됨 ('＋ PDF 추가...' 버튼으로 파일을 추가하세요)",
        "status_added": "PDF 파일 {count}개 추가됨",
        "status_starting": "처리 시작 중...",
        "status_processing_file": "처리 중 ({idx}/{total}): {name}",
        "status_compressing_images": "이미지 압축 중...",
        "status_optimizing_fonts": "글꼴 최적화 및 저장 중...",
        "status_done": "완료!",
        "status_failed": "처리 실패",
        "dialog_select_title": "병합할 PDF 파일 선택",
        "dialog_save_title": "병합된 PDF 저장",
        "dialog_default_filename": "병합결과_A4_압축.pdf",
        "filetype_pdf": "PDF 파일",
        "filetype_all": "모든 파일",
        "title_info": "안내",
        "title_warning": "경고",
        "title_error": "오류",
        "title_partial_error": "일부 파일을 읽을 수 없습니다",
        "title_done": "완료",
        "title_failed": "실패",
        "msg_only_pdf": "PDF 파일만 지원됩니다. 다른 형식의 파일은 제외되었습니다.",
        "msg_add_first": "먼저 PDF 파일을 하나 이상 추가해 주세요.",
        "msg_same_output": "입력 파일과 동일한 경로에는 저장할 수 없습니다. 다른 이름을 선택해 주세요.",
        "msg_done_detail": (
            "병합 및 압축이 완료되었습니다!\n\n"
            "병합된 파일: {files}개 (총 {pages}페이지, A4 통일)\n"
            "원본 전체 크기: {in_size}\n"
            "출력 파일 크기: {out_size} (변화: {delta:+.1f}%)\n"
            "저장 위치:\n{path}"
        ),
        "err_no_inputs": "최소 하나 이상의 PDF 파일을 지정해 주세요.",
        "err_bad_quality": "지원하지 않는 압축 프리셋: {value}",
        "err_bad_orientation": "지원하지 않는 용지 방향: {value}",
        "err_encrypted": "암호화된 PDF는 읽을 수 없습니다: {name}",
        "preset_lossless": "무손실 (불필요한 객체 정리만 수행)",
        "preset_medium": "균형 압축 (150 DPI, 더 선명한 화질)",
        "preset_strong": "강력 압축 (기본 추천: 110 DPI, 작고 선명함)",
        "preset_extreme": "최대 압축 (100 DPI 흑백, 최소 용량)",
        "ori_portrait": "모두 A4 세로로 통일 (비율 유지·중앙 정렬)",
        "ori_auto": "A4 세로/가로 자동 맞춤 (페이지 비율 기준)",
        "ori_landscape": "모두 A4 가로로 통일 (비율 유지·중앙 정렬)",
        "cli_done": (
            "\n완료! {files}개 파일 / {pages}페이지 병합 -> {path}\n"
            "크기: {in_size} -> {out_size} ({reduction:.1f}% 감소)"
        ),
    },
}


def detect_system_lang() -> str:
    """Detect user's OS UI language and map to a supported language code."""
    if sys.platform == "win32":
        try:
            lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            # Primary / specific Chinese, Japanese, Korean LCIDs
            if lcid in (0x0804, 0x1004):  # zh-CN, zh-SG
                return "zh_CN"
            if lcid in (0x0404, 0x0C04, 0x1404):  # zh-TW, zh-HK, zh-MO
                return "zh_TW"
            if lcid == 0x0411:  # ja-JP
                return "ja"
            if lcid == 0x0412:  # ko-KR
                return "ko"
            return "en"
        except Exception:
            pass

    raw = (
        os.environ.get("LC_ALL")
        or os.environ.get("LANG")
        or (locale.getlocale()[0] if locale.getlocale() else "")
        or ""
    ).lower()
    if raw.startswith(("zh_tw", "zh-tw", "zh_hk", "zh-hk", "zh_mo", "zh-mo")):
        return "zh_TW"
    if raw.startswith("zh"):
        return "zh_CN"
    if raw.startswith("ja"):
        return "ja"
    if raw.startswith("ko"):
        return "ko"
    return "en"


def tr(lang: str, key: str, **kwargs) -> str:
    """Translate a key for the given language with safe fallback."""
    table = TRANSLATIONS.get(lang) or TRANSLATIONS["en"]
    text = table.get(key) or TRANSLATIONS["en"].get(key) or TRANSLATIONS["zh_CN"].get(key) or key
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text
