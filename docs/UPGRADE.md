# 更新演示与使用紧凑列表

## 完整手册与自动 YAML 模板

新增 docs/ACADEMIC_SITE_MANUAL.md；覆盖网站功能、27 个通用字段、专用字段、筛选器与六种上传/取回流程。
Note、Idea、Essay、Resource 模板改为完整字段，并带中文注释；Supplement 不带文章 YAML。
在 Obsidian 内置 Default template for new notes 中选择 templates/Note.md。
publish.py new 也使用同一组完整默认值；core.py 与 publish.py 应成对更新。
scripts/install_writer.py 提供受限范围的安装和备份，保留个人配置、发布记录、稿件及插件。
资源包中补充文字稿若被全局默认模板插入了文章 YAML，应删除它，防止草稿附件阻止发布。

## macOS 修复：取回时 /var 与 /private/var 不一致

如果 fetch 报 is not in the subpath，且两条路径分别以 /var 和 /private/var 开头，
这是临时仓库路径与 Catalog 内已解析的路径不一致导致的。
scripts/publish.py 现在先对临时仓库路径调用 resolve，再进行取回、更新和清理检查。
没有放宽版本冲突、部署成功或本地修改检查。

先更新实际写作区（例如 Academic Blog）中的 .tools/publish.py，然后重新运行 fetch。
保留 publish.yml、.publisher、drafts 和个人插件配置。
再把同一修复同步到工程 scripts/publish.py、writer-kit/.tools/publish.py，
并更新 tests/test_site.py 后提交到 GitHub。写作工具与工程工具应保持一致。
回归测试用真实目录别名复现此错误，验证取回、修改、重新发布、清理和再次取回。

## 写作兼容：TikZJax 与 LaTeX Suite

scripts/build.py 已支持 TikZJax 使用的 \begin{document} / \end{document}，
保留其前置宏包与宏定义，网站不再重复添加 document 环境。
原来的短绘图命令和 tikzpicture 环境继续支持。不要在代码块中写 \documentclass。
更新 scripts/build.py 和 tests/test_site.py 后提交并推送；不修改写作区的 .tools。

文章仍需标准 Markdown：顶部以 --- 包裹 YAML，公式以 $ 或 $$ 包裹。
LaTeX Suite 的输入辅助可保留；TikZJax 的 document 环境也可同时供本地预览与网站构建使用。
准备公开发布时使用 draft: false。

插件格式参考：https://github.com/artisticat1/obsidian-tikzjax 。

## 部署修复：固定 Pandoc 版本

如果 GitHub Actions 中 test_alias_heading_link_embed_and_backlink 和
test_cycles_and_missing_links_fail 失败，这是旧版 Pandoc 没有识别 ![[笔记]] 嵌入。
Ubuntu 24.04 默认安装 3.1.3，相关语法从 3.1.7 开始支持。
新版 .github/workflows/deploy.yml 改用官方发行包安装固定的 3.1.11.1，并核对安装版本。
保留全部测试；build 通过后仍由同一工作流部署到 /academic/。

已经推送初始工程的用户，只需替换原工程的 .github/workflows/deploy.yml，
提交并 push 即可。保留自己的 site.yml、data/、content/、files/ 和写作库。
不需要重新创建仓库或初始化 Git，也不需要在 Mac 安装 TeX。

参考：https://packages.ubuntu.com/noble/pandoc ；
https://pandoc.org/releases.html#pandoc-3.1.7-2023-08-31 。

## 后续小更新：About Me 照片位

About Me 已预留照片区域。默认不需要照片文件，使用占位框。
以后在 site.yml 填写 portrait.file: files/portrait.jpg 即可替换为真实图片。
对应更新文件为 scripts/build.py、theme/academic.css；portrait 配置可合并到自己的 site.yml。
完整配置示例见 YAML_FIELDS.md 的 About Me 个人照片。

这次更新包含：

- Resources 和其他汇总列表的 Files 默认折叠，点击后显示文件和整包下载。
- 新增 data/resources.yml；一份 PDF 只需标题、可选简介和路径，不需要 Markdown 介绍页。
- view: file 直接打开文件；view: pdf 在站内阅读 PDF。
- Research 列表默认隐藏 Linked from；PDF 阅读页下方显示它。
- backlinks 可设置 page、list、both、hidden；files_expanded 可控制列表文件区的初始状态。

## 现在只想检查新演示

1. 将更新包解压到一个新文件夹，保留原来解压的文件夹。
2. 回到之前正在运行服务器的终端，按 Control+C 停止旧服务。
3. 输入 cd 后按空格，把新包里的 AcademicPreview 文件夹拖入终端，再回车。
4. 执行 python3 -m http.server 8000。
5. 打开 http://localhost:8000/academic/ 并刷新。

在新演示中检查：

- Resources 的 Files (N) 默认收起，展开后下载可用。
- “Demonstration: a standalone PDF” 的标题直接打开 PDF，没有介绍页。
- Research 中的 Demonstration thesis 标题进入站内 PDF 阅读页。
- Research 列表不再显示 Linked from；论文 PDF 下方可以看到它。

所有例子均明确标注为演示，正式构建不包含它们。

## 已开始填写真实内容时

不要用新包中的空 works.yml、resources.yml 或模板内容覆盖你的真实记录。
保存自己的 site.yml、data/、content/、files/ 和 AcademicWriting。

| 需要更新的文件 | 从新包复制到原工程 |
| --- | --- |
| 构建与校验 | AcademicSite/scripts/core.py、build.py、publish.py |
| 新显示样式 | AcademicSite/theme/academic.css |
| 字段与操作说明 | AcademicSite/docs/ |
| 写作区工具 | AcademicWriting/.tools/core.py、publish.py |
| 新集中清单 | data/resources.yml，仅在原工程不存在时新增 |

保留写作区的 publish.yml、drafts、attachments、.publisher 和个人 Obsidian 设置。
若你还没有开始填写或发布真实内容，直接使用新包的 AcademicSite 和 AcademicWriting 即可。
初始目录与 /academic/ 部署步骤没有变化。

## 两个常用设置

简单资料：

~~~yaml
resources:
  - id: short-handout
    title: "一份讲义"
    summary: "简短说明。"
    type: lecture-notes
    pdf: files/short-handout.pdf
    view: file
~~~

研究成果在站内阅读，反向链接只放在 PDF 下方：

~~~yaml
pdf: files/thesis.pdf
view: pdf
backlinks: page
~~~

以上文件路径是填写示意；使用时替换为自己已经上传的文件。
