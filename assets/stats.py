"""把自己部署的 github-readme-stats 生成的统计卡片存进仓库：stats.svg 和 top-langs.svg。

主页直接引用那个服务时，它冷启动太慢，GitHub 的图片代理会超时，图片显示不出来。
服务出错时保留原来的图片，并以失败退出。

用法：python3 assets/stats.py [用户名]
由 .github/workflows/contributions.yml 每天运行。
"""
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

SERVICE = "https://github-readme-stats.muyangplus.top/api"
TRIES, WAIT = 3, 10

THEME = {
    "title_color": "ffd479",
    "text_color": "c9d1d9",
    "bg_color": "0d1117",
    "hide_border": "true",
    "locale": "cn",
}
# 文件名、接口路径、参数、正常的卡片里必有的标记
CARDS = [
    ("stats.svg", "", {
        "custom_title": "账号数据（含私有仓库）",
        "hide": "contribs",
        "show_icons": "true",
        "include_all_commits": "true",
        "line_height": "24",
        "icon_color": "ffd479",
        "ring_color": "73e0a9",
    }, 'data-testid="commits"'),
    ("top-langs.svg", "/top-langs/", {
        "custom_title": "代码量最多的语言（含私有仓库）",
        "hide": "html",
        "layout": "compact",
        "langs_count": "8",
    }, 'data-testid="lang-name"'),
]


def fetch(url, mark):
    for attempt in range(1, TRIES + 1):
        try:
            with urlopen(Request(url, headers={"User-Agent": "profile-readme"}), timeout=60) as response:
                svg = response.read().decode("utf-8")
            ElementTree.fromstring(svg.strip())
            # 服务出错时也返回 200 和一张写着错误的图片
            if mark not in svg:
                raise ValueError("返回的不是统计卡片")
            return "\n".join(line.rstrip() for line in svg.strip().splitlines()) + "\n"
        except (OSError, ValueError, ElementTree.ParseError) as error:
            print(f"第 {attempt} 次获取失败：{error}", file=sys.stderr)
            if attempt < TRIES:
                time.sleep(WAIT)
    return None


def main():
    login = sys.argv[1] if len(sys.argv) > 1 else os.environ["GITHUB_REPOSITORY_OWNER"]
    failed = []
    for name, route, options, mark in CARDS:
        svg = fetch(f"{SERVICE}{route}?{urlencode({'username': login, **THEME, **options})}", mark)
        if svg:
            Path(__file__).with_name(name).write_text(svg, encoding="utf-8", newline="\n")
        else:
            failed.append(name)
    if failed:
        sys.exit(f"没有更新：{'、'.join(failed)}")


if __name__ == "__main__":
    main()
