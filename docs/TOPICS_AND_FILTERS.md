# 分栏筛选与主题分类

## 访客如何使用

筛选条使用网站自己的文字导航和宽面板。点击 Type / Topics / Date / Series 等入口
展开分栏选项，选中项目后立即筛选；不会调用 Safari 或 macOS 的原生选项弹窗。
每次展开一个面板，Escape、Close 或点击面板外可以收起。键盘可用 Tab、Enter 和空格操作。
单项筛选选择后收起并显示结果；Date 把 Year 和 Month 放在同一面板，可以连续选择，再点击 Close 收起。
筛选条件继续保存在网址里。
Clear all 清除全部筛选。所有原有组合筛选规则保持不变，包括资料的用途和文件格式需匹配同一附件。
切换筛选不会锁住其余面板；即使没有匹配结果，仍可重新打开、换选项或清空。
面板收起后不会遮挡下方内容。切换按钮的展开状态也会同步提供给屏幕阅读器。

这一版统一用于 Writings、Notebook、书籍页、Resources、Research 以及主题页的筛选条。
界面参考提供的 FT 分栏菜单与 QJE 主题浏览截图，沿用本站已有字体、颜色和细线分隔。
Research、资源下载结构、只读计划、年月检索和章节汇总继续工作。

## 采用什么分类参考

准确名称是 AEA 维护的 JEL 分类体系；它广泛用于经济学文献分类，QJE 也提供按 JEL 浏览的入口。
这里借用其大类组织主题菜单，并保留你自己的具体标签。菜单只展示当前页面实际有内容的标签和分组。

当前工程原有的 Decision & Information 默认组调整为 `D — Microeconomics`，
Crime & Institutions 默认组调整为 `K — Law and Economics`。
你已经自行修改过的组名会保留。标签的 id、别名、描述、研究兴趣标记和原链接保留。

## 字段怎样影响页面

文章中继续手动填写：

```yaml
type: essay
sections: [writings]
tags: [decision-theory, incomplete-preferences]
```

在 `data/tags.yml` 维护显示名和组别：

```yaml
tags:
  decision-theory:
    label: Decision Theory
    group: "D — Microeconomics"
    interest: true
    description: "Questions about choice, preferences, and uncertainty."
  incomplete-preferences:
    label: Incomplete Preferences
    group: "D — Microeconomics"
```

| 字段 | 作用 |
|---|---|
| 文章 tags | 手动选择具体主题，决定主题页、筛选结果和研究兴趣页收录 |
| 标签 label | 菜单、标签页和文章中显示的主题名 |
| 标签 group | 分栏面板与 Tags 目录中的组标题，不会成为另一个标签 |
| 标签 interest | 是否列为 Research 页的研究兴趣 |
| 文章 type | 写作性质，例如 essay、note、paper-review；和主题是两个维度 |

没有父子标签自动继承。若希望一篇不完全偏好笔记同时进入 Decision Theory 研究兴趣页，
仍显式填写两个标签。group 只负责把它们在菜单里放在一起。
只改 group 不改变标签地址，也不改变文章是否被某个具体标签收录。

组名自由填写。可以使用 JEL 大类标题，也可以为纯数学、编程或个人学习保留
Mathematics / Computing 等自定义组。带 JEL 字母前缀的组按字母排列，自定义组随后按组名排列。

## 写作时的分类练习

先用一句话说明文章的问题，再选大类和少量具体主题。可以区分：研究对象是什么、
核心机制是什么、使用了什么方法。不要仅因为使用了数学，就把文章主主题一律判成计量或数学方法。

下面只是候选参考，不会自动给文章添加 JEL 代码：

| 内容 | 可以进一步核对的 JEL 范围 |
|---|---|
| 偏好、选择的基本原理 | D01、D11；涉及风险与不确定性时再核对 D81 |
| 信息不对称、信号或机制设计 | D82 |
| 学习、信息沟通、信念与认知范围 | D83 |
| 犯罪激励与执法 | K42 |

最终分类应由具体问题和论证决定。普通学习笔记可以先使用具体 tags，
以后有正式论文时，再根据官方分类说明确定文章级 JEL 代码。
本版没有新增强制的 JEL front matter 字段，模板仍是 28 个通用字段。

官方参考（核对日期：2027-01-01）：

- AEA JEL 分类与说明：https://www.aeaweb.org/econlit/jelCodes.php?view=jel
- QJE 的主题浏览及说明：https://academic.oup.com/qje/pages/publish-with-us
- FT 分栏参考页：https://www.ft.com/companies

