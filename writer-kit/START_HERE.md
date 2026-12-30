# 这是你的临时写作区

## 新笔记自动填写完整字段

在 Obsidian 开启内置 Templates，将模板目录设为 templates。
Settings → Files and links → Default template for new notes 选择 templates/Note.md。
此后新空白笔记会带上 27 个通用字段与中文注释。
想法和 essay 通常只需修改 type；资源包可选 Resource 模板或使用 new --bundle。
Supplement 模板面向补充文字稿，不含独立文章元数据。
如果给 transcript.md 这类附件误加了完整默认 YAML，请删除这块元数据后再随包发布。
完整操作、字段表与筛选器说明见 reference/ACADEMIC_SITE_MANUAL.md，或工程 docs 中的同名手册。

把这个目录作为 Obsidian vault 打开。完整网站长期保存在 GitHub，不要求留在这里。

先用纯文本编辑器填写 publish.yml 中的 author_email。
repo 已设为 JinX0106/academic，网址为 https://jinx0106.github.io/academic/。

在此文件夹的终端执行：

~~~bash
python .tools/publish.py doctor
python .tools/publish.py new "我的第一篇笔记" --type note --section writings
~~~

打开命令打印出的文件，写作并把 draft 改为 false。
用实际路径替换下面的占位文字：

~~~bash
python .tools/publish.py plan "drafts/实际稿件.md"
python .tools/publish.py publish "drafts/实际稿件.md"
python .tools/publish.py status
~~~

创建整套资料时：

~~~bash
python .tools/publish.py new "我的讲座材料" --type seminar --section resources --bundle
~~~

其余操作见随包的 SETUP、YAML_FIELDS、OPERATIONS 文档。
单个 PDF 也可以直接上传到 files/，再填 data/resources.yml，无需介绍正文。
view: file 直接打开文件；view: pdf 使用站内阅读页。
列表 Files 默认折叠；backlinks: page 默认只在阅读页显示反向链接。
保持 .publisher/ 发布收据；它不包含远端正文，但用于检查后续更新和清理。
清理前先确认部署成功；工具不会因本地稿件不存在而删除 GitHub 原稿。
