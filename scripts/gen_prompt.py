#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Low-Poly 等距微缩景 提示词生成器（Polygon Runway 风格）

设计原则：**不另存一份模板**。
所有骨架文本直接从 SKILL.md §3 的 fenced block 解析，槽位替换后输出。
这样 SKILL.md 始终是唯一真源，杜绝"两处各存一份 → 必然漂移"（2026-10-06 P0-3 教训）。

用法:
    python3 gen_prompt.py --subject "蒙德风车小镇"
    python3 gen_prompt.py --subject "赛博朋克面馆" --container box --palette B --time night --platform mj --out en
    python3 gen_prompt.py --check "/path/to/generated.png"
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SKILL = os.path.join(PROJ, 'SKILL.md')

# ---------------- 槽位取值表（与 SKILL.md §2/§4 保持一致） ----------------
CONTAINER = {
    'plot': ('整个场景被整整齐齐切成一块厚实的方形底板，厚度约为主体的十分之一，边缘做一到两级台阶，侧壁是几块大岩体的切面，不做密集横向条纹，底部齐平',
             'cleanly cut into one thick square slab, thickness about one tenth of the subject, one or two shallow steps at the rim, side walls show a few large rock facets rather than dense horizontal layers, bottom flush'),
    'box': ('房间盒式切角微缩景，两面外墙为半高墙体，另两面朝向观众敞开，顶部敞开只留一圈檐口，底部是一级简洁的木质台基，不做多层台阶',
            'inside a corner-room cutaway box, two outer walls kept at half height, two sides open to the viewer, open top with only a rim cornice, one plain wooden plinth, no multi-tier steps'),
    'organic': ('地块为有机起伏的轮廓，边缘不规则但底部齐平，底板厚度约为主体的十分之一',
                'an organically contoured plot with irregular edges but a flush bottom, sitting on a stone base'),
    'broken': ('主地块外散落几块小平台，像舞台延展台，主地块底部齐平',
               'a main plot with a few small scattered platforms extending outward like stage risers, main plot bottom flush'),
}
PALETTE = {
    'A': ('深蓝 #1B3A5C + 青 #2E7C8F（蓝青冷调，默认）', 'deep blue #1B3A5C and teal #2E7C8F'),
    'B': ('藏青 #10152A + 紫 #3A2A5C（深夜霓虹）', 'navy #10152A and violet #3A2A5C'),
    'C': ('赭石 #8A5A3B + 橄榄灰绿 #6B7A5A（暖秋）', 'ochre #8A5A3B and olive grey-green #6B7A5A'),
    'D': ('灰褐 #6E6560 + 铁锈 #8C5A3C（废土灰）', 'taupe #6E6560 and rust #8C5A3C'),
    'E': ('冰蓝 #A8C8DC + 蓝紫 #5A6B9A（冰雪）', 'ice blue #A8C8DC and blue-violet #5A6B9A'),
}
ACCENT = {  # (中文, English)
    'orange': ('暖橙 #FF9A4D', 'warm orange #FF9A4D'),
    'magenta': ('品红 #FF3D8B', 'magenta #FF3D8B'),
    'red': ('朱红 #D94F3D', 'vermilion #D94F3D'),
    'gold': ('金黄 #FFD07A', 'warm gold #FFD07A'),
    # 2026-10-07 一致性审计补齐：§4 令牌强调色中真源已定义、脚本原先缺失的两色
    'lime': ('荧光黄绿 #B8D13F', 'lime green #B8D13F'),   # 令牌 D 废土灰的强调色
    'cyan': ('青 #00E5D0', 'cyan #00E5D0'),               # 令牌 B 深夜霓虹的第二强调色
}
TIME = {'day': ('白天柔光', 'soft daylight'), 'golden': ('黄金时刻暖光', 'golden hour warm light'),
        'dusk': ('黄昏柔光', 'dusk light'), 'night': ('夜晚', 'night')}
# v3：背景不再是固定灰，改成「同色系派生」——原作 364 张的背景几乎全是与主体同色系的彩色渐变
BG = {'dark': ('同色系深色调垂直渐变，明度比主体低三到五成', 'same-hue dark vertical gradient, 30-50% darker than the subject'),
      'light': ('同色系浅色调垂直渐变，明度比主体低一到两成', 'same-hue light vertical gradient, 10-20% darker than the subject'),
      'mid': ('同色系中间调垂直渐变，明度比主体低两到三成', 'same-hue mid-tone vertical gradient, 20-30% darker than the subject'),
      'sunset': ('暖橙粉的垂直渐变', 'warm orange-pink vertical gradient'),
      'bright': ('浅暖灰到淡米白的垂直渐变，明度接近主体，整体明亮', 'light warm-grey to cream vertical gradient, close to subject in value, overall bright')}
GLOW = {'day': '窗灯与招牌有轻微光晕', 'golden': '窗灯与招牌有暖色光晕',
        'dusk': '窗灯与招牌有暖色光晕', 'night': '窗灯、灯笼与霓虹有暖色发光'}
PLATFORM_NOTE = {
    'doubao': '豆包/Seedream/即梦：不要写英文参数；无独立负面栏 —— 负面约束已织入正文，且"禁浮空岛"等已写成强肯定句放靠前；已默认注入 §11 补丁（治发灰/黏土感/暗角失效），`--patch off` 可关闭。',
    'mj': 'Midjourney：末尾加 ` --ar 4:3 --style raw --s 200`；`--style raw` 必加，否则 MJ 会自作主张加电影感。',
    'flux': 'Flux：去掉诗意形容，只留字面描述（写"冷蓝环境光 + 暖橙窗灯"，别写"忧郁氛围"）。',
    'sd': 'SD/SDXL：可用权重语法加强关键项，例如 `(orthographic projection:1.3)`；负面词对 SD 影响极大，务必带上。',
}
PLATFORM_OUT = {'doubao': 'zh', 'mj': 'en', 'flux': 'en', 'sd': 'en'}

BASELINE = {  # Polygon Runway 实测基准（364 张筛选样本，与 check() 同代码路径全量复跑）
    # chroma = 全像素 (max−min) 均值 —— **彩度**，不是 HSV 饱和度 S=(max−min)/max（后者实测 0.4645）
    # ⚠️ 旧值 'sat': 0.449 是无源遗留值：与彩度 0.2402、HSV 饱和度 0.4645 **两种口径都不符**，2026-10-07 作废
    'chroma': 0.2402, 'val': 0.437, 'cool': 71.8, 'green': 2.2,
    'hiwarm': 66.1, 'locool': 81.9, 'vig': 0.165, 'fill': 42.0,
    # 元素预算 / 拥挤度（2026-10-07 新增）：抓"参考图元素太多 → 元素塞满画面 → 每个元素像素预算被摊薄"
    # 这类问题**不会**让高频细节密度下降（反而更高），必须用这两个指标才看得见
    'crowd': 30.02, 'even': 17.26,
}


def block_after(marker, text):
    """取 marker 之后第一个 fenced block 的正文（剥离语言标记）。"""
    i = text.find(marker)
    if i < 0:
        return ''
    j = text.find('```', i)
    if j < 0:
        return ''
    k = text.find('```', j + 3)
    if k < 0:
        return ''
    body = text[j + 3:k].strip('\n')
    lines = body.split('\n')
    if lines and re.match(r'^[A-Za-z0-9_+-]{0,12}$', lines[0].strip()):
        lines = lines[1:]
    return '\n'.join(lines).strip()


def apply_patch(body, patch):
    """按 SKILL.md §11 的补丁规则改写骨架（真源只有一处，不另存模板）。

    规则行格式： OP|ANCHOR|TEXT
      INSERT_AFTER  在包含 ANCHOR 的那一行之后插入一行 TEXT
      REPLACE_SUBSTR  把 ANCHOR 替换成 TEXT
    补丁在槽位替换**之前**执行，锚点用 [SUBJECT] / [GLOW] 等模板常量。
    """
    applied = 0
    missing = []
    for raw in patch.split('\n'):
        line = raw.strip()
        if not line or line.count('|') < 2:
            continue
        op, anchor, text = line.split('|', 2)
        op = op.strip()
        if op == 'INSERT_AFTER':
            lines = body.split('\n')
            hit = -1
            for i, l in enumerate(lines):
                if anchor in l:
                    hit = i
                    break
            if hit < 0:
                missing.append(anchor)
                continue
            lines.insert(hit + 1, text)
            body = '\n'.join(lines)
            applied += 1
        elif op == 'REPLACE_SUBSTR':
            if anchor not in body:
                missing.append(anchor)
                continue
            body = body.replace(anchor, text)
            applied += 1
        else:
            missing.append('未知操作 %s' % op)
    return body, applied, missing


VARY = {  # 结构化 diff：每次只变一个变量轴（对齐报告 §8 方法论）
    'palette': list(PALETTE), 'accent': list(ACCENT), 'time': list(TIME),
    'bg': list(BG), 'container': list(CONTAINER),
}


def build(args):
    if not os.path.exists(SKILL):
        sys.exit('找不到真源 SKILL.md: %s' % SKILL)
    text = open(SKILL, encoding='utf-8').read()

    zh = block_after('### 3.1', text)
    zh_neg = block_after('### 3.2', text)
    en = block_after('### 3.3', text)
    en_neg = block_after('### 3.4', text)
    if not (zh and en):
        sys.exit('SKILL.md §3 结构变了（找不到 3.1/3.3 的代码块），请检查真源')

    t_cn, t_en = TIME[args.time]
    b_cn, b_en = BG[args.bg]
    p_cn, p_en = PALETTE[args.palette]
    c_cn, c_en = CONTAINER[args.container]

    # §11 平台补丁（真源解析，锚点用模板常量 → 必须在槽位替换之前注入）
    patch_zh = block_after('### 11.1', text)
    patch_en = block_after('### 11.2', text)
    want_patch = (args.patch == 'on') or (args.patch == 'auto' and args.platform == 'doubao')
    patch_report = ''
    if want_patch:
        zh, n1, miss1 = apply_patch(zh, patch_zh)
        en, n2, miss2 = apply_patch(en, patch_en)
        patch_report = '已注入 §11 补丁：中文 %d 条 / 英文 %d 条' % (n1, n2)
        for m in (miss1 + miss2):
            patch_report += '；⚠️ 锚点失效: %s' % m
        # --allow-candy：只摘掉「禁粉彩/禁浅色」这几句纠偏，其余补丁全部保留。
        # 用途：马卡龙、糖果、梦核等高明度参考图。默认关（保持 Polygon Runway 的降饱和纠偏）。
        if args.allow_candy:
            for frag in ('不要粉彩马卡龙淡色，', '避免粉彩马卡龙色调，'):
                zh = zh.replace(frag, '')
            for frag in ('no pastel macaron palette, ', 'no pastel macaron tones, ',
                         'no large near-white areas,'):
                en = en.replace(frag, '')
            patch_report += '；🍬 已放开粉彩与浅色限制（--allow-candy）'

    sub_zh = {
        '[SUBJECT]': args.subject, '[CONTAINER]': c_cn, '[PALETTE]': p_cn,
        '[ACCENT]': ACCENT[args.accent][0], '[TIME]': t_cn, '[BG]': b_cn, '[GLOW]': GLOW[args.time],
    }
    sub_en = {
        '[SUBJECT]': args.subject, '[CONTAINER_EN]': c_en, '[PALETTE]': p_en,
        '[ACCENT]': ACCENT[args.accent][1], '[TIME]': t_en, '[BG]': b_en,
    }
    out = []
    if args.out == 'zh':
        body = zh
        for k, v in sub_zh.items():
            body = body.replace(k, v)
        out.append('【中文提示词 · %s】' % args.platform)
        out.append(body)
        if args.with_negative:
            out.append('\n【负面词（豆包等无负面栏平台：把关键项织进正文即可）】')
            out.append(zh_neg)
    else:
        body = en
        for k, v in sub_en.items():
            body = body.replace(k, v)
        out.append('[EN prompt · %s]' % args.platform)
        out.append(body)
        if args.platform == 'mj':
            body += ' --ar 4:3 --style raw --s 200'
            out[-1] = body
        if args.with_negative:
            out.append('\n[Negative]')
            out.append(en_neg)
    if patch_report:
        out.append('\n【平台补丁】' + patch_report)
    out.append('\n【平台要点】' + PLATFORM_NOTE[args.platform])
    out.append('\n【本轮槽位】subject=%s | container=%s | palette=%s | accent=%s | time=%s | bg=%s'
               % (args.subject, args.container, args.palette, args.accent, args.time, args.bg))
    out.append('\n【自检 5 项】平行边是否仍平行 · 暗部是否冷色 · 有无景深虚化 · 强调色≤10% · 绿色是否已降为偏青灰绿')
    return '\n'.join(out)


def check(path):
    """对照 PR 基准测量生成图，输出偏差项。"""
    # 本环境的 numpy/PIL 装在 /usr/bin/python3（WorkBuddy 的 python3 可能没有）
    SYSTEM_PY = '/usr/bin/python3'
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        if os.path.exists(SYSTEM_PY) and os.path.realpath(sys.executable) != os.path.realpath(SYSTEM_PY):
            os.execv(SYSTEM_PY, [SYSTEM_PY, os.path.abspath(__file__), '--check', path])
        sys.exit('需要 numpy / PIL（可显式用 /usr/bin/python3 运行）')
    if not os.path.exists(path):
        sys.exit('找不到图片: %s' % path)

    def hsv(a):
        mx = a.max(2); mn = a.min(2); d = mx - mn
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        h = np.zeros_like(mx); m = d > 1e-6
        i = (mx == r) & m; h[i] = ((g - b)[i] / d[i]) % 6
        i = (mx == g) & m & ~i; h[i] = ((b - r)[i] / d[i]) + 2
        i = (mx == b) & m & ~i; h[i] = ((r - g)[i] / d[i]) + 4
        return h * 60.0, (mx + mn) / 2.0, d

    im = Image.open(path).convert('RGB')
    W, H = im.size
    sm = im.resize((320, max(1, int(320 * H / W)))) if W >= H else im.resize((max(1, int(320 * W / H)), 320))
    a = np.asarray(sm).astype(np.float32) / 255.0
    h, v, s = hsv(a)
    hh = h[s > 0.10]; vv = v[s > 0.10]
    cool = ((hh >= 150) & (hh < 330)).mean() * 100
    green = ((hh >= 70) & (hh < 160)).mean() * 100
    hi = vv >= np.percentile(vv, 98)
    hiwarm = (((hh[hi] % 360) >= 300) | ((hh[hi] % 360) <= 70)).mean() * 100
    lo = vv <= np.percentile(vv, 20)
    locool = ((hh[lo] >= 150) & (hh[lo] < 330)).mean() * 100
    Hs, Ws = v.shape
    k = max(2, Hs // 10); kw = max(2, Ws // 10)
    corners = np.concatenate([v[:k, :kw].ravel(), v[:k, -kw:].ravel(),
                              v[-k:, :kw].ravel(), v[-k:, -kw:].ravel()])
    center = v[Hs // 2 - 16:Hs // 2 + 16, Ws // 2 - 21:Ws // 2 + 21].ravel()
    vig = center.mean() - corners.mean()
    bg = np.median(np.concatenate([a[:4].reshape(-1, 3), a[:, :4].reshape(-1, 3),
                                   a[:, -4:].reshape(-1, 3)]), axis=0)
    mask = np.linalg.norm(a - bg, axis=2) > 0.30
    fill = mask.mean() * 100
    rows = mask.mean(1)
    peak = rows.max() * 100; peakpos = float(np.argmax(rows) / len(rows)) * 100
    bottom = rows[-max(1, len(rows) // 10):].mean() * 100
    top = rows[:max(1, len(rows) // 10)].mean() * 100

    # 元素预算 / 拥挤度：中心边缘密度 crowd + 边缘均匀度 even
    # 机理：参考图元素多 → 模型把元素全塞进地块 → 中心边缘密集、边缘均匀铺满 →
    #       每个元素分到的像素预算被摊薄 → "元素级细节不可辨识"（主观：细节不行）
    gg = a.mean(2)
    gx = np.zeros_like(gg); gy = np.zeros_like(gg)
    gx[:, 1:-1] = gg[:, 2:] - gg[:, :-2]
    gy[1:-1, :] = gg[2:, :] - gg[:-2, :]
    emag = np.sqrt(gx * gx + gy * gy) > 0.12
    eh, ew = emag.shape
    cy, cx = eh // 2, ew // 2
    crowd = float(emag[cy - eh // 4:cy + eh // 4, cx - ew // 4:cx + ew // 4].mean() * 100)
    bs = 16
    blocks = emag[:eh // bs * bs, :ew // bs * bs].reshape(eh // bs, bs, ew // bs, bs).mean((1, 3))
    even = float(blocks.std() * 100)

    # s = max−min（彩度 chroma），v = (max+min)/2（HSL 明度）；两者都是全像素均值
    got = dict(chroma=s.mean(), val=v.mean(), cool=cool, green=green,
               hiwarm=hiwarm, locool=locool, vig=vig, fill=fill,
               crowd=crowd, even=even)
    print('== 生成图质检：%s  (%dx%d, 画幅 %.3f) ==' % (os.path.basename(path), W, H, W / float(H)))
    print('   口径：chroma = 全像素 (max−min) 均值；val = 全像素 (max+min)/2 均值')
    print('%-10s %10s %10s   %s' % ('指标', 'PR基准', '实测', '判定'))
    # (容差, 偏低提示, 偏高提示)；空串 = 该方向不给提示。提示必须分方向，否则会反着说
    rules = {
        'chroma': (0.08, '偏低=画面发灰寡淡', '偏高=艳俗塑料'),
        'val':    (0.12, '偏低=整体过暗', '偏高=过曝发白'),
        'cool':   (15.0, '偏低=冷调丢失、偏暖', '偏高=冷过头、偏青'),
        'green':  (6.0, '', '偏高=绿色超标、被参考图内容色污染'),
        'hiwarm': (25.0, '偏低=顶部暖光不足', '偏高=顶部亮晕失控、高光过暖'),
        'locool': (12.0, '偏低=暗部不冷（灵魂规律丢了）', '偏高=暗部过冷、发蓝'),
        'vig':    (0.09, '偏低=暗角没生效、中心亮晕不足', '偏高=暗角过重'),
        'fill':   (16.0, '偏低=主体过小、留白过多', '偏高=主体占比过大、留白不足'),
        'crowd':  (10.6, '偏低=画面偏空、结构不足', '偏高=中心被小元素塞满、每元素像素预算不足 → 减少元素数'),
        'even':   (4.6, '', '偏高=边缘均匀铺满、缺留白层级 → 参考图元素过多，砍到 8–10 件'),
    }
    for key, (tol, lo_hint, hi_hint) in rules.items():
        b = BASELINE[key]; g = got[key]
        delta = abs(g - b)
        flag = 'OK' if delta <= tol else ('偏高' if g > b else '偏低')
        hint = (hi_hint if g > b else lo_hint) if delta > tol else ''
        extra = ('  <- ' + hint) if hint else ''
        print('%-10s %10.3f %10.3f   %s%s' % (key, b, g, flag, extra))
    print('\n剖面：峰值 %.1f%% @ %.0f%% 高度（基准 46.9%% @ 56%%）| 底:顶 = %.2f（基准 ~2.1，该比值口径敏感，仅作参考）'
          % (peak, peakpos, bottom / max(top, 0.5)))
    print('画幅 %s  %s' % ('%.3f' % (W / float(H)), 'OK（目标 1.333 = 4:3）' if abs(W / float(H) - 1.333) < 0.02 else '偏离 4:3'))


def main():
    ap = argparse.ArgumentParser(description='Low-Poly 等距微缩景提示词生成器')
    ap.add_argument('subject_pos', nargs='?', default=None, help='题材（位置参数，等价 --subject）')
    ap.add_argument('--subject', default=None)
    ap.add_argument('--container', default='plot', choices=sorted(CONTAINER))
    ap.add_argument('--palette', default='A', choices=sorted(PALETTE))
    ap.add_argument('--accent', default='orange', choices=sorted(ACCENT))
    ap.add_argument('--time', default='day', choices=sorted(TIME))
    ap.add_argument('--bg', default='dark', choices=sorted(BG))
    ap.add_argument('--platform', default='doubao', choices=sorted(PLATFORM_NOTE))
    ap.add_argument('--patch', default='auto', choices=['auto', 'on', 'off'],
                    help='§11 平台补丁注入：auto=仅 doubao 注入（默认）| on=强制 | off=关闭')
    ap.add_argument('--allow-candy', action='store_true',
                    help='放开粉彩与浅色限制（只摘掉补丁里禁马卡龙/禁大面积浅色的三句，其余保留）。'
                         '用于马卡龙、糖果、梦核等高明度参考图；默认关，保持 Polygon Runway 的降饱和纠偏')
    ap.add_argument('--variants', type=int, default=0,
                    help='结构化 diff：一次输出 N 个变体（每轮只变一个变量轴，配合 --vary 使用）')
    ap.add_argument('--vary', default='palette', choices=sorted(VARY),
                    help='变体所变的轴（默认 palette）')
    ap.add_argument('--out', default=None, help='zh|en，默认按平台推断')
    ap.add_argument('--no-negative', action='store_true')
    ap.add_argument('--check', default=None, metavar='IMAGE', help='对生成图做质检，不生成提示词')
    args = ap.parse_args()

    if args.check:
        check(args.check)
        return
    args.subject = args.subject or args.subject_pos
    if not args.subject:
        print('缺少题材。可用槽位：')
        print('  --subject   "蒙德风车小镇"（必填）')
        print('  --container plot|box|organic|broken  默认 plot（露天岛屿）/ box=切角房间盒')
        print('  --palette   A蓝青冷调 B深夜霓虹 C暖秋 D废土灰 E冰雪  默认 A')
        print('  --accent    orange|magenta|red|gold|lime|cyan  默认 orange（lime/cyan 为 §4 令牌 D/B 专属强调色）')
        print('  --time      day|golden|dusk|night  默认 day')
        print('  --bg        dark|light|mid|sunset  默认 dark')
        print('  --platform  doubao|mj|flux|sd  默认 doubao')
        print('  --check     <图片路径>  对生成图做质检')
        print('\n例：python3 gen_prompt.py --subject "蒙德风车小镇" --time dusk --platform doubao')
        return
    args.out = args.out or PLATFORM_OUT[args.platform]
    args.with_negative = not args.no_negative
    if args.variants and args.variants > 1:
        vals = VARY[args.vary][:args.variants]
        print('== 结构化 diff：固定其他变量，仅轮换 --%s（%s）==\n' % (args.vary, ' / '.join(vals)))
        for v in vals:
            sub = argparse.Namespace(**vars(args))
            setattr(sub, args.vary, v)
            body = build(sub)
            print('#' * 12 + ' 变体 %s=%s ' % (args.vary, v) + '#' * 12)
            print(body.split('\n【平台要点】')[0])
            print()
        print('提示：出图后用 `--check` 逐张质检，按"每轮只改一个变量"的 diff 法判断该轴的真实影响。')
        return
    print(build(args))


if __name__ == '__main__':
    main()
