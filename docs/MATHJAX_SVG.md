# 全站数学排版：MathJax SVG

日期：2026-12-31。

本实现沿用已在用户 Safari 中确认正常的 D 组配置：MathJax **3.2.2**、
`tex-svg-full.js`、`startup.typeset: false`、`svg.fontCache: local`。
这里的 local 指每个公式的 SVG 内部保存所需路径，并不代表 MathJax 已离线安装。

本更新还包含桌面阅读密度和长公式滚动优化，具体字号、间距与可调参数见
`docs/READING_LAYOUT.md`。MathJax 的版本、字形和重音定位配置保持与 D 组一致。
文章二、三级标题还会生成响应式目录，见 `docs/ARTICLE_TOC.md`。

## 写作与构建

继续用 Obsidian 的普通 LaTeX 写法：

```latex
行内公式：$\bar{x}$、$\hat{x}$、$\vec{x}$、$\tilde{x}$、$\dot{x}$。

$$
\frac{\bar{x}_i+\widetilde{x}}{1+\dot{x}}
$$
```

YAML 字段、发布与取回命令不需要变更。`\tilde` 是短波浪重音，`\widetilde`
可按内容宽度伸展；两者按原来的命令含义分别处理。

构建流程变为：

1. Pandoc 读取 Markdown 与 LaTeX，处理双向链接和引用。
2. Pandoc 使用 `--mathjax`，把原始公式放入 `span.math.inline` 或
   `span.math.display`，保留 TeX 分隔符。
3. 页面通过 `/academic/theme/mathjax-svg.js` 找到这些公式。
4. 有公式时才从固定版本的 jsDelivr 地址下载 MathJax；等待启动和
   `typesetPromise()` 完成，再显示排版结果。
5. 数学字形由 MathJax 生成 SVG，不再为帽号、横线、点等分别设置位移。

首次加载公式需要联网。当前固定地址：

```text
https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg-full.js
```

这是与 D 组一致的 CDN 方式；此更新包没有捆绑第三方 MathJax 源码或离线字体。
无公式的页面会跳过 MathJax 下载。公式加载失败时会显示原始 TeX 和重试提示，
不会一直留下不可见公式。

TikZ 仍由服务器或本地构建器用 XeLaTeX 编译为 SVG，属于独立的构建步骤。
已有 PDF 文件及其阅读器、图片、附件、筛选器和文章链接沿用现有逻辑。

## 改动范围

| 文件 | 改动 |
|---|---|
| `scripts/build.py` | `--mathml` 改为 `--mathjax`；引入两个独立数学资源 |
| `theme/mathjax-svg.js` | 固定版本、按需加载、限定公式节点、成功与失败处理 |
| `theme/mathjax-svg.css` | 加载时的显示状态、宽公式横向滚动 |
| `theme/reading-layout.css` | 桌面字号、行段距、文章宽度，以及公式外层滚动布局 |
| `theme/reading-layout.js` | 仅为超宽公式显示滚动提示，处理窗口和折叠区变化 |
| `tests/test_site.py` | 更新一处输出格式断言，保留真实 TikZ 测试 |
| `tests/test_mathjax_svg.py` | 覆盖文章、Research 摘要、标签页、Markdown 附件页面 |
| `tests/mathjax_loader.cjs` | 覆盖无公式页面、成功加载、失败后恢复可见性 |
| `tests/reading_layout.cjs` | 覆盖超宽提示、窗口变化与折叠摘要展开 |
| `scripts/article_toc.py` | 构建静态文章目录，保留原有标题锚点 |
| `theme/article-toc.css` / `theme/article-toc.js` | 右侧目录、窄屏折叠与当前位置高亮 |
| `tests/test_article_toc.py` / `tests/article_toc.cjs` | 目录生成、跳转与响应式行为检查 |

现有 `site.yml`、内容目录、`theme/style.css`、`theme/academic.css` 和
`theme/academic.js` 不需要替换。也不应重新使用已撤回的数学字体补丁。

## 完整网站本地验收

先同步自己的 AcademicSite，然后运行更新包的临时预览：

```bash
conda activate academic-site
python "$HOME/Downloads/academic-mathjax-svg/install.py" --site "/Users/jin/Documents/AcademicSite" --preview --port 8768
```

工具复制网站源文件与已有的 TikZ 缓存到系统临时目录，在副本中应用更新并构建
完整站点，然后调用现有本地服务器。上述命令的地址：

```text
http://localhost:8768/academic/
```

保留终端窗口，在 Safari 普通网页模式中检查原文章。测试结束后按 Control+C，
临时副本会被清理，实际 AcademicSite 文件保持原样。

验收顺序：原来有问题的文章；上下标、粗体、分式和长公式；TikZ；
Research 的折叠摘要；Resources 的在线 Markdown 和下载入口；缩窄窗口。
数学公式所在的 Research 摘要需要展开检查。

本地完整构建需要现有的 Pandoc 和 TikZ 编译工具。如果出现
`Required command not installed`，先保留完整错误，再补齐对应依赖。
不要把尚未构建成功的结果当成视觉验收完成。

## 本地验收通过后应用与部署

以下步骤只在用户确认完整网站预览正常之后执行：

```bash
python "$HOME/Downloads/academic-mathjax-svg/install.py" --site "/Users/jin/Documents/AcademicSite" --apply
```

工具只更新上述文件和本说明。改动前的文件备份在仓库外：

```text
/Users/jin/Documents/.academic-mathjax-backups/AcademicSite/时间戳/
```

安装重复执行不会重复添加代码。实际安装失败会自动回滚已写入的文件。
需要撤销尚未另行修改的本次本地安装时：

```bash
python "$HOME/Downloads/academic-mathjax-svg/install.py" --site "/Users/jin/Documents/AcademicSite" --restore-latest
```

恢复前会核对文件是否仍是安装后的版本；如已有后续改动，会在写入前停止，
避免覆盖新工作。工具的所有模式都不自动执行 Git commit 或 push。

确认改动后，部署仍使用已有 GitHub Actions：

```bash
cd "/Users/jin/Documents/AcademicSite"
git diff --stat
git add scripts/build.py scripts/article_toc.py theme/mathjax-svg.js theme/mathjax-svg.css theme/reading-layout.js theme/reading-layout.css theme/article-toc.js theme/article-toc.css tests/test_site.py tests/test_mathjax_svg.py tests/mathjax_loader.cjs tests/reading_layout.cjs tests/test_article_toc.py tests/article_toc.cjs docs/MATHJAX_SVG.md docs/READING_LAYOUT.md docs/ARTICLE_TOC.md
git commit -m "Improve article navigation, reading layout and SVG math"
git push
```

GitHub Actions 会自动运行全部测试并构建网站。成功后重新打开正式文章复查。
若部署后需要撤销，优先对上述明确的提交执行 `git revert`，保留正常提交历史。

## 维护与诊断

调试时可在浏览器控制台读取 `window.AcademicMath`，其中有
`status`、`expected`、`rendered`、`version` 与错误信息。
正常访客页面不会显示版本号或成功提示，只有加载较慢或失败时出现简短提示。

SVG 是路径，无法像普通文字一样逐个选择其中的数学字符。需要原公式时，
可使用 MathJax 右键菜单的 “Show Math As → TeX Commands”，或者使用原始 Markdown。

固定版本和路径集中在 `theme/mathjax-svg.js` 的 `source` 常量。
将来升级应先复制同样的本地验收流程，再更改正式版本。

参考：

- https://docs.mathjax.org/en/v3.2/output/svg.html
- https://docs.mathjax.org/en/v3.2/web/typeset.html
- https://docs.mathjax.org/en/v3.2/web/components/combined.html
