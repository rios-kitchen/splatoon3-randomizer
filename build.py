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
src_sprite = os.path.join(SRC, 'weapons_sprite.webp')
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
splats = [gen_ink.splat(sd) for sd in gen_ink.SEEDS]
ink = ''.join('  --splat-%d:url("%s");\n' % (i + 1, gen_ink.data_uri(gen_ink.splat_svg(sp))) for i, sp in enumerate(splats))
ink += '  --doodle-dark:url("%s");\n' % gen_ink.data_uri(gen_ink.doodle_svg('rgba(255,255,255,.055)'))
ink += '  --doodle-light:url("%s");\n' % gen_ink.data_uri(gen_ink.doodle_svg('rgba(0,0,0,.05)'))
html = html.replace('/*__INK__*/\n', ink)
html = html.replace('/*__SPLATS__*/[]', dump(splats))
html = html.replace('/*__DOODLE__*/""', json.dumps(gen_ink.data_uri(gen_ink.doodle_svg('rgba(255,255,255,.055)'))))
with io.open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html)
print('index.html: %d 把武器, %d 条任务, 默认池 %d 把, %d KB' % (len(out_w), len(tasks), len(pool), len(html.encode('utf-8')) // 1024))
