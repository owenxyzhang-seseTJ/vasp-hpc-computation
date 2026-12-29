# VASP HPC Computation

[English](#english) · [中文](#中文)

---

<a id="english"></a>

## English

A **framework-agnostic, self-contained skill** that turns porous-material
RASPA / VASP / CI-NEB theoretical-computation tasks into auditable,
semi-automated workflows on an HPC cluster accessed over a direct SSH
connection:

```text
workstation -> HPC login node
```

The repository root *is* the skill. Any agent framework that can read a
Markdown instruction file and call shell scripts can load it (TRADE / Claude
skills, Codex / WorkBuddy, OpenCode, OpenClaw, custom agents, …). No
framework-specific manifests are required at runtime.

All connection parameters are environment-driven — **no host, username, port,
or key path is hardcoded** anywhere in this repo.

### What it does

- Prepare VASP/RASPA project folders and templates.
- Upload local calculation folders to the HPC over SSH.
- Submit Slurm jobs with `hpc-submit` and record job IDs locally.
- Monitor `squeue` / `sacct` status with `hpc-monitor`.
- Download completed output folders with `hpc-download`.
- Parse VASP / RASPA / NEB outputs with bundled Python scripts.
- Return a submission receipt or follow the job through validation, as requested.
- Select scripts and checks from the evidence available at each stage.

### Repository layout

```text
vasp-hpc-computation/
├── SKILL.md              # Entry instruction (point your agent framework here)
├── README.md             # This file
├── LICENSE               # MIT
├── .env.example          # Template for the env config
├── .gitignore
├── bin/                  # Shell helpers (HPC connectivity / submit / monitor / transfer)
│   ├── hpc-common        # Shared env + helpers, sourced by every command
│   ├── hpc-connect
│   ├── hpc-submit
│   ├── hpc-monitor
│   ├── hpc-upload
│   └── hpc-download
├── scripts/              # Python parsers and project tooling
├── templates/            # INCAR.opt, INCAR.neb, submit_opt.sh, submit_neb.sh
└── references/           # Deep SOPs dispatched to by the routing logic
```

### How to load this skill

- **TRADE / Claude skills (single `SKILL.md`)**: point the framework at this
  repo. `SKILL.md` is the entry instruction.
- **Codex / WorkBuddy plugin**: write a thin `plugin.json` that references
  `SKILL.md` as the entry instruction. No code changes are needed.
- **OpenCode / OpenClaw / custom agents**: paste the relevant sections of
  `SKILL.md` into
  the agent's system prompt and add `bin/` to `PATH`.
- **No-skill runtime**: just use `bin/` and `scripts/` directly from a shell.

### Configuration

Every connection parameter is env-overridable. `bin/hpc-common` sources
`~/.config/vasp-hpc-computation/env` automatically if it exists, so you can set
everything once. Copy `.env.example` there and fill in your values:

```bash
mkdir -p ~/.config/vasp-hpc-computation
cp .env.example ~/.config/vasp-hpc-computation/env
$EDITOR ~/.config/vasp-hpc-computation/env
```

#### Environment variables

| Variable | Default | Meaning |
|----------|---------|---------|
| `HPC_HOST` | `hpc-login` | SSH alias (in `~/.ssh/config`) reaching the HPC login node |
| `HPC_USER` | *(required, no default)* | HPC username |
| `HPC_DATA_ROOT` | `/home/${HPC_USER}/data` | HPC data root directory |
| `HPC_JOB_LOG` | `$HOME/.local/share/vasp-hpc-computation/hpc-jobs.jsonl` | Local job log path |
| `HPC_SUBMIT_SCRIPT` | `submit.sh` | Slurm submit script filename inside each job dir (real projects often use `submit.slurm`) |
| `VASP_MODULE` | `vasp/6.4.2_intel` | VASP module name (use a VTST build for NEB) |
| `VASP_PARTITION` | `cpu` (in `#SBATCH`) | Slurm partition name |

#### SSH config

The helpers assume one SSH alias: `hpc-login` (override via `HPC_HOST`). Example
config — replace the placeholders with your real details.

`~/.ssh/config`:

```sshconfig
Host hpc-login
    HostName <HPC_LOGIN_HOST>
    Port <HPC_PORT>
    User <HPC_USER>
    IdentityFile ~/.ssh/hpc_ed25519
    IdentitiesOnly yes
    BatchMode yes
    PreferredAuthentications publickey
    ServerAliveInterval 60
    ServerAliveCountMax 2
```

> If your SSH alias differs, either rename it in your config or override
> `HPC_HOST`.

### Bundled commands

```bash
bin/hpc-connect --check
bin/hpc-connect hostname
bin/hpc-monitor
bin/hpc-upload ./vasp_case /home/${HPC_USER}/data/vasp_case
bin/hpc-submit /home/${HPC_USER}/data/vasp_case
bin/hpc-download /home/${HPC_USER}/data/vasp_case/OUTCAR ./outputs/
```

Per-command overrides:

```bash
HPC_HOST=hpc-login HPC_USER=your_username hpc-connect --check
HPC_SUBMIT_SCRIPT=submit.slurm hpc-submit /home/your_username/data/vasp_project/host
```

### Job tracking and templates

`hpc-submit` records the job ID, directory, calculation type, submit time,
status and notes in `HPC_JOB_LOG`. For monitoring, resume with the recorded ID,
query `hpc-monitor` and verify the actual output before reporting convergence.
`scripts/monitor_and_resubmit.py` previews restart candidates by default.
`hpc-submit` passes sbatch options to the remote scheduler. Check support
for a scheduler test option such as `--test-only` on the target cluster.

Use `templates/INCAR.opt` and `templates/INCAR.neb` as starting points. For
each new structure compare the chemistry, convergence evidence and literature
before selecting settings. Adapt the 24-task examples in `templates/submit_opt.sh`
and `templates/submit_neb.sh` to the partition, installed `VASP_MODULE`,
executable (`vasp_std` or `vasp_neb`) and NEB image count.

### Safety rules

- Never overwrite raw calculation outputs; write derived files under
  `analysis/` or `parsed/`.
- Never delete calculation directories automatically.
- Never change scientific settings (functional, dispersion, ENCUT, KPOINTS,
  force field, charges, NEB path) without explicitly reporting it.
- Preview resubmission by default. Use `--execute` only with explicit authorisation.
- Treat AI-generated scripts as drafts until tested on a small directory.

### License

MIT — see [LICENSE](LICENSE).

---

<a id="中文"></a>

## 中文

一个**框架无关、自包含的 skill**，将多孔材料的 RASPA / VASP / CI-NEB
理论计算任务转化为可审计、半自动化的工作流，运行在通过直接 SSH 连接访问的
HPC 集群上：

```text
工作站 -> HPC 登录节点
```

仓库根目录*即* skill 本身。任何能读取 Markdown 指令文件并调用 shell 脚本的
agent 框架都能加载它（TRADE / Claude skills、Codex / WorkBuddy、OpenCode、
OpenClaw、自定义 agent 等）。运行时不需要任何框架特定的清单文件。

所有连接参数均由环境变量驱动 —— 仓库内**不硬编码任何主机、用户名、端口或
密钥路径**。

### 功能

- 准备 VASP/RASPA 项目目录与模板。
- 通过 SSH 将本地计算目录上传至 HPC。
- 用 `hpc-submit` 提交 Slurm 作业并在本地记录作业 ID。
- 用 `hpc-monitor` 查询 `squeue` / `sacct` 状态。
- 用 `hpc-download` 下载已完成的输出目录。
- 用内置 Python 脚本解析 VASP / RASPA / NEB 输出。
- 根据目标交付提交回执，或持续跟踪到收敛检查和结果解析。
- 根据已有数据和运行结果选择所需脚本及验证方法。

### 仓库结构

```text
vasp-hpc-computation/
├── SKILL.md              # 入口指令（将你的 agent 框架指向这里）
├── README.md             # 本文件
├── LICENSE               # MIT
├── .env.example          # 环境配置模板
├── .gitignore
├── bin/                  # Shell 辅助命令（HPC 连接 / 提交 / 监控 / 传输）
│   ├── hpc-common        # 共享 env 与辅助函数，被每个命令 source
│   ├── hpc-connect
│   ├── hpc-submit
│   ├── hpc-monitor
│   ├── hpc-upload
│   └── hpc-download
├── scripts/              # Python 解析器与项目工具
├── templates/            # INCAR.opt、INCAR.neb、submit_opt.sh、submit_neb.sh
└── references/           # 路由逻辑分派到的深度 SOP
```

### 如何加载本 skill

- **TRADE / Claude skills（单一 `SKILL.md`）**：将框架指向本仓库，
  `SKILL.md` 即入口指令。
- **Codex / WorkBuddy 插件**：写一个薄薄的 `plugin.json`，引用 `SKILL.md`
  作为入口指令即可，无需改动代码。
- **OpenCode / OpenClaw / 自定义 agent**：将 `SKILL.md` 中的相关章节
  粘贴进 agent 的 system prompt，
  并将 `bin/` 加入 `PATH`。
- **无 skill 运行时**：直接在 shell 中使用 `bin/` 与 `scripts/`。

### 配置

每个连接参数都可通过环境变量覆盖。`bin/hpc-common` 会在
`~/.config/vasp-hpc-computation/env` 存在时自动 source 它，因此只需配置
一次。将 `.env.example` 复制到该路径并填入你的值：

```bash
mkdir -p ~/.config/vasp-hpc-computation
cp .env.example ~/.config/vasp-hpc-computation/env
$EDITOR ~/.config/vasp-hpc-computation/env
```

#### 环境变量

| 变量 | 默认值 | 含义 |
|----------|---------|---------|
| `HPC_HOST` | `hpc-login` | `~/.ssh/config` 中通往 HPC 登录节点的 SSH 别名 |
| `HPC_USER` | *（必填，无默认值）* | HPC 用户名 |
| `HPC_DATA_ROOT` | `/home/${HPC_USER}/data` | HPC 数据根目录 |
| `HPC_JOB_LOG` | `$HOME/.local/share/vasp-hpc-computation/hpc-jobs.jsonl` | 本地作业日志路径 |
| `HPC_SUBMIT_SCRIPT` | `submit.sh` | 每个作业目录内的 Slurm 提交脚本文件名（实际项目常用 `submit.slurm`） |
| `VASP_MODULE` | `vasp/6.4.2_intel` | VASP 模块名（NEB 请用 VTST 构建） |
| `VASP_PARTITION` | `cpu`（在 `#SBATCH` 中） | Slurm 分区名 |

#### SSH 配置

辅助命令假定一个 SSH 别名：`hpc-login`（可通过 `HPC_HOST` 覆盖）。以下为
示例配置 —— 请将占位符替换为你的真实信息。

`~/.ssh/config`：

```sshconfig
Host hpc-login
    HostName <HPC_LOGIN_HOST>
    Port <HPC_PORT>
    User <HPC_USER>
    IdentityFile ~/.ssh/hpc_ed25519
    IdentitiesOnly yes
    BatchMode yes
    PreferredAuthentications publickey
    ServerAliveInterval 60
    ServerAliveCountMax 2
```

> 若你的 SSH 别名不同，可在配置中重命名，或覆盖 `HPC_HOST`。

### 内置命令

```bash
bin/hpc-connect --check
bin/hpc-connect hostname
bin/hpc-monitor
bin/hpc-upload ./vasp_case /home/${HPC_USER}/data/vasp_case
bin/hpc-submit /home/${HPC_USER}/data/vasp_case
bin/hpc-download /home/${HPC_USER}/data/vasp_case/OUTCAR ./outputs/
```

单命令覆盖：

```bash
HPC_HOST=hpc-login HPC_USER=your_username hpc-connect --check
HPC_SUBMIT_SCRIPT=submit.slurm hpc-submit /home/your_username/data/vasp_project/host
```

### 作业跟踪与模板

`hpc-submit` 会把作业 ID、目录、计算类型、提交时间、状态和备注写入
`HPC_JOB_LOG`。跟踪时用作业 ID 查询 `hpc-monitor`，结合原始输出核对收敛。
`scripts/monitor_and_resubmit.py` 默认预览重提候选。`hpc-submit` 会把
sbatch 参数传给调度器，使用 `--test-only` 等试算选项前先核实集群支持情况。

`templates/INCAR.opt` 与 `templates/INCAR.neb` 提供初始参数。新结构应结合化学
特征、收敛证据和同类文献选择设置。根据分区、`VASP_MODULE`、实际可执行文件
（`vasp_std` 或 `vasp_neb`）和 NEB 图像数调整 `templates/submit_opt.sh` 与
`templates/submit_neb.sh` 中的 24 任务示例。

### 安全规则

- 绝不覆盖原始计算输出；派生文件写入 `analysis/` 或 `parsed/`。
- 绝不自动删除计算目录。
- 绝不在未显式报告的情况下更改科学设置（泛函、色散校正、ENCUT、KPOINTS、
  力场、电荷、NEB 路径）。
- 默认预览重提命令。仅在用户明确授权后使用 `--execute`。
- 将 AI 生成的脚本视为草稿，先在小目录上测试再投入使用。

### 许可证

MIT —— 见 [LICENSE](LICENSE)。
