#!/usr/bin/env python3
"""API 直取考勤统计（默认数据源）：roster(open_id) → employee_no → 查询统计数据 → summary.json（与 parse_attendance.py 同构）。"""
import argparse
import json
import subprocess
import sys
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

WEEKDAY = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
STATS_PATH = "/open-apis/attendance/v1/user_stats_datas/query"


def cli(args):
    out = subprocess.run(["lark-cli", *args], capture_output=True, text=True)
    try:
        d = json.loads(out.stdout)
    except Exception:
        d = {}
    if out.returncode != 0 or not d.get("ok"):
        raise RuntimeError((out.stderr or out.stdout or "lark-cli failed")[:400])
    return d


def get_employee_no(open_id):
    d = cli(["api", "GET", f"/open-apis/contact/v3/users/{open_id}", "--as", "bot",
             "--params", json.dumps({"user_id_type": "open_id"})])
    no = ((d.get("data") or {}).get("user") or {}).get("employee_no")
    if not no:
        raise RuntimeError(f"通讯录缺少工号: {open_id}")
    return str(no).strip()


def q1(dec):
    return str(dec.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roster", required=True, help="JSON 列表 [{name, open_id}]")
    ap.add_argument("--start", required=True, help="周一起 YYYY-MM-DD")
    ap.add_argument("--end", required=True, help="周日止 YYYY-MM-DD")
    ap.add_argument("--operator-open-id", default="ou_1b1f6a8dec563b0a2ef98cacb1265695",
                    help="操作者 open_id（取其工号作为 user_id，须与 employee_type 同型）")
    ap.add_argument("--exclude", action="append", default=[], help="排除的姓名（如离职成员），可重复")
    ap.add_argument("--out", default="summary.json")
    a = ap.parse_args()

    start, end = date.fromisoformat(a.start), date.fromisoformat(a.end)
    days = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    assert 1 <= len(days) <= 31, "统计窗口须在 1~31 天"

    roster = [p for p in json.load(open(a.roster)) if p["name"] not in set(a.exclude)]
    assert roster, "roster 为空"
    no_by_name, name_by_no = {}, {}
    for p in roster:
        no = get_employee_no(p["open_id"])
        no_by_name[p["name"]] = no
        name_by_no[no] = p["name"]
    operator_no = get_employee_no(a.operator_open_id)

    body = {"locale": "zh", "stats_type": "daily",
            "start_date": int(start.strftime("%Y%m%d")), "end_date": int(end.strftime("%Y%m%d")),
            "user_ids": list(no_by_name.values()), "user_id": operator_no}
    d = cli(["api", "POST", STATS_PATH, "--as", "bot",
             "--params", json.dumps({"employee_type": "employee_no"}),
             "--data", json.dumps(body, ensure_ascii=False)])
    data = d.get("data") or {}
    invalid = data.get("invalid_user_list") or []
    if invalid:
        print(f"ERROR invalid_user_list={invalid}；请核对这些工号", file=sys.stderr)
        sys.exit(1)

    daily = {name: {} for name in no_by_name}   # name -> {date: Decimal hours}
    group_of = {}
    for ud in data.get("user_datas") or []:
        cells = {c.get("title"): c for c in (ud.get("datas") or [])}
        no = str((cells.get("工号") or {}).get("value") or "").strip()
        name = name_by_no.get(no)
        if not name:
            continue
        day = str((cells.get("日期") or {}).get("value") or "").strip()
        try:
            hours = Decimal(str((cells.get("实际出勤时长(小时)") or {}).get("value") or "0").strip() or "0")
        except Exception:
            hours = Decimal("0")
        daily[name][day] = hours
        g = (cells.get("考勤组名称") or {}).get("value")
        if g and name not in group_of:
            group_of[name] = g

    people, missing = [], []
    for i, p in enumerate(roster):
        name = p["name"]
        entries, total_minutes = [], Decimal("0")
        missing_days = 0
        for day in days:
            key = int(day.strftime("%Y%m%d"))
            h = daily.get(name, {}).get(str(key))
            if h is None:
                missing_days += 1
                h = Decimal("0")
            total_minutes += h * 60
            entries.append({"date": day.strftime("%m-%d"), "weekday": WEEKDAY[day.weekday()],
                            "minutes": int((h * 60).quantize(Decimal("1"))),
                            "hours_display": q1(h), "bonus_minutes": 0, "bonus_display": "0.0"})
        if missing_days:
            missing.append((name, missing_days))
        total = total_minutes / 60
        people.append({"row": i + 3, "name": name, "group": group_of.get(name, ""),
                       "daily": entries,
                       "window_raw_minutes": int(total_minutes.quantize(Decimal("1"))),
                       "window_bonus_minutes": 0, "window_bonus": "0.0",
                       "window_total_minutes": int(total_minutes.quantize(Decimal("1"))),
                       "window_total": q1(total),
                       "zero_in_window": total == 0,
                       "full_total": float(q1(total))})

    result = {"source": "attendance_stats_api",
              "window": {"start": a.start, "end": a.end},
              "people": people, "audit_odd_punches": [], "validation": []}
    json.dump(result, open(a.out, "w"), ensure_ascii=False, indent=1)
    zero = [p["name"] for p in people if p["zero_in_window"]]
    totals = [float(p["window_total"]) for p in people]
    print(f"OK {len(people)}人（API直取）; 总工时范围 {min(totals)}~{max(totals)}; 零工时={zero}")
    if missing:
        print(f"WARN 缺天记录（按0计）: {missing}", file=sys.stderr)


if __name__ == "__main__":
    main()