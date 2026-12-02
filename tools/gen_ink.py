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


def _teardrop(hx, hy, r, ang, tail):
    """水滴形：圆头在 (hx,hy)，尖尾朝 ang+π 方向拖出 tail 长度"""
    ca, sa = math.cos(ang), math.sin(ang)
    tx, ty = hx - ca * (r + tail), hy - sa * (r + tail)
    L = r + tail
    phi = math.asin(min(0.99, r / L))
    # 两个切点
    p1 = (hx + r * math.cos(ang + math.pi / 2 + phi), hy + r * math.sin(ang + math.pi / 2 + phi))
    p2 = (hx + r * math.cos(ang - math.pi / 2 - phi), hy + r * math.sin(ang - math.pi / 2 - phi))
    return 'M%s %sL%s %sA%s %s 0 1 0 %s %sZ' % (_f(tx), _f(ty), _f(p1[0]), _f(p1[1]), _f(r), _f(r), _f(p2[0]), _f(p2[1]))


def _tendril(cx, cy, ang, r0, length, wb, wn, rb, bend):
    """流动的墨柱：一条连续的轮廓——根部粗、中段收腰、末端平滑鼓成圆头墨珠，略带弯曲"""
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    L = length - r0
    sc = L - rb                                  # 墨珠圆心所在位置

    def width(t):
        sp = t * L
        neck = wn + (wb - wn) * max(0.0, 1 - sp / sc) ** 2
        bulb = rb * math.sqrt(max(0.0, 1 - ((sp - sc) / rb) ** 2))
        return max(neck if sp <= sc else 0, bulb)

    def center(t):
        off = bend * (math.sin(t * math.pi) * 0.6 + t * 0.4)
        dist = r0 + t * L
        return cx + ca * dist + nx * off, cy + sa * dist + ny * off

    n = 18
    left, right = [], []
    for k in range(n + 1):
        t = k / n
        x, y = center(t)
        w = max(width(t), 0.3)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    tip = center(1.0)
    return [_smooth(left + [tip] + list(reversed(right)))]


def flow_splat(seed, size=SIZE):
    """流动型：朝一个方向泼出去的墨。墨团拉长、墨柱集中在前方并收腰鼓头、
    沿飞溅方向排一串越来越小的水滴形墨点，前方散些墨雾"""
    rng = random.Random(seed)
    c = size / 2
    th = rng.uniform(0, 2 * math.pi)          # 泼出去的方向
    ct, st = math.cos(th), math.sin(th)
    R = size * rng.uniform(0.15, 0.18)
    # 墨团中心往后挪，给前方的飞溅留空间
    cx, cy = c - ct * size * 0.1, c - st * size * 0.1
    d = []
    # 拉长的主墨团：沿方向排几团
    for k in range(5):
        f = k / 4
        d.append(_blob(cx + ct * R * 1.15 * f, cy + st * R * 1.15 * f, R * (1 - 0.3 * f) * rng.uniform(0.9, 1.1), rng, 0.14, 36))
    for _ in range(rng.randint(2, 3)):        # 侧面鼓包
        a = th + rng.choice([-1, 1]) * rng.uniform(0.9, 2.2)
        d.append(_blob(cx + math.cos(a) * R * 0.7, cy + math.sin(a) * R * 0.7, R * rng.uniform(0.35, 0.5), rng, 0.12, 24))
    # 前方的流动墨柱
    n = rng.randint(4, 7)
    for k in range(n):
        a = th + (k / max(1, n - 1) - 0.5) * rng.uniform(1.6, 2.4) + rng.uniform(-0.12, 0.12)
        length = size * rng.uniform(0.28, 0.44) * (1.15 - 0.35 * abs(math.sin((a - th))))
        wb = size * rng.uniform(0.035, 0.06)
        wn = wb * rng.uniform(0.25, 0.4)
        rb = wb * rng.uniform(0.75, 1.15)
        d += _tendril(cx, cy, a, R * 0.5, length, wb, wn, rb, size * rng.uniform(-0.04, 0.04))
    # 后方几根短小的墨柱
    for _ in range(rng.randint(1, 3)):
        a = th + math.pi + rng.uniform(-1.0, 1.0)
        wb = size * rng.uniform(0.02, 0.03)
        d += _tendril(cx, cy, a, R * 0.5, R * rng.uniform(1.25, 1.6), wb, wb * 0.45, wb * 1.1, 0)
    # 沿飞溅方向的水滴串：越远越小，尖尾朝向墨团
    for _ in range(rng.randint(3, 5)):
        a = th + rng.uniform(-0.9, 0.9)
        dist = size * rng.uniform(0.24, 0.3)
        r = size * rng.uniform(0.026, 0.042)
        while r > size * 0.005 and dist < size * 0.5 - r:
            x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist
            d.append(_teardrop(x, y, r, a, r * rng.uniform(1.8, 3.4)))
            dist += r * rng.uniform(2.6, 4.2)
            r *= rng.uniform(0.62, 0.78)
            a += rng.uniform(-0.05, 0.05)
    # 前方墨雾
    for _ in range(rng.randint(14, 24)):
        a = th + rng.gauss(0, 0.7)
        dist = size * rng.uniform(0.3, 0.49)
        r = size * rng.uniform(0.004, 0.011)
        x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist
        if min(x, y, size - x, size - y) > r * 6 + 1:
            # 一部分是细长拖尾，像高速甩出的墨丝
            d.append(_teardrop(x, y, r, a, r * rng.uniform(3, 7)) if rng.random() < 0.45 else _circle(x, y, r))
    return {'d': d, 's': ''}


def _limb(center, width, n=26):
    """沿中心线 center(t) 生成一条闭合的平滑轮廓，宽度 width(t)（半宽），t∈[0,1]。
    末端附近加密采样，配合宽度在 t=1 收到 0，得到圆润的末端"""
    ts = [1 - (1 - k / n) ** 1.8 for k in range(n + 1)]
    left, right = [], []
    for t in ts:
        x, y = center(t)
        x2, y2 = center(min(1.0, t + 0.01))
        x1, y1 = center(max(0.0, t - 0.01))
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w = max(0.0, width(t))
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return _smooth(left[:-1] + [center(1.0)] + list(reversed(right[:-1])))


def _softmax(a, b, p=3.0):
    """平滑地取两者较大值，让细杆和墨珠的衔接处没有拐角"""
    return (a ** p + b ** p) ** (1 / p)


def _spike(cx, cy, ang, r0, length, wb, bend, droplet, rng):
    """尖墨柱：根部宽、两侧内凹地收细；末端要么收成尖头，要么平滑地鼓成一颗略长的椭圆墨珠
    （细杆和墨珠是同一条连续轮廓），有时前方还飞出一颗分离的小墨滴。整体带弧度"""
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    L = length - r0

    def center(t):
        off = bend * t * t                     # 越往外弯得越厉害，像被甩出去
        dist = r0 + t * L
        return cx + ca * dist + nx * off, cy + sa * dist + ny * off

    def base_widen(t):                          # 根部加宽，和墨团连成一片
        return wb * 0.6 * max(0.0, 1 - t / 0.18) ** 2

    out = []
    if droplet:
        rb = wb * rng.uniform(0.5, 0.75)        # 墨珠半宽
        a = rb * rng.uniform(1.25, 1.6) / L     # 墨珠沿长度方向的半轴（归一化），略长的椭圆
        sc = 1 - a                              # 墨珠中心
        neck = rb * rng.uniform(0.32, 0.45)     # 颈部宽度

        def width(t):
            stem = (neck + (wb - neck) * max(0.0, 1 - t / sc) ** 1.6 + base_widen(t)) if t <= sc else 0.0
            bulb = rb * math.sqrt(max(0.0, 1 - ((t - sc) / a) ** 2))
            return _softmax(stem, bulb)
        out.append(_limb(center, width))
        if rng.random() < 0.35:                 # 前方飞出的小墨滴
            x1, y1 = center(1.0)
            x0, y0 = center(0.98)
            da = math.atan2(y1 - y0, x1 - x0)
            r2 = rb * rng.uniform(0.35, 0.55)
            gap = rb * rng.uniform(0.6, 1.2)
            out.append(_teardrop(x1 + math.cos(da) * (gap + r2), y1 + math.sin(da) * (gap + r2), r2, da, r2 * rng.uniform(1.0, 1.8)))
    else:
        out.append(_limb(center, lambda t: wb * (1 - t) ** 1.5 + base_widen(t)))
    return out


def ink_splat(seed, size=SIZE):
    """仿游戏风格：不规则墨团 + 长短悬殊、带弧度的尖墨柱 + 几颗墨珠，
    再用同方向的断续条纹和麻点挖出喷漆般的做旧质感（集中在墨团一侧）"""
    rng = random.Random(seed)
    c = size / 2
    R = size * rng.uniform(0.2, 0.24)
    cx, cy = c + rng.uniform(-0.04, 0.04) * size, c + rng.uniform(-0.04, 0.04) * size
    d = [_blob(cx, cy, R, rng, 0.24, 44)]
    for _ in range(rng.randint(3, 5)):
        a = rng.uniform(0, 2 * math.pi)
        dist = R * rng.uniform(0.5, 0.85)
        d.append(_blob(cx + dist * math.cos(a), cy + dist * math.sin(a), R * rng.uniform(0.35, 0.6), rng, 0.2, 28))
    # 尖墨柱：方向分散但不均匀，长短悬殊
    n = rng.randint(6, 9)
    angs = sorted(rng.uniform(0, 2 * math.pi) for _ in range(n))
    for a in angs:
        kind = rng.random()
        if kind < 0.3:      # 细长鞭子
            length, wb = size * rng.uniform(0.4, 0.49), size * rng.uniform(0.03, 0.045)
        elif kind < 0.75:   # 中等
            length, wb = size * rng.uniform(0.32, 0.42), size * rng.uniform(0.042, 0.065)
        else:               # 短粗
            length, wb = size * rng.uniform(0.28, 0.33), size * rng.uniform(0.055, 0.08)
        bend = size * rng.uniform(-0.07, 0.07)
        d += _spike(cx, cy, a, R * 0.55, length, wb, bend, rng.random() < 0.7, rng)
    # 散落的圆墨珠，越远越小
    for _ in range(rng.randint(4, 8)):
        a = rng.uniform(0, 2 * math.pi)
        t = rng.random()
        dist = size * (0.3 + 0.17 * t)
        r = size * (0.028 * (1 - t) ** 1.2 + 0.006)
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a)
        if min(x, y, size - x, size - y) > r + 1:
            d.append(_circle(x, y, r))
    # 做旧质感：沿同一方向的不规则碎斑和短刮痕 + 麻点，在墨团一侧最密、往里渐稀
    g = rng.uniform(-0.3, 0.3)                   # 刮痕方向（接近水平）
    cg, sg = math.cos(g), math.sin(g)
    side = rng.uniform(0, 2 * math.pi)
    ox, oy = cx + math.cos(side) * R * 0.85, cy + math.sin(side) * R * 0.85
    sc = ''
    tries = 0
    placed = 0
    target = rng.randint(120, 170)
    while placed < target and tries < 2000:
        tries += 1
        # 在“一侧”附近取点：沿刮痕方向拉长的椭圆分布
        u, v = rng.gauss(0, R * 0.9), rng.gauss(0, R * 0.55)
        x, y = ox + cg * u - sg * v, oy + sg * u + cg * v
        dist = math.hypot(x - ox, y - oy)
        if math.hypot(x - cx, y - cy) > R * 1.1:   # 只落在墨团本体上，不挖到外面的墨珠
            continue
        if rng.random() > math.exp(-dist / (R * 0.75)):
            continue
        placed += 1
        near = 1.4 - min(1.0, dist / (R * 1.3))   # 越靠近那一侧，碎斑越大
        L = size * rng.uniform(0.01, 0.06) * near
        w = size * rng.uniform(0.004, 0.015) * near
        # 不规则碎斑：沿方向拉长的抖动四边形（整数坐标，体积小；碎斑本来就是粗糙质感）
        q = []
        for px, py in ((-0.5, 0.0), (0.0, 0.5), (0.5, 0.0), (0.0, -0.5)):
            px *= L * rng.uniform(0.75, 1.2)
            py *= w * rng.uniform(0.6, 1.5)
            q.append((round(x + cg * px - sg * py), round(y + sg * px + cg * py)))
        sc += 'M%d %dL%d %dL%d %dL%d %dZ' % (q[0] + q[1] + q[2] + q[3])
    for _ in range(rng.randint(50, 90)):          # 麻点
        u, v = rng.gauss(0, R * 1.0), rng.gauss(0, R * 0.7)
        x, y = ox + cg * u - sg * v, oy + sg * u + cg * v
        if math.hypot(x - cx, y - cy) > R * 1.1:
            continue
        k = max(1, round(size * rng.uniform(0.004, 0.009)))
        sc += 'M%d %dh%dv%dh-%dZ' % (round(x), round(y), k, k, k)
    return {'d': d, 's': sc}


DRIP_W, DRIP_H = 200, 280


def drips(seed, w=DRIP_W, h=DRIP_H):
    """从顶部往下流的墨：厚厚的波浪形墨带，下面挂着又短又胖的墨滴——
    颈部略收、底部鼓成大圆头，像融化的油漆；旁边散几颗圆墨点。
    左边(x=0)贴着画面边缘；右边(x=w)朝向内容，墨带在这一侧向上收拢成圆弧，避免出现直边"""
    rng = random.Random(seed)
    d = []
    base = h * rng.uniform(0.14, 0.2)
    # 顶部墨带：下沿起伏
    waves = [(rng.uniform(1.5, 3.5), rng.uniform(0, 6.3), rng.uniform(0.15, 0.35)) for _ in range(3)]
    end = w * rng.uniform(0.9, 0.98)                       # 墨带在内容一侧收拢到这里

    def env(x):  # 朝内容一侧逐渐变薄：前 55% 保持厚度，之后平滑收到 0
        t = min(1.0, max(0.0, (x - w * 0.55) / (end - w * 0.55)))
        return math.sqrt(max(0.0, 1 - t * t))

    def wave(x):
        return base * (1 + sum(a * math.sin(f * x / w * 2 * math.pi + ph) for f, ph, a in waves) / 2)

    n = 36
    edge = [(end * k / n, wave(end * k / n) * env(end * k / n)) for k in range(n + 1)]
    band = 'M-4 -4L-4 %s' % _f(edge[0][1])
    for i in range(len(edge) - 1):
        (x0, y0), (x1, y1) = edge[i], edge[i + 1]
        band += 'Q%s %s %s %s' % (_f(x0), _f(y0), _f((x0 + x1) / 2), _f((y0 + y1) / 2))
    band += 'L%s -4Z' % _f(end)
    d.append(band)
    # 胖墨滴：间隔排开，长短不一但都不长
    xs, x = [], rng.uniform(w * 0.04, w * 0.14)
    while x < w * 0.78:
        xs.append(x)
        x += w * rng.uniform(0.17, 0.3)
    for x in xs:
        e = env(x)
        hw = w * rng.uniform(0.045, 0.085) * (0.6 + 0.4 * e)    # 半宽（靠内容一侧更细）
        y0 = wave(x) * e * 0.75
        L = hw * rng.choice([rng.uniform(1.6, 2.8), rng.uniform(2.8, 4.5), rng.uniform(4.5, 8)]) * (0.5 + 0.5 * e)
        rb = hw * rng.uniform(1.15, 1.4)                  # 底部圆头
        sway = hw * rng.uniform(-0.4, 0.4)
        # 一条连续轮廓：顶部和墨带融成一片，中段略收，底部平滑地鼓成圆头
        total = L + rb                              # 从墨带到圆头最底端
        a = rb * 1.05 / total                       # 圆头沿竖直方向的半轴（归一化）
        sc = 1 - a

        def center(t, x=x, y0=y0, total=total, sway=sway):
            return x + sway * t * t, y0 + total * t

        def width(t, hw=hw, rb=rb, sc=sc, a=a):
            body = hw * (0.85 + 1.4 * max(0.0, 1 - t / 0.35) ** 2) if t <= sc else 0.0
            bulb = rb * math.sqrt(max(0.0, 1 - ((t - sc) / a) ** 2))
            return _softmax(body, bulb)
        d.append(_limb(center, width, 22))
        # 让墨流顶端埋进墨带里
        d.append(_circle(x, y0, hw * 1.6))
        # 小一点的墨滴挂在旁边
        if rng.random() < 0.35:
            sx = x + rng.choice([-1, 1]) * hw * rng.uniform(1.8, 2.6)
            sr = hw * rng.uniform(0.5, 0.75)
            d.append(_circle(sx, base * 0.9 + sr * rng.uniform(0.8, 1.6), sr))
    # 散落的圆墨点：越往下越小
    for _ in range(rng.randint(2, 5)):
        t = rng.random()
        r = w * (0.03 * (1 - t) + 0.012)
        x, y = rng.uniform(r, w * 0.7), base + h * (0.12 + 0.35 * t)
        if y + r < h:
            d.append(_circle(x, y, r))
    return d


def drip_svg(paths, w=DRIP_W, h=DRIP_H):
    return "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d'>%s</svg>" % (
        w, h, ''.join("<path d='%s'/>" % p for p in paths))


DRIP_SEEDS = [5, 17, 29, 41]


def splat(spec, size=SIZE):
    seed, style = spec
    return {'blob': blob_splat, 'flow': flow_splat, 'ink': ink_splat}.get(style, spray_splat)(seed, size)


def splat_svg(sp, size=SIZE):
    paths = ''.join("<path d='%s'/>" % p for p in sp['d'])
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d'>"
            "<mask id='m'><rect width='%d' height='%d' fill='white'/><path d='%s' fill='black'/></mask>"
            "<g mask='url(#m)'>%s</g></svg>") % (size, size, size, size, sp['s'], paths)


def _c(cx, cy, r):
    """圆 -> 路径（canvas 的 Path2D 和 SVG 都能用）"""
    return 'M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 %s 0' % (_f(cx - r), _f(cy), _f(r), _f(r), _f(2 * r), _f(r), _f(r), _f(-2 * r))


_SQ = ("M16 1.5C12 4.6 7.6 8.6 3.6 13.4c-.5.6-.1 1.4.7 1.4H9c0 3.2.2 6.2.8 8.7h12.4c.6-2.5.8-5.5.8-8.7h4.7"
       "c.8 0 1.2-.8.7-1.4C24.4 8.6 20 4.6 16 1.5zM11.3 23.5v6M14.7 23.5v4.5M17.3 23.5v4.5M20.7 23.5v6")
_OCTO = "M0 14a14 14 0 0 1 28 0v8q-3.5 4-7 0q-3.5 4-7 0q-3.5 4-7 0q-3.5 4-7 0z"
# 涂鸦贴纸纹理（320×320 平铺，只描边）：每项 [平移x, 平移y, 旋转角度, 缩放, 线宽, 路径]
DOODLE = [
    [18, 20, 0, 2.2, 1.3, _SQ],
    [210, 170, -24, 1.6, 1.8, _SQ],
    [150, 30, 12, 1.9, 1.6, _OCTO + _c(9, 13, 3) + _c(19, 13, 3)],
    [40, 220, -15, 1.4, 2.1, _OCTO],
    [0, 0, 0, 1, 3, _c(262, 58, 16) + _c(266, 60, 6)],
    [0, 0, 0, 1, 3, 'M118 140l6 13 14 2-10 10 2 14-12-7-12 7 2-14-10-10 14-2z'],
    [0, 0, 0, 1, 3, 'M240 262l8 18h32l8-18-14 9-10-14-10 14z'],
    [0, 0, 0, 1, 3, 'M20 150q10-10 20 0t20 0t20 0M260 120l14-10 6 14 14-10'],
    [0, 0, 0, 1, 3, 'M128 270c10-14 26-14 36 0' + _c(100, 60, 4) + _c(300, 220, 3) + _c(190, 120, 3) + _c(70, 300, 4)],
    [0, 0, 0, 1, 3, 'M95 95c8-8 20-2 18 8 6 2 6 12-2 13-2 9-14 9-16 1-9 1-11-12-3-14-4-4-2-10 3-8z'],
]


def doodle_svg(color):
    """网页 CSS 背景用的涂鸦纹理（结果图在 canvas 里用同一份 DOODLE 数据直接描线）"""
    s = ("<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320' viewBox='0 0 320 320'>"
         "<g fill='none' stroke='%s' stroke-linecap='round' stroke-linejoin='round'>") % color
    for tx, ty, rot, sc, w, d in DOODLE:
        tf = 'translate(%s %s) rotate(%s) scale(%s)' % (tx, ty, rot, sc)
        s += "<path transform='%s' stroke-width='%s' d='%s'/>" % (tf, w, d)
    return s + "</g></svg>"


def data_uri(svg):
    return 'data:image/svg+xml,' + (svg.replace('%', '%25').replace('#', '%23').replace('<', '%3C')
                                    .replace('>', '%3E').replace('"', "'"))


# 前四个用于网页（角落、卡片），全部用于结果图背景
SEEDS = [(1, 'ink'), (2, 'ink'), (5, 'ink'), (7, 'ink'), (9, 'ink'), (13, 'ink'), (3, 'flow'), (11, 'blob')]
