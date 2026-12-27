#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""真源（SKILL.md 槽位表）↔ 生成器脚本字典 一致性审计。

纪律：**只报告差异，不修改真源**。
SKILL.md 是唯一真源；本脚本把 §2 / §4 / §12.2 的槽位表抽出来，
与 gen_prompt.py / gen_video_prompt.py 里的 Python 字典逐项对照，
列出「真源有但脚本没有」与「脚本有但真源未单列」两类差异。

用法:
    python3 scripts/consistency_audit.py            # 人读报告
    python3 scripts/consistency_audit.py --json     # 机器可读
"""
import argparse
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SKILL = os.path.join(PROJ, 'SKILL.md')


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def clean(s):
    """剥掉 markdown 修饰，留纯文本。"""
    s = s.replace('**', '').replace('`', '').strip()
    s = re.sub(r'\s+', ' ', s)
    return s


def table_rows(text, marker):
    """取 marker 之后连续的第一个 markdown 表格（含表头），返回 list[list[cell]]。"""
    i = text.find(marker)
    if i < 0:
        return []
    rows, started = [], False
    for raw in text[i:].split('\n'):
        line = raw.strip()
        if line.startswith('|'):
            rows.append([clean(c) for c in line.strip('|').split('|')])
            started = True
        elif started:
            break
    return rows


def slot_choices(text, marker, slot):
    """从 §2/§12.2 的槽位表里取某个槽位的「可选值」单元格原文。"""
    for r in table_rows(text, marker):
        if len(r) >= 3 and slot in r[0]:
            return r[2]
    return ''


def split_choices(cell, keep_paren=False):
    """把「A x（…）/ B y / C z」切成条目列表。

    keep_paren=True 时保留括号内的子形态说明（用于 [CONTAINER]：
    真源把「有机轮廓 / 夜景破碎延伸」写成 A 原型括号内的子形态）。
    """
    if not keep_paren:
        cell = re.sub(r'（[^）]*）', '', cell)
    parts = [clean(p) for p in cell.split('/')]
    return [p for p in parts if p]


def norm(s):
    """归一化：去空白、去标点，便于中文子串匹配。"""
    return re.sub(r'[\s，,、·。．\.\-—]', '', s or '')


# 轴定义：真源槽位 → 脚本字典 + 规范值的中文指纹（用于把脚本 key 对齐到真源中文条目）
AXES = [
    dict(slot='[TIME]', marker='## 2. 变量轴', dictname='TIME',
         zh={'day': '白天', 'golden': '黄金时刻', 'dusk': '黄昏', 'night': '夜晚'}),
    dict(slot='[BG]', marker='## 2. 变量轴', dictname='BG',
         zh={'dark': '深色', 'light': '浅色', 'mid': '中灰', 'sunset': '暖橙粉'}),
    dict(slot='[ACCENT]', marker='## 2. 变量轴', dictname='ACCENT', hex_align=True,
         zh={'orange': '暖橙', 'magenta': '品红', 'red': '朱红', 'gold': '金黄',
             'lime': '荧光黄绿', 'cyan': '青'}),
    dict(slot='[CONTAINER]', marker='## 2. 变量轴', dictname='CONTAINER', keep_paren=True,
         zh={'plot': '露天岛屿', 'box': '切角房间盒', 'organic': '有机轮廓', 'broken': '破碎延伸'}),
    dict(slot='[CAM]', marker='### 12.2', dictname='CAM',
         zh={'lock': 'lock', 'drift': 'drift', 'orbit': 'orbit'}),
    dict(slot='[SUBMOTION]', marker='### 12.2', dictname='SUB',
         zh={'leaves': 'leaves', 'water': 'water', 'smoke': 'smoke', 'none': 'none'}),
    dict(slot='[MOOD]', marker='### 12.2', dictname='MOOD',
         zh={'breathe': 'breathe', 'flicker': 'flicker', 'steady': 'steady'}),
]

# 无脚本字典的真源槽位（应报告为「真源有、生成器未接入」）
# 2026-10-07：[BASE] / [AR] 属死槽位（§2 声明但 §3 骨架无替换位），已从 §2 删除，故不再列入。
# [PALETTE] 在 §3 骨架中有替换位，不会触发；保留在清单里仅作占位说明。
UNWIRED = ['[PALETTE]']


def life_types_from_skill(text):
    """§12.2「主生命源词库」表的「型」列 → 生命源类型列表。

    只取紧跟在标记之后的**第一张**表，避免把后续章节（§12.3/§12.5）的表也算进来。
    """
    types = []
    for cells in table_rows(text, '**主生命源词库**'):
        if not cells or '写法' in cells[0]:
            continue
        if set(cells[0]) <= set('-: '):      # markdown 分隔行
            continue
        m = re.match(r'^(\w+)\s', cells[0])
        if m:
            types.append(m.group(1))
    return types


def palette_accents(text):
    """§4 配色令牌库表里出现过的强调色 hex 集合。"""
    rows = table_rows(text, '## 4. 配色令牌库')
    hexes = set()
    if len(rows) < 2:
        return hexes
    header = rows[0]
    col = 3 if len(header) > 3 else len(header) - 1
    for r in rows[1:]:
        if len(r) > col and re.search(r'#?[0-9A-Fa-f]{6}', r[col]):
            for h in re.findall(r'#([0-9A-Fa-f]{6})', r[col]):
                hexes.add(h.upper())
    return hexes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()

    text = open(SKILL, encoding='utf-8').read()
    gen = load_module('gen_prompt', os.path.join(HERE, 'gen_prompt.py'))
    vid = load_module('gen_video_prompt', os.path.join(HERE, 'gen_video_prompt.py'))

    diffs = []      # 差异条目
    matrix = []     # 全量对照

    hex_src = palette_accents(text)   # §4 令牌强调色 hex（供 [ACCENT] 交叉核对）

    for ax in AXES:
        src_vals = split_choices(slot_choices(text, ax['marker'], ax['slot']),
                                 keep_paren=ax.get('keep_paren', False))
        d = getattr(gen, ax['dictname'], None) or getattr(vid, ax['dictname'], None)
        py_keys = list(d) if d else []
        src_norm = [norm(v) for v in src_vals]

        matched_src = set()
        py_only, hex_aligned = [], []
        for k in py_keys:
            fp = norm(ax['zh'].get(k, k))
            hit = next((i for i, sv in enumerate(src_norm) if fp and fp in sv), None)
            if hit is None:
                # 交叉核对：该键的 hex 若已在 §4 令牌表定义，则视为「真源已定义」（只是 §2 未单列）
                hexes = re.findall(r'#([0-9A-Fa-f]{6})', d[k][0]) if isinstance(d[k], tuple) else []
                if ax.get('hex_align') and hexes and all(h.upper() in hex_src for h in hexes):
                    hex_aligned.append(k)
                    continue
                py_only.append(k)
            else:
                matched_src.add(hit)
        src_only = [src_vals[i] for i in range(len(src_vals)) if i not in matched_src and src_vals[i]]

        matrix.append(dict(slot=ax['slot'], dict=ax['dictname'],
                           src=src_vals, py=py_keys, py_only=py_only, src_only=src_only,
                           hex_aligned=hex_aligned))
        for v in src_only:
            diffs.append(dict(slot=ax['slot'], kind='真源有·脚本缺', value=v,
                              note='脚本 %s 字典缺该取值' % ax['dictname']))
        for k in py_only:
            diffs.append(dict(slot=ax['slot'], kind='脚本有·真源未单列', value=k,
                              note='脚本 %s 多出该键（可能为真源括号内/子形态，或脚本扩展）' % ax['dictname']))
        for k in hex_aligned:
            diffs.append(dict(slot=ax['slot'], kind='脚本扩展·已对齐真源 §4',
                              value='%s (%s)' % (k, d[k][0]),
                              note='§2 未单列，但 §4 令牌表已定义该色（交叉核对通过，非缺陷）'))

    # 生命源：真源词库表 vs 脚本 LIFE
    life_src = life_types_from_skill(text)
    life_py = list(vid.LIFE)
    for t in life_src:
        if t not in life_py:
            diffs.append(dict(slot='[LIFE]', kind='真源有·脚本缺', value=t, note='脚本 LIFE 缺该型'))
    for k in life_py:
        if k not in life_src:
            diffs.append(dict(slot='[LIFE]', kind='脚本有·真源未单列', value=k,
                              note='脚本 LIFE 多出该键（自行标注为"辅助/无位移"）'))
    matrix.append(dict(slot='[LIFE]', dict='LIFE', src=life_src, py=life_py,
                       py_only=[k for k in life_py if k not in life_src],
                       src_only=[t for t in life_src if t not in life_py]))

    # 配色强调色 hex：真源 §4 每令牌强调色 vs 脚本 ACCENT
    hex_src = palette_accents(text)
    hex_py = {re.search(r'#([0-9A-Fa-f]{6})', v[0]).group(1).upper()
              for v in gen.ACCENT.values() if re.search(r'#([0-9A-Fa-f]{6})', v[0])}
    for h in sorted(hex_src - hex_py):
        diffs.append(dict(slot='[ACCENT]', kind='真源有·脚本缺', value='#%s' % h,
                          note='§4 令牌强调色，脚本 ACCENT 字典无此色'))
    for h in sorted(hex_py - hex_src):
        diffs.append(dict(slot='[ACCENT]', kind='脚本有·真源未单列', value='#%s' % h,
                          note='脚本 ACCENT 多出色'))

    # §4 存在「中性底」列 → 脚本 PALETTE 只有主色相 pair
    p_rows = table_rows(text, '## 4. 配色令牌库')
    p_header = p_rows[0] if p_rows else []
    if any('中性底' in c for c in p_header):
        pal_k = set()
        for v in gen.PALETTE.values():
            pal_k |= set(re.findall(r'#([0-9A-Fa-f]{6})', v[0]))
        mid_hex = set()
        col = [i for i, c in enumerate(p_header) if '中性底' in c]
        if col:
            for r in p_rows[1:]:
                if len(r) > col[0]:
                    mid_hex |= {h.upper() for h in re.findall(r'#([0-9A-Fa-f]{6})', r[col[0]])}
        missing = sorted(h for h in mid_hex if h not in {h.upper() for h in pal_k})
        if missing:
            diffs.append(dict(slot='[PALETTE]', kind='真源有·脚本缺',
                              value=' / '.join('#' + h for h in missing),
                              note='§4「中性底」（B 组主体固有色）未编码进脚本 PALETTE'))

    # 未接入生成器的真源槽位
    for slot in UNWIRED:
        in_tpl = slot in text.split('## 3. 提示词骨架')[1].split('## 4.')[0]
        declared = slot in slot_choices(text, '## 2. 变量轴', slot) or \
                   any(slot in r[0] for r in table_rows(text, '## 2. 变量轴'))
        if declared and not in_tpl:
            diffs.append(dict(slot=slot, kind='真源有·脚本未接入',
                              value='§2 已声明该槽位，但 §3 骨架与生成器均无对应替换位',
                              note='需改真源骨架才能接入 —— 本轮只报告不动真源'))

    if args.json:
        print(json.dumps(dict(diffs=diffs, matrix=matrix), ensure_ascii=False, indent=2))
        return

    print('=' * 78)
    print('真源 SKILL.md ↔ 生成器脚本 一致性审计（只报告，不改真源）')
    print('=' * 78)
    print('\n【1. 槽位对照矩阵】')
    for m in matrix:
        print('\n%s  (脚本字典 %s)' % (m['slot'], m['dict']))
        print('  真源可选值 : %s' % (' / '.join(m['src']) or '(未解析到)'))
        print('  脚本键     : %s' % (' / '.join(m['py']) or '(无)'))
        if m['src_only']:
            print('  ⚠ 真源有·脚本缺 : %s' % (' / '.join(m['src_only'])))
        if m['py_only']:
            print('  ⚠ 脚本有·真源未单列 : %s' % (' / '.join(m['py_only'])))
        if m.get('hex_aligned'):
            print('  ○ 脚本扩展（§4 已定义，§2 未单列） : %s' % (' / '.join(m['hex_aligned'])))
        if not m['src_only'] and not m['py_only']:
            print('  ✓ 一致')

    print('\n【2. 差异清单】共 %d 条' % len(diffs))
    if not diffs:
        print('  （无差异）')
    for i, d in enumerate(diffs, 1):
        print('%2d. [%s] %s → %s' % (i, d['slot'], d['kind'], d['value']))
        print('      %s' % d['note'])

    print('\n【3. 分级】')
    print('  A 明确遗漏（脚本缺真源已定义取值，可直接补）: %s'
          % ('、'.join('%s=%s' % (d['slot'], d['value']) for d in diffs
                       if d['kind'] == '真源有·脚本缺' and '未编码' not in d['note']) or '无'))
    print('  B 需改真源骨架才能收口（只报告）            : %s'
          % ('、'.join('%s' % d['slot'] for d in diffs if d['kind'] == '真源有·脚本未接入') or '无'))
    print('  C 脚本扩展（真源未单列，非缺陷）            : %s'
          % ('、'.join('%s=%s' % (d['slot'], d['value']) for d in diffs
                       if d['kind'] == '脚本有·真源未单列') or '无'))
    print('  D 脚本扩展·已与真源 §4 对齐（非缺陷）       : %s'
          % ('、'.join('%s=%s' % (d['slot'], d['value']) for d in diffs
                       if d['kind'] == '脚本扩展·已对齐真源 §4') or '无'))
    print('  E 真源有·脚本未编码（结构性，非取值遗漏）   : %s'
          % ('、'.join('%s=%s' % (d['slot'], d['value']) for d in diffs
                       if '未编码' in d['note']) or '无'))


if __name__ == '__main__':
    main()
