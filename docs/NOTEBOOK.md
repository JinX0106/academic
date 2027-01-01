# Notebook：学习、阅读与评论

Notebook 是学习与阅读入口，Writings 是全部博客写作的归档。同一条目只有一个
`id` 和一份正文，栏目、标签页和研究兴趣页都指向它的 `/entries/id/` 地址。
本更新沿用现有公式、长公式滚动、文章目录与资源下载设置。

## 页面与类别

Notebook 上方是按领域分组的学习计划、可选的 Currently learning / Currently reading，下面是四类入口与可筛选的
时间归档。支持 Search、Work type、Topic、Course / series，以及多语言内容的 Language。
搜索和筛选继续使用已有前端；类别入口把所选 `type` 放入网址，方便分享。

| Obsidian 模板 | type | 用途 |
|---|---|---|
| LearningLog.md | learning-log | 学习进度、阶段回顾、困难与下一步 |
| ReadingNote.md | reading-note | 阅读笔记、数学推导、概念辨析 |
| BookReview.md | book-review | 书评、理解变化与保留意见 |
| PaperReview.md | paper-review | 论文问题、机制、方法与评论 |

四个模板在原来 27 个字段的基础上增加可选的 `chapter`，共 28 个字段和填写注释，默认：

```yaml
type: reading-note
sections: [notebook, writings]
lang: en
draft: true
```

中文正文可将 `lang` 改为 `zh`。当前目录标题仍按正文语言切换，这是保留的设置。
`series` 可填一本书、一门课或一个持续阅读计划的名称；`course` 也会进入系列筛选。
`source` 记录来源，完整书目、DOI 或作者年份可放在正文的书目信息小节；涉及正式
引用时继续使用原有 `bibliography` 字段和 `.bib` 文件。

## 按时间检索

Writings、Notebook 的文章区，以及书籍汇总页，都有 Browse by date：Year 和 Month。
使用文章的 `date`，不是 `updated`；可以和类型、主题、系列、搜索一起筛选。
未填写日期的文章在 Year 中选择 Undated；只填写年份的文章可按年找到，不属于某个月。
时间条件会保存在网址中，分享网址即可保留检索条件。Clear 会清除全部筛选条件。
日期筛选只影响文章列表，不隐藏或改变上方的当前计划。

## 栏目归属与全部写作归档

`site.yml` 新增：

```yaml
collections:
  notebook:
    title: Notebook
    directory: content/notebook
    description: "Learning in progress, reading notes, and critical reflections."
    also_in: [writings]
```

这是在原有 collections 下新增一项，不要删除原来的 writings / resources。
`also_in` 属于站点栏目配置，不是单篇文章字段。即使某篇文章只写
`sections: [notebook]`，构建器也会把它纳入 Writings，且只显示一次。
首项 `notebook` 保留，因此普通文章的 Back 返回 Notebook。

也可以给已有 `type: note` 的文章加上 Notebook 栏目，不必改类型或移动文件。
文件位置和栏目归属是两回事：原有文章保留在旧文件夹，网址由 `id` 决定。
Resources 的集中下载条目与 Research 的成果清单继续按原栏目组织；Writings
在这里指博客文章归档，Notebook 学习文章全部进入其中。

新增自定义写作性质时，在 `site.yml` 的 `types` 登记显示名，再在模板中使用该值。
当前四张快捷卡片对应上述四类；额外类别仍会出现在 Notebook 列表与 Work type 筛选中。

## 顶部学习计划：和 Obsidian 一样勾选任务

编辑 `AcademicSite/data/notebook-plan.md`。这是一个集中计划文件，和单篇博客分开：

```markdown
---
title: "Winter study plan"
period: ""
updated: "2027-01-01"
lang: en
---

## Mathematics

- [ ] Analysis I — current chapter or milestone

## Computing

- [x] Academic Website
- [ ] Stata Practice — next exercise
```

`##` 创建领域分组，可自由增加、改名和排序；`- [ ]` 为待办，`- [x]` 为已完成。
每项后面可写当前章节或里程碑，也可用 `[[已发表文章id]]` 链接到相关学习日志。
页面自动显示完成数量；数量只描述勾选的任务，并非对学习掌握程度的评分。
桌面按两列排领域，窄屏按一列排列。网页访客看到的是你发布的清单状态。
网页状态标记是静态图标，不能点击切换。你在 Obsidian 的原稿中勾选，发布后更新展示。
上一版浏览器复选框的点击不会回写 GitHub，本版已移除这类可交互输入框。

本次计划按你提供的截图预填四个领域和两项完成状态，供预览时核对。
`updated` 用 YYYY-MM-DD，`period` 是可选的自由文字，`lang` 按计划正文语言填写。
这份文件没有文章的 id、type、sections，也不在 Writings 中制造另一篇计划文章；
有实质内容的阶段回顾可以使用 LearningLog 模板发表。

新增的 `LearningPlan.md` 是专门的清单模板，不属于四类文章模板，不带文章字段。
已有计划直接取回再改即可。确认部署后，在 Academic Blog 中使用：

```bash
python .tools/publish.py fetch --path data/notebook-plan.md
```

然后在 Obsidian 打开 `edits/data/notebook-plan.md`，勾选或修改任务，再运行：

```bash
python .tools/publish.py plan "edits/data/notebook-plan.md" --target data/notebook-plan.md
python .tools/publish.py publish "edits/data/notebook-plan.md" --target data/notebook-plan.md
```

更新它只改计划，不会创建或删除各本书的文章。也可直接在 AcademicSite 编辑该文件后用 Git 提交。

## 一本书或课程的独立笔记页

这是可选功能，不必给每一个计划任务都建页面。在 `data/notebook-studies.yml` 注册需要的汇总页：

```yaml
studies:
  - id: analysis-i
    title: "Analysis I"
    author: "Amann"
    series: "Analysis I"
    summary: "Chapter notes, derivations, and open questions from my reading."
```

`id` 是稳定的英文标识，对应 `/academic/notebook/studies/analysis-i/`；
`title`、`author`、`summary` 决定页面文字。`series` 要和文章的系列字段一致，省略时使用 title。
每个 id 和 series 都应唯一。删除某一注册项仅移除汇总页，不删除对应文章；同时移除原计划中的旧链接。

在 Analysis I 的某一篇笔记中填写：

```yaml
type: reading-note
sections: [notebook, writings]
series: "Analysis I"
chapter: "Chapter 1"
```

该笔记同时进入 Writings、Notebook、主题标签页和 Analysis I 汇总页，正文仍然只有一份。
`chapter` 可填文字或章节号；空值进入 General notes。Chapter 2 会排在 Chapter 10 之前。
同一章节可有多篇笔记，它们在章内按原发表日期排序。改变 chapter 只调整分组，改变 series 会调整所属汇总页，
文章自身的固定地址不变。旧文章不填 chapter 也照常构建。

计划中的对应任务可以写成普通 Markdown 链接：

```markdown
- [ ] [Analysis I — Amann](/notebook/studies/analysis-i/)
```

本版的初始计划已为 Analysis I 配好链接；如果已有自己的计划文件，工具会保留它，
可以自行按以上写法给需要的项目加链接。未加链接的任务保持普通清单项。

Obsidian 更新汇总页注册表：

```bash
python .tools/publish.py fetch --path data/notebook-studies.yml
python .tools/publish.py publish "edits/data/notebook-studies.yml" --target data/notebook-studies.yml
```

先发布站点对新字段的支持，再上传带 chapter 的新文章。章节内容继续使用 ReadingNote 等普通模板。

## 可选的当前学习和阅读概览

想额外突出一两个当前重点时，可以编辑 `AcademicSite/data/notebook.yml`，无需给每本正在读的书另建 Markdown。
两项列表都为空时，这个额外概览不显示，页面直接展示上面的计划：

```yaml
learning:
  - title: "A course or learning project"
    status: "In progress"
    progress: "Working through chapter 3"
    detail: "The question I am trying to understand."
reading:
  - title: "A book or paper title"
    kind: "Book"
    author: "Author name"
    status: "Reading"
    progress: "Chapters 1–2"
```

| 字段 | 作用与取值 |
|---|---|
| learning / reading | 两个顶层列表；暂时没有内容时保留 `[]` |
| title | 每条必填，书、论文、课程或计划名称 |
| detail | 可选的简要说明，普通文本 |
| status | 可选自由文本，例如 Planned、In progress、Reading、Paused、Finished |
| progress | 可选自由文本，例如章节范围、已完成任务、当前疑问；不会自动计算进度 |
| kind | 可选自由文本，例如 Book 或 Paper |
| author | 可选作者文字 |
| entry | 可选的已发布条目 `id`；标题会链接到对应文章 |
| url | 可选 http(s) 外链，或 `/research/` 这类站内路径；与 entry 二选一 |

除两个列表外，条目中的值均按文字填写。`entry` 必须指向实际发布的条目，
真正的草稿不能作为公开概览的跳转目标。概览文字不会另外制造 Linked from。
删除一条概览记录只会移除该条状态展示，不会删除它链接的文章。

## 使用新模板

预览通过并应用更新后，Academic Blog 的 `templates/` 会多出四个文章模板和一个 LearningPlan 清单模板。
原来的默认模板、插件设置和既有模板保留。

- 主要写阅读笔记时，可把 Default template for new notes 改为 `templates/ReadingNote.md`。
- 要改用另一个模板，先在新稿中选中全文清空，再执行 Templates: Insert template，
  选择 LearningLog / BookReview / PaperReview，避免出现两段 YAML。
- 写作时继续使用每篇一个工作文件夹，把 `index.md` 和附件放在一起。
- 四个模板的 `draft` 默认是 true；决定公开时再改为 false。

也可以在 Academic Blog 的终端离线创建完整工作文件夹：

```bash
python .tools/publish.py new "My reading note" --type reading-note --bundle
python .tools/publish.py new "My learning progress" --type learning-log --bundle
python .tools/publish.py new "My book review" --type book-review --bundle
python .tools/publish.py new "My paper review" --type paper-review --bundle
```

默认生成 `drafts/唯一标识/index.md`，包含完整字段与对应正文小标题。
这些命令只创建本地文件，不会提交或发布。

## 发布、取回与更新

新栏目配置部署到 GitHub 后，继续使用原有命令：

```bash
python .tools/publish.py plan "drafts/实际文件夹"
python .tools/publish.py publish "drafts/实际文件夹"
python .tools/publish.py fetch 实际文章id
```

修改取回的内容，再 publish 同一文件夹即可。临时清理、更新冲突检查、附件和 ZIP
规则与原来一致；不因本地删除而撤下远端文章。

若希望通过 Obsidian 修改顶部概览，可以取回集中配置：

```bash
python .tools/publish.py fetch --path data/notebook.yml
```

默认保存在 `edits/data/notebook.yml`。修改后：

```bash
python .tools/publish.py plan "edits/data/notebook.yml" --target data/notebook.yml
python .tools/publish.py publish "edits/data/notebook.yml" --target data/notebook.yml
```

也可直接在 AcademicSite 修改该文件，再用 Git 提交。新类型第一次发布之前，
应先完成 Notebook 配置的正式应用与部署；临时预览不会改变远端栏目。

## 本次先验收预览

更新工具的 `--preview` 在系统临时副本内合并栏目并构建，不写入 AcademicSite 或
Academic Blog，不运行 Git 提交或推送。默认加入五篇明确标记为 Preview 的示例，
用于测试四类入口、跨年月筛选、Analysis I 的两个章节、Writings 汇总，以及文章目录；它们只在临时副本中。
`--no-examples` 可只查看真实已发布内容。正式应用不会安装演示文章或虚构阅读进度。

`--apply --vault ...` 会在后续确认后安装网站改动、五个新模板和写作工具。
本阶段按更新包 README 只运行预览即可。
