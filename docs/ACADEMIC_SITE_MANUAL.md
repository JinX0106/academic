---
title: "个人学术网站使用与维护手册"
subtitle: "JinX0106 / academic：Obsidian 写作、资料管理与自动部署"
date: "2026-12-30"
---

# 阅读指南与当前状态

本手册针对你正在使用的自建静态网站工程，而不是通用 Obsidian Publish、Jekyll 或 Hugo 教程。网站地址为 <https://jinx0106.github.io/academic/>，源仓库为 `JinX0106/academic`。

你已经在自己的账户中完成文章发布、数学公式、TikZ、Resources 在线阅读与下载、清理本地后取回、修改和再次发布的测试。这意味着主要日常工作流已经实际跑通。以后仍需在每次更新后确认 Actions 成功；新增复杂宏包、大文件或自定义功能需要单独验证。

本手册中的路径按你的 Mac 设置编写：

| 位置 | 实际路径 | 用途 |
|---|---|---|
| 写作库 | `/Users/jin/Documents/Academic Blog` | Obsidian 当前稿件、附件、模板、发布记录 |
| 网站工程 | `/Users/jin/Documents/AcademicSite` | 代码、配置、测试；用于维护网站 |
| 远端源仓库 | `JinX0106/academic` | 长期保存正文、文件、配置与历史 |
| 正式网页 | `https://jinx0106.github.io/academic/` | GitHub Actions 构建后的静态页面 |

示例中的 `my-note`、`my-kit`、`handout.pdf` 是演示标识和文件名。只有在你已经创建对应文件后才能执行相应命令。示例中的占位 DOI、期刊和作者信息不要当作真实成果发布。

复制命令和 YAML 时优先使用 Markdown 版本。PDF 适合阅读，打印排版可能让长命令换行。

## 最常用的六件事

| 目标 | 阅读章节 | 使用工具 |
|---|---|---|
| 上传一份 PDF，并在 Resources 中列出 | 单个 PDF 的上传与展示 | `publish --target` + `data/resources.yml` |
| 上传一篇 Markdown 正文 | 上传一篇 Markdown | `plan`、`publish` |
| 上传整套工作文件夹 | 上传一个完整资料包 | 对文件夹执行 `plan`、`publish` |
| 取回一份独立 PDF 后修改 | 取回 PDF | `fetch --path` |
| 取回一篇正文后修改 | 取回单篇 Markdown 条目 | `fetch 文章id` |
| 取回整个资料包后修改 | 取回整个工作文件夹 | `fetch 资料包id` |

# 网站整体功能与内容来源

## 页面功能

| 页面 | 主要内容 | 维护位置 |
|---|---|---|
| Home | 简短 bio、身份、入口、最近的 Writings | `site.yml`；可附加 `content/pages/home.md` |
| About Me | 详细个人陈述、照片位、CV 下载 | `content/pages/about.md`；`site.yml` 的 portrait/cv |
| Research | 研究兴趣介绍、按性质分组的成果清单 | `data/tags.yml`、`data/works.yml` |
| Writings | 按年份组织的博客档案与筛选 | 条目的 `sections` 包含 `writings` |
| Resources | 简单 PDF 或完整资料包、阅读和下载 | `data/resources.yml` 或资源 Markdown |
| Tags | 标签按组展示；点击后汇总各类内容 | 条目 `tags`；`data/tags.yml` |
| 新增独立页 | 例如 Archive、Teaching、个人声明 | `content/pages/`，可配合导航设置 |
| 新增内容栏目 | 例如 Teaching 或 Reading | `site.yml` 的 `collections` |

Home 的最近写作取已发布 Writings 的前五条。它不会把所有资源自动当作博客。Research 的集中成果不需要逐篇创建 Markdown。

## 三层内容如何连接

Obsidian 写作库是临时工作区。`publish.py` 每次临时获取 GitHub 最新源仓库，只提交你明确选中的新增与更新。GitHub Actions 随后运行检查、生成网页并交给 Pages 部署。

本地没有某篇文章，不代表删除远端文章。删除 Academic Blog 中的一个已发布稿件，再发布另一篇，不会产生远端删除。完整工程 AcademicSite 是正常的 Git 仓库；在那里明确提交并推送的删除会改变远端。

## 条目、正文、附件与目录

一个条目有稳定 `id`。一篇纯 Markdown 可以先保存在 `drafts/my-note.md`；发布器会把它保存为远端 `content/writings/文章id/index.md`。资料包以文件夹为单位，主文件必须叫 `index.md`。

取回时，无论最初是单文件还是资料包，都恢复成 `drafts/文章id/index.md` 这种文件夹结构。图片、PDF 和数据在需要时放在同目录或子目录。这是保持相对路径的约定，网页标题仍来自 `title`。

| 内容 | 普通条目的实际地址 |
|---|---|
| Markdown 正文 | `/academic/entries/文章id/` |
| 集中成果列表锚点 | `/academic/research/#成果id` |
| 集中资源列表锚点 | `/academic/resources/#资源id` |
| 集中记录的 PDF 阅读页 | `/academic/read/条目id/` |
| 完整下载包 | `/academic/downloads/条目id.zip` |
| 标签页 | `/academic/tags/标签标识/` |

修改标题、性质或展示栏目，通常不改变普通条目的 `entries` 地址。修改 `id` 会被当作另一个身份；旧条目也不会被自动删除，因此不要用换 `id` 的方式修改旧文。独立页面使用 `slug` 决定地址。

# YAML 基础与填写规则

## 文章 YAML 必须放在开头

```yaml
---
id: my-note
title: "一篇笔记"
type: note
sections: [writings]
tags: [decision-theory]
date: "2026-12-29"
lang: zh
draft: true
---
```

上面的两行 `---` 是实际 Markdown 的一部分。不要把整块元数据放进正文中的 yaml 代码围栏代替它。独立 `site.yml`、`data/works.yml` 等配置文件不需要这两行分隔符。

| 形式 | 正确写法 | 注意 |
|---|---|---|
| 文字 | `summary: "简短介绍"` | 含冒号等符号时建议加引号 |
| 空文字 | `summary: ""` | 不要写成空值/null 代替所有文字字段 |
| 布尔 | `draft: true` | 本手册统一使用不加引号的 true/false |
| 列表 | `tags: [decision-theory]` | 不要把整个列表写成一个字符串 |
| 空列表 | `files: []` | 不需要附件时保持空列表 |
| 日期 | `date: "2026-12-29"` | 支持四位年份；不要带时分秒 |
| 多段文字 | `abstract: |` 后缩进 | 保留摘要、作者短评的段落 |

缩进用空格，同一层级对齐。不要在一个 YAML 区域重复同一个键。字段名、类型标识、文件用途标识区分拼写，建议一律使用文档中的英文键。

## 三个分类字段的区别

| 字段 | 回答的问题 | 示例 |
|---|---|---|
| `sections` | 在网站哪个栏目出现？ | `[writings]`、`[resources]`、两者同时 |
| `type` | 这条内容是什么性质？ | `idea`、`note`、`essay`、`lecture` |
| `tags` | 内容讨论哪些主题？ | `[information-economics, decision-theory]` |

例如 `type: note`、`sections: [resources]` 是完全合理的：它是一份放在 Resources 中的笔记。`type` 不会自动替你改变栏目。

# 文章与资料包：27 个通用字段

这些字段适用于普通博客和有 Markdown 主文件的资源包。完整新笔记模板会预先列出全部 27 项。并非每项都必须填写，空字符串和空列表就是多数可选字段的安全默认值。

| 字段 | 可填类型或值 | 实际作用及填写建议 |
|---|---|---|
| `id` | 稳定标识字符串 | 小写英文字母、数字、短横线、下划线；首字符为字母或数字。模板可留空，发布器首次补全并写回；发表后保持不变 |
| `title` | 非空文字 | 网页标题与列表标题。模板变量取创建时文件名；改名后核对它 |
| `summary` | 文字或 `""` | 列表简介，参与 Search；正文开头不会自动复制 summary |
| `type` | 已登记的性质标识 | 对应 Work type；下面列出当前全部内置选项 |
| `sections` | 已登记栏目的列表 | 普通条目可用 writings、resources 或自定义栏目；可以多选 |
| `tags` | 主题文字标识列表 | 聚合到主题页；建议使用登记过的英文标签 id |
| `date` | 年月日、四位年份或空 | 发表日期、年份归档和倒序排列依据 |
| `updated` | 年月日、年份或空 | 显示修订日期；不会替代 date 作为排序字段 |
| `lang` | 语言标识文字 | 如 zh、en；用于正文语言声明和语言筛选，不自动翻译 |
| `translation_key` | 文字或空 | 双语关联的预留字段，目前不会生成语言切换器 |
| `draft` | true / false | true 排除正式网页；模板默认 true。它不把公开仓库中的源文件变为私密 |
| `example` | true / false | true 只在演示构建出现；真实文章保持 false |
| `view` | article / file / pdf / list | 控制标题打开方式；见下一节 |
| `backlinks` | page / list / both / hidden | 控制 Linked from 在哪里显示 |
| `files_expanded` | true / false | 汇总列表中的 Files 是否默认展开；默认 false |
| `download_bundle` | true / false | 为本地资料生成 ZIP；工作文件夹通常设 true |
| `pdf` | 相对路径、HTTP(S) URL 或空 | 主 PDF 快捷字段；会加入附件列表的首位 |
| `files` | 文件记录的列表 | 定义独立阅读、下载入口及 Material/Format 筛选 |
| `series` | 文字或空 | 系列名称；进入 Course / series |
| `course` | 文字或空 | 课程名称；也进入 Course / series |
| `event` | 文字或空 | 活动、讲座名称；也进入 Course / series |
| `authors` | 作者文字或作者列表 | 显示作者。推荐 `[Collin Xu]` 这种列表格式 |
| `source` | 文字或空 | 正文末尾的来源说明；不等于已经取得转载许可 |
| `license` | 复用说明文字或空 | 显示复用条款；留空显示未指定，不会自动授予开放许可 |
| `aliases` | 文章别名列表 | 供 Wikilink 定位同一条目；不是主题标签的同义词配置 |
| `bibliography` | `.bib` 相对路径或路径列表 | 启用 Pandoc 的文献引用处理，例如 `[references.bib]` |
| `exclude` | 相对路径通配符列表 | 排除文件夹中的指定文件，例如 `["scratch/**", "*.bak"]` |

模板的 `id` 可以为空，但公开源仓库中的条目最终必须有有效 id。`plan` 不写回本地生成值，`publish` 才会持久化它。文件名全为中文时，自动 id 可能是 `entry-...`，这是正常的；也可以在第一次发布前手工指定更易读的英文 id。

## type：当前所有内置选项

| 写入 YAML 的值 | 网页显示名称 | 常见用途 |
|---|---|---|
| idea | Ideas | 想法、初步猜测 |
| note | Notes | 推导、概念辨析、阅读笔记 |
| essay | Essays | 较完整的分析与判断文章 |
| journal-article | Journal articles | 期刊成果 |
| working-paper | Working papers | 工作论文 |
| report | Reports | 报告 |
| news-article | News articles | 新闻或公共写作成果 |
| thesis | Theses & dissertations | 毕业论文、学位论文 |
| lecture | Lectures | 自编 lecture 或整套讲授资料 |
| seminar | Seminars | 讲座资料 |
| slides | Slides | 以幻灯片为主的条目 |
| transcript | Transcripts | 独立文字稿条目 |
| lecture-notes | Lecture notes | 讲义 |
| dataset | Datasets | 以数据为主的条目 |
| code | Code | 以源码为主的条目 |
| other | Other materials | 其他材料 |

类型值使用单数英文标识，例如 `note`，不是网页显示的 `Notes`。`research` 不是一个 type。普通 Markdown 即使设成 journal-article，也不会自动进入 Research 成果列表；该列表由 works.yml 维护。

## view：四种打开方式

| 值 | 标题的行为 | 条件 |
|---|---|---|
| article | 打开 Markdown 正文页 | 适用于普通文章和资源包；集中记录不支持此值 |
| file | 直接打开第一个附件的阅读地址 | 至少有 pdf 或一项 files；适合简单 PDF |
| pdf | 打开含 PDF 框架的站内阅读页 | 必须实际关联至少一个 PDF |
| list | 定位到汇总列表中的本条记录 | 需要展示栏目；适合集中成果或仅列表条目 |

普通 Markdown 的 pdf 模式仍使用原来的 `/entries/id/`。集中 Research/Resources 记录的 pdf 模式使用 `/read/id/`。普通 Markdown 改成 file 或 list 后，旧 entries 地址会保留为跳转。

## backlinks：四种显示选择

| 值 | Linked from 显示位置 |
|---|---|
| page | 正文或 PDF 阅读页，普通模板默认值 |
| list | Research、Resources 等汇总列表，使用可展开区域 |
| both | 页面与列表两处 |
| hidden | 两处都隐藏 |

没有独立页面的列表记录，设 page 不会凭空产生一个正文页。希望论文标题进入站内 PDF，且反向链接只在 PDF 下方，使用 `view: pdf` 与 `backlinks: page`。

# 附件 files、文件用途与格式

## 一份完整附件清单

```yaml
files:
  - path: slides.pdf
    role: slides
    label: "展示稿"
  - path: transcript.md
    role: transcript
    label: "讲座文字稿"
  - path: images/figure.png
    role: other
    label: "图示"
  - path: data/example.csv
    role: dataset
    label: "数据"
```

| 附件字段 | 可填内容 | 作用 |
|---|---|---|
| path | 相对于正文的本地路径 | 例如 data/example.csv；推荐把文件放在同一资料包中 |
| url | 完整 HTTP(S) 地址 | 用于外部文件；与 path 二选一；外部文件不会被工具下载 |
| role | 已登记的 file_roles 键 | 文件用途，决定 Material |
| label | 文字 | 网页文件名称；不是原始文件名 |
| license | 文字 | 该文件的复用说明；默认继承条目 license |

同一附件不要同时填写 path 和 url。路径不要以 `/` 开头，不使用 `..` 跨出工作包，不指向 `.obsidian` 或 `.publisher`。

当 pdf 快捷字段没有匹配到 files 中的既有项时，Research 的 PDF 默认用途为 paper；其他条目若 type 恰好也是一个 file_roles 键则沿用该用途，否则使用 other。希望 Material 明确为 Slides 时，使用 files 记录并指定 role:slides，文件名叫 slides.pdf 本身不会推断出这个用途。

## 当前所有 role 选项

| 值 | 网页 Material 名称 |
|---|---|
| slides | Slides |
| transcript | Transcript |
| lecture-notes | Lecture notes |
| note | Notes |
| dataset | Data |
| code | Source code |
| paper | Paper |
| other | Other files |

图片的格式可以是 PNG，但其用途目前可以填 other。role 回答“用来做什么”，扩展名回答“文件是什么格式”，两者独立。一个 PDF 可以是 slides、paper 或 lecture-notes。

Format 自动从扩展名生成大写值，例如 PDF、MD、PNG、SVG、CSV、ZIP、PY、DTA、IPYNB。不要新增一个顶层 `format` 字段来控制它。识别为某格式不表示网站提供该格式的完整在线编辑器；CSV、DTA 等主要用于下载。

pdf 快捷字段对应的附件会按 PDF 处理。普通外部 url 没有扩展名时，格式可能显示为 LINK；网站不会下载文件来猜测其格式。正文里插入一张图片也不会自动把它加入 files；要让它有独立下载入口并参与 Material/Format 筛选，应显式写进 files。

Markdown 附件提供 Read 和原始 Download；PDF、常见图片提供阅读入口。ZIP 的作用是下载整个资料包，不等于给每篇文章新增一条格式为 ZIP 的 files 记录；因此生成 ZIP 按钮本身不保证 Format 下拉出现 ZIP，除非 files 中确实列出一个 ZIP 附件。

## 文件夹的上传范围

对文件夹执行 publish，会上传其中所有未排除的文件。files 清单控制独立按钮，不是上传白名单。未写进 files 的公开文件仍会随文件夹保存并进入生成的整包 ZIP。

默认排除隐藏文件、隐藏目录、private 目录和 Python 缓存。额外排除规则使用 exclude。文件超过发布工具的 95 MiB 限制时，工具会拒绝；此时可改用你自行维护的外部下载 URL。删除本地旧附件不会自动删除远端旧附件。

# 筛选器逐项对应关系

你截图中的标签页是跨栏目汇总，因此会同时看到 Collection、Material、Format 等选项。

| 网页控件 | 对应数据 | 可选值从哪里来 |
|---|---|---|
| Search | title、summary、abstract、标签显示名、series/course/event、authors、venue/journal | 当前列表的这些文字；不是正文全文搜索 |
| Work type | `type` | site.yml 的 types；当前列表实际出现的类型才进入选项 |
| Topic | `tags` | 已解析的主题标签；别名会合并到规范标签 |
| Collection | `sections` | Research 及 site.yml 的 collections；表示栏目归属 |
| Material | `files[].role`，也包括 pdf 快捷字段转成的附件 | site.yml 的 file_roles；当前列表实际存在的用途 |
| Format | 每个实际附件的扩展名 | PDF、MD、CSV 等；不是 type，也不是手工顶层字段 |
| Course / series | `series`、`course`、`event` 三个字段合并 | 自由文字，当前列表里出现的非空值 |
| Language | `lang` | 列表存在多种语言时才显示 |
| Clear | 清空当前筛选 | 同时清空搜索框 |

不同控件之间使用“同时满足”。Material 与 Format 还要求**同一个附件**同时满足。

例如一个资料包有 Slides/PDF 与 Data/CSV：选择 Slides + PDF 可以找到；选择 Data + CSV 也可以找到；选择 Slides + CSV 会过滤掉这套资料，因为 CSV 的用途是 Data。筛选后，文件列表也只显示满足用途与格式条件的附件。

Search 是不区分大小写的文字包含匹配，不是分词搜索、语义搜索或所有 PDF 的内容检索。附件 label、文件内容和正文全文目前不作为搜索文本。若希望某关键词容易被找到，写进 title、summary 或合适的主题字段。

筛选状态会写入当前网址的查询参数，可以复制链接分享同一个筛选结果。下拉没有某个值时，先检查当前列表中是否真的有已发布条目或附件使用它。

# 日常命令与发布前检查

以下日常命令都在 Academic Blog 根目录执行：

```bash
conda activate academic-site
cd "/Users/jin/Documents/Academic Blog"
```

| 命令 | 作用 | 是否修改 GitHub |
|---|---|---|
| doctor | 检查 Git、gh、仓库设置格式和登录状态 | 否 |
| new | 创建本地带完整字段的新稿件 | 否 |
| plan | 临时读取远端并预览选中的新增/更新 | 否 |
| publish | 校验、提交并推送选中的文件 | 是 |
| status | 查询最近一次发布对应的 Actions | 否 |
| fetch | 从源仓库取回稿件或指定公共配置/文件 | 否；会写本地副本与基线记录 |
| clean | 检查本地副本能否安全清理 | 默认不删；加 --yes 才删本地 |

doctor 不替代完整构建，也不检查你填的邮箱是否属于你的 GitHub。首次配置 author_name 与 author_email 后，通常不需要每篇文章重复登录。凭据使用 gh 的现有配置，不写进 YAML。

publish 打印 Pushed commit 只表示源码已推送。等 status 显示 `completed / success`，或对应 Actions 的 build/deploy 都变绿，才算部署完成。刚推送时还查不到运行或显示 in_progress，可以稍后重复 status。

现在的构建包含元数据、内链、发布保护和真实 TikZ 检查。构建失败时保留本地稿件；GitHub Pages 会继续提供上一次成功版本。

# 六种上传与取回操作

## 一：上传单个 PDF，不创建 Markdown 介绍页

适合“一个标题、一段简介、一份 PDF”。先把自己的文件放到写作库 `attachments/handout.pdf`。

```bash
python .tools/publish.py plan "attachments/handout.pdf" --target files/handout.pdf
python .tools/publish.py publish "attachments/handout.pdf" --target files/handout.pdf
```

接着取回资源清单：

```bash
python .tools/publish.py fetch --path data/resources.yml
open -e "edits/data/resources.yml"
```

保留 resources 列表中所有已有记录，在列表下新增一项。下面展示单项结构，不能用它覆盖整份真实清单：

```yaml
resources:
  # 保留这里已有的其他记录
  - id: my-handout
    title: "我的一份讲义"
    summary: "一句话说明这份资料。"
    type: lecture-notes
    tags: [decision-theory]
    date: "2026-12-29"
    pdf: files/handout.pdf
    view: file
    draft: false
```

```bash
python .tools/publish.py plan "edits/data/resources.yml" --target data/resources.yml
python .tools/publish.py publish "edits/data/resources.yml" --target data/resources.yml
python .tools/publish.py status
```

文件上传与记录更新会分别产生推送。先上传文件，再添加引用，避免记录指向不存在的文件。仅上传未被引用的文件不等于创建 Resources 入口；完成记录并成功构建后再检查网页。

view:file 点击标题直接打开 PDF；改成 view:pdf 会使用站内阅读页。相同方式可把 PDF 放入 files 的子目录，清单路径要一致。

## 二：上传单个 Markdown 正文

在 Obsidian 新建笔记，例如 `drafts/my-note.md`。自动模板会列出全部通用字段。填写 title、主题与正文，选择 type，准备公开时改 draft:false。

```bash
python .tools/publish.py plan "drafts/my-note.md"
python .tools/publish.py publish "drafts/my-note.md"
python .tools/publish.py status
```

纯正文最适合单文件方式。单文件也会收集明确列在 files/pdf/bibliography 中的本地文件，以及能识别的 Markdown/Wikilink 图片和相对文件链接。附件多、文件名复杂或补充文件之间也有相对链接时，使用下一节的整包方式。

单个 Markdown 文件上的 download_bundle:true 也可生成 ZIP，但完整工作文件夹更容易保持结构。不要改已发布稿件的 id 来绕过版本保护。

## 三：上传整个工作文件夹

可以在终端创建一个完整字段的资源包入口：

```bash
python .tools/publish.py new "我的讲座资料" --type seminar --section resources --bundle
```

命令会打印实际目录，名称中带自动生成的唯一后缀。以下统一以你已经准备好的 `drafts/my-kit` 举例，执行时使用真实目录名。

| 相对包目录的文件 | 用途 |
|---|---|
| index.md | 主文件，含文章 YAML |
| slides.pdf | 展示稿 |
| transcript.md | 补充文字稿，通常不带文章 YAML |
| images/figure.png | 插图 |
| data/example.csv | 数据 |

在 index.md 中填写文件清单，设置 sections:[resources]、download_bundle:true、draft:false。

```bash
python .tools/publish.py plan "drafts/my-kit"
python .tools/publish.py publish "drafts/my-kit"
python .tools/publish.py status
```

这里传入整个文件夹。工具不会只上传 index.md，也不会只上传 files 列出的附件。检查 Resources 中的折叠文件区、文字稿 Read、PDF、数据下载、图片与整包 ZIP。原有其他文章应保持不变。

## 四：取回 PDF，修改后覆盖同一份文件

如果 PDF 原先独立上传在 `files/handout.pdf`，执行：

```bash
python .tools/publish.py fetch --path files/handout.pdf
```

默认保存到 `edits/files/handout.pdf`。用适当的 PDF 编辑器修改，或从自己的 LaTeX/文档源重新生成并替换该本地 PDF。Obsidian 主要负责查看 PDF，不会把 PDF 自动转换成可编辑 Markdown。

```bash
python .tools/publish.py plan "edits/files/handout.pdf" --target files/handout.pdf
python .tools/publish.py publish "edits/files/handout.pdf" --target files/handout.pdf
python .tools/publish.py status
```

清单中的 pdf 路径没变时通常不必修改清单。若同时改标题或简介，再单独取回和更新 resources.yml。

也可以指定取回位置，例如 `fetch --path files/handout.pdf --destination attachments/handout-edit.pdf`；上传时 target 仍使用原远端路径。

如果 PDF 在某个资料包内部，例如该包的 slides.pdf，使用第六种方式取回整个包、修改其 PDF，再发布整个包。当前 fetch --path 并不支持任意 content 子路径；不要从网页下载一个 PDF 后直接假定已有版本基线。

## 五：取回单篇 Markdown 条目，修改后更新原文

```bash
python .tools/publish.py fetch my-note
```

这里传入 YAML 中的 id，不带 `.md`，不是网页标题。取回后保存到 `drafts/my-note/index.md`。对于纯正文条目，包中主要就是这个 Markdown 文件；如果该条目原本带附件，会一起取回。

在 Obsidian 修改 index.md，保持 id 不变。公开更新保持 draft:false；可填写 updated 日期。

```bash
python .tools/publish.py plan "drafts/my-note"
python .tools/publish.py publish "drafts/my-note"
python .tools/publish.py status
```

取回后推荐按整个文件夹发布。该命令更新原来的文章，不新增第二篇。当前工具没有 --single 参数把任意文章仅取回为一个孤立文件；这是一项条目级取回操作。

如果本地已有不同内容，fetch 会保留它并拒绝覆盖。此时取到新位置：

```bash
python .tools/publish.py fetch my-note --destination "drafts/my-note-latest"
```

比较并把自己的修改合并到最新副本，之后发布最新副本。不要通过改 id、删 .publisher 或强制覆盖绕过冲突。

## 六：取回完整工作文件夹，修改后重新发布

```bash
python .tools/publish.py fetch my-kit
```

它会恢复 `drafts/my-kit/`，包括 index.md、PDF、图片、数据等远端包内文件。取回的是原始文件，不是网站生成的 transcript.html 或下载页；补充 Markdown 在线页、图形 SVG 和整包 ZIP 会在下次构建重新生成。

修改所需文件；新增附件时更新 index.md 的 files。调整文件名时，同时更新正文链接和 files.path。

```bash
python .tools/publish.py plan "drafts/my-kit"
python .tools/publish.py publish "drafts/my-kit"
python .tools/publish.py status
```

原目录中独立引用的全站 files/ 文件并不属于包内附件；需要另用 fetch --path 获取。外部 URL 对应的文件也不会自动下载到本地。

本地移除一个旧附件再发布，不会删除远端旧附件。需要撤销远端旧文件时，在 AcademicSite 或 GitHub 上明确提交删除，并检查其他引用。

# 清理、撤下、删除与恢复

## 安全部署后清理本地副本

```bash
python .tools/publish.py clean "drafts/my-kit"
```

只有工具确认部署成功、本地内容未变、远端副本一致，才继续：

```bash
python .tools/publish.py clean "drafts/my-kit" --yes
```

清理只移除选中的本地副本，不发送远端删除。单文件模式会保留可能共享的附件。文件夹中出现未上传、被排除、隐藏或已修改的文件时，工具会保守保留整个目录；Finder 的 .DS_Store 也可能触发此类检查。

.publisher 保存远端文件基线与发布收据，应保留。清理之后如果已经没有发布收据，status 提示没有收据并不代表网站消失；下一次发布会重新产生收据。

## 仅从网页撤下文章

取回文章，将 draft 改成 true，保持 id，然后再次 publish。等 Actions 成功后，列表与原正文页撤下。恢复时改回 false 并发布即可。

如果其他已发布文章通过 Wikilink 或嵌入引用它，先处理这些引用，否则构建可能失败，上一次成功版本会继续显示。

## 删除远端当前版本的源文件

在 AcademicSite 先 git pull --ff-only，明确删除对应的 content 子目录或清单记录，提交并推送；也可以在 GitHub 文件页面选择 Delete file / Delete directory 并提交到 main。

仅删除一个 PDF 文件而保留引用它的清单会导致构建失败。删除清单记录也不意味着独立 files/ 文件自动删除。

Public 仓库的原稿和历史可被访问。draft:true、撤下网页、普通文件删除都不是私密访问控制，普通删除也不会清除 Git 历史中的旧版本。未准备公开的新草稿继续留在本地。

# Research 集中成果清单

## 编辑方式

```bash
python .tools/publish.py fetch --path data/works.yml
open -e "edits/data/works.yml"
```

在已有 works 列表中维护记录；不用为每篇论文创建 Markdown。修改完成后：

```bash
python .tools/publish.py plan "edits/data/works.yml" --target data/works.yml
python .tools/publish.py publish "edits/data/works.yml" --target data/works.yml
```

## 成果专用字段

成果记录支持通用元数据，并增加以下 13 个字段：

| 字段 | 值与作用 |
|---|---|
| abstract | 多行文字，可含 Markdown 和数学；显示折叠 Abstract |
| author_note | 一段个人短评，可含 Markdown；放在 Author's note |
| author_notes | 带日期短评的列表，每项为 date、text；可与单段短评共用 |
| journal | 期刊名称文字 |
| venue | 发表或发布场合文字，可与 journal 同时显示 |
| doi | 裸 DOI 或 doi.org URL；工具规范化并检查基本形式 |
| volume | 卷号，推荐引号包裹的文字 |
| issue | 期号，推荐文字 |
| pages | 页码范围文字 |
| year | 四位年份；未写 date 键时作为发表日期的后备值 |
| url | 完整 HTTP(S) 发表页面地址，显示 Publication 链接 |
| status | 自由文字，如 In progress、Under review；不自动控制展示状态 |
| thesis_level | undergraduate / masters / doctoral；也可填其他说明文字 |

thesis_level 的三个标准值分别显示本科毕业论文、硕士论文、博士论文的英文名称。学位论文的 type 通常为 thesis，不是直接把 degree 写进 type。

year 不是强制字段。若同时写 `date: ""` 与 year，空 date 会保留为空；需要年份排序时直接填写 date，或省略 date 键以使用 year。

下面是结构示意，填入真实内容后再公开；不要用虚构 DOI 或发表信息凑满字段：

```yaml
works:
  # 保留其他已有成果
  - id: my-thesis
    title: "真实论文题目"
    authors: [Collin Xu]
    type: thesis
    thesis_level: undergraduate
    date: "2025"
    tags: [decision-theory]
    draft: true
    view: list
    abstract: |
      在这里填写真实摘要。
    author_notes:
      - date: "2026-12-29"
        text: |
          记录当时关心的问题、方法局限与后来理解的变化。
```

没有 PDF 时使用 list，不必填写 pdf。以后先上传实际文件，再增加 pdf 路径并把 view 改成 pdf；backlinks:page 会把反向链接放在 PDF 阅读页下方。

默认分组顺序由 site.yml 的 research_order 决定。未列入顺序的新类型也会在后面出现。Research 上方研究兴趣由标签的 interest 配置决定。

# 标签、栏目、导航与个人资料

## 标签注册与研究兴趣

```bash
python .tools/publish.py fetch --path data/tags.yml
open -e "edits/data/tags.yml"
```

在 tags 映射中增加一项，例如：

```yaml
tags:
  # 保留其他已有标签
  mechanism-design:
    label: Mechanism Design
    group: Decision & Information
    interest: true
    description: "研究规则设计如何影响信息揭示、激励与配置结果。"
    aliases: [mechanism-design-theory]
```

| 字段 | 可填值与作用 |
|---|---|
| 映射的键 | 英文标签 id；决定漂亮、稳定的主题 URL |
| label | 给访客看的显示名称，可中英文 |
| group | 自由分组名；将相近主题放在一起 |
| interest | true 时也成为 Research 上方的研究兴趣入口 |
| description | 该主题的问题简介，可使用 Markdown |
| aliases | 同义标签列表，合并到此规范标签 |

文章中填写 `tags: [mechanism-design]` 即可。即使未登记，新标签也能出现；但显示名、分组与简介较简单，中文标签可能生成以 t- 开头的哈希 URL，因此长期主题推荐先登记英文 id。

标签别名与文章 aliases 不同：前者合并 Topic，后者让不同 Wikilink 名字定位到同一篇内容。group 不会自动生成新的文章性质或栏目。

修改后用原路径作为 target 发布：

```bash
python .tools/publish.py publish "edits/data/tags.yml" --target data/tags.yml
```

## 新增 type、Material 或栏目

先取回 site.yml：

```bash
python .tools/publish.py fetch --path site.yml
open -e "edits/site.yml"
```

在对应映射中追加，不覆盖已有条目：

```yaml
types:
  review: Literature reviews
file_roles:
  exercise: Exercises
collections:
  teaching:
    title: Teaching
    directory: content/teaching
    description: "课程、练习与教学材料。"
navigation:
  - label: Teaching
    url: /teaching/
```

此代码只展示要追加的键；真实文件应保留原有 types、file_roles、collections 与 navigation 项。发布 site.yml 后，可在文章中用 type:review、附件中用 role:exercise、栏目中用 sections:[teaching]。

```bash
python .tools/publish.py plan "edits/site.yml" --target site.yml
python .tools/publish.py publish "edits/site.yml" --target site.yml
```

research 是集中成果保留栏目，不作为普通 collections 键。tags、entries、read、assets、downloads、index 也是集合路由的保留名称。新栏目目录要位于 content 下。

新类型和附件用途只有被已发布内容使用后，相关列表的下拉才会出现。新增 Format 不需要修改映射，实际附件扩展名会提供它。

## 新增 About/Archive 等独立页面

普通独立页在 content/pages 下维护，并有这些专用字段：

| 字段 | 值与作用 |
|---|---|
| slug | 英文 URL 标识；默认使用页面 id；home 对应主页 |
| menu | top 时自动加入导航；留空则通过显式 navigation 控制 |
| order | 整数，较小的自动页面靠前；只排序自动添加的页面 |
| layout | page / archive / collection |
| source_collection | 指定 writings、resources 或自定义集合；留空表示所有条目 |

页面仍支持许多通用文字字段，但普通页面没有博客 type 筛选意义。menu:top 不会重排 site.yml 中显式写好的导航顺序。

例如在本地 `edits/content/pages/archive.md` 创建：

```yaml
---
id: archive
title: Archive
slug: archive
menu: top
order: 60
layout: archive
---
```

```bash
python .tools/publish.py publish "edits/content/pages/archive.md" --target content/pages/archive.md
```

archive 与 collection 两种布局目前都使用汇总列表，可按 source_collection 限定。若要归档所有类型，省略 source_collection。

## 全站配置字段

| 字段 | 作用与可填内容 |
|---|---|
| site_url | 完整 HTTP(S) 站点地址，本项目保持包含 /academic |
| name / initials | 姓名与左上角缩写 |
| role / bio | Home 身份说明与短 bio |
| lang | 全站默认正文语言；不是导航的自动翻译开关 |
| email | 页脚 Email 入口；可留空 |
| cv | 本地 PDF 路径，如 files/cv.pdf；缺失时入口隐藏 |
| portrait.file | 本地照片路径；为空时 About 显示占位 |
| portrait.alt | 照片替代文字 |
| home_links | Home 入口列表，每项 label、url |
| navigation | 顶部导航列表；每项 label 与 url，或 label 与 file |
| collections | 栏目映射；每项 title、directory、可选 description |
| types | 性质键到显示名称的映射 |
| file_roles | 附件用途键到显示名称的映射 |
| research_order | Research 成果性质的排列顺序 |

导航中的站内 url 使用 `/about/` 等相对站点路由，构建器添加 /academic。此导航实现面向站内页面；不要直接把外部 URL 当作站内路径混用。

更换照片可先上传 attachments/portrait.jpg 到 files/portrait.jpg，再更新 portrait.file。CV 同理。修改 bio 不会自动修改 About Me 长文；About 正文需单独取回、编辑和发布。

# 如何新增真正的字段

## 先区分三种扩展

| 扩展目标 | 是否需要改代码 | 示例 |
|---|---|---|
| 给自由文字字段填新值 | 否 | 新课程名、新 series、新 status |
| 给注册型字段增加选项 | 通常只改 YAML 配置 | 新 type、新 role、新栏目、新标签 |
| 新增一个有网页行为的字段 | 需要扩展代码和测试 | audience、difficulty 等新筛选器 |

当前在文章中随意增加 audience，不会自动生成一个 Audience 筛选器。源文件会保留该键，但构建器会提示 unknown field，网页也不会自动显示或索引它。不能仅凭“YAML 允许写进去”就当作网站已经支持。

## 进阶示例：为 audience 增加完整支持

下面是维护代码时的操作清单，不是当前版本已安装的功能。若只是想按受众分类，可以先使用合适的 tags；要独立筛选器再按此扩展。

1. 在 scripts/core.py 的 COMMON 集合加入 audience；在 new_metadata 的返回字典加入 `"audience": ""`。把它加入现有文字字段校验列表，以拒绝错误的数据类型。
2. 在 scripts/generate_templates.py 的 HELP 增加说明，再运行生成器，使默认模板也带新字段。
3. 在 Builder.record 中，在构造 data 后增加 `data["audience"] = item.meta.get("audience", "")`。如需搜索，将 audience 加入 search 使用的字段列表。
4. 如需列表可见，在 record 生成 content 后追加已经转义的展示内容，例如：

```python
audience = item.meta.get("audience", "")
if audience:
    content += f'<p class="audience">{esc(audience)}</p>'
```

5. 在 Builder.filters 中，从当前 items 收集实际值，然后添加一个选择器：

```python
audiences = sorted({i.meta.get("audience", "") for i in items
                    if i.meta.get("audience")})
fields.append(select("audience", "Audience", [(a, a) for a in audiences]))
```

6. 在 theme/academic.js 的 names 中加入 audience，并在筛选条件中加入：

```javascript
(!state.audience || data.audience === state.audience) &&
```

7. 若想在普通正文页也显示 audience，还需修改正文页面渲染；列表代码不会自动覆盖所有布局。新增字段也不会自动出现在 catalog.json，若外部程序依赖它，应同步扩展导出。
8. 增加有效值、错误类型、搜索、筛选组合和 URL 恢复的测试；同步写作区 .tools/core.py，再测试、提交、推送。

维护源代码时先执行 git pull --ff-only。生成模板可运行 `python scripts/generate_templates.py`。完整检查使用工程里的 unittest 和 build --check。对网站渲染有影响的新字段需要查看实际页面后再长期使用。

固定枚举 view、backlinks、layout 也不能通过随意填新词扩展。它们控制页面行为，新增值需要一起改校验和渲染。站点无法从一个新名字猜出应该如何生成网页。

# Obsidian 自动完整 YAML 模板

## 安装更新

本次更新提供 Note、Idea、Essay、Resource 四个完整模板，每个含全部 27 个通用字段及中文注释；另提供没有文章 YAML 的 Supplement 模板。

更新包内的安装脚本只复制工具、模板、手册与指定工程文件。它会把被替换的文件备份到 Academic Blog 的 .academic-backups 中，保留 publish.yml、.publisher、草稿、附件和所有 .obsidian 插件设置。

在运行更新包安装命令前，先在 AcademicSite 执行 git pull --ff-only。安装后在 Obsidian 中完成下面的默认模板选择。

将 academic-manual-update.zip 保存到 Downloads 并解压后，执行：

```bash
conda activate academic-site
cd "/Users/jin/Documents/AcademicSite"
git pull --ff-only
python "$HOME/Downloads/academic-manual-update/install.py" --vault "/Users/jin/Documents/Academic Blog" --site "/Users/jin/Documents/AcademicSite"
```

只想预览安装范围时，在同一命令末尾加 --check。正常安装会显示备份路径；重复运行会跳过内容相同的文件。手册副本位于写作库的 reference 文件夹。

更新源码后提交到 academic 仓库，保留这次改动：

```bash
cd "/Users/jin/Documents/AcademicSite"
git --no-pager diff --stat
git add scripts/core.py scripts/publish.py scripts/generate_templates.py scripts/install_writer.py
git add tests/test_site.py tests/test_writer_install.py writer-kit
git add docs/ACADEMIC_SITE_MANUAL.md docs/OPERATIONS.md docs/UPGRADE.md docs/VALIDATION.md
git add README.md
git commit -m "Add full writing templates and site handbook"
git push
```

这次更新只改变工具、模板与说明。网站已有的个人资料、论文和 Resources 不会被空的演示配置覆盖。

## 让每次新建笔记自动出现字段

1. Settings → Core plugins，确认 Templates 开启。
2. Templates → Template folder location 设为 templates。
3. Settings → Files and links → Default template for new notes，选择 `templates/Note.md`。
4. Default location for new notes 保持指定 drafts。
5. 新建一篇临时笔记，切换 Source mode，确认最上方有 27 个字段，日期变量已展开。

内置功能会给新建的空白笔记插入默认模板。已有正文和 fetch 取回的非空文件不会因为安装模板而被整批改写。Daily notes 等专用功能可以使用自己的模板。

type 默认为 note，sections 默认为 writings，draft 默认为 true。其他大多数可选字段已经提供空字符串、空列表或安全布尔值。自动生成字段不代表软件能替你决定研究主题、作者、许可和内容性质；这些值仍由你填写。

title 取创建当时的文件名。之后重命名文件时核对 title；网页不会通过文件名自动重写你的标题。id 留空由发布器补全；日期变量应显示成实际日期，若仍看到双花括号，先检查 Templates 设置与变量替换，不要把未展开变量直接发布。

顶部属性区较长时可以折叠显示；在 Source mode 中仍能查看全部字段与中文注释。发布器自动补全 id 时可能重新排版 YAML 并移除注释，字段本身仍会保留，模板中的说明也仍可查阅。

想写 idea 或 essay，通常只需改 type。想创建资源包，可以使用本手册第三种上传流程中的 new --bundle，它也会生成全部 27 个字段。已有笔记不要直接在正文后插入第二整套 front matter；切换模板时先在源码模式清空待替换的新笔记内容。

## 补充文字稿的例外

transcript.md、README.md 这类资料包附件通常不应有独立文章元数据。默认模板是面向“条目”的；如果 Obsidian 在新建补充文字稿时也插入了完整 YAML，应删除开头的整块元数据，只保留正文，或清空后使用 Supplement 模板。

尤其不要保留补充附件的 draft:true 再将它列入公开 files：构建器会拒绝发布草稿附件。也不要为每个补充文件都填独立 id 和 type，除非你确实希望它成为独立条目。

## 推荐写作设置

| Obsidian 设置 | 值 |
|---|---|
| New notes | 指定 drafts |
| New attachments | 当前目录下的 attachments 子目录 |
| New link format | Path from current file；旧名称 Relative path to file |
| Use Wikilinks | 开启 |
| Automatically update internal links | 开启 |
| Templates folder | templates |
| Default template for new notes | templates/Note.md |

独立 YAML 文件可用 TextEdit 纯文本或代码编辑器编辑。Obsidian 侧栏不显示 CSV 等文件时，可用 Finder 核对；文件是否参与包上传以实际目录为准。

# 数学、TikZ、双向链接与引用

## 数学与图形

行内公式使用 `$x^2$`，独立公式使用成对的 `$$`。LaTeX Suite 可以辅助输入，网站读取最终 Markdown 源码。

````markdown
$$
\mathbb{E}[u(X)] = \sum_{i=1}^{n} p_i u(x_i).
$$

```tikz
\begin{document}
\begin{tikzpicture}
\draw[->] (0,0) -- (3,0) node[right] {$x$};
\end{tikzpicture}
\end{document}
```
````

TikZJax 的 document 环境已经兼容。网站也支持原来的裸绘图命令和单独 tikzpicture 环境；不要另写 documentclass。需要的前置宏包和自定义宏可放在 document 前，所用宏包必须在构建环境中可用。

代码块语言可用 tikz、pgfplots、latex-figure。网站使用 XeLaTeX 生成 SVG，提供图源与 SVG 下载，并按源代码缓存。普通数学公式以 MathML 输出。任意插件的专有交互效果不会自动成为网站功能。

## 链接与反向引用

```markdown
[[my-note]]
[[my-note|显示的标题]]
[[my-note#某个小标题]]
![[my-note]]
![[my-note#某个小标题]]
```

Wikilink 主要使用已发布条目的 id 或 aliases。网站根据远端完整索引解析，因此目标原稿可以不在本地 Obsidian 中；本地 Obsidian 的补全和关系图只知道本地文件，这两者的知识范围不同。

嵌入正文应独占一段。整篇和标题章节嵌入可用；任意单块嵌入、循环嵌入不支持。简单块 id 可用于定位链接。缺失目标和循环引用会中止构建，避免上线断链。

引用同包图片时可以用 `![图示](images/figure.png)`。大量附件之间互相链接时用整包上传，避免只收集一部分依赖。

## 文献引用

将自己的 .bib 文件放在包内，填写 bibliography，例如 `[references.bib]`，在正文使用 Pandoc 的 `[@citation-key]`。工具会启用 citeproc。文献数据和键必须由你提供，网站不会自动补全缺失的书目信息。

# 维护、备份与故障排查

## 修改代码之前同步

```bash
cd "/Users/jin/Documents/AcademicSite"
git pull --ff-only
```

日常写作工具直接向 GitHub 提交，因此 AcademicSite 可能落后于远端。先拉取，再改代码与测试。写作区工具的 core.py、publish.py 与工程副本需要一起更新。

```bash
python -m unittest discover -s tests -v
python scripts/build.py --check
```

真实 TikZ 集成检查需要本地完整 TeX 环境，可使用 TEST_TIKZ=1；GitHub Actions 已安装所需工具并执行该检查。日常写作与发布不要求你在 Mac 上安装完整 TeX。

## 备份建议

GitHub 保存源文件和历史，但不等于你自己控制的独立备份。可定期保留 AcademicSite 的离线副本、当前未发布稿件，以及 Academic Blog 中的 .publisher 与 publish.yml。下载成功部署的整包能取得公开材料，但不能替代所有草稿与版本记录。

## 常见问题

| 现象 | 先检查什么 |
|---|---|
| 文章上传但网页没有 | draft 是否 false、example 是否 false、对应 Actions 是否成功 |
| 想看中文却界面还是英文 | lang 控制正文语言，不自动翻译导航 |
| Work type 没有新值 | site.yml 是否登记，且当前列表是否有已发布条目使用它 |
| Material 没出现 | 文件是否写进 files，role 是否登记，当前列表是否包含它 |
| Format 没出现 | 是否真的有列出的附件使用该扩展名，而不是仅生成了整包 ZIP |
| Search 找不到正文里的词 | 当前是元数据搜索；把关键字放进 summary 或相关字段 |
| YAML 报重复键 | 是否在完整默认模板后又追加了一整段同名字段 |
| 提示 unknown field | 检查拼写；新增字段需按进阶章节实现行为 |
| 新模板里的变量没展开 | 检查内置 Templates 设置和默认模板选项，确认实际源码 |
| 附件提示 draft 不可发布 | 检查 transcript 等补充文件是否误带默认 draft:true 元数据 |
| fetch 报本地内容不同 | 用 --destination 取到新目录，再手动合并 |
| publish 报远端已变化 | 先取回最新版本，不改 id 绕过基线 |
| /var 与 /private/var 路径错误 | 使用包含 macOS 路径修复的最新版 .tools/publish.py |
| clean 拒绝清理文件夹 | 检查未发布修改、隐藏文件、排除项与收据；不要直接删发布状态 |
| 点击正文内链导致构建失败 | 目标是否已公开、id/aliases 是否正确、标题是否存在 |
| PDF 已上传但没展示 | 资源清单或 Markdown 是否引用了它，路径是否一致 |
| 删除本地附件后远端仍在 | 当前上传不发送删除；远端删除要明确提交 |
| publish.py 更新后导入报错 | core.py 与 publish.py 必须成对更新 |

# 功能边界与官方参考

当前已经实现并由你测试过的主要功能：个人介绍与照片位、CV、集中成果、主题聚合、博客与资源、组合筛选、Markdown 附件在线阅读、PDF 与文件下载、完整 ZIP、数学公式、TikZ、链接与反向链接、按需取回和安全本地清理。

尚未实现：完整中英文切换、自动翻译、登录保护、评论系统、动态数据库、服务器端数据分析、PDF 全文搜索、任意 Obsidian 插件效果、任意自定义字段的零代码筛选器。此手册不会把这些能力表述为已经存在。

官方参考，主要用于理解应用本身；本网站字段和命令以本手册及当前工程代码为准：

- [Obsidian 设置：默认笔记模板与文件链接](https://obsidian.md/help/settings)
- [Obsidian Templates：模板变量与插入](https://obsidian.md/help/plugins/templates)
- [TikZJax 标准写法](https://github.com/artisticat1/obsidian-tikzjax)
- [LaTeX Suite 输入辅助](https://github.com/artisticat1/obsidian-latex-suite)
- [GitHub：删除文件与 Git 历史](https://docs.github.com/en/repositories/working-with-files/managing-files/deleting-files-in-a-repository)
- [GitHub CLI：配置 Git 凭据助手](https://cli.github.com/manual/gh_auth_setup-git)

手册编写依据：当前 scripts/core.py 的字段校验、scripts/publish.py 的发布/取回/清理逻辑，以及 scripts/build.py、theme/academic.js 的页面与筛选实现。你之后修改这些行为时，应同步更新手册与模板。
