# AutoLab · 汽车电子学习与题库平台

当前版本 **1.1.0**，按最新要求只提供 **单选、多选、判断** 三种练习/考试题型。

## GitHub Actions + Pages

已配置 [自动部署工作流](.github/workflows/pages.yml)，完整步骤见 [GitHub Pages部署指南](docs/GITHUB_PAGES.md)。上传源码后，在仓库 **Settings → Pages → Source** 选择 **GitHub Actions**，向默认分支提交即可构建发布。工作流自动适配仓库子路径、用户站点和自定义域名，无须改仓库名常量。

`npm run build:pages` 生成 `dist-pages/`，线上阅读/练习不需要Python；`npm run build` 仍生成 `dist/`，供本地FastAPI使用。学习记录优先保存在当前浏览器，可在“数据与设置”连接独立 GitHub 私有数据仓库，合并并自动跨设备同步；也保留完整备份导入。配置与首次同步见 [个人学习同步指南](docs/GITHUB_SYNC.md)。

## 现在如何在本地使用

本地网址：http://127.0.0.1:8000

已创建 Anaconda 环境 `auto-electronics`（Python 3.12）。以后启动：

```powershell
# 在当前项目根目录运行
conda activate auto-electronics
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

也可执行 `start.ps1`。隐藏后台运行用 `start-background.ps1`，停止其后台服务用 `stop.ps1`；脚本兼容 Windows PowerShell 5.1。固定使用相同浏览器与地址，localhost、127.0.0.1和不同端口拥有不同的浏览器学习存储。

## 题库只有一个维护文件

**本地 Python 模式：编辑根目录 `question_bank.json`，保存后刷新网页，无须重建或重启。GitHub Pages 模式：修改仓库文件并提交，等待 Actions 部署完成后刷新。**

- 增加：复制一个题目对象，修改内容并使用唯一新 `id`。
- 删除：从 `questions` 数组删除对应对象，不重新编号其他题目。
- 修改：保留题目 ID；已有选项字母含义也尽量保持，便于理解历史答案。
- 单选 `single`，多选 `multiple`，判断 `boolean`。其他题型会被拒绝。
- `answers` 是选项ID数组；单选/判断恰好一个，多选至少两个且不能重复。
- 模板见 **question_bank.example.json**（三种题型各一例），详细格式见 **题库维护指南.md**。
- 本地 Python 网站“数据与设置”支持下载、预览并整体导入题库；导入更新同一个源文件，保留 `question_bank.previous.json` 作为前一版本。Pages网站保留学习备份导入，题库通过仓库提交更新。

浏览器旧题库覆盖记录不再参与当前内容，题目以该文件为准；个人技术问题标记仍可临时排除正式考试。修改文件不清空答题历史、笔记或试卷快照。文件格式错误时网页明确提示并使用构建时备用题库，不会清除学习数据。`data/chapters/` 是旧多题型作者稿存档，不被网站加载，也不计入正式题量。

## 快捷键

数字键选择选项，第一次 **Enter 提交**。出现“回答正确”后，再按 **Enter 进入下一题**。答错则保留解析页，可重做或手动下一题。长按不连跳；编辑笔记时保留文本输入行为；末题提示本轮完成。章节、筛选及随机练习均保持各自队列顺序。

## 当前实际内容和功能

v1.1.0 首发题库 **750 道：635 单选、54 多选、61 判断**，覆盖全部20章；后续增删后的实时题量以网站和 QUESTION_BANK_STATUS.md 为准。相对最初题库的251道三类客观题，本轮增加499道可练客观题；旧的其他题型移出当前练习范围。逐章题量见 QUESTION_BANK_STATUS.md。

提供题库搜索/组合筛选、独立解析与逐项理由、错题/收藏/笔记、间隔复习、限时考试/刷新续考/试卷快照、领域和难度报告、Dashboard、知识地图、知识卡/术语闪卡、24个教学实验、KaTeX/Mermaid及明暗/响应式布局。学习记录在浏览器Dexie/IndexedDB持久化，支持JSON备份恢复、CSV历史和Markdown报告/笔记。没有账号、付费API或外部AI依赖。

知识学习和实验仍可展示代码、公式、报文和架构材料，但这些材料的相关题目一律使用上述三类客观题。旧历史试卷保留兼容解析，以免破坏此前记录。

## 安装、构建与校验

新机器需 Anaconda 和 Node.js：

```powershell
conda env create -f environment.yml
conda activate auto-electronics
npm ci
npm run build
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

修改网站代码后：

```powershell
npm run check
python -m pytest backend -q
python scripts/audit_bank.py
```

`npm run check` 包含 TypeScript、ESLint、Vitest 和生产构建。`npm run dev` 用于前端开发；/api请求代理到本机Python服务。当前学习题库的普通增删只需要保存文件并刷新；不需要运行任何作者稿生成器。

本地生产输出为 `dist/`，Python提供静态页面、实时单文件目录和本地题库导入接口。Pages输出为 `dist-pages/`，使用随构建复制的题库；修改源码、题库或教材后提交，由Actions重新构建发布。当前仅绑定127.0.0.1，未发布互联网服务。API文档位于 `/docs`。

## 先学知识，再做练习

第06–14章现有独立的系统学习文档，目录见 [docs/learning/README.md](docs/learning/README.md)。内容覆盖通信基础、CAN/CAN FD/LIN、车载以太网、SOME/IP、AUTOSAR、网络管理、UDS、ISO-TP/DoIP和刷写OTA。

“知识学习”按章节显示概念、流程与字段表、逐步示例、故障排查和自检，练习放在正文之后。支持目录定位、单章下载和九章手册下载。其余章节会明确显示独立教材尚未编写。

教材来源为 `docs/learning/ch06.md` 至 `ch14.md`，不从题目解析生成。修改教材后执行 `npm run build`；离线合订本通过 `python scripts/build_learning_handbook.py` 更新。题库仍独立维护在 `question_bank.json`，更新题库仍只需保存后刷新。

## 质量与继续扩展

自动检查结果和题量分布见 `reports/question-bank-quality.json`；测试与浏览器检查见 `reports/VALIDATION.md`。本轮有5个选择/判断算例通过独立数值核对。原批次的独立计算脚本仅针对存档材料，不纳入当前正式题型计数。

`verified`表示作者依据公开官方/原厂资料或明确教学假设核对，不代表外部专家或标准机构认证。自编草稿可使用默认`needs_review`（也兼容`unverified`，读取时归为待审核），可练习但不会进入正式考试；完善来源和逐项解析后再审核。未编造ISO条款。ASPICE内容限定4.0。

题库难度仍偏基础，实时分布与待审核题量见 QUESTION_BANK_STATUS.md。完整题库目标仍未完成：原文说3300，章节目标表合计3500。第06–14章现已提供独立教材，其他章节教材和独立专家审查仍待完善。

实验是明确边界的教学模型，不是实际车载协议栈或实车设备接入工具。浏览器清理站点数据可能丢失尚未同步的本地记录，请定期保存 JSON 备份。GitHub 同步的令牌仅在网页内存中使用，不写入备份或部署配置。
