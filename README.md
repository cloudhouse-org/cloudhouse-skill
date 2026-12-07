# CloudHouse Skills _(cloudhouse-skill)_

CloudHouse 团队技能集合：提供每周考勤推送、发票报销提交与飞书知识库规范。

**项目状态：** 维护中。当前收录 3 个飞书技能，版本与触发条件以各技能的 `SKILL.md` 为准。

本仓库把 CloudHouse 团队的重复工作流整理为可被 Agent 加载的 Skill。每个技能包含触发描述、操作流程、权威参考和确定性脚本；涉及飞书读写时，仍须遵守对应技能的人工审批与回读校验要求。

**文档：** [技能索引](#技能索引) · [考勤推送](cloudhouse-lark/cloudhouse-attendance-push/README.md) · [报销提交](cloudhouse-lark/cloudhouse-reimbursement-submit/README.md) · [知识库规范](cloudhouse-lark/cloudhouse-wiki-standards/README.md)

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
- 报销提交：`pdftotext`、`unzip`。

先克隆仓库，再按需安装 Python 依赖：

```sh
git clone https://github.com/cloudhouse-org/cloudhouse-skill.git
cd cloudhouse-skill
python3 -m pip install openpyxl
```

`openpyxl` 仅考勤推送脚本需要。`lark-cli`、`pdftotext` 和 `unzip` 按团队现有方式安装；本仓库不提供它们的安装脚本。

## 使用

支持 Skill 的 Agent 可以加载对应目录并按照 `SKILL.md` 执行；也可以直接从克隆目录运行脚本。以下命令只检查脚本入口，不访问飞书：

```sh
export SKILL_DIR="$PWD/cloudhouse-lark/cloudhouse-wiki-standards"
python3 "$SKILL_DIR/scripts/audit.py" --help
```

需要读写飞书时，先按对应 `SKILL.md` 完成认证、范围确认和审批。考勤推送必须使用最新一周 xlsx；报销提交必须先全表查重；知识库写入必须先盘点并冻结白名单。

## 技能索引

| 技能 | 用途 | 版本 | 入口 |
|---|---|---:|---|
| [cloudhouse-attendance-push](cloudhouse-lark/cloudhouse-attendance-push/README.md) | 每周考勤解析、四类推送与汇总表导出 | 1.1.1 | [SKILL.md](cloudhouse-lark/cloudhouse-attendance-push/SKILL.md) |
| [cloudhouse-reimbursement-submit](cloudhouse-lark/cloudhouse-reimbursement-submit/README.md) | 发票提取、全表查重、报销提交与回读校验 | 1.0.0 | [SKILL.md](cloudhouse-lark/cloudhouse-reimbursement-submit/SKILL.md) |
| [cloudhouse-wiki-standards](cloudhouse-lark/cloudhouse-wiki-standards/README.md) | 飞书 Wiki 盘点、页面标准化、校验与回滚 | 2.1.0 | [SKILL.md](cloudhouse-lark/cloudhouse-wiki-standards/SKILL.md) |

## 维护者

CloudHouse 团队 — [GitHub Issues](https://github.com/cloudhouse-org/cloudhouse-skill/issues)

## 贡献

- 提问与缺陷反馈：使用 [GitHub Issues](https://github.com/cloudhouse-org/cloudhouse-skill/issues)，并附上复现步骤、脱敏输入和实际结果。
- 是否接受 PR：接受。较大的行为或口径变更请先创建 Issue 确认范围。
- 贡献要求：修改技能时同步更新 `SKILL.md`、权威参考文档和脚本；涉及统计口径、查重规则或页面标准的变更，先改对应参考文档。
- 自动化检查：Pull Request 会触发 [OCR review workflow](.github/workflows/ocr-review.yml)。
- 安全要求：示例和 Issue 中不得包含真实 token、密码、私钥、生产地址或未脱敏的业务数据。

## 许可证

[UNLICENSED](LICENSE) © CloudHouse 团队。本仓库未授予开源许可，详见许可证文件。
