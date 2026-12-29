# 从 Obsidian 到 GitHub Pages：按顺序配置

目标账户：JinX0106

学术项目仓库：JinX0106/academic

目标网址：https://jinx0106.github.io/academic/

你已有的 jinx0106.github.io 个人博客保持独立。本教程不修改、删除或覆盖那个仓库。
不需要组织，不需要购买域名，不需要把学术文件放进个人博客的目录。

## 1. 放好两个文件夹

解压后将 AcademicSite 放在你选择的工程位置，例如：

~~~text
/Users/你的Mac用户名/Projects/AcademicSite
~~~

整包已附带 AcademicWriting，可直接移动到工程之外。也可把 AcademicSite 中的 writer-kit
整个文件夹复制出来并重命名为 AcademicWriting，例如：

~~~text
/Users/你的Mac用户名/Documents/AcademicWriting
~~~

| 文件夹 | 用途 |
| --- | --- |
| AcademicSite | 首次上传网站代码，以及以后修改构建器 |
| AcademicWriting | Obsidian 写作、资料包、按需取回稿件 |

不要把第二个文件夹初始化成完整网站的 Git 镜像。

随包 AcademicPreview 是已生成的演示站点，不需要 Pandoc 或 TeX 即可查看：
在 AcademicPreview 目录运行 python3 -m http.server 8000，
再访问 http://localhost:8000/academic/ 。正式部署不使用此演示输出。

## 2. 准备 Python、Git 与 GitHub CLI

你已使用 conda，可以在终端执行：

~~~bash
conda create -n academic-site python=3.12 pip -y
conda activate academic-site
python -m pip install PyYAML==6.0.3
git --version
gh --version
~~~

若 gh 不存在，按 https://cli.github.com/ 的 macOS 安装说明安装 GitHub CLI。
已使用 Homebrew 的话可执行：

~~~bash
brew install gh
~~~

若 git 提示安装 Apple Command Line Tools，完成系统提示的安装。
日常发布不需要在 Mac 安装 Pandoc 或 TeX；它们由 Actions 安装。

## 3. 用 JinX0106 登录

~~~bash
gh auth login
gh auth setup-git
gh auth status
~~~

在登录向导中选择 GitHub.com、HTTPS、浏览器登录，并确认登录的是 JinX0106。
凭据由 GitHub CLI 管理，不要把 token 写进网站或 YAML。

官方说明：

- https://cli.github.com/manual/gh_auth_login
- https://cli.github.com/manual/gh_auth_setup-git

## 4. 核对站点信息

打开 AcademicSite/site.yml。本包已设置：

~~~yaml
site_url: https://jinx0106.github.io/academic
~~~

检查 name、role、bio、email。About Me 正文在 content/pages/about.md。
CV 准备好后复制到 files/cv.pdf；没有时入口会自动隐藏。
data/works.yml 目前为空，避免生成虚构研究成果。

## 5. 检查 academic 仓库是否已存在

在 AcademicSite 目录打开终端：

~~~bash
gh repo view JinX0106/academic
~~~

如果返回仓库信息，先查看其现有内容；不要重复创建，不要强制推送覆盖。
如果你确认它是这次的新空仓库，可跳过下一节的创建命令，连接该仓库即可。
如果返回 Not Found，而且登录账户正确，才创建新仓库。

本教程的新建命令明确指向 academic，不指向 jinx0106.github.io。

## 6. 创建仓库并首次上传

先进入解压后的 AcademicSite，确保 pwd 显示正确位置。以下路径请替换为你的实际路径：

~~~bash
cd ~/Projects/AcademicSite
git init -b main
git config user.name "Collin Xu"
git config user.email "替换为你的GitHub提交邮箱"
git add .
git commit -m "Initialize academic site"
gh repo create JinX0106/academic --public
git remote add origin https://github.com/JinX0106/academic.git
git push -u origin main
~~~

提交邮箱可以在 GitHub Settings → Emails 复制 noreply 地址。
如果 academic 已是你准备好的空仓库，跳过 gh repo create 那一行。
如果出现 workflow scope 权限提示，可按提示补充：

~~~bash
gh auth refresh --hostname github.com --scopes workflow
~~~

再重复失败的 push，不要重新初始化或强制推送。

## 7. 启用这个项目的 Pages

浏览器打开 https://github.com/JinX0106/academic ：

1. Settings → Pages。
2. Build and deployment → Source 选择 GitHub Actions。
3. 打开 Actions，查看 Build and deploy。
4. 如果首次构建发生在启用 Pages 之前，可重新运行工作流。

也可在上述设置完成后手动触发：

~~~bash
gh workflow run deploy.yml --repo JinX0106/academic --ref main
gh run list --repo JinX0106/academic --workflow deploy.yml
~~~

等 build 和 deploy 成功后，打开 https://jinx0106.github.io/academic/ 。
初次安装 TeX 会花一些时间；后续图示使用缓存。
如果是组织或账户策略限制了 Actions/Pages，需要在对应设置中处理，工程不会修改这些策略。

官方说明：

- https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages
- https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages

## 8. 打开 Obsidian 写作库

Obsidian 的 vault 选择页，使用 Open folder as vault，选择 AcademicWriting。
复制时要包含隐藏的 .obsidian 和 .tools 文件夹。

本包已提供设置；仍建议在 Settings → Files and links 核对：

- Default location for new notes：指定目录 drafts。
- Default location for new attachments：当前笔记目录下的 attachments 子目录。
- Automatically update internal links：开启。
- 模板目录：templates。

在 Core plugins 中确认 Templates 开启。不需要安装 Obsidian Git 或 Obsidian Publish。
大型资料包推荐先建一个文件夹，并以 index.md 为主文件。

## 9. 填写发布身份

打开 AcademicWriting/publish.yml：

~~~yaml
repo: JinX0106/academic
branch: main
author_name: Collin Xu
author_email: "填写你的GitHub提交邮箱"
~~~

进入写作目录，启用先前环境并检查：

~~~bash
conda activate academic-site
cd ~/Documents/AcademicWriting
python .tools/publish.py doctor
~~~

不要求本地保存完整网站。以后每次发布只临时获取远端内容。

## 10. 完成第一篇文章

在写作目录执行：

~~~bash
python .tools/publish.py new "我的第一篇学术笔记" --type note --section writings
~~~

终端会打印实际路径。在 Obsidian 打开它，写一段文字、一个公式，并添加标签。
初次先不要链接尚未发布的其他稿件；完整链接检查会在云端执行。
准备发布时，把 draft: true 改为 draft: false。

以下文章路径请替换为 new 命令刚才打印的实际路径：

~~~bash
python .tools/publish.py plan "drafts/实际文件名.md"
python .tools/publish.py publish "drafts/实际文件名.md"
python .tools/publish.py status
~~~

plan 只预览本次新增/更新；不会提交，也不会清理文件。
publish 推送后触发 Actions；status 可以重复执行直到部署结束。
打开网站 Writings 和对应标签页，确认新文章、公式与链接。

## 11. 验证按需清理与取回

确认部署成功后，先查看清理检查：

~~~bash
python .tools/publish.py clean "drafts/实际文件名.md"
~~~

只有全部检查通过，它才会提示可以加 --yes：

~~~bash
python .tools/publish.py clean "drafts/实际文件名.md" --yes
~~~

这只移除这份本地稿件，不会删除 GitHub 原稿，也不发送删除提交。
单文件模式不会顺便删除可能被其他笔记使用的共享附件。
以后按 id 取回：

~~~bash
python .tools/publish.py fetch 实际文章id
~~~

它会下载到 drafts/实际文章id/，打开 index.md 即可继续编辑。
修改后发布整个该文件夹，保持同一 id。

## 12. 再测试一个资源包

~~~bash
python .tools/publish.py new "我的第一套讲义" --type lecture --section resources --bundle
~~~

把 PDF、图片、文字稿和数据放进打印出的目录，按 YAML_FIELDS.md 填 files 和 role。
把 draft 改为 false，再 plan、publish 整个文件夹。

最后验证：

- Resources 可按主题、文件用途、格式和系列筛选。
- 每个下载按钮可用，Markdown 文字稿可在线阅读。
- 整包 ZIP 中的目录和文件完整。
- 本地清理后重新发布另一篇文章，旧内容仍然存在。
- 现有 https://jinx0106.github.io 个人博客依然独立。
