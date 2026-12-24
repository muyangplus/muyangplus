"""生成主页选择题的配图：题面 quiz.svg 和四个选项的判题结果 quiz-*.svg。

用法：python3 assets/quiz.py
"""
from collections import Counter
from pathlib import Path

SIZE, CELL, STEP = 11, 10, 0.32  # 棋盘边长、格子像素、每代秒数
BOARD = SIZE * CELL

SHAPES = {
    "a": ("方块", {(4, 4), (5, 4), (4, 5), (5, 5)}, "纹丝不动，躺平一辈子"),
    "b": ("闪光灯", {(4, 5), (5, 5), (6, 5)}, "原地转圈，看着很忙"),
    "c": ("滑翔机", {(5, 4), (6, 5), (4, 6), (5, 6), (6, 6)}, "每 4 代往斜下方走一格"),
    "d": ("信标", {(3, 3), (4, 3), (3, 4), (6, 5), (5, 6), (6, 6)}, "只会眨眼，不会挪窝"),
}
ANSWER = "c"

STYLE = """text{font-family:-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}"""
GRID = (
    f'<defs><pattern id="grid" width="{CELL}" height="{CELL}" patternUnits="userSpaceOnUse">'
    f'<rect width="{CELL - 1}" height="{CELL - 1}" fill="#1b222c"/></pattern></defs>'
)


def evolve(cells):
    # 棋盘上下左右相连，走出边界会从对面回来
    around = Counter(
        ((x + dx) % SIZE, (y + dy) % SIZE)
        for x, y in cells
        for dx in (-1, 0, 1)
        for dy in (-1, 0, 1)
        if dx or dy
    )
    return {c for c, n in around.items() if n == 3 or (n == 2 and c in cells)}


def cycle(cells):
    frames = [cells]
    while (cells := evolve(cells)) != frames[0]:
        frames.append(cells)
    return frames


def path(cells):
    size = CELL - 1
    return "".join(f"M{x * CELL} {y * CELL}h{size}v{size}h-{size}z" for x, y in sorted(cells))


def frame(width, height, label, style, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">
<style>
{STYLE}{style}
</style>
{GRID}
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12" fill="#0d1117" stroke="#2b3440"/>
{body}
</svg>
"""


def question():
    column = 205
    body = "".join(
        f'<g transform="translate({10 + i * column + (column - BOARD) // 2} 24)">'
        f'<rect width="{BOARD}" height="{BOARD}" fill="url(#grid)"/><path fill="#ffd479" d="{path(cells)}"/>'
        f'<text x="{BOARD / 2}" y="{BOARD + 32}" font-size="20" font-weight="600" fill="#e6edf3" text-anchor="middle">{key.upper()}</text></g>'
        for i, (key, (_, cells, _)) in enumerate(SHAPES.items())
    )
    return frame(840, BOARD + 76, "四个生命游戏图案", "", body)


def verdict(key):
    name, cells, comment = SHAPES[key]
    result, color = ("Accepted", "#73e0a9") if key == ANSWER else ("Wrong Answer", "#ff8a65")
    frames = cycle(cells)
    count = len(frames)
    style = f".f{{opacity:0;animation:f {count * STEP:.2f}s step-end infinite}}@keyframes f{{0%{{opacity:1}}{100 / count:.4f}%{{opacity:0}}}}"
    style += "@media (prefers-reduced-motion:reduce){.f{animation:none}.f0{opacity:1}}"
    if count == 1:
        style = ""
    boards = "".join(
        f'<path class="f f{i}" style="animation-delay:{i * STEP:.2f}s" d="{path(c)}"/>'
        for i, c in enumerate(frames)
    )
    body = (
        f'<g transform="translate(24 20)"><rect width="{BOARD}" height="{BOARD}" fill="url(#grid)"/><g fill="{color}">{boards}</g></g>'
        f'<text x="160" y="58" font-size="22" font-weight="700" fill="{color}">{result}</text>'
        f'<text x="160" y="88" font-size="16" fill="#e6edf3">{key.upper()}. {name}</text>'
        f'<text x="160" y="114" font-size="14" fill="#9aa4af">{comment}</text>'
    )
    return frame(410, BOARD + 40, f"{result}：{name}，{comment}", style, body)


def main():
    here = Path(__file__)
    here.with_name("quiz.svg").write_text(question(), encoding="utf-8")
    for key in SHAPES:
        here.with_name(f"quiz-{key}.svg").write_text(verdict(key), encoding="utf-8")


if __name__ == "__main__":
    main()
