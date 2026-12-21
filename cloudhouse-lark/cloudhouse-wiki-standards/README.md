# cloudhouse-wiki-standards _(cloudhouse-wiki-standards)_

盘点并统一飞书 Wiki 的首页、索引页、内容页与记录页，完成校验和回滚。

**项目状态：** 维护中，当前版本 2.2.0。

**文档：** [技能说明](SKILL.md) · [页面标准](references/page-standards.md) · [操作流程](references/operations.md)

## 安装

前置依赖：`python3`、`lark-cli`，以及目标知识空间的飞书用户权限。

```sh
git clone https://github.com/cloudhouse-org/cloudhouse-skill.git
cd cloudhouse-skill
```

## 使用

全程使用 `--as user`。先盘点真实节点树并分类，再冻结写入白名单；有实质内容的页面禁止整页覆盖，只允许精准编辑。每页写入前记录基线、revision 和历史锚点，写入后回读校验，失败按锚点回滚。

```sh
export SKILL_DIR="$PWD/cloudhouse-lark/cloudhouse-wiki-standards"
python3 "$SKILL_DIR/scripts/audit.py" --help
python3 "$SKILL_DIR/scripts/audit.py" --node-token "$WIKI_URL" --check-index --out .local/wiki-audit/page.tsv
```

`WIKI_URL` 填指定页面的链接。默认只读该页，明确需要下级目录时加 `--include-children`。只读巡检不修改知识库。

完整盘点、预检、写入和验证命令见 [SKILL.md](SKILL.md) 与 [references/operations.md](references/operations.md)。

## 维护者

CloudHouse 团队 — [GitHub Issues](https://github.com/cloudhouse-org/cloudhouse-skill/issues)

## 贡献

请在 [Issue](https://github.com/cloudhouse-org/cloudhouse-skill/issues) 中说明问题复现步骤和脱敏输入。修改页面结构或写入规则时，先更新权威参考文档，再同步模板、脚本和 `SKILL.md`。

## 许可证

[UNLICENSED](../../LICENSE) © CloudHouse 团队
