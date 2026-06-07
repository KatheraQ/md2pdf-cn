#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
md2pdf-cn — 把 Markdown 转换为 PDF，完美支持中文与数学公式 (LaTeX/MathJax)。

工作流程:  Markdown --(Python + markdown)--> HTML --(无头浏览器打印)--> PDF

数学公式通过 MathJax 渲染为清晰的矢量公式，中文使用系统字体，
表格 / 代码块 / 引用块都有美观的排版，适合手机或电脑阅读。

用法:
    python md2pdf.py 输入.md
    python md2pdf.py 输入.md -o 输出.pdf
    python md2pdf.py 输入.md --title "我的文档" --keep-html

依赖:
    - Python 包: markdown   (pip install markdown)
    - 浏览器:   Microsoft Edge 或 Google Chrome (用于打印 PDF)
    - 渲染数学公式需要联网 (从 CDN 加载 MathJax)
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

try:
    import markdown
except ImportError:
    sys.exit("缺少依赖: 请先运行  pip install markdown")


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<script>
window.MathJax = {
  tex: { inlineMath: [['$','$']], displayMath: [['$$','$$']] },
  options: { skipHtmlTags: ['script','noscript','style','textarea','pre','code'] }
};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js" id="MathJax-script"></script>
<style>
  body {
    font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC",
                 "SimSun", "Segoe UI", sans-serif;
    font-size: 15px; line-height: 1.7; color: #222;
    max-width: 820px; margin: 0 auto; padding: 24px 28px;
  }
  h1 { font-size: 1.9em; border-bottom: 3px solid #2c5aa0; padding-bottom: .3em; color:#1a3c6e; }
  h2 { font-size: 1.5em; border-bottom: 2px solid #ccc; padding-bottom: .25em;
       margin-top: 1.6em; color:#1a3c6e; }
  h3 { font-size: 1.22em; color: #2c5aa0; margin-top: 1.3em; }
  h4 { font-size: 1.05em; color: #444; }
  table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 0.92em; }
  th, td { border: 1px solid #bbb; padding: 6px 10px; text-align: left; vertical-align: top; }
  th { background: #eaf0f8; }
  tr:nth-child(even) td { background: #f7f9fc; }
  code { background: #f0f0f0; padding: 1px 5px; border-radius: 3px;
         font-family: Consolas, "Courier New", monospace; font-size: 0.9em; }
  pre { background: #1e1e2a; color: #e6e6e6; padding: 14px 16px; border-radius: 6px;
        overflow-x: auto; line-height: 1.5; }
  pre code { background: none; color: inherit; padding: 0; }
  blockquote { border-left: 4px solid #2c5aa0; margin: 1em 0; padding: .4em 1em;
               background: #f4f7fb; color: #555; }
  hr { border: none; border-top: 1px solid #ddd; margin: 2em 0; }
  img { max-width: 100%; }
  mjx-container { overflow-x: auto; overflow-y: hidden; }
  @media print {
    body { max-width: none; }
    h2, h3 { page-break-after: avoid; }
    table, pre, blockquote { page-break-inside: avoid; }
  }
</style>
</head>
<body>
__BODY__
</body>
</html>
"""

# 浏览器可能的安装位置 (Windows / macOS / Linux)
BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/microsoft-edge",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium-browser",
    "/usr/bin/chromium",
]


def find_browser(explicit=None):
    """返回可用的 Edge/Chrome 可执行文件路径。"""
    if explicit:
        if os.path.isfile(explicit):
            return explicit
        sys.exit(f"指定的浏览器不存在: {explicit}")
    for name in ("msedge", "chrome", "chromium", "google-chrome", "microsoft-edge"):
        found = shutil.which(name)
        if found:
            return found
    for path in BROWSER_CANDIDATES:
        if os.path.isfile(path):
            return path
    sys.exit("未找到 Microsoft Edge 或 Google Chrome。请用 --browser 指定浏览器路径。")


def md_to_html(md_text, title):
    """把 Markdown 文本转为完整 HTML，保护数学公式不被 markdown 处理器破坏。"""
    store = []

    def stash(m):
        store.append(m.group(0))
        return f"\x00MATH{len(store) - 1}\x00"

    # 先抽出块级公式 $$...$$ (可跨行)，再抽出行内公式 $...$
    md_text = re.sub(r"\$\$.*?\$\$", stash, md_text, flags=re.DOTALL)
    md_text = re.sub(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", stash, md_text)

    body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
    )

    # 还原公式原文，交给 MathJax 渲染
    body = re.sub(r"\x00MATH(\d+)\x00", lambda m: store[int(m.group(1))], body)

    return HTML_TEMPLATE.replace("__TITLE__", title).replace("__BODY__", body)


def html_to_pdf(browser, html_path, pdf_path, wait_ms):
    """用无头浏览器把 HTML 打印成 PDF。"""
    url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    cmd = [
        browser,
        "--headless=old",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        f"--virtual-time-budget={wait_ms}",
        f"--print-to-pdf={os.path.abspath(pdf_path)}",
        url,
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 个别浏览器版本写盘略有延迟
    for _ in range(10):
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            return True
        time.sleep(0.3)
    return os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0


def main():
    ap = argparse.ArgumentParser(
        description="把 Markdown 转换为 PDF，支持中文与数学公式 (MathJax)。"
    )
    ap.add_argument("input", help="输入的 Markdown 文件 (.md)")
    ap.add_argument("-o", "--output", help="输出 PDF 路径 (默认与输入同名)")
    ap.add_argument("-t", "--title", help="HTML/PDF 标题 (默认取文件名)")
    ap.add_argument("--browser", help="手动指定 Edge/Chrome 可执行文件路径")
    ap.add_argument("--wait", type=int, default=20000,
                    help="等待 MathJax 渲染的时间，单位毫秒 (默认 20000)")
    ap.add_argument("--keep-html", action="store_true",
                    help="保留中间生成的 HTML 文件")
    args = ap.parse_args()

    # 让中文 / 符号在 Windows 终端 (GBK) 下也能正常打印
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    if not os.path.isfile(args.input):
        sys.exit(f"找不到输入文件: {args.input}")

    base, _ = os.path.splitext(args.input)
    pdf_path = args.output or base + ".pdf"
    title = args.title or os.path.splitext(os.path.basename(args.input))[0]

    with open(args.input, encoding="utf-8") as f:
        md_text = f.read()

    html = md_to_html(md_text, title)

    if args.keep_html:
        html_path = base + ".html"
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
        tmp_html = None
    else:
        fd, html_path = tempfile.mkstemp(suffix=".html",
                                         dir=os.path.dirname(os.path.abspath(pdf_path)))
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(html)
        tmp_html = html_path

    browser = find_browser(args.browser)
    print(f"浏览器: {browser}")
    print(f"正在渲染 (等待 {args.wait/1000:.0f}s 让公式排版)...")

    ok = html_to_pdf(browser, html_path, pdf_path, args.wait)

    if tmp_html and os.path.exists(tmp_html):
        os.remove(tmp_html)

    if ok:
        size_kb = round(os.path.getsize(pdf_path) / 1024)
        print(f"✓ 已生成 PDF: {pdf_path}  ({size_kb} KB)")
    else:
        sys.exit("✗ PDF 生成失败。请尝试加大 --wait，或用 --browser 指定浏览器。")


if __name__ == "__main__":
    main()
