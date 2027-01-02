"""统计账号数据和常用语言，生成 stats.svg 和 top-langs.svg，私有仓库也算在内。

用法：STATS_TOKENS=... python3 assets/stats.py [用户名]
由 .github/workflows/contributions.yml 每天运行。

STATS_TOKENS 每行一个只读令牌。细粒度令牌只能读一个账号或组织，私有仓库分在几处就要几个，
各令牌能读的私有仓库不能重复。任何一步出错都不改动原来的图片，并以失败退出。
"""
import json
import math
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"
TRIES, WAIT = 3, 10
HIDDEN_LANGUAGES = {"HTML"}
LANGUAGE_COUNT = 8

QUERY = """query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositoriesContributedTo(contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER) {
      pageInfo { hasNextPage }
      nodes {
        nameWithOwner
        isFork
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
  }
}"""

ICONS = {
    "star": "M8 .25a.75.75 0 01.673.418l1.882 3.815 4.21.612a.75.75 0 01.416 1.279l-3.046 2.97.719 4.192a.75.75 0 01-1.088.791L8 12.347l-3.766 1.98a.75.75 0 01-1.088-.79l.72-4.194L.818 6.374a.75.75 0 01.416-1.28l4.21-.611L7.327.668A.75.75 0 018 .25zm0 2.445L6.615 5.5a.75.75 0 01-.564.41l-3.097.45 2.24 2.184a.75.75 0 01.216.664l-.528 3.084 2.769-1.456a.75.75 0 01.698 0l2.77 1.456-.53-3.084a.75.75 0 01.216-.664l2.24-2.183-3.096-.45a.75.75 0 01-.564-.41L8 2.694v.001z",
    "commit": "M1.643 3.143L.427 1.927A.25.25 0 000 2.104V5.75c0 .138.112.25.25.25h3.646a.25.25 0 00.177-.427L2.715 4.215a6.5 6.5 0 11-1.18 4.458.75.75 0 10-1.493.154 8.001 8.001 0 101.6-5.684zM7.75 4a.75.75 0 01.75.75v2.992l2.028.812a.75.75 0 01-.557 1.392l-2.5-1A.75.75 0 017 8.25v-3.5A.75.75 0 017.75 4z",
    "pr": "M7.177 3.073L9.573.677A.25.25 0 0110 .854v4.792a.25.25 0 01-.427.177L7.177 3.427a.25.25 0 010-.354zM3.75 2.5a.75.75 0 100 1.5.75.75 0 000-1.5zm-2.25.75a2.25 2.25 0 113 2.122v5.256a2.251 2.251 0 11-1.5 0V5.372A2.25 2.25 0 011.5 3.25zM11 2.5h-1V4h1a1 1 0 011 1v5.628a2.251 2.251 0 101.5 0V5A2.5 2.5 0 0011 2.5zm1 10.25a.75.75 0 111.5 0 .75.75 0 01-1.5 0zM3.75 12a.75.75 0 100 1.5.75.75 0 000-1.5z",
    "issue": "M8 1.5a6.5 6.5 0 100 13 6.5 6.5 0 000-13zM0 8a8 8 0 1116 0A8 8 0 010 8zm9 3a1 1 0 11-2 0 1 1 0 012 0zm-.25-6.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5z",
}
FONT = "'Segoe UI',Ubuntu,Sans-Serif"


def call(token, path, body=None):
    """请求 GitHub 接口。错误信息里不带令牌。"""
    for attempt in range(1, TRIES + 1):
        try:
            request = Request(
                API + path,
                data=json.dumps(body).encode() if body else None,
                headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-readme"},
            )
            with urlopen(request, timeout=30) as response:
                result = json.load(response)
            if result.get("errors"):
                raise ValueError(result["errors"])
            if result.get("incomplete_results"):
                raise ValueError("搜索结果不完整")
            return result
        except (OSError, ValueError) as error:
            print(f"第 {attempt} 次请求 {path.split('?')[0]} 失败：{error}", file=sys.stderr)
            if attempt < TRIES:
                time.sleep(WAIT)
    sys.exit("没有取到数据，保留原来的图片")


def count(token, kind, query):
    return call(token, f"/search/{kind}?{urlencode({'q': query, 'per_page': 1})}")["total_count"]


def collect(login, tokens):
    total = {
        "commits": count(tokens[0], "commits", f"author:{login} is:public"),
        "prs": count(tokens[0], "issues", f"author:{login} is:pr is:public"),
        "issues": count(tokens[0], "issues", f"author:{login} is:issue is:public"),
    }
    repos, contributed = {}, 0
    for i, token in enumerate(tokens, 1):
        private = count(token, "commits", f"author:{login} is:private")
        if not private:
            sys.exit(f"第 {i} 个令牌读不到私有仓库的提交，请检查它的权限和有效期")
        total["commits"] += private
        total["prs"] += count(token, "issues", f"author:{login} is:pr is:private")
        total["issues"] += count(token, "issues", f"author:{login} is:issue is:private")
        user = call(token, "/graphql", {"query": QUERY, "variables": {"login": login}})["data"]["user"]
        if user["repositories"]["pageInfo"]["hasNextPage"]:
            sys.exit("仓库超过 100 个，需要先给脚本加上翻页")
        repos.update((repo["nameWithOwner"], repo) for repo in user["repositories"]["nodes"])
        contributed = max(contributed, user["repositoriesContributedTo"]["totalCount"])
        total["followers"] = user["followers"]["totalCount"]
    total["stars"] = sum(repo["stargazerCount"] for repo in repos.values())
    total["repos"] = len(repos)
    total["contributed"] = contributed
    return total, languages(repos.values())


def languages(repos):
    """返回占比最高的几种语言：(名称, 颜色, 百分比)。"""
    sizes, colors = {}, {}
    for repo in repos:
        if repo["isFork"]:
            continue
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in HIDDEN_LANGUAGES:
                sizes[name] = sizes.get(name, 0) + edge["size"]
                colors[name] = edge["node"]["color"] or "#858585"
    top = sorted(sizes.items(), key=lambda item: -item[1])[:LANGUAGE_COUNT]
    whole = sum(size for _, size in top)
    return [(name, colors[name], size / whole * 100) for name, size in top]


def rank(total):
    """沿用 github-readme-stats 旧版的等级算法，返回等级和百分位，百分位越小越好。"""
    score = (
        total["commits"] * 1.65
        + total["contributed"] * 1.65
        + total["issues"]
        + total["stars"] * 0.75
        + total["prs"] * 0.5
        + total["followers"] * 0.45
        + total["repos"]
    ) / 100
    percentile = 50 * (1 + math.erf((5.35 - score) / (231 * math.sqrt(2))))
    for limit, level in ((1, "S+"), (25, "S"), (45, "A++"), (60, "A+")):
        if percentile < limit:
            return level, percentile
    return "B+", percentile


def short(number):
    return str(number) if number < 1000 else f"{number / 1000:.1f}".removesuffix(".0") + "k"


def frame(width, height, title, label, style, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{label}">
<style>
.header{{font:600 18px {FONT};fill:#ffd479}}
@supports(-moz-appearance:auto){{.header{{font-size:15.5px}}}}
{style}
</style>
<rect x=".5" y=".5" width="{width - 1}" height="99%" rx="4.5" fill="#0d1117"/>
<text class="header" x="25" y="35">{title}</text>
{body}
</svg>
"""


def stats_card(total):
    level, percentile = rank(total)
    around = 2 * math.pi * 40
    rows = [
        ("star", "获标星数（star）", str(total["stars"])),
        ("commit", "累计提交数（commit）", short(total["commits"])),
        ("pr", "拉取请求数（PR）", short(total["prs"])),
        ("issue", "指出问题数（issue）", short(total["issues"])),
    ]
    body = (
        '<circle class="rim" cx="390" cy="95.5" r="40"/>'
        '<circle class="ring" cx="390" cy="95.5" r="40" transform="rotate(-90 390 95.5)"/>'
        f'<text class="rank" x="390" y="95.5" dominant-baseline="central" text-anchor="middle">{level}</text>'
    )
    for i, (icon, name, value) in enumerate(rows):
        body += (
            f'\n<g class="row" style="animation-delay:{450 + i * 150}ms" transform="translate(25 {55 + i * 24})">'
            f'<path fill="#ffd479" fill-rule="evenodd" d="{ICONS[icon]}"/>'
            f'<text class="stat" x="25" y="12.5">{name}:</text><text class="stat" x="269" y="12.5">{value}</text></g>'
        )
    style = f""".stat{{font:700 14px 'Segoe UI',Ubuntu,"Helvetica Neue",Sans-Serif;fill:#c9d1d9}}
@supports(-moz-appearance:auto){{.stat{{font-size:12px}}}}
.rank{{font:800 24px {FONT};fill:#c9d1d9}}
.rim,.ring{{stroke:#73e0a9;stroke-width:6;opacity:.2}}
.ring{{stroke-dasharray:{around:.2f};stroke-dashoffset:{around * percentile / 100:.2f};stroke-linecap:round;opacity:.8;animation:ring 1s ease-in-out}}
.row{{animation:fade .3s ease-in-out backwards}}
@keyframes ring{{from{{stroke-dashoffset:{around:.2f}}}}}
@keyframes fade{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.ring,.row{{animation:none}}}}"""
    label = "账号数据（含私有仓库）：" + "，".join(f"{name} {value}" for _, name, value in rows) + f"，等级 {level}"
    return frame(495, 165, "账号数据（含私有仓库）", label, style, body)


def languages_card(top):
    bars, names, left = "", "", 0
    for i, (name, color, percent) in enumerate(top):
        width = percent * 3
        # 太窄的色块加宽一点，不然看不见
        bars += f'<rect x="{left:.2f}" width="{width if width >= 10 else width + 10:.2f}" height="8" fill="{color}"/>'
        left += width
        column, row = divmod(i, (len(top) + 1) // 2)
        names += (
            f'\n<g transform="translate({25 + column * 150} {80 + row * 25})"><circle cx="5" cy="6" r="5" fill="{color}"/>'
            f'<text class="name" x="15" y="10">{name} {percent:.2f}%</text></g>'
        )
    body = (
        '<clipPath id="bar"><rect width="300" height="8" rx="5"/></clipPath>'
        f'<g transform="translate(25 55)"><g clip-path="url(#bar)">{bars}</g></g>{names}'
    )
    title = "代码量最多的语言（含私有仓库）"
    label = f"{title}：" + "，".join(f"{name} {percent:.2f}%" for name, _, percent in top)
    return frame(350, 190, title, label, f".name{{font:400 11px {FONT};fill:#c9d1d9}}", body)


def main():
    login = sys.argv[1] if len(sys.argv) > 1 else os.environ["GITHUB_REPOSITORY_OWNER"]
    tokens = os.environ.get("STATS_TOKENS", "").split()
    if not tokens:
        sys.exit("没有设置 STATS_TOKENS，保留原来的图片")
    total, top = collect(login, tokens)
    cards = {"stats.svg": stats_card(total), "top-langs.svg": languages_card(top)}
    for name, svg in cards.items():
        Path(__file__).with_name(name).write_text(svg, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
