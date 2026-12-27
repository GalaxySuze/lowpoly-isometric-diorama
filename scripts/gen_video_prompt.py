#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
静帧转视频 提示词生成器（Polygon Runway 风格 · 基于 31 个原作动画 + 178 个 Tutorial 标题实证）

与 gen_prompt.py 同构：**不另存模板**，骨架文本从 SKILL.md §12.1 的 fenced block 解析，
槽位替换后输出 —— SKILL.md 始终是唯一真源（2026-10-06 P0-3 教训）。

用法:
    python3 gen_video_prompt.py --subject "林间魔女小屋…" --life fall --sub leaves --dur 6
    python3 gen_video_prompt.py --subject "湖心城堡小镇…" --life rotate --sub water --cam lock --platform jimeng
    python3 gen_video_prompt.py --list                      # 查看槽位词库
    python3 gen_video_prompt.py --check "<成片.mp4>"         # 量化运动能量，对照原作基准
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SKILL = os.path.join(PROJ, 'SKILL.md')

# ---------- 槽位取值表（与 SKILL.md §12.1/§12.2 保持一致）----------
CAM = {
    'lock': '相机完全固定不动，无推拉摇移，无变焦',
    'drift': '相机以极慢速度向前推进约百分之五，全程有轻微位移但无晃动',
    'orbit': '相机以极慢速度环绕约八度，主体始终完整在画面内',
}
# 主生命源：必须有可见位移；禁降幅词（2026-10-07 首版翻车教训）
LIFE = {
    'fall': '树叶与花瓣持续不断地从树冠飘落，旋转下坠并轻轻落地，全程不停',
    'rotate': '风车叶片持续匀速旋转，完整转过多圈，桨叶位置明显变化',
    'water': '溪流持续流动，水面波纹不断向岸边推移，瀑布持续倾泻',
    'boat': '小船在水面上持续航行前进，船尾不断拖出扩散的水波',
    'float': '云雾与萤火光点持续飘移上升，不断有新的光点浮现',
    'walk': '一个极小的角色剪影沿小径持续走过画面',
    'machine': '齿轮持续转动，传送带不停运转，活塞反复上下',
    'flicker': '窗灯与灯笼依次点亮并持续明暗脉动（仅作辅助，无位移）',
}
SUB = {
    'leaves': '树叶与灌木随风持续轻微摆动',
    'water': '水面持续泛起细密波纹',
    'smoke': '炊烟与雾气持续上升飘散',
    'none': '其余元素保持稳定',
}
MOOD = {
    'breathe': '窗灯与路灯的暖光缓慢呼吸，明暗轻微起伏',
    'flicker': '霓虹与招牌轻微闪烁',
    'steady': '光照恒定不变',
}
PLATFORM_NOTE = {
    'kling': '可灵：首帧传已定稿静帧（--check 通过的那张）；支持首尾帧模式时首尾传同一张 = 最稳 loop。',
    'jimeng': '即梦/Seedance：同上；负面约束织入正文，无独立负面栏。',
    'vidu': 'Vidu：中文骨架即可；若有 camera lock 参数可额外加上。',
    'runway': 'Runway：可加英文 `camera locked, static shot, loop` 强化；首帧同上。',
}
# 原作基准（2026-10-07 实测，见 SKILL.md §12.7）
BASELINE_VIDEO = {'diff': 0.0365, 'area': 14.2}      # 口径① 9 帧等距抽样（间隔≈1s，Windmill-Farm）
BASELINE_DENSE = {'fdiff': 0.0028, 'cover': 19.14}   # 口径② 逐帧密集（真实相邻帧差 / 运动覆盖并集）
PASS = {'diff': 0.025, 'area': 10.0}                 # 口径① 通过线（原实现，保留以保持历史可比）
PASS_DENSE = {'fdiff': 0.0015, 'cover': 4.0}         # 口径② 正式通过线（2026-10-07 主理人拍板采纳）
# 运动质量（2026-10-08 新增，抓「亮度脉动冒充位移」）：14 个固定机位原作实测标定
#   滞后比 = lag24帧差 / lag1帧差 —— 位移会持续累积（原作 p50≈10）；亮度脉动在 ~0.3s 内饱和（<5）
#   平坦能量占比 = 帧差落在无结构平坦区的比例 —— 位移只动边缘（原作 p50≈40）；闪烁弥散全区（>55）
BASELINE_QUAL = {'lagratio': 10.0, 'flat': 39.5}
PASS_QUAL = {'lagratio': 5.8, 'flatmax': 55.0}       # 原作 p25（下限）/ p75（上限）
# ⚠️ 口径① 的两个坑（2026-10-07 实测确认）：采样间隔 = 时长/9 → **跨时长不可比**；
#    且会奖励"全局缓慢漂移"（旧片真实运动覆盖 0.00%，却因漂移拿到 7.25% 面积分）。
#    故新增口径② 作为**主判据**：逐帧帧差（幅度）+ 运动覆盖（全片动过的像素占比）。


def block_after(marker, text):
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


def build(args):
    if not os.path.exists(SKILL):
        sys.exit('找不到真源 SKILL.md: %s' % SKILL)
    text = open(SKILL, encoding='utf-8').read()
    zh = block_after('### 12.1', text)
    neg = block_after('### 12.3', text)
    if not zh:
        sys.exit('SKILL.md §12.1 结构变了（找不到代码块），请检查真源')

    sub = {
        '[SUBJECT]': args.subject,
        '[CAM]': CAM[args.cam],
        # --life-text / --sub-text 可覆盖：词库条目是"通用型"，可能含本场景没有的名词
        # （如 water 条目自带"瀑布持续倾泻"，场景里没瀑布就会被模型凭空造出来）
        '[LIFE]': getattr(args, 'life_text', None) or LIFE.get(args.life, args.life),
        '[SUBMOTION]': getattr(args, 'sub_text', None) or SUB.get(args.sub, args.sub),
        '[MOOD]': MOOD.get(args.mood, args.mood),
        '[DUR]': str(args.dur),
    }
    for k, v in sub.items():
        zh = zh.replace(k, v)
    out = ['【视频提示词 · %s】' % args.platform, zh]
    if neg and args.with_negative:
        out.append('\n【视频负面词（图生视频平台多无独立负面栏：织入正文）】')
        out.append(neg)
    out.append('\n【槽位】cam=%s | life=%s | sub=%s | mood=%s | dur=%ds%s'
               % (args.cam, args.life, args.sub, args.mood, args.dur,
                  '' if not (getattr(args, 'life_text', None) or getattr(args, 'sub_text', None))
                  else '  ⚠ 已用 --life-text/--sub-text 覆盖（非词库原文）'))
    out.append('【节奏】0–2s 建立（静）→ 2–%ds 主生命源持续运动 → 末 2s 回落' % max(3, args.dur - 2))
    out.append('【平台要点】' + PLATFORM_NOTE[args.platform])
    out.append('【出片必测】python3 scripts/gen_video_prompt.py --check "<成片>" → '
               '主判据：逐帧帧差 ≥%.4f、运动覆盖 ≥%.0f%%（原作标杆 %.4f / %.1f%%）；'
               '另附 9 帧抽样口径供与历史读数对比。三句话出片必查：相机锁死、主生命源有位移、全片周期循环。'
               % (PASS_DENSE['fdiff'], PASS_DENSE['cover'],
                  BASELINE_DENSE['fdiff'], BASELINE_DENSE['cover']))
    return '\n'.join(out)


def video_check(path):
    """量化运动能量（需 numpy/PIL；本环境用 /usr/bin/python3）"""
    SYSTEM_PY = '/usr/bin/python3'
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        if os.path.exists(SYSTEM_PY) and os.path.realpath(sys.executable) != os.path.realpath(SYSTEM_PY):
            os.execv(SYSTEM_PY, [SYSTEM_PY, os.path.abspath(__file__), '--check', path])
        sys.exit('需要 numpy / PIL（可显式用 /usr/bin/python3 运行）')
    import subprocess
    import tempfile
    if not os.path.exists(path):
        sys.exit('找不到视频: %s' % path)

    def probe(args):
        return subprocess.run(['ffprobe', '-v', 'quiet'] + args,
                              capture_output=True, text=True).stdout.strip()

    dur = float(probe(['-show_entries', 'format=duration', '-of', 'csv=p=0', path]))
    vinfo = probe(['-select_streams', 'v:0', '-show_entries',
                   'stream=width,height,r_frame_rate,nb_frames', '-of', 'csv=p=0', path]).split(',')
    VW, VH = int(vinfo[0]), int(vinfo[1])
    fps = vinfo[2] if len(vinfo) > 2 else '?'
    nfr = vinfo[3] if len(vinfo) > 3 else '?'

    # ---------- 口径① 9 帧等距抽样（原实现保留；间隔≈时长/9，跨时长不可比） ----------
    n, w = 9, 160
    fs = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        tmp = os.path.join(tempfile.gettempdir(), '_mvf_%d.jpg' % i)
        subprocess.run(['ffmpeg', '-y', '-v', 'quiet', '-ss', str(t), '-i', path,
                        '-frames:v', '1', '-vf', 'scale=%d:-1' % w, tmp], check=False)
        if os.path.exists(tmp):
            fs.append(np.asarray(Image.open(tmp).convert('L')).astype(np.float32) / 255.0)
    if len(fs) < 2:
        sys.exit('抽帧失败')
    h = min(f.shape[0] for f in fs); ww = min(f.shape[1] for f in fs)
    fs = [f[:h, :ww] for f in fs]
    diffs = [np.abs(fs[i + 1] - fs[i]).mean() for i in range(len(fs) - 1)]
    area = [float((np.abs(fs[i + 1] - fs[i]) > 0.06).mean() * 100) for i in range(len(fs) - 1)]
    fl = float(np.abs(fs[-1] - fs[0]).mean())
    s_diff, s_area = float(np.mean(diffs)), float(np.mean(area))

    # ---------- 口径② 逐帧密集：真实相邻帧差 + 运动覆盖 + 漂移探针 ----------
    fw = 160
    fh = max(2, (fw * VH // VW) // 2 * 2)
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', path,
                          '-vf', 'scale=%d:%d,format=gray' % (fw, fh), '-f', 'rawvideo', '-'],
                         capture_output=True).stdout
    buf = np.frombuffer(raw, dtype=np.uint8)
    N = len(buf) // (fh * fw)
    fdiff = cover = drift = cv = lagratio = flatshare = float('nan')
    if N >= 3:
        F = buf[:N * fh * fw].reshape(N, fh, fw).astype(np.float32) / 255.0
        d = np.abs(F[1:] - F[:-1])                     # [N-1,h,w]
        per = d.reshape(N - 1, -1).mean(1)
        fdiff = float(per.mean())                      # 真实相邻帧差（逐帧法）
        cover = float((d.max(0) > 0.06).mean() * 100)  # 全片动过的像素占比（并集）
        seg = np.array_split(per, 5)
        drift = float(seg[-1].mean() / max(seg[0].mean(), 1e-9))
        dm = d.mean(0)
        cv = float(dm.std() / max(dm.mean(), 1e-9))
        # 运动质量（2026-10-08 新增）：滞后比 + 平坦能量占比，抓「亮度脉动冒充位移」
        if N >= 50:
            L = 24
            d1m = float(np.abs(F[1:] - F[:-1]).mean())
            dLm = float(np.abs(F[L:] - F[:-L]).mean())
            lagratio = dLm / max(d1m, 1e-9)
            g0 = F[0]
            gxx = np.zeros_like(g0); gyy = np.zeros_like(g0)
            gxx[:, 1:-1] = g0[:, 2:] - g0[:, :-2]
            gyy[1:-1, :] = g0[2:, :] - g0[:-2, :]
            edge = np.sqrt(gxx * gxx + gyy * gyy) > 0.06
            dL = np.abs(F[L:] - F[:-L])
            flatshare = float((dL[:, ~edge]).sum() / max(dL.sum(), 1e-9) * 100)

    print('== 视频运动能量：%s（%.1fs, %dx%d, %sfps, %s 帧）=='
          % (os.path.basename(path), dur, VW, VH, fps, nfr))
    print('%-20s %10s %10s   %s' % ('指标', '原作标杆', '实测', '判定'))
    rows = (
        ('逐帧帧差(密集)', fdiff, BASELINE_DENSE['fdiff'], PASS_DENSE['fdiff'], '运动幅度太小'),
        ('运动覆盖%(并集)', cover, BASELINE_DENSE['cover'], PASS_DENSE['cover'], '全片动过的像素太少'),
        ('抽样帧差(≈1s)', s_diff, BASELINE_VIDEO['diff'], PASS['diff'], '画面几乎没动'),
        ('抽样运动面积%', s_area, BASELINE_VIDEO['area'], PASS['area'], '动得太局部'),
    )
    for name, val, base, pas, hint in rows:
        print('%-20s %10.4f %10.4f   %s' % (name, base, val, 'OK' if val >= pas else '不足 <- ' + hint))
    print('首末帧差 %.4f（≈0 说明事件型运动已结束，改周期性运动才循环得上）' % fl)
    print('漂移探针：逐帧差 尾/首 = %.2f（<1 运动在收尾；>1.5 疑为全局漂移而非真实运动）| '
          '帧差图变异系数 %.2f（>0.6 = 局部真实运动；≈0 = 全画面均匀漂移）' % (drift, cv))
    if lagratio == lagratio:
        ok = ('OK' if lagratio >= PASS_QUAL['lagratio']
              else '偏低 <- 运动已饱和：多为亮度脉动/原地抖动，不是持续位移')
        print('%-20s %10.2f %10.2f   %s' % ('滞后比 lag24/lag1', BASELINE_QUAL['lagratio'], lagratio, ok))
    if flatshare == flatshare:
        ok = ('OK' if flatshare <= PASS_QUAL['flatmax']
              else '偏高 <- 帧差落在无结构平坦区：亮度闪烁在冒充运动')
        print('%-20s %10.1f %10.1f   %s' % ('平坦能量占比%', BASELINE_QUAL['flat'], flatshare, ok))
    print('｜前两行为**主判据**（逐帧密集，标杆 %.4f / %.1f%%）；滞后比与平坦占比为**运动质量判据**'
          '（14 个固定机位原作标定，抓"亮度脉动冒充位移"）；后两行为原 9 帧抽样口径，'
          '仅保留以与历史读数可比 —— 其采样间隔 = 时长/9，**跨时长不可比**，且会奖励全局漂移。'
          % (BASELINE_DENSE['fdiff'], BASELINE_DENSE['cover']))


def main():
    ap = argparse.ArgumentParser(description='静帧转视频提示词生成器（Polygon Runway 风格）')
    ap.add_argument('subject_pos', nargs='?', default=None)
    ap.add_argument('--subject', default=None)
    ap.add_argument('--life', default='fall',
                    help='主生命源：fall|rotate|water|boat|float|walk|machine|flicker（默认 fall）')
    ap.add_argument('--sub', default='leaves', choices=sorted(SUB), help='次级动效（默认 leaves）')
    ap.add_argument('--mood', default='breathe', choices=sorted(MOOD), help='光效（默认 breathe）')
    ap.add_argument('--cam', default='lock', choices=sorted(CAM), help='相机（默认 lock）')
    ap.add_argument('--dur', type=int, default=6, help='时长秒数（默认 6，建议 5–8）')
    ap.add_argument('--life-text', default=None,
                    help='覆盖主生命源描述：剔除词库条目里本场景没有的名词（如 water 自带"瀑布"）')
    ap.add_argument('--sub-text', default=None,
                    help='覆盖次级动效描述：按场景调幅度（连续场景想加大覆盖时用）')
    ap.add_argument('--platform', default='kling', choices=sorted(PLATFORM_NOTE))
    ap.add_argument('--no-negative', action='store_true')
    ap.add_argument('--list', action='store_true', help='打印槽位词库')
    ap.add_argument('--check', default=None, metavar='VIDEO', help='量化成片运动能量')
    args = ap.parse_args()

    if args.check:
        video_check(args.check)
        return
    if args.list:
        for name, d in (('相机 CAM', CAM), ('主生命源 LIFE', LIFE), ('次级动效 SUB', SUB), ('光效 MOOD', MOOD)):
            print('%s：' % name)
            for k, v in d.items():
                print('  %-9s %s' % (k, v))
        return
    args.subject = args.subject or args.subject_pos
    if not args.subject:
        print('缺少题材。示例：')
        print('  python3 gen_video_prompt.py --subject "<静帧提示词首句>" --life fall --sub leaves --dur 6')
        print('  python3 gen_video_prompt.py --list / --check <成片.mp4>')
        return
    args.with_negative = not args.no_negative
    print(build(args))


if __name__ == '__main__':
    main()
