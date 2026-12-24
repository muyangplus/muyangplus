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

COLS, ROWS, CELL = 60, 17, 14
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
        weeks { contributionDays { weekday contributionLevel } }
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
    return result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]


def render(weeks):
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
    # 有贡献的日子是活细胞
    alive = set().union(*(cells for level, cells in levels.items() if level != "NONE"))
    return animate(alive, COLS, ROWS, CELL, "最近一年的贡献图，按生命游戏的规则演化", opening)


def main():
    login = sys.argv[1] if len(sys.argv) > 1 else os.environ["GITHUB_REPOSITORY_OWNER"]
    svg = render(fetch(login))
    Path(__file__).with_name("contributions.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
