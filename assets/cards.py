"""生成主页的项目卡片 card-*.svg，图标用和横幅一样的细胞格子拼成。

用法：python3 assets/cards.py
"""
from pathlib import Path

WIDTH, HEIGHT, CELL = 410, 116, 6

# 图标里 # 是亮格，+ 是暗格，o 是会闪的格子
CARDS = [
    ("dawn-tick", "晓刻 DawnTick", "替你记着下节课在哪", "课表与日程提醒 · Windows / Android / Web", "#ff8a65", """
...#####...
..#.....#..
.#...o...#.
#....o....#
#....o....#
#....ooo..#
#.........#
#.........#
.#.......#.
..#.....#..
...#####..."""),
    ("algohone", "算砚 AlgoHone", "出题人的磨刀石", "和 AI agent 一起出题、验题、组卷、发布", "#ffb26b", """
###########
#..#...#..#
#.###.ooo.#
#..#...#..#
###########
#..#...#..#
#.###..#..#
#..#..ooo.#
#.###..#..#
#..#..###.#
###########"""),
    ("algogauge", "算衡 AlgoGauge", "考生只管写题，代码自己交卷", "编程考试与竞赛模拟的同步评测", "#ffd479", """
#++##++##..
#++##++##..
###++##++..
###++##++..
#++##++##..
#++##++##..
#..........
#..........
#..........
#..........
#.........."""),
    ("algotrace", "算迹 AlgoTrace", "看清每一分是怎么拿到的", "信息学竞赛的全流程跟踪教学平台", "#e9d77e", """
........ooo
........ooo
......##ooo
......#....
......#....
...####....
...#.......
...#.......
####.......
...........
+++++++++++"""),
    ("inkcraft", "墨迹工坊 InkCraft", "让写字机写出你的字", "Word / PDF 变手写笔迹，自带仿真机", "#d3d982", """
........##.
.......####
......####.
.....####..
....####...
...####....
..####.....
.+###......
.++#.......
...........
ooooooo...."""),
    ("qq-group-ops", "QQ Group Ops", "群管理员的替身", "入群审批、内容审核、活动报名", "#a3dd95", """
.....o.....
.....#.....
.#########.
.#.......#.
##.oo.oo.##
##.oo.oo.##
.#.......#.
.#..###..#.
.#########.
...#...#...
..###.###.."""),
    ("eavekit", "屋檐 EaveKit", "功能写一次，多个站点共用", "用插件搭建网站后台的轻量框架", "#8bdf9f", """
.....#.....
.....#.....
....###....
...#####...
#.#######.#
###########
.#########.
...........
+++.+++.ooo
+++.+++.ooo
+++.+++.ooo"""),
    ("slurm-train-skill", "SLURM Train Skill", "炼丹炉旁的值班员", "提交、监控、回收集群上的训练作业", "#73e0a9", """
..#.#.#.#..
.#########.
##.......##
.#.#####.#.
##.#ooo#.##
.#.#ooo#.#.
##.#ooo#.##
.#.#####.#.
##.......##
.#########.
..#.#.#.#.."""),
]


def cells(icon, mark):
    size = CELL - 1
    return "".join(
        f"M{x * CELL} {y * CELL}h{size}v{size}h-{size}z"
        for y, row in enumerate(icon.split())
        for x, char in enumerate(row)
        if char == mark
    )


def card(name, tagline, detail, color, icon):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{name}：{tagline}">
<style>
text{{font-family:-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}
.blink{{animation:blink 2.4s step-end infinite}}
@keyframes blink{{0%{{opacity:1}}75%{{opacity:.25}}}}
@media (prefers-reduced-motion:reduce){{.blink{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" fill="#0d1117" stroke="#2b3440"/>
<g transform="translate(24 25)" fill="{color}"><path d="{cells(icon, '#')}"/><path opacity=".35" d="{cells(icon, '+')}"/><path class="blink" d="{cells(icon, 'o')}"/></g>
<text x="112" y="42" font-size="18" font-weight="600" fill="{color}">{name}</text>
<text x="112" y="67" font-size="15" fill="#e6edf3">{tagline}</text>
<text x="112" y="91" font-size="13" fill="#9aa4af">{detail}</text>
</svg>
"""


def main():
    for repo, *rest in CARDS:
        Path(__file__).with_name(f"card-{repo}.svg").write_text(card(*rest), encoding="utf-8")


if __name__ == "__main__":
    main()
