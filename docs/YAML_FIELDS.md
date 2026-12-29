# YAML 字段说明与页面效果

文章开头两个 --- 之间叫 front matter。研究清单、标签注册表和网站设置是独立 YAML 文件。
缩进使用空格；true/false 不加引号。日期用 YYYY-MM-DD，或仅写年份。
正文可写中文或英文；示例日期不是你的实际发表日期。

## 最重要的三个字段

| 字段 | 回答的问题 | 改动效果 |
| --- | --- | --- |
| sections | 在哪里展示？ | 决定出现在 Writings、Resources 或你新建的栏目 |
| type | 内容是什么性质？ | 决定性质标签和组合筛选，不改变文章地址 |
| tags | 讨论什么主题？ | 决定进入哪些标签页与研究兴趣页 |

文件夹用于组织源文件，sections 用于决定页面归属。
type: note 不会自动把资源搬进 Writings；需要同时设置对应 sections。
同一份笔记可使用 sections: [writings, resources]，正文只生成一份。

## 博客和资源条目

| 字段 | 类型／默认值 | 网页变化 |
| --- | --- | --- |
| id | 稳定英文标识；new 命令自动生成 | 固定网址、内链、反向链接的身份；发表后保留 |
| title | 必填文字 | 页面和列表中的标题 |
| type | 必填；site.yml 的 types 之一 | 作品性质和筛选选项 |
| sections | 列表；默认由源集合决定 | 出现的栏目，可多个 |
| summary | 可选文字 | 列表简介，并参与关键词检索 |
| tags | 列表，默认 [] | 主题页、研究兴趣页、标签筛选 |
| date | 日期或年份，可留空 | 发表时间及倒序排列；无日期归 Undated |
| updated | 可选日期 | 显示修订日期，保留原发表时间 |
| draft | 布尔，默认 false；写作模板为 true | true 从正式网页中排除，--drafts 中可见 |
| example | 布尔，默认 false | true 只在 --demo 下出现并标为演示 |
| lang | 语言标识；默认 site.yml 的 lang | 正文语言声明、语言筛选；不触发翻译 |
| translation_key | 可选文字 | 为以后关联不同语言版本保留，目前不生成切换器 |
| aliases | 字符串列表 | 给同一条目增加 Wikilink 可用的名字 |
| files | 文件记录列表，默认 [] | 阅读、下载入口，以及资料用途和格式筛选 |
| pdf | 可选路径或 http(s) 地址 | 主 PDF 的快捷写法，会自动成为第一个下载文件 |
| view | article／file／pdf／list | 选择文章页、直接文件、站内 PDF 阅读页或仅列表条目；见下表 |
| files_expanded | 布尔，默认 false | 列表内文件区默认折叠；true 时默认展开 |
| backlinks | page（默认）／list／both／hidden | 反向链接仅在阅读页、仅在列表、两处显示或完全隐藏 |
| download_bundle | 布尔，默认 false | 生成公开资料包 ZIP |
| series | 可选文字 | 系列筛选、显示和检索 |
| course | 可选文字 | 课程筛选、显示和检索 |
| event | 可选文字 | 讲座／活动筛选、显示和检索 |
| authors | 文字或作者列表 | 作者信息 |
| source | 可选文字 | 来源说明，不代表已获得某种使用许可 |
| license | 可选文字 | 复用说明；留空显示未指定 |
| exclude | 相对路径通配符列表 | 文件夹发布和打包时排除这些文件 |
| bibliography | .bib 相对路径或路径列表 | 启用 Pandoc citeproc，如 [@paper-key] |

id 只能使用小写英文字母、数字、短横线和下划线，首字符为字母或数字。
标题和标签显示名可使用中文。新标签可以直接使用；未登记的标签进入 Other topics。
未知 type 会提示在 site.yml 登记，不会把拼写错误默默作为新类别。
未知顶层字段会发出警告，方便发现例如 summmary 这样的拼写错误。

简单笔记：

~~~yaml
---
id: my-first-note
title: "我的第一篇笔记"
type: note
sections: [writings]
tags: [decision-theory, incomplete-preferences]
date: 2026-12-29
lang: zh
draft: false
---
~~~

把 type 改为 essay，会进入 Essays 筛选。
把 sections 改为 [writings, resources]，两边都会显示。
把 tags 增加 information-economics，对应主题页也会收录。
上述修改都不改变 /academic/entries/my-first-note/。

## 成套资源

~~~yaml
---
id: signals-lecture-kit
title: "信号与信念更新"
summary: "展示稿、文字稿和练习数据。"
type: lecture
sections: [resources]
tags: [information-economics, bayesian-updating]
series: "信息经济学学习资料"
lang: zh
date: 2026-12-29
draft: false
download_bundle: true
exclude: ["scratch/**", "*.bak"]
files:
  - path: slides.pdf
    role: slides
    label: "展示稿"
  - path: transcript.md
    role: transcript
    label: "讲座文字稿"
  - path: data/signals.csv
    role: dataset
    label: "练习数据"
---
~~~

files 的字段：

| 字段 | 作用 |
| --- | --- |
| path | 本地相对路径，相对于当前 Markdown；也可指向站点 files/ 下已有文件 |
| url | 外部 http(s) 下载地址；与 path 二选一 |
| role | 资料用途，对应 site.yml 的 file_roles；默认 other |
| label | 按钮旁显示的名称；默认文件名 |
| license | 该文件独立的复用说明；默认继承条目 license |

格式由扩展名识别。资料用途由 role 决定：同样的 PDF 可以是 Slides、讲义或报告。
一个资料条目含多种附件，就能从多种 Material 筛选中找到。
Material 和 Format 同时选择时，要求同一个附件同时满足条件。
Markdown 附件会生成阅读页，不会因而变成一篇博客。
外部文件不下载到资料包；ZIP 只包含本地发布的材料。

## 简单 PDF：标题和简介即可

不需要正文的资料，直接维护 data/resources.yml：

~~~yaml
resources:
  - id: short-handout
    title: "一份简短的讲义"
    summary: "对这份 PDF 的一句话介绍。"
    type: lecture-notes
    tags: [information-economics]
    pdf: files/short-handout.pdf
    view: file
~~~

先上传真实 PDF，再填清单。这里不需要为 short-handout 创建 Markdown。
条目进入 Resources、相关标签和资料筛选，点击标题直接打开文件，没有介绍页。
date、authors、tags、summary 都可按需填写；不存在的内容不会被要求补成一篇文章。
如果只准备了一份带 YAML 的 Markdown，也可使用 view: file 和 pdf，正文留空。

| view | 点击标题后 | 适用内容 |
| --- | --- | --- |
| article | 完整 Markdown 正文页 | 普通文章和资料包；Markdown 默认值 |
| file | 直接打开主文件 | 简单 PDF 等；resources.yml 默认值 |
| pdf | 站内 PDF 阅读页，包含 PDF 框和直接打开／下载入口 | 研究论文或资料 PDF |
| list | 定位到列表中的该条目 | 只列出的记录；works.yml 默认值 |

主文件优先使用 pdf 快捷字段；没有 pdf 时，file 模式使用 files 中第一个文件。
pdf 模式会从附件中选择 PDF，没有 PDF 会明确报错。
集中记录只有元数据，使用 list/file/pdf；完整 article 模式使用 Markdown。

列表中的 Files (N) 默认收起，点击后才能看到逐项下载和整包下载。
files_expanded: true 可让某个条目默认展开。正文页中的完整下载列表不受此开关影响。
修改这些设置不会改变附件格式、标签或筛选规则。

## 反向链接放在哪里

~~~yaml
view: pdf
backlinks: page
~~~

例如用于 works.yml 中的论文：Research 列表不显示 Linked from，
点击标题后进入 PDF 阅读页，反向链接显示在 PDF 下方。

| backlinks | 列表 | 文章／PDF 阅读页 |
| --- | --- | --- |
| page | 隐藏 | 显示 |
| list | 点击 Linked from (N) 展开 | 隐藏 |
| both | 点击 Linked from (N) 展开 | 显示 |
| hidden | 隐藏 | 隐藏 |

即使隐藏，链接关系仍被计算；开关只影响展示。
只列出的条目或直接文件没有阅读页，默认 page 因而不显示反向链接；
需要查看时可以改为 list/both，或使用 pdf 阅读模式。
站内 PDF 最适合嵌入；外部来源是否允许嵌入取决于来源网站和浏览器，阅读页始终提供直接打开入口。

## Research 集中清单

直接修改 data/works.yml，不需要为成果建立 Markdown：

~~~yaml
works:
  - id: undergraduate-thesis
    title: "填写你的本科毕业论文标题"
    authors: [Collin Xu]
    type: thesis
    thesis_level: undergraduate
    date: 2026
    lang: en
    tags: [decision-theory]
    pdf: files/undergraduate-thesis.pdf
    view: pdf
    backlinks: page
    abstract: |
      在这里填写摘要，可以分段，也可以写 $u(x)$。

      这是第二段。
    author_notes:
      - date: 2026-12-29
        text: |
          在这里记录你现在如何看待这篇工作。
      - date: 2027-06-01
        text: |
          可在以后追加带日期的新反思；日期与论文发表时间分开。
~~~

这只是填写结构，不能在尚无该 PDF 时原样发布。没有 PDF 就先删除 pdf 字段。

研究记录额外支持：

| 字段 | 网页效果 |
| --- | --- |
| type | 研究成果分组，如 journal-article、working-paper、report、news-article、thesis |
| thesis_level | undergraduate、masters、doctoral，显示相应学位论文名称 |
| authors | 作者，保持填写顺序 |
| venue／journal | 发表场所／期刊名，均为可选 |
| volume／issue／pages | 卷、期、页码 |
| doi | DOI 或 https://doi.org/ 开头的地址，生成 DOI 入口 |
| url | 外部发表位置 |
| pdf | 本站路径或外部 PDF 地址 |
| abstract | 可展开的摘要，使用 Markdown |
| author_note | 可展开的一段作者短评 |
| author_notes | 带 date 和 text 的列表，可累计保存；按填写顺序展示 |
| files | 额外数据、代码等文件，写法同资源条目 |
| year | date 缺省时可用的年份 |
| status | 显示状态文字；当前分组由 type 控制，不据此推断已发表 |

以上基本信息均不会自动推断。没有期刊或 DOI 就留空。
每条成果仍可通过 /academic/research/#id 定位，也参与标签聚合和反向链接。
view: pdf 时标题与新的站内引用进入 /academic/read/id/ 阅读页。

## 标签与研究兴趣

~~~yaml
tags:
  decision-theory:
    label: Decision Theory
    group: Decision & Information
    aliases: [decision]
    interest: true
    description: |
      简要介绍这个领域主要研究什么问题。
~~~

| 字段 | 效果 |
| --- | --- |
| 标签键 decision-theory | 稳定网址和内容关联标识 |
| label | 显示文字，可中文；改它不会改变网址 |
| group | 在 Tags 页面放在哪个组 |
| aliases | 同义标签自动归并到这个标签 |
| interest: true | 出现在 Research 顶部研究兴趣区 |
| description | Research 上的简要介绍和该标签页的简介 |

标签页自动汇总研究清单、博客和资源，无需复制内容。

## 新增页面与全站配置

Research 成果由 works.yml 管理；博客 sections 不直接使用保留的 research 栏目名。
普通页面额外字段：slug、menu: top、order。
layout 可为 page（默认）、archive、collection。
source_collection 可让 archive/collection 只展示某个集合；不填则汇总全部公开条目。
当配置 navigation 时，直接调整其中条目的顺序即可改变主导航。
CV 的文件不存在时入口自动隐藏；放入 files/cv.pdf 后自动出现。

## About Me 个人照片

在 site.yml 中配置，不写在文章开头：

~~~yaml
portrait:
  file: ""
  alt: "Portrait of Collin Xu"
~~~

file 留空时，About Me 会显示一块安静的照片占位框。
桌面布局放在正文右侧；窄屏时居中排列。照片采用 4:5 竖幅区域。
准备好照片后，把图片保存／上传为 files/portrait.jpg，再改成：

~~~yaml
portrait:
  file: files/portrait.jpg
  alt: "Collin Xu 的个人照片"
~~~

file 是相对工程根目录的图片路径；支持 JPG、PNG、WebP 等常用图片。
alt 是图片的替代文字。网站会将真实图片随构建发布，并自动带上 /academic/ 前缀。
图片按比例裁切填满区域；可先准备一张接近 4:5 的照片。
已经填写路径但文件不存在时会明确报错，避免发布出损坏的图片。
