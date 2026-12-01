# -*- coding: utf-8 -*-
"""把 64px 武器雪碧图做成“贴纸”风格：每把武器外面一圈平滑的白边和淡淡的投影。

在 4 倍超采样画布上做：放大图标 -> 用模糊+阈值把轮廓向外扩成圆滑的白边 -> 缩回目标尺寸，
这样白边是平滑曲线，没有锯齿。由 build.py 调用，输出 webp 字节。
"""
import io

from PIL import Image, ImageChops, ImageFilter

SRC_CELL = 64      # 原雪碧图单元格
CELL = 128         # 输出单元格（网页最大约 48px × 3 倍屏，结果图里会再放大）
ICON = 100         # 武器本体在单元格里的尺寸，四周留给白边和投影
OUTLINE = 6.5      # 白边宽度（输出像素）
SS = 4             # 超采样倍数
COLS, ROWS = 16, 10


def _levels(img, lo, hi):
    """把 lo~hi 之间拉伸到 0~255，用来把模糊后的边缘重新变锐利（但保留抗锯齿）"""
    lut = [0 if v <= lo else 255 if v >= hi else int((v - lo) * 255 / (hi - lo)) for v in range(256)]
    return img.point(lut)


def sticker(cell_img):
    W = CELL * SS
    # 原图边缘有半透明的暗色像素，放到白底上会变成噪点：先把透明度收紧
    cell_img = cell_img.copy()
    cell_img.putalpha(_levels(cell_img.getchannel('A'), 70, 170))
    icon = cell_img.resize((ICON * SS, ICON * SS), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    off = (W - ICON * SS) // 2
    canvas.paste(icon, (off, off), icon)
    alpha = canvas.getchannel('A')
    solid = _levels(alpha, 40, 90)
    # 向外扩：高斯模糊后取较低阈值 ≈ 圆形膨胀，边缘天然圆滑
    r = OUTLINE * SS
    grown = _levels(solid.filter(ImageFilter.GaussianBlur(r * 0.62)), 6, 30)
    # 再轻微模糊并收紧，得到干净的抗锯齿边
    edge = _levels(grown.filter(ImageFilter.GaussianBlur(SS * 0.9)), 100, 160)
    edge = ImageChops.lighter(edge, solid)
    # 投影
    shadow_a = edge.filter(ImageFilter.GaussianBlur(SS * 2.2)).point(lambda v: int(v * 0.45))
    out = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    shadow = Image.new('RGBA', (W, W), (0, 0, 0, 255))
    shadow.putalpha(shadow_a)
    out.alpha_composite(shadow, (0, int(SS * 2.2)))
    white = Image.new('RGBA', (W, W), (255, 255, 255, 255))
    white.putalpha(edge)
    out.alpha_composite(white)
    out.alpha_composite(canvas)
    return out.resize((CELL, CELL), Image.LANCZOS)


def sticker_sprite(src_path, quality=82):
    src = Image.open(src_path).convert('RGBA')
    sheet = Image.new('RGBA', (CELL * COLS, CELL * ROWS), (0, 0, 0, 0))
    for r in range(ROWS):
        for c in range(COLS):
            cell = src.crop((c * SRC_CELL, r * SRC_CELL, (c + 1) * SRC_CELL, (r + 1) * SRC_CELL))
            if cell.getchannel('A').getbbox() is None:
                continue
            sheet.alpha_composite(sticker(cell), (c * CELL, r * CELL))
    buf = io.BytesIO()
    sheet.save(buf, 'WEBP', quality=quality, method=6)
    return buf.getvalue(), sheet
