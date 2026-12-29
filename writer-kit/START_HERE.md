# 这是你的临时写作区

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
