# md2pdf-cn 演示文档

> 这是一个演示，用来展示**中文**、**数学公式**与**表格**的渲染效果。

## 一、行内与块级公式

爱因斯坦质能方程 $E = mc^2$ 是物理学中最著名的公式之一。

欧拉公式把指数与三角函数联系起来：

$$e^{j\varphi} = \cos\varphi + j\sin\varphi$$

正弦量的有效值（rms）为：

$$Y = \sqrt{\frac{1}{T}\int_{0}^{T} y^2(t)\,dt} = \frac{\hat{Y}}{\sqrt{2}}$$

## 二、表格

| 元件 | 元件方程 | 阻抗 $\underline{Z}$ | 相位 |
|---|---|---|---|
| 电阻 R | $u = R\,i$ | $R$ | $0$ |
| 电容 C | $i = C\,\dfrac{du}{dt}$ | $\dfrac{1}{j\omega C}$ | $-\pi/2$ |
| 电感 L | $u = L\,\dfrac{di}{dt}$ | $j\omega L$ | $+\pi/2$ |

## 三、列表与代码

常见步骤：

1. 写好带公式的 Markdown
2. 运行转换命令
3. 在手机上阅读 PDF

```python
# 一行命令完成转换
python md2pdf.py examples/demo.md
```

## 四、引用

> 数学公式通过 MathJax 渲染为矢量，缩放不失真。
