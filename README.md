# md2pdf-cn

> 把 Markdown 转换为 PDF —— 完美支持**中文**与**数学公式 (LaTeX / MathJax)**。

一个零配置的单文件命令行工具。数学公式通过 MathJax 渲染为清晰的矢量公式（而不是丑陋的 `$...$` 源码），中文使用系统字体，表格、代码块、引用块都有美观排版，生成的 PDF 适合在手机或电脑上阅读。

## 原理

```
Markdown ──(Python + markdown)──> HTML ──(无头 Edge/Chrome 打印)──> PDF
```

不依赖 LaTeX / pandoc / wkhtmltopdf，只用一个 Python 包和系统自带的浏览器。

## 安装

```bash
# 1. 克隆仓库
git clone https://github.com/KatheraQ/md2pdf-cn.git
cd md2pdf-cn

# 2. 安装唯一的 Python 依赖
pip install -r requirements.txt
```

另需满足：

- **Microsoft Edge** 或 **Google Chrome**（Windows / macOS / Linux 大多自带，用于打印 PDF）
- 渲染数学公式时需**联网**（从 CDN 加载 MathJax）

## 用法

```bash
# 最简单：生成同名 PDF
python md2pdf.py 文档.md

# 指定输出路径
python md2pdf.py 文档.md -o 输出.pdf

# 自定义标题、保留中间 HTML
python md2pdf.py 文档.md --title "复习总结" --keep-html
```

### 参数

| 参数 | 说明 |
|---|---|
| `input` | 输入的 Markdown 文件（必填） |
| `-o, --output` | 输出 PDF 路径（默认与输入同名） |
| `-t, --title` | PDF 标题（默认取文件名） |
| `--browser` | 手动指定 Edge/Chrome 可执行文件路径 |
| `--wait` | 等待 MathJax 渲染的毫秒数（默认 20000） |
| `--keep-html` | 保留中间生成的 HTML 文件 |

## 示例

仓库内附带 [`examples/demo.md`](examples/demo.md)，可直接试转：

```bash
python md2pdf.py examples/demo.md
```

## 支持的语法

- ✅ 中文（自动选用微软雅黑 / 苹方 / Noto 等系统字体）
- ✅ 行内公式 `$E=mc^2$` 与块级公式 `$$...$$`
- ✅ 表格、代码块（语法高亮配色）、引用块、分隔线、图片
- ✅ 多级标题、有序/无序列表

## 常见问题

**公式没渲染出来，显示成了 `$...$` 源码？**
说明 MathJax 没加载完。请检查网络，或加大等待时间，例如 `--wait 30000`。

**提示找不到浏览器？**
用 `--browser` 指定路径，例如：
`python md2pdf.py a.md --browser "C:\Program Files\Google\Chrome\Application\chrome.exe"`

**生成的 PDF 是空白 / 失败？**
某些浏览器版本对新版无头模式支持不一，本工具默认用 `--headless=old`，一般最稳定。若仍失败可尝试加大 `--wait`。

## License

[MIT](LICENSE)
