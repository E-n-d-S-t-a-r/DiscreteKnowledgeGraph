# Discrete Knowledge Graph

离散数学课程知识图谱项目 · 小组协作与开发指南

本项目使用 JSON 定义锚点和传送迹，Markdown/LaTeX 编写知识正文，NetworkX 进行图论分析，Neo4j 可选用于持久化存储。新版展示层使用 HTML、CSS、JavaScript 和 SVG，由 Python 同一进程提供本地页面和只读查询。原 Streamlit + Plotly 版本保留用于对照。

**快速预览**　在项目根目录激活 Python 虚拟环境后，执行 `python -m pip install networkx==3.7` 和 `python -m frontend`，打开 [本地图谱](http://127.0.0.1:8501/)。JSON 模式只需要 NetworkX。完整环境和数据库模式见下文。

> 新成员请依次完成：注册/登录 GitHub → 接受邀请 → 克隆仓库 → 配置虚拟环境 → 检查知识数据 → 启动 Web UI → 创建任务分支。已有账号或已安装的软件可以跳过对应步骤。

## 1. GitHub 入组与 Git 配置

### 1.1 注册 GitHub 账号（Windows / macOS 通用）

注册在浏览器中完成，与操作系统及 IDE 无关。Windows 可使用 Edge、Chrome 等浏览器；macOS 可使用 Safari、Chrome 等浏览器。

1. 已有账号的成员直接登录 [GitHub](https://github.com/login)，无需重复注册。
2. 没有账号的成员打开 [GitHub 注册页面](https://github.com/signup)，按页面提示填写邮箱、用户名和密码，或使用页面提供的第三方登录方式。
3. 完成页面要求的人机验证及邮箱验证。使用本人能够长期访问的邮箱，账号免费即可满足本项目基本协作需求。
4. 建议启用双重验证（2FA），妥善保存恢复码。不要共享密码、令牌、验证码或恢复码。
5. 登录后点击头像进入个人主页，将 GitHub 用户名或个人主页链接发给组长。注意用户名不一定等于真实姓名或邮箱。

参考：[GitHub 注册说明](https://docs.github.com/en/account-and-profile/how-tos/account-management/creating-an-account-on-github)。

### 1.2 组长邀请成员

以下操作由仓库所有者或具备相应管理权限的人执行：

1. 登录 GitHub，打开本项目的正式仓库。
2. 进入 `Settings` → `Access` 下的 `Collaborators`（组织仓库的入口可能显示为 `Collaborators and teams` 或 `Manage access`）。
3. 点击 `Add people`，搜索组员的 GitHub 用户名，核对账号后发送邀请。
4. 组员登录自己的 GitHub 账号，通过邀请邮件、通知或邀请链接接受邀请。
5. 组长确认邀请不再处于待接受状态；组员确认可以打开项目仓库页面。

个人私有仓库的协作者通常具有读写权限，因此请遵守第 6 节的分支规则。若仓库属于组织，请由管理员分配足以提交分支的权限。建议保持仓库私有，不要上传未经授权的教材全文。

参考：[邀请个人仓库协作者](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository)。

### 1.3 检查 Git（VS Code / PyCharm / 系统终端均可）

在终端执行：

```bash
git --version
```

正常输出类似 `git version 2.x.x`。能输出版本号说明当前终端可以找到 Git，不代表已经登录 GitHub 或绑定正确的远程仓库。

- Windows：未安装时从 [Git 官网](https://git-scm.com/downloads) 安装 Git for Windows，安装后重启终端。
- macOS：可在 Terminal 中执行 `xcode-select --install` 安装命令行工具，或使用已安装的 Homebrew 执行 `brew install git`。如果已有 Git，无需重装。
- VS Code：打开整个项目文件夹，使用 `Terminal → New Terminal`。
- PyCharm：打开整个项目文件夹，使用 `View → Tool Windows → Terminal`。如需检查 IDE 本身的 Git 配置，在 Settings（macOS 也可能称 Preferences）→ Version Control → Git 中检查 Git 路径并点击 Test。

设置提交身份（替换示例内容，每人使用自己的身份）：

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
git config --get user.name
git config --get user.email
```

邮箱建议使用 GitHub 已验证邮箱或 GitHub Settings → Emails 提供的 noreply 邮箱。`--global` 会影响本机其他仓库；若只想设置本项目，在克隆后进入仓库，改用 `--local`。提交身份仅用于标记提交作者，不等于远程登录认证。`git` 配置的邮箱和 `github` 绑定的邮箱只有一样时，才可联动二者。

### 1.4 克隆项目并检查远程地址

接受邀请后，进入正式仓库网页，点击 `Code → HTTPS`，复制地址。下列 `OWNER` 和 `REPOSITORY` 是占位符，请用实际地址替换（仓库所有者通常是组长，不是每个成员自己的用户名）。

在准备存放项目的父目录中执行：

```bash
git clone https://github.com/E-n-d-S-t-a-r/DiscreteKnowledgeGraph.git
cd DiscreteKnowledgeGraph
```

也可在 VS Code 中使用 `Git: Clone`，或在 PyCharm 中使用 `Get from VCS` / `Clone Repository`。不要用 Download ZIP 代替克隆，不要在克隆后的目录中再次执行 `git init`。

进入项目根目录后执行：

```bash
git rev-parse --show-toplevel
git status
git remote -v
git remote get-url origin
git remote get-url --push origin
git ls-remote origin
git fetch origin
git branch -vv
```

预期：

- `--show-toplevel` 指向本项目根目录。
- `git status` 正常显示当前分支。
- `origin` 的 fetch 和 push 地址都指向组长指定的正式仓库，例如：

```text
origin  https://github.com/OWNER/REPOSITORY.git (fetch)
origin  https://github.com/OWNER/REPOSITORY.git (push)
```

- `git ls-remote origin` 能够访问远程仓库并显示引用（通常包含 `refs/heads/main`）；`git fetch origin` 成功。
- `git branch -vv` 可查看本地分支及其跟踪关系。首次克隆通常已经建立 `main` 与 `origin/main` 的跟踪关系。

SSH 地址 `git@github.com:OWNER/REPOSITORY.git` 如果指向同一仓库，也是正确的。

如果已确认本地仓库确实是同一项目、只是地址填错，可修正：

```bash
git remote set-url origin https://github.com/OWNER/REPOSITORY.git
git remote -v
```

若存在单独配置的错误 push 地址，确认后使用：

```bash
git remote set-url --push origin https://github.com/OWNER/REPOSITORY.git
```

如果同一项目的本地 Git 仓库确实没有 `origin`，才使用：

```bash
git remote add origin https://github.com/OWNER/REPOSITORY.git
```

如果提示 `not a git repository`、本地只是 ZIP 解压目录、或本地历史与远程项目无关，优先在新目录重新克隆；先备份尚未提交的个人工作，再有选择地复制修改，不要强行合并无关历史。

**注意：** 地址正确、fetch 成功只能证明远程配置及读取能力。真正的写入权限还需要通过第 6 节首次推送自己的任务分支验证。

## 2. Python 环境与依赖

当前开发基准：Python 3.14.0，64 位。Windows 与 macOS 使用各自平台的原生 Python 安装包（Apple Silicon 通常为 arm64，Intel Mac 通常为 x86_64）。从 [Python 官网](https://www.python.org/downloads/) 获取 Python。若依赖尚不支持当前版本或平台，先联系组长统一调整 Python/依赖版本，不要自行修改共享依赖清单。

所有命令均在**项目根目录**执行，即包含 `app.py`、`requirements.txt` 和 `data/` 的目录。

### 2.1 Windows（PowerShell）

```powershell
py -3.14 --version
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

若没有 `py` 启动器，但 `python --version` 已确认是项目要求的版本，可用 `python -m venv .venv`。

若 PowerShell 禁止运行激活脚本，可以不改变执行策略，直接使用虚拟环境解释器：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.check_data
```

或在 Windows CMD 中使用 `.venv\Scripts\activate.bat`。后续命令假定已激活虚拟环境；若未激活，请将其中的 `python` 换为虚拟环境解释器的路径。

### 2.2 macOS（Terminal / zsh / bash）

```bash
python3.14 --version
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

若没有 `python3.14` 命令，但 `python3 --version` 已确认是项目要求的版本，可用 `python3 -m venv .venv`。不要使用未经确认的系统 Python 创建环境。

不激活时也可以直接使用：

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m scripts.check_data
```

### 2.3 IDE 解释器选择（两个系统均适用）

- VS Code：安装 Microsoft Python 扩展，打开命令面板（Windows `Ctrl+Shift+P`；macOS `Cmd+Shift+P`），选择 `Python: Select Interpreter`，选择项目中的 `.venv`。
- PyCharm：Settings / Preferences → Project → Python Interpreter（不同版本入口名称可能略有差异），添加或选择已有本地解释器，指向下表路径。无需再创建另一套虚拟环境。

| 操作系统 | 解释器路径 |
| --- | --- |
| Windows | `.venv\Scripts\python.exe` |
| macOS | `.venv/bin/python` |

### 2.4 环境验证

```bash
python --version
python -c "import sys,struct; print(sys.executable); print(struct.calcsize('P')*8); print(sys.prefix != sys.base_prefix)"
python -m pip check
python -c "import networkx, matplotlib, neo4j, dotenv, streamlit, plotly; print('Imports OK')"
```

正常结果：版本符合开发基准；解释器路径包含 `.venv`；位数为 `64`；最后一个布尔值为 `True`；pip 无依赖冲突；输出 `Imports OK`。

依赖由 `requirements.txt` 管理，主要涉及 NetworkX、Matplotlib、Neo4j Python Driver（`neo4j`）、python-dotenv、Streamlit、Plotly；若仓库使用 pytest，也应包含相应测试依赖。Neo4j Desktop/数据库服务是独立软件，不是 pip 安装的 Python 驱动。

不需要在每次打开终端时重新创建虚拟环境，只需重新激活。依赖清单更新后执行 `python -m pip install -r requirements.txt`。不要提交 `.venv/`，不要在不同操作系统间复制虚拟环境，不要自行用 `pip freeze` 覆盖团队的依赖清单。

## 3. data 目录与知识图谱构建规范（schema v0.3）

### 3.1 目录结构

```text
data/
├── manifest.json
├── modules/
│   ├── root.json
│   ├── LuoJiLun.json
│   ├── JiHeLun.json
│   ├── HanShu.json
│   └── TuLun.json
└── content/
    ├── HanShu/
    ├── JiHeLun/
    ├── LuoJiLun/
    └── TuLun/
        └── Shu.md
```

上图是规划中的目录结构，部分模块或空目录可能尚未提交（Git 不跟踪空目录）。以实际仓库和 `manifest.json` 为准。所有 JSON、Markdown 文件使用 UTF-8 编码。

### 3.2 模块与锚点 ID 命名

- 普通知识模块的文件名、`module_id` 和本模块锚点 ID 前缀统一使用中文拼音，沿用现有逐音节首字母大写的写法，例如 `TuLun`、`LuoJiLun`、`JiHeLun`、`HanShu`。
- 模块文件 `TuLun.json` 的 `module_id` 为 `TuLun`；其锚点使用 `TuLun.局部拼音名称` 的形式。
- 模块入口传送锚点必须写完整 ID `TuLun.TuLun`，不可简写为 `TuLun`，也不可用 `TuLun.json` 代替。
- 内容锚点示例：`TuLun.Shu`。`name` 使用中文供用户阅读；`id` 用于程序引用，不随显示名称随意更改。
- ID 在全部已加载模块中全局唯一，不能有空格、中文字符、声调符号或空的命名段。拼音重名时协商使用能区分含义的拼音名称，不要重复定义。
- 所有 ID、文件名、目录名及引用路径均严格区分大小写，即使本机文件系统不区分大小写，也必须保持一致，否则可能在其他成员电脑或 Linux CI 中报错。
- `root.json` 是课程公共入口模块，保留仓库现有的 `module_id` 和根锚点 ID；新增或重命名公共入口须与后端、前端负责人协调。

| 项目 | 图论示例 |
| --- | --- |
| 模块文件 | `data/modules/TuLun.json` |
| module_id | `TuLun` |
| 模块入口 ID | `TuLun.TuLun` |
| 内容锚点 ID | `TuLun.Shu` |
| 正文实际位置 | `data/content/TuLun/Shu.md` |
| content_file 字段 | `content/TuLun/Shu.md` |

### 3.3 两种锚点（anchors）

**传送锚点（teleport）**：用于课程、章节、专题或分类导航。必填 `id`、`type`、`name`；不要求正文。可选 `metadata`。

```json
{
    "id": "TuLun.TuLun",
    "type": "teleport",
    "name": "图论"
}
```

**内容锚点（content）**：用于承载定义、定理、性质、算法、例题等具体知识。必填 `id`、`type`、`name`、`content_file`；正式知识应记录 `metadata.source_ref` 等来源信息。

```json
{
    "id": "TuLun.Shu",
    "type": "content",
    "name": "树",
    "content_file": "content/TuLun/Shu.md",
    "metadata": {
        "chapter": "图论",
        "source_ref": "教材章节及页码待核实"
    }
}
```

上面的来源文字是当前样例中的占位符，正式提交前须替换为真实教材版本、章节及页码（注明印刷页码或 PDF 页码）。`metadata` 是可选附加信息对象；不能用它代替 `contains` 分类传送迹。

正文约定：

- 每个内容锚点对应一个独立的 `.md` 文件，不重复共用正文文件。
- `content_file` 是相对于 `data/`（即 manifest 所在目录）的路径，不是相对于模块 JSON 的路径。
- `TuLun.Shu` 对应 `content/TuLun/Shu.md`。不要写成 `data/content/TuLun/Shu.md`、`../content/TuLun/Shu.md` 或绝对路径。
- 路径统一使用 `/`，Windows 也一样。不得同时填写 `content` 和 `content_file`；本组正式内容统一使用 `content_file`。
- 正文文件必须存在、非空；建议包含定义、必要性质、示例/证明和知识来源。正文可以使用 Markdown 标题、列表及 LaTeX 数学公式。

### 3.4 Markdown 正文示例

文件：`data/content/TuLun/Shu.md`

```markdown
## 定义

无向连通且无环的图称为树。

## 基本性质

设树 $T=(V,E)$，且顶点数为 $n$，则：

$$
|E|=n-1
$$

## 知识来源

教材对应章节及页码待核实。
```

行内公式使用 `$...$`，独立公式使用 `$$...$$`。Markdown 正文中的 LaTeX 命令使用正常的单反斜杠，例如 `\subseteq`；不需要像 JSON 字符串那样将反斜杠写成双反斜杠。正式知识请使用自己的语言整理，并注明来源，不要直接上传整本教材。

### 3.5 三种传送迹（traces）

每条传送迹由 `source`（起点）、`target`（终点）、`relation`（关系类型）组成，可选 `metadata` 对象。

| relation | 方向及含义 | 约束 |
| --- | --- | --- |
| `contains` | 分类入口 → 下属锚点 | 起点必须为 teleport；终点可为任意类型；无环 |
| `prerequisite` | 前置知识 → 后续知识 | 两端必须为 content；无环 |
| `related` | 起点知识/入口 → 相关知识/入口 | 两端可为任意类型；允许不同节点之间形成环 |

**包含传送迹：**

```json
{
    "source": "TuLun.TuLun",
    "target": "TuLun.Shu",
    "relation": "contains"
}
```

表示“图论”分类入口包含“树”。

**前置传送迹：**

```json
{
    "source": "TuLun.LianTongTu",
    "target": "TuLun.Shu",
    "relation": "prerequisite"
}
```

表示学习“树”之前应掌握“连通图”。箭头方向不可写反。后端可以推导间接前置关系，不必人工重复写入推导边。

**关联传送迹：**

```json
{
    "source": "TuLun.Shu",
    "target": "TuLun.ShengChengShu",
    "relation": "related"
}
```

表示“树”指向相关知识“生成树”。如果希望双向关联，需要另行写出反方向的传送迹。

后两个示例中的 `TuLun.LianTongTu`、`TuLun.ShengChengShu` 是教学示例，当前上传的图论模块尚未定义这些锚点。只有对应节点已在已加载模块中定义后，才能添加这些边。

共同规则：端点必须存在；禁止自环；相同 `(source, relation, target)` 不得重复；相同起终点的不同关系可以共存。跨模块关系必须引用完整 ID，并确保相关模块均已注册到 manifest。知识构建队应协商跨模块传送迹的唯一维护者，避免双方重复添加。

### 3.6 完整模块 JSON 示例

文件：`data/modules/TuLun.json`（沿用当前项目样例）

```json
{
    "schema_version": "0.3",
    "module_id": "TuLun",
    "anchors": [
        {
            "id": "TuLun.TuLun",
            "type": "teleport",
            "name": "图论"
        },
        {
            "id": "TuLun.Shu",
            "type": "content",
            "name": "树",
            "content_file": "content/TuLun/Shu.md",
            "metadata": {
                "chapter": "图论",
                "source_ref": "教材章节及页码待核实"
            }
        }
    ],
    "traces": [
        {
            "source": "course.LiSanShuXue",
            "target": "TuLun.TuLun",
            "relation": "contains"
        },
        {
            "source": "TuLun.TuLun",
            "target": "TuLun.Shu",
            "relation": "contains"
        }
    ]
}
```

`schema_version` 必须为字符串 `"0.3"`；`module_id` 为模块名；`anchors`、`traces` 都必须为数组，没有内容时写 `[]`。JSON 字符串使用双引号，不允许注释、末尾多余逗号或重复字段名。其中第一条传送迹一定是关联总体根节点“course.LiSanShuXue”和当前模块根节点 “TuLun.TuLun”的传送迹。

### 3.7 manifest.json：正式知识模块加载清单

当前 `data/manifest.json`：

```json
{
    "schema_version": "0.3",
    "modules": [
        "modules/root.json",
        "modules/TuLun.json",
        "modules/HanShu.json",
        "modules/JiHeLun.json",
        "modules/LuoJiLun.json"
    ]
}
```

后端按 `modules` 清单读取文件、合并锚点与传送迹、读取 Markdown 正文，再进行全局验证。它不会自动扫描 `modules/` 目录。

新增模块的步骤：

1. 创建模块 JSON 和对应正文文件。
2. 确认模块内部 ID、正文路径、跨模块端点正确。
3. 将模块路径加入 `data/manifest.json`（相对于 `data/`），例如 `"modules/JiHeLun.json"`。
4. 确认 `root.json` 或公共分类模块中有从课程总入口到该模块入口的 `contains` 传送迹，使用真实根锚点 ID。仅注册 manifest 不等于已经建立导航关系。
5. 执行 `python -m scripts.check_data`，再启动或重新运行 Web UI。

请勿提前注册不存在的模块，也不要重复注册同一文件。跨模块边所依赖的模块需要一并注册；如果删去某模块，还必须处理其他模块对它的引用。

### 3.8 知识构建验收

每次提交知识文件前执行：

```bash
python -m scripts.check_data
```

预期：知识文件验证通过，并输出实际锚点、传送迹数量。再用 Web UI 验证正文、公式、分类入口及跳转。

人工审核还应检查：数学定义和定理是否正确；来源是否可追溯；是否存在遗漏的分类入口、不可达知识点、错误方向的传送迹；是否存在重复知识、分类矛盾或不合理的前置依赖；是否符合两种锚点及三种传送迹的约束。结构检查通过不代表数学内容正确，也不代表检查脚本已经实现了上述所有规则。

## 4. 启动 Web UI

本地图谱统一使用 [http://127.0.0.1:8501/](http://127.0.0.1:8501/)。Windows 可直接双击 `启动图谱.cmd`。缺少 `.venv` 时，脚本优先用 uv 创建 Python 3.14 环境，也可使用本机兼容的 Python（推荐 3.14.0）。脚本会检查并按需安装 NetworkX 3.7，然后启动 JSON 预览。首次配置可能需要联网。Neo4j 和旧版界面的完整依赖请按第 2 节安装。已激活环境时也可在终端运行 `python -m frontend`。保持启动窗口运行，按 Ctrl+C 停止。若 8501 已有图谱服务，直接打开原地址即可。若被其他程序占用，请释放端口后重试。页面和公式渲染资源随仓库提供，无需联网或启动 Node.js。

- 单击节点查看详情，拖动节点或画布，滚轮缩放。点击“适应画布”可查看整个图谱。节点位置保存在当前浏览器站点，全局、结构和各中心节点的局部视图分别记录。点击百分比仅重置平移和缩放，点击“一键排布”才会重新排列当前视图中的可见节点。点击左上角课程名回到课程入口。
- 按 `/` 搜索名称、编号或正文。点击节点或选择搜索结果会自动放大对应区域，章节和小节会带上直接下属节点。点击详情中的“放大查看”可重新定位。列表视图显示节点和关系明细。收藏保存在当前浏览器的当前站点。
- 单独筛选“前置”时，只显示当前范围内参与前置关系的节点，按先修顺序从左向右分层。手动位置与其他关系视图分开保存。
- 路径探索按筛选条件查询有向最短路径。查询后自动显示整条路径。点击每站右侧的放大镜查看该站，点击“定位”回到整条路径。一键排布后自动显示当前范围，有路径时优先显示路径。知识点详情中的学习顺序按前置关系计算。
- 点击顶部的“全局”打开图谱设置。知识结构图谱只显示课程、章节等导航节点，局部视图沿筛选后的入边和出边探索 1～3 跳。列表和统计跟随当前范围。路径探索临时使用全图。
- 图谱设置可切换节点名称显示方式、关系文字及画布高度（自适应或 500～1000 像素）。
- 在节点详情点击“管理”新增知识点，或在知识点详情修改、删除内容和设置前置知识。首次保存会在当前浏览器站点生成完整图谱草稿，后续查询使用该副本。点击“本地草稿”中的“恢复正式数据”可清除副本并重新加载源数据。操作不会写入教材文件或数据库。
- 只需维护页面时修改 `frontend/web/`。如需更新 Markdown/KaTeX 离线包，进入 `frontend/renderer/` 运行 `npm ci` 和 `node build.mjs`，同步更新 `markdown.min.js` 和 `licenses.txt`。

### 4.1 JSON 开发模式（所有成员优先使用）

该模式直接读取 `data/manifest.json` 指定的 JSON 与 Markdown，无需启动 Neo4j，也无需 FastAPI。

明确读取当前 `data` 快速启动 Web UI：

```powershell
python -m frontend --source json
```

Windows PowerShell：

```powershell
$env:KG_SOURCE = "json"
python -m scripts.check_data
python -m frontend
```

macOS：

```bash
export KG_SOURCE=json
python -m scripts.check_data
python -m frontend
```

如果数据检查失败，请先修复错误。修改 JSON/Markdown 后，保存文件并刷新浏览器。

如需对照原版，安装完整的 `requirements.txt` 后运行 `python -m streamlit run app.py --server.port 8502`。

### 4.2 Neo4j 数据库模式（后端及正式演示）

1. 安装并启动专用本地 Neo4j 实例（[官方安装说明](https://neo4j.com/docs/desktop/current/installation/)）。
2. 根据 `.env.example` 在项目根目录创建 `.env`，填写自己的连接信息。示例：

```dotenv
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=replace-with-your-local-password
NEO4J_DATABASE=neo4j
```

实际 URI、数据库名称、密码以本机 Neo4j 配置为准。不要提交 `.env`。

3. **已有数据库快照时直接跳到第 4 步**。仅在需要首次导入或有意替换快照时，确认连接的是本项目专用本地数据库，运行数据检查，成功后再执行导入：

```bash
python -m scripts.check_data
python -m scripts.import_neo4j --replace-local
```

**警告：** `--replace-local` 是全量快照重建操作，可能删除旧 Anchor 节点及其关系。只允许在明确确认的项目专用本地数据库中执行；不得用于共享数据库或含其他重要数据的实例，必要时先备份。该命令不是普通的只读查询。

4. 只读启动 UI。Windows PowerShell 和 macOS 均可直接运行以下命令。这里使用独立端口，便于和 8501 上的 JSON 服务同时对照。

```bash
python -m frontend --source neo4j --port 8510
```

打开 [Neo4j 图谱](http://127.0.0.1:8510/)，核对终端地址和页面顶部的 `Neo4j` 标识。也可访问 [同端口的正式图谱接口](http://127.0.0.1:8510/api/graph)，核对顶层 `data_source` 为 `neo4j`。这个接口始终以 GET 读取正式数据，浏览器的本地草稿不会影响它。若端口已占用，可改用 `--port 0` 并打开终端实际打印的地址。

命令行 `--source` 优先于启动终端的环境变量 `KG_SOURCE`，两者均未设置时默认为 JSON。`.env` 用于数据库连接参数。更改环境变量不会切换已启动的进程。复用原端口前，先在旧服务终端按 Ctrl+C，再启动新服务并刷新网页。若页面显示“旧服务”，请重启该端口的服务。

也可继续用环境变量启动，在**同一终端**依次执行：

Windows PowerShell：

```powershell
$env:KG_SOURCE = "neo4j"
python -m frontend
```

macOS：

```bash
export KG_SOURCE=neo4j
python -m frontend
```

数据库模式读取 Neo4j 快照，修改 JSON 或 Markdown 不会自动改变快照。切回文件模式可用 `python -m frontend --source json`。若页面顶部显示“草稿”，当前查询使用浏览器副本。JSON 与 Neo4j 的草稿按站点和来源分别保存，升级前未区分来源的草稿保留在 JSON 模式下。要保留草稿并查看正式数据，可用隐私窗口打开同一地址。只有确定要丢弃当前来源的本地修改时，才使用“本地草稿”中的“恢复正式数据”。

## 5. 工作分工与文件所有权

| 工作方向 | 主要维护范围 |
| --- | --- |
| 前端视图 | `app.py`、`frontend/` 中的绘图与交互代码 |
| 后端引擎 | `backend/`、数据库模块、`scripts/`、后端测试 |
| 知识构建成员 | 各自负责的 `data/modules/*.json` 和 `data/content/` 子目录 |
| 公共文件 | `data/manifest.json`、`data/modules/root.json`、`requirements.txt`、README 由指定成员维护，修改前协调 |

正式教材范围及模块分配以组内任务安排为准。知识构建成员不需要修改后端代码或直接操作 Neo4j；前端与后端通过约定的 Python 服务接口连接。修改数据模型、公共 ID、接口或依赖之前必须与相关成员讨论。

## 6. GitHub 日常协作流程

以下 Git 命令在 Windows、macOS、VS Code、PyCharm 终端中均可使用。

### 6.1 开始任务

先检查工作区是否干净；若有未提交工作，先妥善提交或备份，不要强行切换分支。

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c knowledge/tulun-tree
```

分支名称示例：`knowledge/tulun-tree`、`frontend/graph-view`、`backend/validator`。每个任务创建独立分支，不直接在 `main` 上开发。首次创建任务分支后，可先执行 `git push -u origin knowledge/tulun-tree` 验证本人具有写入权限；也可在首次提交后执行该命令。

### 6.2 修改、检查与提交

知识构建示例（其他任务请替换为实际修改的文件）：

```bash
python -m scripts.check_data
git status
git diff
git add data/modules/TuLun.json data/content/TuLun/Shu.md
git diff --staged
git commit -m "writing-down-update-log"
git push -u origin knowledge/tulun-tree
```

如果本次还修改了其他文件，确认内容后也需要将它们加入暂存区。已设置上游的分支后续可直接 `git push`。`git add .` 命令可以一次性将所有修改过的文件加入暂存区。`git diff` 命令可以跳过。

### 6.3 Pull Request（PR）与审核

1. 在 GitHub 仓库中点击 `Compare & pull request`，或进入 Pull requests 创建 PR。
2. 目标分支（base）选择 `main`，来源分支（compare）选择自己的任务分支。
3. 描述修改内容、涉及文件、测试结果及待审核事项；如有关联 Issue，可填写 `Closes #编号`。
4. 由另一名组员检查 Files changed、数学内容或接口兼容性；如有 CI，等待检查通过。
5. 审核通过后由组长或指定审核者合并。修复审核意见时，在原分支继续提交并 push，不必新建 PR。

合并完成后，在工作区干净的前提下同步主分支：

```bash
git switch main
git pull --ff-only origin main
```

### 6.4 合并冲突

如果任务分支落后于主分支，先确认当前工作区干净、仍处于自己的任务分支，再执行：

```bash
git fetch origin
git merge origin/main
```

若发生冲突，使用 IDE 的合并工具或手动修改冲突文件，保留正确的内容，删除冲突标记。特别注意 JSON 数组逗号、重复 ID 和 manifest 中的模块引用。解决后重新运行数据检查及相关测试，再 `git add` 冲突文件、`git commit`、`git push`。若无法解决且合并尚未完成，可执行 `git merge --abort` 并联系组长。

禁止未经协调执行 `git push --force`、重写共享历史或直接覆盖他人的文件。

## 7. 常见问题与排查

| 现象 | 检查方式 |
| --- | --- |
| `git --version` 正常但仓库打不开 | 确认已接受邀请、使用本人账号，检查 `git remote -v`、`git ls-remote origin` |
| 可以 fetch 但不能 push | 检查写权限、认证账号、分支限制及 push 地址 |
| `not a git repository` | 进入实际克隆的项目根目录，不要盲目 `git init` |
| `ModuleNotFoundError` | 检查 `.venv`、IDE 解释器，重新安装 requirements |
| pip 安装失败 | 核对 Python 版本、平台架构及依赖清单，不自行改共享版本 |
| 锚点 ID 不合法 | 检查完整拼音命名、大小写以及后端验证器是否支持大写字母 |
| JSON 格式错误 | 检查双引号、逗号、括号；可执行 `python -m json.tool data/modules/TuLun.json` |
| 正文文件找不到 | 检查 `content_file` 相对路径、大小写及 `.md` 文件是否已提交 |
| 新模块没有显示 | 检查 manifest 是否注册、root 是否连接、是否误用了 Neo4j 模式 |
| 传送迹端点不存在 | 检查完整 ID、对应模块是否已注册 |
| 包含/前置关系有环 | 按语义修正相关传送迹，不要通过关闭验证器绕过 |
| Neo4j 连接失败 | 检查实例状态、URI、数据库名、密码；普通开发可切回 JSON 模式 |
| 修改正文后仍显示旧内容 | JSON 模式重新运行 UI；Neo4j 模式重新导入并重新运行 UI |
| UI 尝试访问 8000 端口 | 检查是否残留 FastAPI/APIClient 调用，联系后端或前端负责人 |

## 8. 提交前检查清单

- [ ] 已在自己的任务分支开发，未直接修改 main。
- [ ] 知识文件为 UTF-8，ID、路径、大小写一致，正文文件已纳入 Git。
- [ ] manifest 已正确注册需要的模块，课程入口与分类关系正确。
- [ ] `python -m scripts.check_data` 通过，相关测试和 UI 操作通过。
- [ ] 知识内容、数学公式及教材来源经过人工核验。
- [ ] 没有提交 `.venv/`、`__pycache__/`、`.env`、密码、令牌、数据库文件或未经授权的教材全文。
- [ ] 已检查暂存区内容，并通过 PR 提交审核。

## 9. 常用命令速查

| 命令 | 作用 |
| --- | --- |
| `git status` | 检查当前分支和修改 |
| `git remote -v` | 查看远程仓库地址 |
| `git fetch origin` | 获取远程更新，不直接合并 |
| `git pull --ff-only origin main` | 在本地 main 上同步远程主分支 |
| `python -m pip install -r requirements.txt` | 安装项目依赖 |
| `python -m pip check` | 检查依赖冲突 |
| `python -m scripts.check_data` | 检查知识数据 |
| `python -m frontend` | 启动 UI（可先确认 KG_SOURCE 或 --source ） |
| `python -m scripts.import_neo4j --replace-local` | 重建专用本地数据库（有删除风险） |

新版和原版均通过 `backend.bootstrap.create_service()` 使用同一套图谱服务。
