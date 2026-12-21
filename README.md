# CloudHouse Skills _(cloudhouse-skill)_

大云屋团队的四个 Skill 覆盖发票报销、考勤汇总与推送、飞书知识库维护和项目 README。

**项目状态**　维护中。收录 3 个飞书技能和 1 个开发文档技能，可独立使用，也可从大云屋工作台进入 DSH 会话。

本仓库把 CloudHouse 团队的重复工作流整理为可被 Agent 加载的 Skill。每个技能包含触发描述、操作流程、权威参考和确定性脚本；涉及飞书读写时，仍须遵守对应技能的人工审批与回读校验要求。

**文档**　[技能索引](#技能索引) · [考勤推送](cloudhouse-lark/cloudhouse-attendance-push/README.md) · [报销提交](cloudhouse-lark/cloudhouse-reimbursement-submit/README.md) · [知识库规范](cloudhouse-lark/cloudhouse-wiki-standards/README.md) · [开发文档](cloudhouse-dev/cloudhouse-dev-readme/SKILL.md)

## 目录

- [背景](#背景)
- [安装](#安装)
- [使用](#使用)
- [技能索引](#技能索引)
- [维护者](#维护者)
- [贡献](#贡献)
- [许可证](#许可证)

## 背景

考勤推送、发票报销和知识库维护都需要严格的读取、审批与校验流程。本仓库将这些流程封装为独立 Skill，让 Agent 在明确触发条件下执行可复现的步骤，同时把统计口径、查重规则和页面标准留在仓库内维护。

本仓库不包含 `lark-cli` 本体，也不包含各技能引用的全部前置 `lark-*` Skill；使用时需确保运行环境已具备这些依赖。

## 安装

### 依赖

- 所有技能：`git`、`python3`。
- 飞书技能：`lark-cli`，以及与操作对应的飞书用户或机器人权限。
- 考勤推送：Python `openpyxl`。
- PDF 票面提取使用 Poppler 提供的 `pdftotext`。ZIP 由 Python 标准库读取。

先克隆仓库，再按需安装 Python 依赖：

```sh
git clone https://github.com/cloudhouse-org/cloudhouse-skill.git
cd cloudhouse-skill
python3 -m pip install openpyxl
```

`openpyxl` 仅考勤脚本需要。`lark-cli` 和 `pdftotext` 按团队现有方式安装。

### DeepSeek Harness

大云屋工作台插件会注册四个技能，无需另行安装。只想使用独立 Skill 时，可将需要的技能目录放到项目的 `.dsh/skills/` 或用户的 `~/.dsh/skills/`。每个目录直接包含 `SKILL.md`。例如只安装报销技能并保留已有版本。

```sh
mkdir -p "$HOME/.dsh/skills"
target="$HOME/.dsh/skills/cloudhouse-reimbursement-submit"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then
  cp -R cloudhouse-lark/cloudhouse-reimbursement-submit "$target"
fi
```

## 使用

支持 Skill 的 Agent 可以加载对应目录并按照 `SKILL.md` 执行；也可以直接从克隆目录运行脚本。以下命令只检查脚本入口，不访问飞书：

```sh
export SKILL_DIR="$PWD/cloudhouse-lark/cloudhouse-wiki-standards"
python3 "$SKILL_DIR/scripts/audit.py" --help
```

在 DSH 中用斜杠指令开始任务，填写本机实际路径和项目名后发送。

```text
/cloudhouse-reimbursement-submit
发票文件位置（路径）：
所属项目：
```

报销先做全表与批内查重，确认后才提交。报销表可用链接或 `CLOUDHOUSE_REIMBURSEMENT_URL` 指定。考勤默认使用统计 API，异常时用当次提供的最新周表。只汇总时不发消息。知识库写入前先确认范围。README 检查只读。

## 技能索引

| 技能 | 用途 | 版本 | 入口 |
|---|---|---:|---|
| [cloudhouse-attendance-push](cloudhouse-lark/cloudhouse-attendance-push/README.md) | API 取数、三列汇总表导出、四类推送与逐条核验 | 1.3.0 | [SKILL.md](cloudhouse-lark/cloudhouse-attendance-push/SKILL.md) |
| [cloudhouse-reimbursement-submit](cloudhouse-lark/cloudhouse-reimbursement-submit/README.md) | 单张或批量提取、查重、提交与回读 | 1.1.0 | [SKILL.md](cloudhouse-lark/cloudhouse-reimbursement-submit/SKILL.md) |
| [cloudhouse-wiki-standards](cloudhouse-lark/cloudhouse-wiki-standards/README.md) | 单页、子树或空间巡检，页面维护与回滚 | 2.2.0 | [SKILL.md](cloudhouse-lark/cloudhouse-wiki-standards/SKILL.md) |
| [cloudhouse-dev-readme](cloudhouse-dev/cloudhouse-dev-readme/SKILL.md) | 创建、修订或离线检查 README | 1.1.0 | [规范](cloudhouse-dev/cloudhouse-dev-readme/references/standards.md) |

## 维护者

CloudHouse 团队 — [GitHub Issues](https://github.com/cloudhouse-org/cloudhouse-skill/issues)

## 贡献

请先运行离线回归。飞书测试使用临时目录中的模拟命令，不读取账号或发消息。

```sh
python3 -B -m unittest discover -s tests
python3 -B -m unittest discover -s cloudhouse-dev/cloudhouse-dev-readme/tests
```

- 提问与缺陷反馈：使用 [GitHub Issues](https://github.com/cloudhouse-org/cloudhouse-skill/issues)，并附上复现步骤、脱敏输入和实际结果。
- 是否接受 PR：接受。较大的行为或口径变更请先创建 Issue 确认范围。
- 贡献要求：修改技能时同步更新 `SKILL.md`、权威参考文档和脚本；涉及统计口径、查重规则或页面标准的变更，先改对应参考文档。
- 自动化检查：Pull Request 会触发 [OCR review workflow](.github/workflows/ocr-review.yml)。
- 安全要求：示例和 Issue 中不得包含真实 token、密码、私钥、生产地址或未脱敏的业务数据。

## 许可证

[UNLICENSED](LICENSE) © CloudHouse 团队。本仓库未授予开源许可，详见许可证文件。
