# 日常操作

完整手册见 ACADEMIC_SITE_MANUAL.md：含六类上传/取回、全部字段、筛选器来源与自定义扩展。
新版本的 new 命令和 Obsidian 模板会列出全部 27 个通用字段。
在内置 Default template for new notes 选择 templates/Note.md 可自动插入；补充 Markdown 附件不使用文章元数据。

以下命令在 AcademicWriting 根目录执行，先启用安装了 PyYAML 的 Python 环境。
稿件或目录名包含空格时使用引号。id 和本地路径是不同概念：
fetch 使用 id，publish/plan/clean 使用本地路径。

## 一篇博客

~~~bash
python .tools/publish.py new "一个问题" --type idea --section writings
python .tools/publish.py plan "drafts/实际文件名.md"
python .tools/publish.py publish "drafts/实际文件名.md"
python .tools/publish.py status
~~~

先完成正文并把 draft 改为 false。不要原样复制“实际文件名”。
单文件模式会收集明确列出的文件、普通 Markdown 图片和 Wikilink 图片。
补充文件较多、附件彼此还有相对链接时，直接使用整文件夹模式。

## 一套资料

~~~bash
python .tools/publish.py new "讲座材料" --type seminar --section resources --bundle
~~~

创建后以 index.md 为入口，图片、PDF、CSV、ZIP、源码都可以放入同目录或子目录。
files 决定在网页上有哪些独立阅读/下载按钮；没有列出的公开文件仍会随整文件夹打包。
这允许一套资料同时包含 slides、transcript、lecture-notes、dataset、code。

~~~bash
python .tools/publish.py plan "drafts/实际资料目录"
python .tools/publish.py publish "drafts/实际资料目录"
~~~

新增作者自定义附件用途：在 site.yml 的 file_roles 登记。
一个文件超过发布工具的 95 MiB 限制时，使用外部下载地址；工具不会下载这个外部文件。
数据是静态下载材料，本网站不提供服务器端数据执行环境。

## 修改已发布的文章

~~~bash
python .tools/publish.py fetch my-article-id
~~~

从 drafts/my-article-id/index.md 修改，保持 id 不变。
可更改标题、type、sections、tags，不会产生第二篇文章。
修改 sections 后，工具沿用原远端源路径，而页面展示位置按新 sections 变化。
如果远端在你编辑后发生变化，工具拒绝覆盖；可 fetch 到新目录，手动合并：

~~~bash
python .tools/publish.py fetch my-article-id --destination "drafts/my-article-latest"
~~~

比较两个版本并合并到最新版本，再发布最新目录。没有 force 覆盖选项。

## 只上传一份 PDF，不写介绍正文

先上传 PDF：

~~~bash
python .tools/publish.py publish attachments/short-handout.pdf --target files/short-handout.pdf
~~~

再取回集中资源清单，添加标题、简介、type 和 pdf 路径：

~~~bash
python .tools/publish.py fetch --path data/resources.yml
python .tools/publish.py plan edits/data/resources.yml --target data/resources.yml
python .tools/publish.py publish edits/data/resources.yml --target data/resources.yml
~~~

清单填写方式见 YAML_FIELDS.md。view: file 让标题直接打开 PDF，view: pdf 使用站内阅读页。
无需为这个资料另建 Markdown。所有常规标签和资料筛选继续生效。
如果从旧版升级、远端尚无 data/resources.yml，可先在本地创建 resources: [] 文件，
以 --target data/resources.yml 上传一次，再按上述流程维护。

## 集中维护 Research

~~~bash
python .tools/publish.py fetch --path data/works.yml
~~~

用纯文本编辑器打开 edits/data/works.yml，按模板加入或修改记录。
独立 YAML 可以用 VS Code 等编辑器；这不要求为每篇成果建立 Markdown。

~~~bash
python .tools/publish.py plan edits/data/works.yml --target data/works.yml
python .tools/publish.py publish edits/data/works.yml --target data/works.yml
~~~

新条目不必有 PDF、DOI、期刊或作者短评；只提供真实已有的信息。
列表中的反向链接默认隐藏。需要在 PDF 下方展示时，为成果填写 view: pdf 和 backlinks: page；
完全隐藏使用 backlinks: hidden。下载文件区默认折叠，files_expanded: true 可覆盖。
如果要新增 PDF，可先上传文件：

~~~bash
python .tools/publish.py publish attachments/thesis.pdf --target files/thesis.pdf
~~~

再在作品清单填写 pdf: files/thesis.pdf。先上传附件可避免清单先指向不存在的文件。

## 修改标签、导航、个人陈述与 CV

~~~bash
python .tools/publish.py fetch --path data/tags.yml
python .tools/publish.py fetch --path site.yml
python .tools/publish.py fetch --path content/pages/about.md
~~~

对应文件出现在 edits/ 下。编辑后使用 --target 上传到原位置。
新普通页面也可以写在本地，再指定 --target content/pages/teaching.md。

~~~bash
python .tools/publish.py publish edits/data/tags.yml --target data/tags.yml
python .tools/publish.py publish edits/site.yml --target site.yml
python .tools/publish.py publish edits/content/pages/about.md --target content/pages/about.md
python .tools/publish.py publish attachments/cv.pdf --target files/cv.pdf
~~~

同名已有文件若无取回基线或已被别人更新，工具会拒绝覆盖。先 fetch，再编辑。
这是版本保护，不要通过改 id 或换路径绕过。

## 清理和失败恢复

- plan 不写远端，不清理本地，也不修改缺失 id 的稿件。
- publish 成功推送后保存提交号和文件校验记录，但不自动删除本地稿。
- status 查询 deploy.yml 对应提交的 Actions 状态。
- clean 先检查部署成功、远端内容一致、本地未修改，默认仅报告。
- clean --yes 才移除选中本地副本；它不提交远端删除。
- 如果整个文件夹有未上传的 private/、隐藏文件或新草稿，clean 会保留整个文件夹。
- .publisher/ 是本地版本与发布收据，应保留；不要上传或手工改写其内容。

构建失败时先保留本地文件，到 GitHub Actions 查看错误，修正后再次发布。
已上线版本在失败时不被新构建替换。
目录同步不会自动移除远端旧附件；需要永久删除远端条目/文件时，在独立维护流程中处理。
本版本不提供批量远端删除命令。

## 常见问题

| 现象 | 处理 |
| --- | --- |
| /academic/ 页面有内容但样式或下载 404 | 核对 site_url 必须包含 /academic；不要直接双击 HTML |
| 本地预览 404 | 使用 scripts/serve.py；它会把根地址转到 /academic/ |
| gh 未登录或无权限 | gh auth status；确认是 JinX0106，仓库为 JinX0106/academic |
| 出现新 type 或 role 报错 | 在 site.yml 登记，再发布相应条目 |
| 标签被拆成两个 | 在 data/tags.yml 用 aliases 合并同义名 |
| YAML 报错 | 检查缩进、列表、重复键；多段文字使用竖线 |
| Wikilink 无法解析 | 使用已发布条目的 id 或 aliases；草稿目标不会成为公开链接 |
| TikZ 失败 | 按日志补齐语法或所需宏包，避免依赖 shell escape |
| Obsidian 不显示远端旧文补全 | 旧原稿不在本地；按需 fetch，网站仍使用完整远端索引 |
| clean 拒绝 | 先 status，再检查本地新改动和远端版本；不要删除收据绕过校验 |
| fetch 报 /private/var 与 /var 的 is not in the subpath | 更新写作区 .tools/publish.py，再重试；保留 .publisher 和 publish.yml |
| 网站没有演示论文 | 这是预期行为，示例只供 --demo 预览，不作为真实作品发布 |

构建器更新需要在完整工程 Git 克隆中先 git pull，再修改、测试、提交；内容日常维护继续用写作区。
