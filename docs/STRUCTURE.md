# 结构与固定规则

## 三层

1. Obsidian 写作区：只保存当前稿件、附件、模板和少量发布状态。
2. GitHub 源仓库：长期保存完整原稿、资源、配置和版本历史。
3. GitHub Actions / Pages：读取完整源仓库，生成并发布静态网站。

写作区不是完整源仓库的镜像。发布工具创建一次性 Git 克隆，覆盖明确选中的文件，
提交并推送后移除临时克隆。它不提交删除操作。

## 页面如何产生

| 页面或文件 | 数据来源 |
| --- | --- |
| / | site.yml 的个人信息，可附加 content/pages/home.md |
| /about/ | content/pages/about.md |
| /research/ | data/tags.yml 的 interest 标签 + data/works.yml 的成果 |
| /writings/ | sections 包含 writings 的已发布文章，按年排列 |
| /resources/ | sections 包含 resources 的已发布文章或资料包 |
| /resources/ 中的简单记录 | data/resources.yml，无需独立 Markdown |
| /tags/ | 活跃标签与重点研究兴趣，按 group 分组 |
| /tags/标签标识/ | 全部带该标签的成果、博客和资源 |
| /entries/文章标识/ | 博客或资源正文的唯一固定地址 |
| /research/#成果标识 | 集中清单中某一成果的固定位置 |
| /read/条目标识/ | 集中研究成果或简单资料的可选站内 PDF 阅读页 |
| /downloads/文章标识.zip | 生成的公开资料整包 |
| catalog.json | 精简的公开内容目录，用于查询和未来扩展 |

本工程部署在 /academic/；表中所有站内路径都会自动带上 /academic 前缀。
例如实际文章地址为 /academic/entries/文章标识/。
固定地址来自 id，不随标题、type、sections 或文件夹分类变化。
改变 id 会改变地址和内链目标，故发表后应保留。
view 可改变点击标题后的打开方式；普通 Markdown 改为 file 时，其原 entries 地址保留为文件跳转，
无需显示介绍页。集中记录的旧列表锚点仍保留，pdf 模式增加 read 阅读入口。
普通独立页的 slug 决定其网址；改 slug 后需自行维护既有外部链接。

## 文件与条目的关系

- 一个普通文章文件必须有 id、title、type。
- 文件夹主文件 index.md 必须有文章元数据。
- 同包其他 Markdown 如果有 id 和 type，也成为独立条目。
- 没有这些字段的 README、transcript.md 等是补充文件，不加入 Writings。
- files 中声明的 Markdown 补充文件自动生成在线阅读页，并保留原文件下载。
- 文件夹是一个公开发布单元；除排除项外的文件都会保存到公开资产并包含在 ZIP 中。
- 默认排除隐藏项、private/ 和 Python 缓存；也可使用条目的 exclude 列表。
- draft/example 的 Markdown 不进入正式网页输出。公开源码仓库中的原始文件仍可见，
  所以真正私密的正文与附件应放在未上传的本地位置或被排除的目录中。

同一条目可被多个 sections 引用；生成一份正文，不复制为多篇文章。
成果清单条目同样参与标签和反向链接索引，不创建额外的论文 Markdown 或空详情页。
data/resources.yml 提供相同的集中记录能力，适合只需要标题、简介和 PDF 的资料。
列表下载区默认折叠；反向链接默认放在阅读页，避免列表过于繁杂。

## 链接与数学

~~~markdown
[[article-id]]
[[article-id|自定义显示文字]]
[[article-id#一个标题]]
[一篇文章](../other-package/index.md)
![[article-id]]
![[article-id#一个标题]]

$x \succeq y$

$$
u(x)\geq u(y)
$$
~~~

网站内链以已发布目录解析，故目标原稿可以不在本地 Obsidian 中。
Obsidian 本身的补全和关系图只知道本地文件；需要编辑旧文时可用 fetch 取回。
aliases 可保留额外的链接名字。普通外链直接使用 https URL。
未发布目标、缺失标题、循环嵌入会中止构建并报告原因。

支持 Obsidian 简单块 id 的定位链接，如段落后的 ^claim-1。
嵌入支持整篇或标题章节；不支持任意单块嵌入、Dataview、Canvas 或任意插件输出。

~~~~markdown
~~~{.tikz caption="图示标题"}
\draw[->] (0,0) -- (3,0);
\draw[->] (0,0) -- (0,2);
\draw (0.5,1.5) -- (2.5,0.5);
~~~
~~~~

上例复制渲染后的代码内容即可；实际文章只保留包围 TikZ 的一组围栏。
也可用 tikz、pgfplots、latex-figure 作为代码块语言。
TikZ 在隔离临时目录、关闭 shell escape 的 XeLaTeX 进程中编译；按图源缓存 SVG。
只处理站点作者提供的源文件，不执行访问者上传内容。

## 新增页面、类别和栏目

普通页面：新建 content/pages/teaching.md，填写：

~~~yaml
---
id: teaching-page
title: Teaching
slug: teaching
menu: top
order: 60
---
~~~

然后写正文。menu: top 会自动加入导航；也可以在 site.yml 的 navigation 自行指定位置。
order 只排序这些自动加入的页面，不重排显式 navigation。

增加 Archive 页面时使用 layout: archive；source_collection 可限制到某个集合。

增加作品类型只需在 site.yml 的 types 登记新键及显示名。
增加栏目只需在 collections 登记 title 和 content/ 下的 directory，再加入导航。
为避免网址冲突，research、tags、entries、read、assets、downloads 是保留路径。
