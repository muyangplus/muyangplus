"""生成“关于我”的终端动画 terminal.svg：逐条敲命令，敲完停住。

用法：python3 assets/terminal.py
"""
from pathlib import Path

WIDTH, LEFT, TOP, LINE = 740, 30, 82, 33
CHAR = 12  # 命令里每个字符的宽度
TYPE, PAUSE = 0.07, 0.5  # 每个字符的秒数、每条命令之间的停顿

SESSION = [
    ("whoami", "沐阳先生"),
    ("cat focus.txt", "竞赛 / OI 工具链 · 评测与教学平台 · 网站后台框架 · 群运营 · 跨端小工具"),
    ("cat habit.txt", "同一件事做到第三遍，就想写个工具；写顺手了，再做成 AI agent 的插件"),
    ("ls repos/", "TypeScript / Python / C++ 为主，另有若干科研与全栈项目暂未开源"),
    ("./contact", "muyangplus@163.com（请备注事由）"),
]


def main():
    clock, y, body = 0.6, TOP, []
    start = LEFT + 2 * CHAR
    for i, (command, output) in enumerate(SESSION):
        width = len(command) * CHAR
        typing = len(command) * TYPE
        body.append(
            f'<g class="show" style="animation-delay:{clock - 0.3:.2f}s"><text class="mono" x="{LEFT}" y="{y}" fill="#73e0a9">$</text></g>'
            f'<clipPath id="c{i}"><rect class="type" x="{start}" y="{y - 22}" width="{width}" height="30" '
            f'style="animation-duration:{typing:.2f}s;animation-delay:{clock:.2f}s;'
            f'animation-timing-function:steps({len(command)})"/></clipPath>'
            f'<text class="mono" clip-path="url(#c{i})" x="{start}" y="{y}" textLength="{width}" fill="#ffd479">{command}</text>'
        )
        clock += typing + 0.2
        body.append(
            f'<text class="show" style="animation-delay:{clock:.2f}s" x="{LEFT}" y="{y + LINE}" fill="#e6edf3">{output}</text>'
        )
        clock += PAUSE
        y += 2 * LINE + 8
    body.append(
        f'<g class="show" style="animation-delay:{clock:.2f}s"><text class="mono" x="{LEFT}" y="{y}" fill="#73e0a9">$</text>'
        f'<rect class="cursor" x="{start}" y="{y - 17}" width="11" height="21" fill="#ffd479"/></g>'
    )

    height = y + 28
    dots = "".join(
        f'<circle cx="{LEFT + 4 + i * 22}" cy="25" r="6" fill="{color}"/>'
        for i, color in enumerate(("#ff8a65", "#ffd479", "#73e0a9"))
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="关于我">
<style>
text{{font:20px -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}
.mono{{font-family:ui-monospace,Consolas,Menlo,"DejaVu Sans Mono",monospace}}
.show{{animation:show .01s both}}
.type{{transform-box:fill-box;transform-origin:left;animation:type 1s both}}
.cursor{{animation:cursor 1.1s step-end infinite}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes type{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes cursor{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.show,.type,.cursor{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="12" fill="#0d1117" stroke="#2b3440"/>
{dots}
{"".join(body)}
</svg>
"""
    Path(__file__).with_name("terminal.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
