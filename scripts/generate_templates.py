#!/usr/bin/env python3
"""Generate complete Obsidian templates from the same defaults as publish.py new."""
from pathlib import Path
import yaml
from core import COMMON, NOTEBOOK_BODIES, new_metadata


HELP = {
    "id": "留空时由 publish 自动补全；首次发布后保持不变。",
    "title": "自动填入创建时文件名；之后改名时请核对网页标题。",
    "summary": "列表简介；也参与网页 Search 搜索。",
    "type": "性质：idea / note / essay / lecture / seminar / lecture-notes 等；新值先在 site.yml 的 types 登记。",
    "sections": "展示栏目：writings / resources；可以同时填写两项。",
    "tags": "主题标签，如 [decision-theory, information-economics]；使用英文标识。",
    "date": "日期 YYYY-MM-DD；也支持仅写四位年份。",
    "updated": "修订日期；没有就保留空字符串。",
    "lang": "正文语言，如 zh / en；用于语言筛选，不会自动翻译。",
    "translation_key": "未来关联双语版本的预留字段；目前留空即可。",
    "draft": "true 为本地草稿状态；准备公开网页时改成 false。公开仓库源码仍可见。",
    "example": "仅供工程演示；正常文章保持 false。true 会被正式构建排除。",
    "view": "article=正文页；file=标题打开附件；pdf=站内 PDF 阅读页；list=列表锚点。",
    "backlinks": "page=正文/阅读页；list=汇总列表；both=两处；hidden=隐藏。",
    "files_expanded": "false 默认折叠列表 Files；true 默认展开。",
    "download_bundle": "true 为整套本地资料生成 ZIP；false 不生成。",
    "pdf": "可选主 PDF 相对路径，例如 slides.pdf；没有就留空。",
    "files": "附件列表；无附件保持 []。有附件时参照本模板末尾注释替换。",
    "series": "自由填写系列名，进入 Course / series 筛选。",
    "chapter": "可选章节，如 Chapter 1；配合 series 归入书籍/课程汇总页，留空为综合笔记。",
    "course": "自由填写课程名，也进入 Course / series 筛选。",
    "event": "自由填写活动/讲座名，也进入 Course / series 筛选。",
    "authors": "作者列表，如 [Collin Xu]；不是文件上传者或登录账号。",
    "source": "来源说明，显示在正文末尾。",
    "license": "复用说明；为空时网页显示未指定许可。",
    "aliases": "文章链接别名列表；与 tags 的同义标签不同。",
    "bibliography": "参考文献 .bib 相对路径列表，如 [references.bib]。",
    "exclude": "文件夹排除规则，如 [scratch/**, '*.bak']；原本在远端的旧文件不会自动删除。",
}


def template(kind="note", section="writings", bundle=False):
    meta = new_metadata("{{title}}", kind=kind, section=section,
                        date="{{date:YYYY-MM-DD}}", bundle=bundle)
    assert set(meta) == COMMON == set(HELP)
    lines = ["---"]
    for key, value in meta.items():
        lines.append("# " + HELP[key])
        if key == "title":
            lines.extend(["title: >-", "  {{title}}"])
        else:
            lines.extend(yaml.safe_dump({key: value}, allow_unicode=True, sort_keys=False).rstrip().splitlines())
    lines += ["# 将上面的 files: [] 替换成下列结构即可；路径相对于当前正文。",
              "# files:", "#   - path: slides.pdf", "#     role: slides",
              '#     label: "展示稿"', "#   - path: transcript.md", "#     role: transcript",
              '#     label: "文字稿"', "#   - path: data/example.csv", "#     role: dataset",
              '#     label: "数据"', "# role 还支持 lecture-notes / note / code / paper / other。",
              "# 外部附件将 path 换成 url: https://example.org/file.pdf；path 与 url 二选一。",
              "---", ""]
    if kind in NOTEBOOK_BODIES:
        lines += [NOTEBOOK_BODIES[kind]]
    elif section == "resources":
        lines += ["## 资料说明", "", "从这里介绍这套资料。", "", "## 使用与复用说明", ""]
    else:
        lines += ["从这里开始写作。", ""]
    return "\n".join(lines)


def generate(root):
    output = Path(root) / "writer-kit/templates"
    output.mkdir(parents=True, exist_ok=True)
    for name, kind, section, bundle in [
        ("Note", "note", "writings", False), ("Idea", "idea", "writings", False),
        ("Essay", "essay", "writings", False), ("Resource", "lecture", "resources", True),
    ]:
        (output / (name + ".md")).write_text(template(kind, section, bundle), encoding="utf-8")
    (output / "Supplement.md").write_text(
        "# 补充文字稿\n\n从这里开始写作。补充附件不需要文章 YAML 元数据。\n", encoding="utf-8")
    generate_notebook(root)


def generate_notebook(root):
    output = Path(root) / "writer-kit/templates"
    output.mkdir(parents=True, exist_ok=True)
    for name, kind in [("LearningLog", "learning-log"), ("ReadingNote", "reading-note"),
                       ("BookReview", "book-review"), ("PaperReview", "paper-review")]:
        text = template(kind, "notebook")
        text = text.replace("展示栏目：writings / resources；可以同时填写两项。",
                            "Notebook 学习与阅读入口；同时收入 Writings 总归档。")
        (output / (name + ".md")).write_text(text, encoding="utf-8")
    (output / "LearningPlan.md").write_text('---\ntitle: "My learning plan"\nperiod: ""\nupdated: "{{date:YYYY-MM-DD}}"\nlang: en\n---\n\n<!-- This template is for data/notebook-plan.md, not a separate blog article.\nUse ## to group tasks. Mark a task - [x] when it is completed.\nKeep the fixed target path; do not add article id/type/sections fields. -->\n\n## Mathematics\n\n- [ ] A topic or book — current scope\n\n## Economics\n\n- [ ] A topic or paper — next milestone\n\n## Computing\n\n- [ ] A course, exercise or project\n\n## Reading\n\n- [ ] A book or paper\n', encoding="utf-8")


if __name__ == "__main__":
    generate(Path(__file__).resolve().parents[1])
