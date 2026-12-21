# cloudhouse-reimbursement-submit _(cloudhouse-reimbursement-submit)_

对单个发票文件、ZIP 或目录全表查重，可只输出结果或经确认后提交飞书并回读。

**项目状态：** 维护中，当前版本 1.1.0。

**文档：** [技能说明](SKILL.md) · [查重台账](references/dedup-playbook.md) · [更正与替换](references/corrections.md)

## 安装

前置依赖：`python3`、`lark-cli`、`pdftotext`，在线查重需有目标 Base 读取权限，提交时还需写入权限。

```sh
git clone https://github.com/cloudhouse-org/cloudhouse-skill.git
cd cloudhouse-skill
```

`pdftotext` 通常由 Poppler 提供；本仓库不提供系统依赖安装脚本。

## 使用

全程使用 `--as user`，以票面信息为准。先扫描本地发票并构建全表已提交台账，再跳过重复发票、串行提交未提交记录，最后回读字段与附件。

```sh
export SKILL_DIR="$PWD/cloudhouse-lark/cloudhouse-reimbursement-submit"
python3 "$SKILL_DIR/scripts/extract_invoices.py" --help
```

完整提交流程、字段规则和失败处理见 [SKILL.md](SKILL.md)。查重与跨轮复用规则见 [references/dedup-playbook.md](references/dedup-playbook.md)。

## 维护者

CloudHouse 团队 — [GitHub Issues](https://github.com/cloudhouse-org/cloudhouse-skill/issues)

## 贡献

请在 [Issue](https://github.com/cloudhouse-org/cloudhouse-skill/issues) 中说明问题复现步骤和脱敏输入。修改字段或查重规则时，同步更新 `SKILL.md`、参考文档和脚本。

## 许可证

[UNLICENSED](../../LICENSE) © CloudHouse 团队
