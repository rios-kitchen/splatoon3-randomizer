"""生成 README 里的冷却曲线图：python3 docs/cooldown_chart.py → docs/cooldown_{zh,en,ja}.svg
公式和 src/template.html 的 coolWeight 一致：权重 = 2% + 98% × ((n − 1) / K)³，最多 100%"""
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

here = os.path.dirname(os.path.abspath(__file__))
for lang in TEXT:
    io.open(os.path.join(here, f'cooldown_{lang}.svg'), 'w', encoding='utf-8').write(svg(lang))
print('ok')
