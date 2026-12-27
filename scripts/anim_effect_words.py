#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 Polygon Runway 的 178 个 `-Tutorial` 教学封面标题反推「作者动效词库」。

输入：本地存放 `*-Tutorial.mp4` 的目录（通过环境变量 LOWPOLY_ANIM_SRC 或第一个命令行参数传入，不入包）
输出：references/anim_effect_words.json

方法（可复现）：
  1. 取目录下所有含 `Tutorial` 的 mp4（当前 178 个），剥掉 `<id>_` 前缀与 `-Tutorial.mp4` 后缀；
  2. 按 `-` 切词，得到标题 token 序列（保留原始大小写归一为 TitleCase 比对）；
  3. 与 MOTION_LEXICON（动效语义词典，见下）逐词比对，命中即记一次；
  4. 统计每个词条的出现次数，并记录首个（字典序）示例文件名。

纪律：词典是**显式列举**的，不做模糊语义推断 —— 宁可少收，不可臆测。
额外输出 top_raw_tokens（全部原始 token 频次前 40），供读者核对无遗漏。
"""
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('LOWPOLY_ANIM_SRC', '')
OUT = os.path.join(PROJ, 'references', 'anim_effect_words.json')

# 动效语义词典：词条 → 类别。只收「与运动/动画主题相关」的词，
# 场景名词（Tavern / Castle / Room …）与 IP 名（Star-Wars / Cyberpunk …）不计。
MOTION_LEXICON = {
    # 形式标记：说明这是动画/循环，而非静帧
    'Animation': '形式标记', 'Animated': '形式标记', 'Loop': '形式标记', 'Motion': '形式标记',
    # 自然动效：风、植被、天气、光照
    'Wind': '自然动效', 'Tree': '自然动效', 'Leaves': '自然动效', 'Falling': '自然动效',
    'Clouds': '自然动效', 'Snow': '自然动效', 'Globe': '自然动效', 'Flower': '自然动效',
    'Glowing': '自然动效', 'Shroom': '自然动效', 'Beach': '自然动效',
    # 载具动效：行驶/靠泊/飞行
    'Boat': '载具动效', 'Docking': '载具动效', 'Car': '载具动效', 'Driving': '载具动效',
    'Airplane': '载具动效', 'Helicopter': '载具动效', 'Drone': '载具动效', 'UFO': '载具动效',
    # 机械动效：旋转/往复/机械装置
    'Cannon': '机械动效', 'Fire': '机械动效', 'Robot': '机械动效', 'Arm': '机械动效',
    'Clock': '机械动效', 'Watch': '机械动效', 'Gauge': '机械动效', 'Factory': '机械动效',
    'Switch': '机械动效', 'Battery': '机械动效', 'Chest': '机械动效', 'Trophy': '机械动效',
    # UI/产品动效：图标、标志、界面、屏幕
    'Logo': 'UI/产品动效', 'Icon': 'UI/产品动效', 'Visualizer': 'UI/产品动效',
    'Audio': 'UI/产品动效', 'Volume': 'UI/产品动效', 'Loading': 'UI/产品动效',
    'Product': 'UI/产品动效', 'Laptop': 'UI/产品动效', 'Phone': 'UI/产品动效',
    'Pattern': 'UI/产品动效', 'Alert': 'UI/产品动效',
    # 角色/互动动效：人物、乐器、道具
    'Game': '角色/互动', 'Guitar': '角色/互动', 'Piano': '角色/互动',
    'Haunted': '角色/互动', 'Lantern': '角色/互动', 'Cloth': '角色/互动',
}


def tokens_of(fname):
    """文件名 → 标题 token 列表。

    注意：极少数文件把 `Tutorial` 放在中间（如 `25474359_Product-Tutorial-Animation.mp4`），
    因此不能只剥结尾的 `-Tutorial.mp4`，要去扩展名后**剔除任意位置的 Tutorial token**。
    """
    stem = re.sub(r'\.mp4$', '', fname)
    stem = re.sub(r'^\d+_', '', stem)
    return [t for t in stem.split('-') if t and t != 'Tutorial']


def main():
    if not os.path.isdir(SRC):
        sys.exit('找不到素材目录: %s' % SRC)
    files = sorted(f for f in os.listdir(SRC) if 'Tutorial' in f and f.endswith('.mp4'))
    if not files:
        sys.exit('素材目录下没有 Tutorial 文件')

    cnt = Counter()
    example = {}
    raw = Counter()
    for f in files:
        for t in tokens_of(f):
            raw[t] += 1
            if t in MOTION_LEXICON:
                cnt[t] += 1
                example.setdefault(t, f)

    entries = [dict(word=w, count=c, example=example[w],
                    category=MOTION_LEXICON[w],
                    share_of_tutorials=round(c / float(len(files)) * 100, 1))
               for w, c in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))]

    data = dict(
        generated_from='Polygon Runway Dribbble 教学封面（-Tutorial）标题',
        source_dir=SRC,
        tutorial_count=len(files),
        method='剥 <id>_ 前缀与 -Tutorial.mp4 后缀 → 按 "-" 切词 → 与显式 MOTION_LEXICON 比对计数；'
               '不做模糊语义推断，场景名词与 IP 名不计入。',
        category_order=['形式标记', '自然动效', '载具动效', '机械动效', 'UI/产品动效', '角色/互动'],
        effect_words=entries,
        top_raw_tokens=[dict(token=t, count=c) for t, c in raw.most_common(40)],
    )
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write('\n')

    print('写入 %s' % OUT)
    print('Tutorial 标题数: %d ；命中词条: %d' % (len(files), len(entries)))
    print('%-14s %5s  %-10s %s' % ('词条', '次数', '类别', '示例'))
    for e in entries:
        print('%-14s %5d  %-10s %s' % (e['word'], e['count'], e['category'], e['example']))
    print('\n未命中词典的高频 token（供核对）：')
    miss = [(t, c) for t, c in raw.most_common(30) if t not in MOTION_LEXICON][:15]
    print('  ' + ' / '.join('%s×%d' % (t, c) for t, c in miss))


if __name__ == '__main__':
    main()
