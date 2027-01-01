# 阅读版式与长公式

本次按提供的报刊截图调整阅读密度，保留现有主题字体与配色。
数学继续使用已经在 Safari 确认的 MathJax SVG 方案。

## 桌面阅读参数

这些取值用于屏幕宽度至少 711px 的正文阅读区：

| 项目 | 原值 | 本次值 |
|---|---|---|
| 英文正文 | 21px | 18px |
| 英文行高 | 1.78 | 1.62 |
| 中文正文 | 19px | 17px |
| 中文行高 | 2.02 | 1.8 |
| 文章最大宽度 | 740px | 780px |
| 段落下间距 | 1em | 0.75em |
| 文章标题最大字号 | 58px | 44px |
| 文章顶部间距 | 58px | 40px |

文章正文与 Research 摘要等长文字区采用新密度；首页导航、资料下载结构和
原字体文件沿用现有配置。手机正文仍沿用原来的字号设置。

所有主要取值集中在 `theme/reading-layout.css` 开头：

```css
:root{
  --reading-width:780px;
  --reading-size:18px;
  --reading-leading:1.62;
  --reading-zh-size:17px;
  --reading-zh-leading:1.8;
  --reading-paragraph-gap:.75em;
  --reading-equation-gap:.65em;
}
```

例如想把英文正文调整到 19px，只改 `--reading-size`。
`1.62` 是字号的倍数；`0.75em` 则相当于当前字号的四分之三。
这些是站点样式参数，不是文章 YAML 字段。文章不需要为新版式修改 front matter。

## 超宽公式的处理

1. 每个独立公式的外层 `span.math.display` 是宽度受正文限制的滚动区域。
2. 无编号公式的内部 MathJax 容器保持公式自然宽度，至少占满正文宽度。
   公式较短时居中；过长时从可滚动内容的起点开始，避免负方向溢出。
   含 `\tag{1}` 等编号的公式使用 MathJax 的 `width="full"` SVG 布局：
   容器明确取正文区的 100% 宽度并保留 flex 排列，由 MathJax 将公式主体居中、
   编号放到右侧。过长时保留其内部最小宽度，在外层区域滚动。
3. 公式超宽时才显示“左右滚动查看完整公式”提示，并使区域可获得键盘焦点。
4. 窗口尺寸变化，或展开 Research 摘要等折叠内容时，提示会重新判断。
5. 原始 TeX 和 SVG 路径没有被删截或按横向比例压缩。

桌面触控板可在公式区域用双指横向滚动；鼠标用户可使用区域的横向滚动条。
macOS 的滚动条可能按系统偏好自动隐藏，文字提示用于说明这里仍有可滚动内容。
宽公式在手机上也使用独立横向滚动区域，不把整张网页撑宽。

### 带编号公式的居中修正

上一版统一对 MathJax 容器使用 `width: max-content`，遗漏了带编号公式依赖
整行百分比宽度的情况，可能导致它们靠左。本版对 `[width="full"]` 单独设置
`display: flex; width: 100%`，保留原始 `\tag`、数学字形和重音位置。

继续这样写即可：

```latex
$$
\boldsymbol{p}\cdot\boldsymbol{a}\le y
\implies t\boldsymbol{p}\cdot\boldsymbol{a}\le ty.\tag{1}
$$
```

公式主体应在正文栏居中，编号靠右。预览时还应分别检查：短的带编号公式、
短的无编号公式、长的带编号公式，以及长的无编号公式。

## 推导很长时，按逻辑主动分行

横向滚动用于保证内容完整。若一个推导包含多个等号或不等号，写作时用
`aligned` 能更清楚地呈现逻辑，例如：

```latex
$$
\begin{aligned}
\sum_{i=1}^{N}p_i\bar{x}_i
  &= \sum_{i=1}^{N}p_i[ta_i+(1-t)b_i] \\
  &= t\sum_{i=1}^{N}p_i a_i
     +(1-t)\sum_{i=1}^{N}p_i b_i \\
  &\le ty+(1-t)y = y.
\end{aligned}
$$
```

`&` 指定对齐位置，`\\` 指定换行。这里的预算集推导沿用正文中已有的条件。
更新工具不会自动改写文章中的公式或选择推导断点。

## 本地验收

先停止旧的临时预览，替换下载目录里的更新工具，然后运行：

```bash
python "$HOME/Downloads/academic-mathjax-svg/install.py" --site "/Users/jin/Documents/AcademicSite" --preview --port 8769
```

在 Safari 普通网页模式访问 `http://localhost:8769/academic/`。
比较时使用相同页面缩放比例，建议先设为 100%。

请检查：

- 原来有问题的长公式能否从第一个符号滚动到最后一个符号。
- 较短公式仍居中，没有多余滚动提示。
- 英文与中文正文、段距、文章标题是否合适。
- 缩窄窗口后网页是否保持原宽度，只有公式区横向滚动。
- 展开 Research 摘要后，其长公式提示是否出现。
- 原先已确认的波浪号、点、帽号和箭头是否保持正常比例。

预览通过后再 `--apply`；备份和 `--restore-latest` 的规则与 MathJax 更新相同。
首次安装后需提交的文件另增加：

```text
theme/reading-layout.css
theme/reading-layout.js
tests/reading_layout.cjs
docs/READING_LAYOUT.md
```

`scripts/build.py` 和 `tests/test_mathjax_svg.py` 也会更新，以引入并验证上述资源。
新版同时提供文章目录，详见 `docs/ARTICLE_TOC.md`；完整提交文件列表见更新包的 README。
