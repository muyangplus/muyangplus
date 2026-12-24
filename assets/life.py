"""生成主页横幅 life.svg：名字按康威生命游戏的规则散开，再倒放拼回来。

用法：python3 assets/life.py
"""
from collections import Counter
from pathlib import Path

TEXT = "MUYANGPLUS"
COLS, ROWS, CELL = 84, 23, 10
GENERATIONS, STEP, HOLD = 36, 0.14, 3.0  # 演化代数、每代秒数、名字停留秒数

FONT = {
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "G": "01110 10001 10000 10111 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "S": "01111 10000 10000 01110 00001 00001 11110",
}


def seed():
    left = (COLS - len(TEXT) * 7 + 2) // 2
    top = (ROWS - 7) // 2
    return {
        (left + i * 7 + x, top + y)
        for i, char in enumerate(TEXT)
        for y, row in enumerate(FONT[char].split())
        for x, bit in enumerate(row)
        if bit == "1"
    }


def evolve(cells):
    around = Counter(
        (x + dx, y + dy)
        for x, y in cells
        for dx in (-1, 0, 1)
        for dy in (-1, 0, 1)
        if dx or dy
    )
    return {
        c
        for c, n in around.items()
        if (n == 3 or (n == 2 and c in cells)) and 0 <= c[0] < COLS and 0 <= c[1] < ROWS
    }


def path(cells):
    size = CELL - 2
    return "".join(
        f"M{x * CELL + 1} {y * CELL + 1}h{size}v{size}h-{size}z" for x, y in sorted(cells)
    )


def main():
    frames = [seed()]
    for _ in range(GENERATIONS):
        frames.append(evolve(frames[-1]))

    # 正放一遍再倒放一遍，首尾都是名字，循环时看不出接缝
    total = HOLD + STEP * (2 * GENERATIONS - 1)
    pct = lambda t: f"{t / total * 100:.3f}%"
    rules, paths = [], []
    for i, cells in enumerate(frames):
        if i == 0:
            spans = [(0, HOLD)]
        elif i == GENERATIONS:
            start = HOLD + STEP * (i - 1)
            spans = [(start, start + STEP)]
        else:
            start = HOLD + STEP * (i - 1)
            back = HOLD + STEP * (2 * GENERATIONS - 1 - i)
            spans = [(start, start + STEP), (back, back + STEP)]
        stops = {0: 0}
        for a, b in spans:
            stops[a] = 1
            stops[b] = 0
        keys = "".join(f"{pct(t)}{{opacity:{v}}}" for t, v in sorted(stops.items()))
        rules.append(f"@keyframes f{i}{{{keys}}}#f{i}{{animation-name:f{i}}}")
        paths.append(f'<path id="f{i}" d="{path(cells)}"/>')

    width, height = COLS * CELL, ROWS * CELL
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{TEXT}：一局生命游戏">
<style>
path{{fill:url(#ink);opacity:0;animation:{total:.2f}s step-end infinite}}
{"".join(rules)}
@media (prefers-reduced-motion:reduce){{path{{animation:none}}#f0{{opacity:1}}}}
</style>
<defs>
<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{width}" y2="0"><stop stop-color="#ff8a65"/><stop offset=".5" stop-color="#ffd479"/><stop offset="1" stop-color="#73e0a9"/></linearGradient>
<pattern id="grid" width="{CELL}" height="{CELL}" patternUnits="userSpaceOnUse"><rect x="1" y="1" width="{CELL - 2}" height="{CELL - 2}" fill="#1b222c"/></pattern>
</defs>
<rect width="{width}" height="{height}" rx="12" fill="#0d1117"/>
<rect x="{CELL}" y="{CELL}" width="{width - 2 * CELL}" height="{height - 2 * CELL}" fill="url(#grid)"/>
{"".join(paths)}
</svg>
"""
    Path(__file__).with_name("life.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
