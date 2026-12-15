# 金融经济学

本仓库整理两套金融经济学学习资料：

- **王江《金融经济学》讲义与习题解答**：以教材和教师 PPT 为基础，梳理课程内容，整理概念、公式推导与图示，并附课后习题及参考解答。
- **熊和平《金融经济学》习题解答**：按教材章序整理本章小结、章末习题及参考解答，并附布朗运动相关附录。

资料用于课程学习与复习，解答和整理内容可能存在疏漏，使用时可结合教材和课堂资料核对。仓库提供 LaTeX 源码，不包含生成的 PDF；可按下方说明自行编译。

## 章节结构

### 王江《金融经济学》

| 章节 | 内容 |
| --- | --- |
| 第 1 章 | 引论 |
| 第 2 章 | 基本框架 |
| 第 3 章 | Arrow–Debreu 经济 |
| 第 4 章 | 套利和资产定价 |
| 第 5 章 | 期权 |
| 第 6 章 | 期望效用函数 |
| 第 7 章 | 风险厌恶 |
| 第 8—9 章 | 组合选择（一、二） |
| 第 10 章 | 完全市场 |
| 第 11 章 | 不完全市场 |
| 第 12 章 | 均值方差偏好 |
| 第 13 章 | 资本资产定价模型（CAPM） |
| 第 14 章 | 套利定价理论（APT） |
| 第 15 章 | 完全市场下的公司财务 |

完整讲义包括第 1—15 章，习题及解答按第 2—15 章整理。讲义围绕经济环境、偏好与选择、市场均衡和资产定价展开，并结合图示和推导辅助理解。

### 熊和平《金融经济学》

| 章节 | 内容 |
| --- | --- |
| 第 1 章 | 基本框架及分析模式 |
| 第 2 章 | 期望效用理论 |
| 第 3 章 | 风险厌恶及典型的效用函数 |
| 第 4 章 | Arrow–Debreu 经济 |
| 第 5 章 | 套利定价的理论基础 |
| 第 6 章 | 无套利原理在衍生证券定价中的应用 |
| 第 7 章 | 基于消费的投资组合理论 |
| 第 8 章 | 马科维茨投资组合理论 |
| 第 9 章 | 资本资产定价模型 |
| 第 10 章 | 因子模型与套利定价理论 |
| 第 11 章 | 完全市场下的资源配置与资产定价 |
| 第 12 章 | 基于消费的资产定价模型 |
| 第 13 章 | 生产性经济与资源配置 |
| 第 14 章 | 异质性投资者 |
| 第 15 章 | 家庭金融 |
| 附录 | 布朗运动及其简单描述 |

## 编译

需要 XeLaTeX、latexmk 和包含文档所需宏包的 TeX Live / MacTeX。中文字体以及定制 exam-zh 运行时随仓库提供。
在仓库根目录执行：

```sh
latexmk -xelatex 金融经济学_王江_讲义及习题.tex
latexmk -xelatex 金融经济学_熊和平_习题.tex
```

讲义 PDF 写入 `output/handouts/`，中间文件写入 `build/<主文档名>/`。从根目录编译 `Beamer/` 的课件时，PDF 写入 `output/Beamer/`，中间文件写入 `build/Beamer/<课件名>/`。课件入口见 [Beamer 构建说明](Beamer/README.md)。

输出目录按产物类型分一层。两套教材及不同版本共用 `output/handouts/`。单章与示例预览在 `output/preview/`，精选作业在 `output/assignments/`，单独导出的图形和核对记录分别在 `output/figures/` 和 `output/audit/`。如有同名 SyncTeX 文件，与 PDF 一起保存。

Cursor 的 XeLaTeX 讲义配方也写入 `output/handouts/`。LaTeX Workshop 根据本次编辑器构建记录定位 PDF。重新打开工作区后，可以先运行一次对应配方，或直接打开目标目录中的 PDF。

教师版和学生版（脚本需要 zsh，并使用 macOS 上的 `/Library/TeX/texbin/latexmk`）：

```sh
tools/latex/build-dual.sh 金融经济学_王江_讲义及习题.tex output/handouts build/金融经济学_王江_讲义及习题
tools/latex/build-dual.sh 金融经济学_熊和平_习题.tex output/handouts build/金融经济学_熊和平_习题
```

两套讲义和单章双版预览的学生版统一使用 `_student.pdf` 后缀。王江的学生留白版中，每个 `solution` 显示“证明”或“解答”等标题，标题和书写区的总高度按 `blank-vsep` 设置，缺省为 `5\baselineskip`。

只构建王江学生留白版：

```sh
tools/latex/build-dual.sh --student-blank 金融经济学_王江_讲义及习题.tex output/handouts build/金融经济学_王江_讲义及习题
```

王江仅习题版：

```sh
latexmk -xelatex -usepretex -pretex='\def\WJExercisesOnly{}' -jobname=金融经济学_王江_exercises_only 金融经济学_王江_讲义及习题.tex
```

王江精选作业解答：

```sh
# 默认：第6章第1、2、3题，第7章第1、4、5题，各输出一份 PDF
python3 tools/latex/export-wj-homework.py

# 自定义章节与题号，按参数中的题号顺序排版
python3 tools/latex/export-wj-homework.py 6:1,3 7:4,5

# 仅生成入口，供检查选题和源码
python3 tools/latex/export-wj-homework.py --prepare-only
```

脚本每次读取当前章节源码，复用正式入口的字体和排版定义。精选版连续排版、无页眉文字，标题仅保留章节名称；题干、原题号及星号与解答原文一并保留。PDF 写入 `output/assignments/`，生成入口与缓存写入 `build/作业精选/`，均不纳入 Git。脚本也可从其他工作目录通过绝对路径调用。

默认输出：

- `output/assignments/王江_第6章_作业解答_1-2-3.pdf`
- `output/assignments/王江_第7章_作业解答_1-4-5.pdf`

更新章节解答后，重新运行脚本即可更新这两份文件。

## 目录

- `tex/金融经济学_王江/`：第 1—15 章的讲义及第 2—15 章的习题，共 29 个文件。
- `tex/金融经济学_熊和平/`：第 1—15 章的小结、习题和布朗运动附录，共 31 个文件。
- `tex/_shared/`：从 431 复制的独立排版主题，保留原有命令与封面。
- `texmf/`：项目定制的 exam-zh 运行时与许可说明。构建时只优先搜索 `texmf/tex/latex/exam-zh/`。
- XeLaTeX 跨页框颜色依赖 tcolorbox 6.11.0 或更高版本。主包与 breakable 库由同一套 TeX Live 提供，保留 `use color stack`。旧版 6.10.0 的本地补丁已由[上游 PR #374](https://github.com/T-F-S/tcolorbox/pull/374) 合入，无需单独安装。
- `fonts/`：当前排版实际使用的 6 个字体。
- `tools/latex/`：构建脚本，以及历史拆分/编号维护工具。历史工具会写入源码，正常编译无需运行。
- `docs/migration.md`、`docs/migration-manifest.json`：迁移来源和文件哈希。

## 本地参考资料

教材、课件、论文、熊和平原图、小组讲义、课程笔记和历史题库按用途存放在本地 `references/`。目录、文献对应章节和扫描来源见[参考资料索引](docs/参考资料索引.md)。`references/`、生成 PDF、图片和缓存均由 Git 忽略。
正式文档编译不读取这些参考资料；需要核对题目时再使用本地原件。

已从 dk431 补迁金融经济学及必要依赖的 31 个历史提交，保留作者、时间、提交说明和改名前路径。原初始化提交仍保留；详见 [历史补迁记录](docs/history-import.md) 和 [提交对应表](docs/history-commit-map.tsv)。迁移只验证文件完整性和编译可复现性，不代表重新核验每道题的内容。
