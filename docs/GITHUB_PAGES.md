# 使用 GitHub Actions 部署到 GitHub Pages

项目同时支持两种运行方式：本地 Python 服务，以及 GitHub Pages 静态网站。线上版提供知识文档、练习、考试、错题、收藏、笔记、交互实验和学习数据备份。学习记录继续保存在访问者自己的浏览器中，不需要在线运行 Python 或 Anaconda。

部署工作流已经准备在 [`.github/workflows/pages.yml`](../.github/workflows/pages.yml)。还需要把项目放入你自己的 GitHub 仓库并开启 Pages；本次适配没有创建仓库或实际发布网站。

## 1. 准备仓库

1. 在 GitHub 创建一个仓库。仓库名可以自定，不必修改代码中的路径。若使用 GitHub Free 的公共仓库 Pages，请选择公共仓库；私有仓库的 Pages 可用性取决于账号计划。
2. 将项目源文件上传或提交到仓库根目录。根目录应能直接看到 `package.json`、`package-lock.json`、`question_bank.json`、`src/`、`docs/` 和 `.github/`。避免把整个项目再套进一层文件夹。
3. 保留 `package-lock.json`、`requirements-lock.txt` 和 `.env.pages`。`.env.pages` 是静态构建配置，里面不放密码或令牌。
4. 不上传 `node_modules/`、`dist/`、`dist-pages/`、本地日志、个人学习备份、`backups/` 和 `question_bank.previous.json`。已有 `.gitignore` 会排除常见本地文件；自行导出的备份也请放在仓库之外。

可以使用 GitHub Desktop 的“Add existing repository”，或在项目目录执行 Git 命令。若此目录尚不是 Git 仓库，先初始化、检查文件清单再提交：

```powershell
git init
git branch -M main
git status --short
git add .
git diff --cached --stat
git commit -m "Prepare learning platform for GitHub Pages"
```

随后按 GitHub 新仓库页面给出的真实地址添加 `origin` 并推送。已有仓库请沿用现有远端、分支和历史，无需重新初始化。推送前检查暂存清单，确保只有网站源码与公共教学内容。

## 2. 开启 Pages 并首次部署

1. 打开仓库的 **Settings → Pages**。
2. 在 **Build and deployment → Source** 选择 **GitHub Actions**。
3. 把源代码推送到仓库的**默认分支**。工作流自动识别默认分支，名称可以是 `main`、`master` 或其他名字。
4. 打开 **Actions → Check and deploy GitHub Pages** 查看运行结果。首次推送发生在开启 Pages 之前，可能使读取 Pages 配置的步骤失败；开启后选择 **Re-run jobs**，或在默认分支使用 **Run workflow**。
5. `Deploy GitHub Pages` 成功后，进入该次运行的 `github-pages` 环境，或 Settings → Pages，打开 GitHub 返回的网站地址。

工作流会依次执行前端检查与本地构建、Python 测试、题库与文档审计，然后构建静态版 `dist-pages/`，上传并部署。Python只在 Actions 校验期间运行，不会成为线上服务。Pull Request仅检查并构建，不部署、也不改变线上题库。

无需填写个人访问令牌。部署使用 GitHub 提供的短期 `GITHUB_TOKEN`；权限在工作流中声明，发布步骤使用 `github-pages` 环境。如果仓库有组织策略或环境保护规则，需要按 GitHub 页面要求启用相应 Actions 或允许默认分支部署。

## 3. 仓库子路径与自定义域名

工作流读取 `actions/configure-pages` 的实际 `base_path`，不把用户名、仓库名写死：

- 普通项目站点：使用仓库对应的子路径。
- 用户或组织的根站点：使用 `/`。
- 自定义域名：按 Pages 中已配置的域名与路径构建。

Vite资源、题库JSON和相关页面请求使用同一基础路径。更换仓库名或自定义域名后，重新运行默认分支的部署工作流。自定义域名的DNS和HTTPS仍需在 GitHub Pages 配置中完成；无需手改打包后的HTML。

## 4. 更新题库和学习文档

线上题库依然只有一个源文件：根目录 `question_bank.json`。只支持单选、多选和判断，格式见 [题库维护指南](../题库维护指南.md)。编辑时保留已有题目的稳定ID。

更新流程为：

1. 在本地或 GitHub 编辑 `question_bank.json`，或 `docs/learning/ch06.md` 至 `ch14.md`。
2. 提交修改并推送到默认分支。
3. 等 Actions 校验和部署成功，再刷新线上网页。

修改本地文件后仅刷新线上网页，不会上传新内容。静态网站也不能通过浏览器把题库写回仓库；线上设置页面会说明维护方式。需要批量编辑时可以先下载可编辑题库，修改后替换仓库里的源文件再提交。

教材单章源文件直接参与网站构建。如果同时维护本地合订手册，可运行 `python scripts/build_learning_handbook.py` 后提交生成的阅读副本。不要运行旧作者稿生成器来发布手工修改的题库。

本地 Python 方式保持原有行为：修改题库保存后刷新本地网页即可，设置页面也可校验后整体导入同一个文件。线上版使用 `build:pages`，本地 Python 服务使用普通 `build`，两份输出目录互相独立。

## 5. 从本地迁移学习记录

`localhost`、`127.0.0.1` 和 GitHub Pages 属于不同的网站存储空间，记录不会自动搬过去。

1. 在原来的本地网站打开 **数据与设置 → 导出完整学习备份 JSON**。
2. 打开线上网站，进入 **数据与设置**，选择 **完整学习备份**。
3. 选择刚才的JSON，预览后执行 **校验并合并学习数据**。

题库、教材更新不会主动清空线上学习记录。每位使用者拥有自己的本机记录。在“数据与设置”连接同一独立 GitHub 私有数据仓库后，各设备会合并并自动同步；配置与授权见 [个人学习同步指南](GITHUB_SYNC.md)。清理浏览器站点数据前请保存备份，令牌不进入备份或网站部署环境。部署仍使用工作流的 GITHUB_TOKEN，个人学习同步另用仅授权数据仓库的 Fine-grained Token。

## 6. 在本机检查静态版

前端构建建议使用Node.js24，与工作流一致。在项目根目录运行：

```powershell
npm ci
npm run check
npm run build:pages
npm run preview:pages
```

按预览命令输出的地址访问。检查非根路径时，先指定一个模拟仓库目录，再构建并预览：

```powershell
$env:PAGES_BASE_PATH = '/learning-demo/'
npm run build:pages
npm run preview:pages
```

访问预览地址下的 `/learning-demo/`。构建结束后可清除当前终端的变量，避免影响后续操作：

```powershell
Remove-Item Env:PAGES_BASE_PATH
```

`dist-pages/` 是发布产物，`dist/` 是本地 Python 的静态资源。不要把Pages子路径构建输出覆盖到正在使用的本地 `dist/`。

## 7. 常见问题

| 现象 | 优先检查 |
|---|---|
| Actions列表没有部署工作流 | `.github/workflows/pages.yml` 是否提交到正确目录，仓库Actions是否允许运行 |
| 读取Pages设置失败 | Settings → Pages 的Source是否已切换GitHub Actions，再重跑 |
| 页面资源或题库404 | 是否使用本工作流构建，网站路径是否保留末尾 `/`，域名变更后是否重新部署 |
| 校验失败没有发布 | 打开失败步骤修正题库格式、代码或文档；保留已发布的上一版本 |
| 线上题库仍是旧内容 | 修改是否已提交默认分支，本次部署是否成功，刷新是否仍使用旧缓存 |
| 本地学习记录在线上为空 | 在原地址导出完整备份，再到线上导入；只上传源代码不会上传学习记录 |
| 网页不能保存题库到GitHub | 静态版通过仓库提交更新公共题库；完整学习备份导入仍可在浏览器使用 |

官方依据：[GitHub Pages工作流](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)、[Vite静态部署](https://vite.dev/guide/static-deploy.html#github-pages)、[configure-pages输出字段](https://github.com/actions/configure-pages#outputs)。
