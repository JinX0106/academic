# 更新演示与使用紧凑列表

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
