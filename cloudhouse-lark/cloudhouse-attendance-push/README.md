# cloudhouse-attendance-push _(cloudhouse-attendance-push)_

大云屋每周考勤推送：默认按最新规则和考勤统计 API 生成成员、组长、管理群和群公告推送。

**项目状态：** 维护中，当前版本 1.5.0。

**文档：** [技能说明](SKILL.md) · [考勤口径与文案标准](references/standards.md)

## 安装

前置依赖：`python3`、Python `openpyxl`、`lark-cli`，以及可用的飞书用户或机器人身份。

```sh
git clone https://github.com/cloudhouse-org/cloudhouse-skill.git
cd cloudhouse-skill
python3 -m pip install openpyxl
```

## 使用

每次执行必须重新读取最新考勤规则（由模型实时理解规则，不在脚本中写死），考勤负责人通过飞书考勤组 API 读取子负责人（`sub_group_leader_ids`），默认从统计 API 获取上周工时，仅在接口异常时回退到当次提供的最新一周 xlsx。只汇总时直接导出，不发送任何消息。推送时四类样板（成员版、组长版、管理群总览、群公告文本）一次性发给请求者，一次批准后统一推送全部四类，全部核验后导出三列 xlsx。

```sh
export SKILL_DIR="$PWD/cloudhouse-lark/cloudhouse-attendance-push"
python3 "$SKILL_DIR/scripts/parse_attendance.py" --help
```

实际解析、发送和导出命令见 [SKILL.md](SKILL.md)。统计口径与文案以 [references/standards.md](references/standards.md) 为准。

## 维护者

CloudHouse 团队 — [GitHub Issues](https://github.com/cloudhouse-org/cloudhouse-skill/issues)

## 贡献

请在 [Issue](https://github.com/cloudhouse-org/cloudhouse-skill/issues) 中说明问题复现步骤和脱敏输入。修改口径时先更新 [references/standards.md](references/standards.md)，再同步脚本、`SKILL.md` 和版本号。

## 许可证

[UNLICENSED](../../LICENSE) © CloudHouse 团队
