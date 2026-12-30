# AcademicSite

基于用户提供的 academic-theme(2).zip 重建的个人学术网站完整工程。
保留纸白、深蓝和赭红配色、Fraunces / DM Sans 字体和经济学图示。
日常发布只需 Python、PyYAML、Git 和 GitHub CLI；Pandoc 与 TeX 可以只装在 GitHub Actions。

## 先阅读

| 文档 | 内容 |
| --- | --- |
| docs/ACADEMIC_SITE_MANUAL.md | 完整中文使用与维护手册；27 个通用字段、筛选器、六种上传/取回、自动模板 |
| docs/SETUP.md | 从账户和仓库，到 Obsidian、第一篇文章和自动部署的逐步配置 |
| docs/YAML_FIELDS.md | 每一个字段会怎样改变网页；完整示例与默认值 |
| docs/STRUCTURE.md | 目录结构、内容索引、固定链接与双向链接 |
| docs/OPERATIONS.md | 日常写作、资源包、研究清单修改、取回与清理、故障处理 |
| docs/UPGRADE.md | 这次紧凑列表更新、新字段、检查演示和保留现有内容的方法 |
| docs/VALIDATION.md | 已执行的验证与尚需在你账户中完成的部署验证 |
| PROVENANCE.md | 主题来源、字体许可、示例和内容许可说明 |

## 已实现

- Home、About Me、Research、Writings、Resources、Tags，可配置导航和新增集合。
- Obsidian 完整字段模板；内置默认模板可自动插入。new 命令也生成全部 27 个通用字段。
- About Me 带个人照片预留位置，可通过 site.yml 的 portrait 配置换上真实图片。
- Research 从集中 works.yml 生成成果清单，无需每篇建 Markdown。
- Abstract、带日期的 Author’s note 可展开，支持数学和段落；可选 DOI、期刊和 PDF。
- 研究兴趣与标签共用索引，跨成果清单、博客、资料聚合。
- Writings 按年份归档；类型、标签、集合、资料用途、格式、系列和语言可以组合筛选。
- 单个 Markdown 或整个文件夹发布；保持相对文件关系；资料逐项下载与整包 ZIP。
- Markdown 资料附件可在线阅读，PDF 可以直接查看并下载。
- 列表中的下载区默认折叠；可逐项设置展开或收起。
- 简单 PDF 可在 data/resources.yml 集中列出，标题直接打开文件，无需介绍正文。
- 可选站内 PDF 阅读页；反向链接默认只在阅读页出现，也可隐藏或放入列表折叠区。
- LaTeX 数学转 MathML；TikZ / PGFPlots 用 XeLaTeX 编译为 SVG，提供图源下载。
- Wikilinks、Markdown 内链、标题链接、反向引用、整篇和章节嵌入。
- 临时 Git 工作目录上传，只添加/更新指定文件，不以本地缺失删除远端。
- 更新前检查版本；清理前检查部署成功、远端副本和本地未修改。
- 预留 lang 与 translation_key；目前不提供双语切换或自动翻译。

## 内容目录

| 路径 | 维护内容 |
| --- | --- |
| site.yml | 个人资料、网址、导航、栏目、作品类型与附件用途 |
| data/works.yml | 所有研究成果，包括摘要和主观反思 |
| data/resources.yml | 不需要单独 Markdown 的简单资料清单 |
| data/tags.yml | 标签、同义名、分组、重点研究兴趣及简介 |
| content/pages/ | About Me、普通独立页，可增设 Archive |
| content/writings/ | 博客正文或资料文件夹 |
| content/resources/ | 可检索、阅读、下载的学术资料包 |
| files/ | CV、独立论文 PDF 等 |
| theme/ | 原始主题资产与新增样式、筛选交互 |
| scripts/ | 元数据校验、构建器、发布工具 |
| writer-kit/ | 复制到工程外，作为 Obsidian 临时写作库 |
| examples/ | 集中研究成果记录的演示模板 |
| tests/ | 内容行为和发布安全集成测试 |
| .github/workflows/deploy.yml | 云端安装、测试、构建、部署 |

public/、preview/、.cache/ 是生成目录，不提交到 GitHub。
生产构建不包含示例文章；初始站点没有虚构论文或 CV。

## 本地构建，可选

要求 Python 3.10+、Pandoc 3.1.7+（Actions 固定使用已测试的 3.1.11.1）。含 TikZ 时还需 XeLaTeX、standalone、TikZ、
PGFPlots、pdftocairo。日常发布工具不需要这些构建依赖。

~~~bash
python3 -m pip install -r requirements.txt
python3 scripts/build.py
python3 scripts/build.py --demo
python3 scripts/serve.py --directory preview
~~~

打开 http://localhost:8000/academic/ 。demo 模式会明确标记演示内容，并禁止搜索引擎收录。
不要把 preview/ 当作正式部署输出。正式工作流只上传 public/。

~~~bash
python3 scripts/build.py --inspect
python3 scripts/build.py --check
python3 -m unittest discover -s tests -v
TEST_TIKZ=1 python3 -m unittest discover -s tests -v
~~~

--inspect 不需要 Pandoc；--check 执行完整临时构建并检查本地链接。
构建失败不会替换现有生成目录；Actions 也只有构建成功后才会部署。

## 开始部署

按 docs/SETUP.md 顺序操作。本工程已按 JinX0106/academic 配置：
https://jinx0106.github.io/academic/ 。现有个人博客仓库不需要修改。
这里提供的是工程与配置，不代表已经登录或部署到你的 GitHub。
