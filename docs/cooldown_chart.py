"""生成 README 里的两张图：python3 docs/cooldown_chart.py
- docs/cooldown_{zh,en,ja}.svg：冷却曲线，和 src/template.html 的 coolWeight 一致：权重 = 2% + 98% × ((n − 1) / K)³，最多 100%
- docs/cooldown_k_{zh,en,ja}.svg：冷却次数，和 coolK 一致：K = round(候选数 ÷ 每次抽几个 × 0.75)，限制在 1～10"""
import io, os

COOL_MIN = 0.02
SERIES = [  # K, 浅色线, 深色线, 例子
    (1, '#84b9f3', '#1757ac', {'zh': '技能', 'en': 'Abilities', 'ja': 'ギアパワー'}),
    (4, '#519ced', '#257de0', {'zh': '模式', 'en': 'Modes', 'ja': 'ルール'}),
    (6, '#2370cd', '#519ced', {'zh': '任务', 'en': 'Tasks', 'ja': 'お題'}),
    (10, '#0f4a96', '#9dc8f7', {'zh': '武器（全部）、地图', 'en': 'Weapons (all), stages', 'ja': 'ブキ（全部）・ステージ'}),
]
TEXT = {
    'zh': ('被抽到之后的权重恢复', 'K = 冷却次数，按候选数和每次抽几个自动算（标注的是 8 人时的例子）', '被抽到之后的第 n 次抽取', '权重'),
    'en': ('Weight recovery after being drawn', 'K = cooldown length, set from pool size and draws per round (examples: 8 players)', 'n-th draw after being drawn', 'Weight'),
    'ja': ('引かれた後の重みの回復', 'K = クールダウン回数。候補数と1回に引く数から自動で決まります（8 人の場合の例）', '引かれてから n 回目の抽選', '重み'),
}
W, H = 760, 420
X0, X1, Y0, Y1 = 70, 720, 110, 350  # 绘图区
NMAX = 11

def wt(n, k): return min(1.0, COOL_MIN + (1 - COOL_MIN) * ((n - 1) / k) ** 3)
def px(n): return X0 + (n - 1) / (NMAX - 1) * (X1 - X0)
def py(v): return Y1 - v * (Y1 - Y0)

def svg(lang):
    title, sub, xt, yt = TEXT[lang]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',\'PingFang SC\',\'Hiragino Sans\',\'Noto Sans CJK SC\',sans-serif">',
         '<style>.bg{fill:#fff}.t1{fill:#191919}.t2{fill:#666}.grid{stroke:#e6e6e6}.axis{stroke:#bdbdbd}.halo{stroke:#fff}'
         + ''.join(f'.s{i}{{stroke:{c}}}.f{i}{{fill:{c}}}' for i, (_, c, _, _) in enumerate(SERIES))
         + '@media (prefers-color-scheme:dark){.bg{fill:#191919}.t1{fill:#efefef}.t2{fill:#9c9c9c}.grid{stroke:#333}.axis{stroke:#555}.halo{stroke:#191919}'
         + ''.join(f'.s{i}{{stroke:{c}}}.f{i}{{fill:{c}}}' for i, (_, _, c, _) in enumerate(SERIES)) + '}</style>',
         f'<rect class="bg" width="{W}" height="{H}" rx="8"/>',
         f'<text class="t1" x="24" y="34" font-size="18" font-weight="600">{title}</text>',
         f'<text class="t2" x="24" y="56" font-size="13">{sub}</text>']
    for v in (0, .25, .5, .75, 1):
        o.append(f'<line class="{"axis" if v == 0 else "grid"}" x1="{X0}" x2="{X1}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke-width="1"/>')
        o.append(f'<text class="t2" x="{X0 - 10}" y="{py(v) + 4:.1f}" font-size="12" text-anchor="end">{int(v * 100)}%</text>')
    for n in range(1, NMAX + 1):
        o.append(f'<text class="t2" x="{px(n):.1f}" y="{Y1 + 20}" font-size="12" text-anchor="middle">{n}</text>')
    o.append(f'<text class="t2" x="{(X0 + X1) / 2}" y="{Y1 + 44}" font-size="13" text-anchor="middle">{xt}</text>')
    o.append(f'<text class="t2" x="18" y="{(Y0 + Y1) / 2}" font-size="13" text-anchor="middle" transform="rotate(-90 18 {(Y0 + Y1) / 2})">{yt}</text>')
    # 线：K 小的在下面，K=10 在最上面；每条到 100% 后停止，避免重叠在顶线
    for i, (k, _, _, _) in enumerate(SERIES):
        pts = []
        for n in range(1, NMAX + 1):
            pts.append((px(n), py(wt(n, k))))
            if wt(n, k) >= 1: break
        d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        o.append(f'<polyline class="s{i}" points="{d}" fill="none" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        for x, y in pts:
            o.append(f'<circle class="f{i} halo" cx="{x:.1f}" cy="{y:.1f}" r="4.5" stroke-width="2"/>')
    # 标签：放在每条线到达 100% 的点上方
    for i, (k, _, _, ex) in enumerate(SERIES):
        x = px(k + 1); anchor = 'end' if k == 10 else 'middle'
        o.append(f'<text class="t1" x="{x:.1f}" y="{Y0 - 26}" font-size="13" font-weight="600" text-anchor="{anchor}">K={k}</text>')
        o.append(f'<text class="t2" x="{x:.1f}" y="{Y0 - 11}" font-size="12" text-anchor="{anchor}">{ex[lang]}</text>')
    o.append('</svg>')
    return '\n'.join(o)


COOL_RATE, COOL_MAX = 0.75, 10
def coolk(r): return max(1, min(COOL_MAX, int(r * COOL_RATE + 0.5)))   # JS Math.round
EXAMPLES = [  # 候选数, 每次抽几个, 名字, 标签位置：(dx, dy, anchor) 相对点的像素；('at', 比值, K) 放在阶梯右下的空白处并画引线
    (25, 24, {'zh': '技能', 'en': 'Abilities', 'ja': 'ギアパワー'}, ('at', 3, 0.95)),
    (11, 8, {'zh': '武器（默认池）', 'en': 'Weapons (default)', 'ja': 'ブキ（デフォルト）'}, ('at', 3, 0.3)),
    (5, 1, {'zh': '模式', 'en': 'Modes', 'ja': 'ルール'}, (10, 16, 'start')),
    (62, 8, {'zh': '任务', 'en': 'Tasks', 'ja': 'お題'}, (-10, -12, 'end')),
    (160, 8, {'zh': '武器（全部）', 'en': 'Weapons (all)', 'ja': 'ブキ（すべて）'}, (0, -12, 'middle')),
    (25, 1, {'zh': '地图', 'en': 'Stages', 'ja': 'ステージ'}, (0, 22, 'end')),
]
KTEXT = {
    'zh': ('冷却次数怎么算', 'K = 候选数 ÷ 每次抽几个 × 0.75，四舍五入，限制在 1～10。点是 8 人时的例子', '候选数 ÷ 每次抽几个', '冷却次数 K', '未取整'),
    'en': ('How the cooldown length is set', 'K = pool size ÷ items per draw × 0.75, rounded, limited to 1–10. Dots are examples for 8 players', 'Pool size ÷ items per draw', 'Cooldown K', 'before rounding'),
    'ja': ('クールダウン回数の決め方', 'K = 候補数 ÷ 1回に引く数 × 0.75、四捨五入、1～10 に制限。点は 8 人の場合の例', '候補数 ÷ 1回に引く数', 'クールダウン回数 K', '四捨五入前'),
}
RMAX = 26
def kx(r): return X0 + r / RMAX * (X1 - X0)
def ky(k): return Y1 - k / 11 * (Y1 - Y0)

def svg_k(lang):
    title, sub, xt, yt, raw = KTEXT[lang]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',\'PingFang SC\',\'Hiragino Sans\',\'Noto Sans CJK SC\',sans-serif">',
         '<style>.bg{fill:#fff}.t1{fill:#191919}.t2{fill:#666}.grid{stroke:#e6e6e6}.axis{stroke:#bdbdbd}.halo{stroke:#fff}.raw{stroke:#bdbdbd}.s{stroke:#2370cd}.f{fill:#2370cd}'
         '@media (prefers-color-scheme:dark){.bg{fill:#191919}.t1{fill:#efefef}.t2{fill:#9c9c9c}.grid{stroke:#333}.axis{stroke:#555}.halo{stroke:#191919}.raw{stroke:#666}.s{stroke:#519ced}.f{fill:#519ced}}</style>',
         f'<rect class="bg" width="{W}" height="{H}" rx="8"/>',
         f'<text class="t1" x="24" y="34" font-size="18" font-weight="600">{title}</text>',
         f'<text class="t2" x="24" y="56" font-size="13">{sub}</text>']
    for k in range(0, 11, 2):
        o.append(f'<line class="{"axis" if k == 0 else "grid"}" x1="{X0}" x2="{X1}" y1="{ky(k):.1f}" y2="{ky(k):.1f}" stroke-width="1"/>')
        o.append(f'<text class="t2" x="{X0 - 10}" y="{ky(k) + 4:.1f}" font-size="12" text-anchor="end">{k}</text>')
    for r in range(0, RMAX + 1, 2):
        o.append(f'<text class="t2" x="{kx(r):.1f}" y="{Y1 + 20}" font-size="12" text-anchor="middle">{r}</text>')
    o.append(f'<text class="t2" x="{(X0 + X1) / 2}" y="{Y1 + 44}" font-size="13" text-anchor="middle">{xt}</text>')
    o.append(f'<text class="t2" x="18" y="{(Y0 + Y1) / 2}" font-size="13" text-anchor="middle" transform="rotate(-90 18 {(Y0 + Y1) / 2})">{yt}</text>')
    # 未取整的 0.75 × 比值（虚线）
    re = COOL_MAX / COOL_RATE
    o.append(f'<line class="raw" x1="{kx(0):.1f}" y1="{ky(0):.1f}" x2="{kx(re):.1f}" y2="{ky(COOL_MAX):.1f}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    o.append(f'<text class="t2" x="{kx(re) - 18:.1f}" y="{ky(COOL_MAX) - 8:.1f}" font-size="12" text-anchor="end">{raw}</text>')
    # 阶梯：K 变化的位置
    pts, r, step = [], 0.0, 0.01
    pts.append((0, coolk(0)))
    while r <= RMAX:
        if coolk(r) != pts[-1][1]: pts.append((r, pts[-1][1])); pts.append((r, coolk(r)))
        r = round(r + step, 4)
    pts.append((RMAX, coolk(RMAX)))
    d = ' '.join(f'{kx(a):.1f},{ky(b):.1f}' for a, b in pts)
    o.append(f'<polyline class="s" points="{d}" fill="none" stroke-width="2" stroke-linejoin="round"/>')
    for size, per, name, pos in EXAMPLES:
        r = size / per; x, y = kx(r), ky(coolk(r))
        if pos[0] == 'at':
            lx, ly, anc = kx(pos[1]), ky(pos[2]) + 4, 'start'
            o.append(f'<line class="raw" x1="{x:.1f}" y1="{y:.1f}" x2="{lx - 4:.1f}" y2="{ly - 4:.1f}" stroke-width="1"/>')
        else:
            lx, ly, anc = x + pos[0], y + pos[1], pos[2]
        o.append(f'<circle class="f halo" cx="{x:.1f}" cy="{y:.1f}" r="5" stroke-width="2"/>')
        o.append(f'<text class="t1" x="{lx:.1f}" y="{ly:.1f}" font-size="12" text-anchor="{anc}">{name[lang]} {size}÷{per} → {coolk(r)}</text>')
    o.append('</svg>')
    return '\n'.join(o)

here = os.path.dirname(os.path.abspath(__file__))
for lang in TEXT:
    io.open(os.path.join(here, f'cooldown_{lang}.svg'), 'w', encoding='utf-8').write(svg(lang))
for lang in KTEXT:
    io.open(os.path.join(here, f'cooldown_k_{lang}.svg'), 'w', encoding='utf-8').write(svg_k(lang))
print('ok')
