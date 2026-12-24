"""用最近一年的 GitHub 贡献图当初始局面，生成 contributions.svg。

用法：GITHUB_TOKEN=... python3 assets/contributions.py [用户名]
由 .github/workflows/contributions.yml 每天运行。
"""
import json
import os
import sys
from pathlib import Path
from urllib.request import Request, urlopen

from life import animate, path

COLS, ROWS, CELL, HEADER = 60, 17, 14, 44
OPACITY = {
    "NONE": 0.08,
    "FIRST_QUARTILE": 0.45,
    "SECOND_QUARTILE": 0.65,
    "THIRD_QUARTILE": 0.85,
    "FOURTH_QUARTILE": 1,
}
QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionLevel } }
      }
    }
  }
}"""


def fetch(login):
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        sys.exit(f"查询贡献数据失败：{result['errors']}")
    return result["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def text(x, y, content, size=21, fill="#e6edf3", anchor="start"):
    return (
        f'<text x="{x}" y="{y}" fill="{fill}" text-anchor="{anchor}" '
        f"style=\"font:{size}px -apple-system,'Segoe UI','PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif\">"
        f"{content}</text>"
    )


def months(weeks, left, top):
    """月份标在当月 1 日所在的那一周上方。"""
    return "".join(
        text((left + x) * CELL, top * CELL - 9, f"{int(day['date'][5:7])}月", 17, "#9aa4af")
        for x, week in enumerate(weeks)
        for day in week["contributionDays"]
        if day["date"].endswith("-01")
    )


def legend():
    right = (COLS - 2) * CELL
    boxes = "".join(
        f'<path opacity="{opacity}" d="M{right - 100 + i * 15} -14h12v12h-12z"/>'
        for i, opacity in enumerate(OPACITY.values())
    )
    return (
        text(right - 106, -1, "少", 17, "#9aa4af", "end")
        + boxes
        + text(right, -1, "多", 17, "#9aa4af", "end")
    )


def render(calendar):
    weeks = calendar["weeks"]
    left, top = (COLS - len(weeks)) // 2, (ROWS - 7) // 2
    levels = {level: set() for level in OPACITY}
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            levels[day["contributionLevel"]].add((left + x, top + day["weekday"]))
    opening = "".join(
        f'<path opacity="{OPACITY[level]}" d="{path(cells, CELL)}"/>'
        for level, cells in levels.items()
        if cells
    )
    opening += months(weeks, left, top) + legend()

    def caption(i):
        if i == 0:
            return text(CELL * 2, 0, f"我的贡献图：最近一年共 {calendar['totalContributions']:,} 次贡献")
        return text(CELL * 2, 0, "生命游戏：有贡献的日子变成活细胞，开始演化") + text(
            (COLS - 2) * CELL, 0, f"第 {i} 代", fill="#ffd479", anchor="end"
        )

    # 有贡献的日子是活细胞
    alive = set().union(*(cells for level, cells in levels.items() if level != "NONE"))
    return animate(
        alive, COLS, ROWS, CELL, "最近一年的贡献图，按生命游戏的规则演化", opening, HEADER, caption
    )


def main():
    login = sys.argv[1] if len(sys.argv) > 1 else os.environ["GITHUB_REPOSITORY_OWNER"]
    svg = render(fetch(login))
    Path(__file__).with_name("contributions.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
