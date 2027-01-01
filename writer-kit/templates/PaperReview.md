---
# 留空时由 publish 自动补全；首次发布后保持不变。
id: ''
# 自动填入创建时文件名；之后改名时请核对网页标题。
title: >-
  {{title}}
# 列表简介；也参与网页 Search 搜索。
summary: ''
# 性质：idea / note / essay / lecture / seminar / lecture-notes 等；新值先在 site.yml 的 types 登记。
type: paper-review
# Notebook 学习与阅读入口；同时收入 Writings 总归档。
sections:
- notebook
- writings
# 主题标签，如 [decision-theory, information-economics]；使用英文标识。
tags: []
# 日期 YYYY-MM-DD；也支持仅写四位年份。
date: '{{date:YYYY-MM-DD}}'
# 修订日期；没有就保留空字符串。
updated: ''
# 正文语言，如 zh / en；用于语言筛选，不会自动翻译。
lang: en
# 未来关联双语版本的预留字段；目前留空即可。
translation_key: ''
# true 为本地草稿状态；准备公开网页时改成 false。公开仓库源码仍可见。
draft: true
# 仅供工程演示；正常文章保持 false。true 会被正式构建排除。
example: false
# article=正文页；file=标题打开附件；pdf=站内 PDF 阅读页；list=列表锚点。
view: article
# page=正文/阅读页；list=汇总列表；both=两处；hidden=隐藏。
backlinks: page
# false 默认折叠列表 Files；true 默认展开。
files_expanded: false
# true 为整套本地资料生成 ZIP；false 不生成。
download_bundle: false
# 可选主 PDF 相对路径，例如 slides.pdf；没有就留空。
pdf: ''
# 附件列表；无附件保持 []。有附件时参照本模板末尾注释替换。
files: []
# 自由填写系列名，进入 Course / series 筛选。
series: ''
# 可选章节，如 Chapter 1；配合 series 归入书籍/课程汇总页，留空为综合笔记。
chapter: ''
# 自由填写课程名，也进入 Course / series 筛选。
course: ''
# 自由填写活动/讲座名，也进入 Course / series 筛选。
event: ''
# 作者列表，如 [Collin Xu]；不是文件上传者或登录账号。
authors: []
# 来源说明，显示在正文末尾。
source: ''
# 复用说明；为空时网页显示未指定许可。
license: ''
# 文章链接别名列表；与 tags 的同义标签不同。
aliases: []
# 参考文献 .bib 相对路径列表，如 [references.bib]。
bibliography: []
# 文件夹排除规则，如 [scratch/**, '*.bak']；原本在远端的旧文件不会自动删除。
exclude: []
# 将上面的 files: [] 替换成下列结构即可；路径相对于当前正文。
# files:
#   - path: slides.pdf
#     role: slides
#     label: "展示稿"
#   - path: transcript.md
#     role: transcript
#     label: "文字稿"
#   - path: data/example.csv
#     role: dataset
#     label: "数据"
# role 还支持 lecture-notes / note / code / paper / other。
# 外部附件将 path 换成 url: https://example.org/file.pdf；path 与 url 二选一。
---

## Paper and research question

## Mechanism and approach

## Key argument or proof

## Assessment and open questions

## Connections to my research
