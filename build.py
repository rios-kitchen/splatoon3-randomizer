# -*- coding: utf-8 -*-
"""把 src/ 里的武器、任务、雪碧图合成单文件 index.html。
用法：python3 build.py
- 修改默认任务：编辑 src/tasks.txt（每行一条，行首编号可有可无）
- 修改默认武器池：编辑 src/default_pool.txt（每行一个武器名）
"""
import base64, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
sys.path.insert(0, os.path.join(HERE, 'tools'))
import gen_ink  # noqa: E402


def read(p):
    with io.open(os.path.join(SRC, p), encoding='utf-8') as f:
        return f.read()


weapons = json.loads(read('weapons.json'))
names = [w['name'] for w in weapons]

# 武器类别：按图鉴顺序，从某把武器开始归入某一类
CAT_START = [
    ('射击枪', '广域标记枪'), ('爆破枪', '新星爆破枪'), ('射击枪', 'L3卷管枪'),
    ('滚筒', '碳纤维滚筒'), ('笔刷', '巴勃罗'), ('狙击枪', '鱿快洁α'),
    ('泼桶', '飞溅泼桶'), ('旋转枪', '斯普拉旋转枪'), ('双枪', '溅镀枪'),
    ('伞', '遮阳防空伞'), ('弓', '三发猎鱼弓'), ('刮水刀', '工作刮水刀'),
]
cats = []
for c, _ in CAT_START:
    if c not in cats:
        cats.append(c)
starts = sorted((names.index(first), cats.index(c)) for c, first in CAT_START)
out_w = []
for i, w in enumerate(weapons):
    t = [ci for s, ci in starts if s <= i][-1]
    out_w.append({'n': w['name'], 'c': w['col'], 'r': w['row'], 't': t})

tasks = []
for line in read('tasks.txt').splitlines():
    line = re.sub(r'^\s*\d+\s*[.、．)]\s*', '', line).strip()
    if line:
        tasks.append(line)

pool = []
for line in read('default_pool.txt').splitlines():
    n = line.strip()
    if not n:
        continue
    if n not in names:
        raise SystemExit('default_pool.txt 里的武器名不在图鉴中：' + n)
    pool.append(n)

# 贴纸风格的武器图（平滑白边 + 投影）。生成较慢，结果缓存在 src/weapons_sticker.webp，
# 只有原图或生成脚本更新时才重新生成
import gen_sticker  # noqa: E402
src_sprite = os.path.join(SRC, 'weapons_hd.webp')   # Inkipedia 高清平面插画拼成的雪碧图（每格 256px）
sticker_path = os.path.join(SRC, 'weapons_sticker.webp')
deps = [src_sprite, os.path.join(HERE, 'tools', 'gen_sticker.py')]
if not os.path.exists(sticker_path) or os.path.getmtime(sticker_path) < max(os.path.getmtime(d) for d in deps):
    print('生成贴纸风格武器图…')
    data, _ = gen_sticker.sticker_sprite(src_sprite)
    with open(sticker_path, 'wb') as f:
        f.write(data)
with open(sticker_path, 'rb') as f:
    sprite = 'data:image/webp;base64,' + base64.b64encode(f.read()).decode('ascii')

dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
html = read('template.html')
html = html.replace('/*__WEAPONS__*/[]', dump(out_w))
html = html.replace('/*__CATS__*/[]', dump(cats))
html = html.replace('/*__TASKS__*/[]', json.dumps(tasks, ensure_ascii=False, indent=1))
html = html.replace('/*__POOL__*/[]', dump(pool))
html = html.replace('__SPRITE__', sprite)
# 墨水素材：从参考图里抠出的墨汁和滴墨（白色 + 透明度，用时再上色），在 src/ink/
INK_DIR = os.path.join(SRC, 'ink')
def _b64(path):
    with open(path, 'rb') as f:
        return 'data:image/webp;base64,' + base64.b64encode(f.read()).decode('ascii')
splat_urls = [_b64(os.path.join(INK_DIR, n)) for n in sorted(os.listdir(INK_DIR)) if n.startswith('splat_')]
drip_url = _b64(os.path.join(INK_DIR, 'drip_01.webp'))

# 边框条：记下边框线在图中的高度（归一化），画边框时让这条线对齐卡片区域的边
def _frame(path, down):
    """边框条：anchor = 边框线高度（0~1）；inner = 边框线“内侧边缘”逐列的高度（0~1），
    画图时用它围出填色区域。down=True 表示墨花朝下（内侧在上方）"""
    from PIL import Image
    a = Image.open(path).getchannel('A')
    w, h = a.size
    px = a.load()
    ys, inner = [], []
    for x in range(0, w, 4):
        col = [y for y in range(h) if px[x, y] > 128]
        if col and len(col) < h * 0.12:          # 只有边框线、没有墨花的列
            ys.append(sum(col) / len(col))
        # 内侧边缘：取实心（不透明）的边框线，并延伸到线的外沿，保证填色压住整条线、不留缝。
        # 墨花朝下的条（下边）：从上往下第一段实心像素的下沿；墨花朝上的条：从下往上第一段的上沿
        runs, start = [], None
        for y in range(h + 1):
            on = y < h and px[x, y] > 200
            if on and start is None:
                start = y
            elif not on and start is not None:
                if y - start >= 6:              # 边框线足够粗；淡拖影里零星的实心点不算
                    runs.append((start, y - 1))
                start = None
        if runs:
            inner.append((runs[0][1] if down else runs[-1][0]) / h)
        else:
            inner.append(None)
    # 空列用相邻值补上
    last = next(v for v in inner if v is not None)
    for i, v in enumerate(inner):
        if v is None:
            inner[i] = last
        last = inner[i]
    # 中值平滑，去掉孤立的跳点
    k = 4
    inner = [sorted(inner[max(0, i - k):i + k + 1])[len(inner[max(0, i - k):i + k + 1]) // 2] for i in range(len(inner))]
    ys.sort()
    return {'url': _b64(path), 'anchor': round(ys[len(ys) // 2] / h, 4) if ys else 0.5,
            'down': down, 'inner': [round(v, 3) for v in inner]}
frames = [_frame(os.path.join(INK_DIR, n), n == 'frame_03.webp') for n in sorted(os.listdir(INK_DIR)) if n.startswith('frame_')]
ink = ''
ink += '  --doodle-dark:url("%s");\n' % gen_ink.data_uri(gen_ink.doodle_svg('rgba(255,255,255,.055)'))
ink += '  --doodle-light:url("%s");\n' % gen_ink.data_uri(gen_ink.doodle_svg('rgba(0,0,0,.05)'))
html = html.replace('/*__INK__*/\n', ink)
html = html.replace('/*__SPLATS__*/[]', dump(splat_urls))
html = html.replace('/*__DRIP__*/""', json.dumps(drip_url))
html = html.replace('/*__FRAMES__*/[]', dump(frames))
# 地图和模式（Inkipedia 的图片，已压缩成 webp）
sm = json.loads(read('stages.json'))
stages_js = [{'zh': s['zh'], 'en': s['en'], 'url': _b64(os.path.join(SRC, 'stages', s['file']))} for s in sm['stages']]
modes_js = [{'key': m['key'], 'zh': m['zh'], 'url': _b64(os.path.join(SRC, 'modes', m['file']))} for m in sm['modes']]
html = html.replace('/*__STAGES__*/[]', dump(stages_js))
html = html.replace('/*__MODES__*/[]', dump(modes_js))
html = html.replace('/*__DOODLE__*/[]', dump(gen_ink.DOODLE))
with io.open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html)
print('index.html: %d 把武器, %d 条任务, 默认池 %d 把, %d KB' % (len(out_w), len(tasks), len(pool), len(html.encode('utf-8')) // 1024))
