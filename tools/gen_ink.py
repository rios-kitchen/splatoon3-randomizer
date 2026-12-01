# -*- coding: utf-8 -*-
"""原创绘制的墨汁飞溅与涂鸦纹理，由 build.py 调用。

splat(seed) 返回 {'d': [路径...], 's': 刮痕路径}：
- 中心不规则墨团 + 几个副墨团
- 向外甩出的锥形墨柱，末端带圆形墨珠
- 越往外越小的飞溅墨点
- 斜向刮痕（做出喷溅的颗粒感），在 SVG 里用 mask 挖空，在 canvas 里用 destination-out 挖空
"""
import math
import random

SIZE = 200


def _f(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')


def _smooth(points):
    """闭合点列 -> 平滑二次曲线路径"""
    d = 'M%s %s' % (_f((points[0][0] + points[-1][0]) / 2), _f((points[0][1] + points[-1][1]) / 2))
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        d += 'Q%s %s %s %s' % (_f(p[0]), _f(p[1]), _f((p[0] + q[0]) / 2), _f((p[1] + q[1]) / 2))
    return d + 'Z'


def _blob(cx, cy, r, rng, wobble=0.22, pts=40):
    waves = [(rng.choice([2, 3, 4, 5, 7]), rng.uniform(0, 6.3), rng.uniform(0.04, wobble)) for _ in range(4)]
    P = []
    for k in range(pts):
        t = 2 * math.pi * k / pts
        rr = r * (1 + sum(a * math.sin(f * t + ph) for f, ph, a in waves) / 2)
        P.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    return _smooth(P)


def _circle(x, y, r):
    return 'M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 %s 0Z' % (
        _f(x - r), _f(y), _f(r), _f(r), _f(2 * r), _f(r), _f(r), _f(-2 * r))


def _arm(c, a, r0, length, w0, w1, droplet, rng):
    """从墨团边缘甩出的墨柱：宽度基本均匀，末端是更大的圆形墨珠"""
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    bx, by = c + ca * r0, c + sa * r0
    tx, ty = c + ca * length, c + sa * length
    mx, my = c + ca * (r0 + (length - r0) * 0.45), c + sa * (r0 + (length - r0) * 0.45)
    bend = rng.uniform(-0.6, 0.6) * w0
    wm = (w0 + w1) / 2
    d = 'M%s %sQ%s %s %s %sL%s %sQ%s %s %s %sZ' % (
        _f(bx + nx * w0), _f(by + ny * w0),
        _f(mx + nx * (wm + bend)), _f(my + ny * (wm + bend)), _f(tx + nx * w1), _f(ty + ny * w1),
        _f(tx - nx * w1), _f(ty - ny * w1),
        _f(mx - nx * (wm - bend)), _f(my - ny * (wm - bend)), _f(bx - nx * w0), _f(by - ny * w0))
    out = [d]
    if droplet:
        rd = w1 * rng.uniform(1.5, 2.1)
        out.append(_circle(tx + ca * rd * 0.6, ty + sa * rd * 0.6, rd))
    else:
        out.append(_circle(tx, ty, w1))  # 圆头
    return out


def spray_splat(seed, size=SIZE):
    """喷溅型：墨柱较多、带刮痕"""
    rng = random.Random(seed)
    c = size / 2
    R = size * rng.uniform(0.17, 0.2)
    d = [_blob(c, c, R, rng)]
    # 副墨团，让中心更不规则
    for _ in range(rng.randint(3, 5)):
        a = rng.uniform(0, 2 * math.pi)
        dist = R * rng.uniform(0.55, 0.9)
        d.append(_blob(c + dist * math.cos(a), c + dist * math.sin(a), R * rng.uniform(0.38, 0.6), rng, 0.3, 24))
    # 墨柱：长短不一，末端带墨珠或尖头
    n_arms = rng.randint(6, 10)
    for k in range(n_arms):
        a = rng.uniform(0, 2 * math.pi)
        long_arm = rng.random() < 0.45
        length = size * (rng.uniform(0.36, 0.47) if long_arm else rng.uniform(0.24, 0.33))
        w0 = size * rng.uniform(0.011, 0.024)
        w1 = w0 * rng.uniform(0.85, 1.0)
        d += _arm(c, a, R * 0.4, length, w0, w1, rng.random() < 0.85, rng)
    # 飞溅墨点：离中心越远越小
    inner, outer = size * 0.27, size * 0.495
    for _ in range(rng.randint(14, 24)):
        a = rng.uniform(0, 2 * math.pi)
        t = rng.random() ** 0.8
        dist = inner + (outer - inner) * t
        r = size * (0.03 * (1 - t) ** 1.6 + 0.004)
        x, y = c + dist * math.cos(a), c + dist * math.sin(a)
        if min(x, y, size - x, size - y) < r:
            continue
        d.append(_circle(x, y, r))
    # 刮痕：同一方向的细长斜线，集中在墨团中部
    ang = rng.uniform(-0.9, -0.4)
    ca, sa = math.cos(ang), math.sin(ang)
    s = ''
    ox, oy = R * 0.35 * math.cos(ang + 1.6), R * 0.35 * math.sin(ang + 1.6)
    for _ in range(rng.randint(55, 80)):
        rr = R * 1.15 * math.sqrt(rng.random())
        ph = rng.uniform(0, 2 * math.pi)
        x, y = c + ox + rr * math.cos(ph), c + oy + rr * math.sin(ph)
        L = size * rng.uniform(0.012, 0.055)
        w = size * rng.uniform(0.0012, 0.0038)
        nx, ny = -sa * w, ca * w
        s += 'M%s %sL%s %sL%s %sL%s %sZ' % (
            _f(x + nx), _f(y + ny), _f(x + ca * L + nx * 0.3), _f(y + sa * L + ny * 0.3),
            _f(x + ca * L - nx * 0.3), _f(y + sa * L - ny * 0.3), _f(x - nx), _f(y - ny))
    return {'d': d, 's': s}


def blob_splat(seed, size=SIZE):
    """墨团型：一大团圆润的墨，几根短粗、末端鼓起的墨柱，旁边散几颗墨珠"""
    rng = random.Random(seed)
    c = size / 2
    R = size * rng.uniform(0.22, 0.27)
    # 中心偏移一点，让形状不对称
    cx, cy = c + rng.uniform(-0.06, 0.06) * size, c + rng.uniform(-0.06, 0.06) * size
    d = [_blob(cx, cy, R, rng, 0.16, 48)]
    for _ in range(rng.randint(2, 4)):  # 边缘鼓包
        a = rng.uniform(0, 2 * math.pi)
        dist = R * rng.uniform(0.55, 0.8)
        d.append(_blob(cx + dist * math.cos(a), cy + dist * math.sin(a), R * rng.uniform(0.4, 0.62), rng, 0.12, 28))
    # 4~7 根短粗墨柱，方向随意、长短差异大
    for _ in range(rng.randint(4, 7)):
        a = rng.uniform(0, 2 * math.pi)
        length = R * rng.choice([rng.uniform(1.05, 1.3), rng.uniform(1.3, 1.75)])
        w = size * rng.uniform(0.018, 0.034)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        bx, by = cx + ca * R * 0.6, cy + sa * R * 0.6
        tx, ty = cx + ca * length, cy + sa * length
        mx, my = (bx + tx) / 2, (by + ty) / 2
        bend = rng.uniform(-0.5, 0.5) * w
        wb = w * 1.9  # 根部更宽，像从墨团里流出来
        d.append('M%s %sQ%s %s %s %sL%s %sQ%s %s %s %sZ' % (
            _f(bx + nx * wb), _f(by + ny * wb), _f(mx + nx * (w * 0.75 + bend)), _f(my + ny * (w * 0.75 + bend)),
            _f(tx + nx * w * 0.6), _f(ty + ny * w * 0.6), _f(tx - nx * w * 0.6), _f(ty - ny * w * 0.6),
            _f(mx - nx * (w * 0.75 - bend)), _f(my - ny * (w * 0.75 - bend)), _f(bx - nx * wb), _f(by - ny * wb)))
        rb = w * rng.uniform(1.1, 1.7)
        d.append(_circle(tx + ca * rb * 0.5, ty + sa * rb * 0.5, rb))
    # 旁边几颗墨珠，越远越小
    for _ in range(rng.randint(3, 8)):
        a = rng.uniform(0, 2 * math.pi)
        t = rng.random()
        dist = R * (1.3 + 0.6 * t)
        r = size * (0.045 * (1 - t) ** 1.3 + 0.008)
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a)
        if min(x, y, size - x, size - y) < r + 1:
            continue
        d.append(_circle(x, y, r))
    return {'d': d, 's': ''}


def splat(spec, size=SIZE):
    seed, style = spec
    return (blob_splat if style == 'blob' else spray_splat)(seed, size)


def splat_svg(sp, size=SIZE):
    paths = ''.join("<path d='%s'/>" % p for p in sp['d'])
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d'>"
            "<mask id='m'><rect width='%d' height='%d' fill='white'/><path d='%s' fill='black'/></mask>"
            "<g mask='url(#m)'>%s</g></svg>") % (size, size, size, size, sp['s'], paths)


def doodle_svg(color):
    """涂鸦贴纸纹理（只用描边）"""
    s = ("<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320' viewBox='0 0 320 320'>"
         "<g fill='none' stroke='%s' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'>") % color
    sq = ("M16 1.5C12 4.6 7.6 8.6 3.6 13.4c-.5.6-.1 1.4.7 1.4H9c0 3.2.2 6.2.8 8.7h12.4c.6-2.5.8-5.5.8-8.7h4.7"
          "c.8 0 1.2-.8.7-1.4C24.4 8.6 20 4.6 16 1.5zM11.3 23.5v6M14.7 23.5v4.5M17.3 23.5v4.5M20.7 23.5v6")
    s += "<path transform='translate(18 20) scale(2.2)' stroke-width='1.3' d='%s'/>" % sq
    s += "<path transform='translate(210 170) rotate(-24) scale(1.6)' stroke-width='1.8' d='%s'/>" % sq
    octo = "M0 14a14 14 0 0 1 28 0v8q-3.5 4-7 0q-3.5 4-7 0q-3.5 4-7 0q-3.5 4-7 0z"
    s += "<path transform='translate(150 30) rotate(12) scale(1.9)' stroke-width='1.6' d='%s'/>" % octo
    s += ("<g transform='translate(150 30) rotate(12) scale(1.9)' stroke-width='1.6'>"
          "<circle cx='9' cy='13' r='3'/><circle cx='19' cy='13' r='3'/></g>")
    s += "<path transform='translate(40 220) rotate(-15) scale(1.4)' stroke-width='2.1' d='%s'/>" % octo
    s += "<circle cx='262' cy='58' r='16'/><circle cx='266' cy='60' r='6'/>"
    s += "<path d='M118 140l6 13 14 2-10 10 2 14-12-7-12 7 2-14-10-10 14-2z'/>"
    s += "<path d='M240 262l8 18h32l8-18-14 9-10-14-10 14z'/>"
    s += "<path d='M20 150q10-10 20 0t20 0t20 0'/><path d='M260 120l14-10 6 14 14-10'/>"
    s += ("<path d='M128 270c10-14 26-14 36 0'/><circle cx='100' cy='60' r='4'/><circle cx='300' cy='220' r='3'/>"
          "<circle cx='190' cy='120' r='3'/><circle cx='70' cy='300' r='4'/>")
    s += "<path d='M95 95c8-8 20-2 18 8 6 2 6 12-2 13-2 9-14 9-16 1-9 1-11-12-3-14-4-4-2-10 3-8z'/>"
    return s + "</g></svg>"


def data_uri(svg):
    return 'data:image/svg+xml,' + (svg.replace('%', '%25').replace('#', '%23').replace('<', '%3C')
                                    .replace('>', '%3E').replace('"', "'"))


# 前四个用于网页（角落、卡片），全部用于结果图背景
SEEDS = [(11, 'blob'), (29, 'blob'), (41, 'spray'), (64, 'blob'), (83, 'blob'), (97, 'blob')]
