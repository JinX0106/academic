# Obsidian callouts 与正文标题

网站直接识别正文中的 Obsidian callout，无需新增 YAML 字段或安装另一个 Obsidian 插件。
英文博客可以继续写英文类型名和自定义标题；正文的 lang 仍控制文章目录的界面语言。

## 三种状态

| 写法 | 网页默认状态 | 读者能否折叠 |
|---|---|---|
| `> [!note] Title` | 常显 | 否 |
| `> [!note]+ Title` | 展开 | 是 |
| `> [!note]- Title` | 收起 | 是 |

+ / - 紧跟在 ] 后。点击标题切换，键盘 Tab 聚焦后可以用 Enter / 空格操作。
折叠只影响浏览状态，不修改作者原稿。

```markdown
> [!note]- Proof: uniqueness of the indifference probability
> Consider two probabilities $\alpha$ and $\beta$.
>
> $$
> \alpha\geq\beta,\qquad\beta\geq\alpha\implies\alpha=\beta.
> $$
>
> This completes the proof.
```

每一行都保留引用符号 >，包括空行和公式两端的 $$。
标题后可以直接写项目符号或编号列表，不必额外插入空行；嵌套列表保持 Markdown 缩进。
完整正文仍在 HTML 中，展开折叠不需要登录，基本开关也不依赖 JavaScript。

## 内容、标题与嵌套

自定义标题支持粗体、斜体、行内公式和链接；正文继续支持数学、列表、表格、代码、
图片、TikZ、双向链接和笔记嵌入。callout 的标题本身不作为文章目录项。

```markdown
> [!question]+ Why is this representation useful?
> An explanation.
>
> > [!tip]- A supplementary observation
> > Some additional detail.
```

标准类型包括 note、abstract、info、todo、tip、success、question、warning、failure、danger、bug、example、quote。
支持 Obsidian 常用别名，例如 summary / tldr、hint / important、check / done、help / faq、
caution / attention、fail / missing、error、cite；类型名不区分大小写。
自定义类型如 [!proof]- 也会呈现，默认采用 Note 配色，并可写自定义标题。

样式使用本站字体、较淡背景和细边框。Obsidian 插件或主题附加的 CSS 不会自动导入网站。
在 theme/callouts.css 可按 data-callout 自定义，例如：

```css
.prose .callout[data-callout="proof"] {
  --callout-accent: #3e6856;
  --callout-background: #f0f4f0;
}
```

## 正文 # / ## / ### 与网页标题

网页顶部的文章标题来自 YAML title。正文可以独立使用 # 作为章节标题：

```markdown
# Preferences

## Axioms of choice under uncertainty

### A supplementary case

# Von Neumann–Morgenstern utility

## Expected utility property
```

目录按真实的 # / ## / ### 层级嵌套；不加入 YAML 生成的顶部标题。
跳过某一级时，挂在此前最近的较高层级下；不会补造空标题。
至少有两个符合条件的正文标题时显示目录，#### 及更深层仍正常显示，但不进入目录。
旧的 ## / ### 文章继续有效，无需统一改写。
与 Obsidian 一样，ATX 标题前没有额外空行也能识别；代码块中的 # 保持代码文本。
正文 # 字号小于页面顶部标题，延续已有阅读密度。

callout 内的 # / ## / ### 同样可以进入目录；点击目录会先展开它所在的折叠框。
链接到折叠框内的标题或 ^block-id 时，也会展开所需的嵌套框。
自动展开与布局后的跳转使用 JavaScript；不改变原来的标题 ID 和链接地址。

如果辅助内容无需目录项，可用粗体小标题；已有 {.unlisted} / {.no-toc} 排除规则继续有效。

## 更新与部署

本次更新仅改变渲染、目录、样式与测试。原文章、YAML、站点个人设置、照片、
Notebook 注册表、筛选、发布工具与 Obsidian 模板不需要改动。
更新后可以直接使用原始 callout 和 # 章节，不必再为了网页显示转换成普通引用框或降低标题级别。
已人工转换过的旧文章不会自动恢复正文，可在需要修改时取回原稿自行调整。

先使用更新包 install.py 的 --preview 预览，确认后再 --check、--apply。
GitHub Actions 的下一次构建会为所有现存 Markdown 应用新渲染，无需逐篇重新上传。

语法参考：https://obsidian.md/help/callouts （核对日期：2027-01-01）。
