# 睡前完整回归：生成器矩阵 / 安装落位 / HTML 完整性 / 真源一致性
import os
import re
import subprocess
import sys
import json
import importlib.util as _ilu

# 根目录由脚本位置推导，外部用户 clone 任意目录均可直接运行
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
GEN = os.path.join(PROJ, 'scripts', 'gen_prompt.py')
fail = []


def ck(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fail.append(msg)


print('== 1. 项目文件清单 ==')
want = ['SKILL.md', 'README.md', 'LICENSE', 'templates/lowpoly-diorama.md',
        'scripts/gen_prompt.py', 'scripts/gen_video_prompt.py', 'scripts/consistency_audit.py',
        'scripts/install.sh', 'references/perwork.json', 'references/anim_index.json']
for w in want:
    p = os.path.join(PROJ, w)
    ck(os.path.exists(p), '%s 存在 (%.1fKB)' % (w, os.path.getsize(p) / 1024.0 if os.path.exists(p) else 0))

print('\n== 2. 生成器矩阵 ==')
cases = [
    ['--subject', '蒙德风车小镇', '--time', 'dusk'],
    ['--subject', 'cyberpunk bar', '--container', 'box', '--palette', 'B', '--time', 'night', '--platform', 'mj'],
    ['--subject', 'snow village', '--palette', 'E', '--accent', 'gold', '--bg', 'light', '--platform', 'flux'],
    ['--subject', 'tavern', '--platform', 'sd'],
    ['--subject', '书房', '--out', 'zh', '--no-negative', '--container', 'box'],
]
CJK = re.compile(r'[\u4e00-\u9fff]')
for c in cases:
    r = subprocess.run([sys.executable, GEN] + c, capture_output=True, text=True)
    tag = ' '.join(c[:4])
    ok_exit = r.returncode == 0
    leftover = set(re.findall(r'\[[A-Z_]{3,}\]', r.stdout))
    ck(ok_exit, 'exit=0 : %s' % tag)
    if not ok_exit:
        print('       stderr:', r.stderr.strip()[:200])
    if leftover:
        ck(False, '槽位未替换 %s : %s' % (tag, leftover))
    # 英文输出不应残留中文
    if '--platform' in c and c[c.index('--platform') + 1] in ('mj', 'flux', 'sd'):
        body = r.stdout.split('[EN prompt')[1] if '[EN prompt' in r.stdout else r.stdout
        head = body.split('【平台要点】')[0]
        ck(not CJK.search(head), 'EN 正文无中文残留 : %s' % tag)

# 无 subject 时应打印槽位帮助且退出 0
r = subprocess.run([sys.executable, GEN], capture_output=True, text=True)
ck(r.returncode == 0 and '--subject' in r.stdout, '缺 subject 时打印槽位帮助')

print('\n== 3. --check 质检 ==')
import tempfile
img = os.environ.get('LOWPOLY_TEST_IMG', '')
_tmp_dir = None
if not (img and os.path.exists(img)):
    try:
        from PIL import Image as _PILImage, ImageDraw as _PILDraw
        _tmp_dir = tempfile.TemporaryDirectory()
        img = os.path.join(_tmp_dir.name, 'synthetic_lowpoly_check.png')
        _im = _PILImage.new('RGB', (400, 300), (24, 38, 72))
        _dr = _PILDraw.Draw(_im)
        _dr.polygon([(120, 90), (280, 90), (330, 140), (170, 140)], fill=(220, 190, 140))
        _dr.polygon([(120, 90), (170, 140), (170, 230), (120, 180)], fill=(70, 105, 160))
        _dr.polygon([(170, 140), (330, 140), (330, 230), (170, 230)], fill=(45, 70, 120))
        _im.save(img)
    except ImportError:
        img = ''
if img and os.path.exists(img):
    r = subprocess.run([sys.executable, GEN, '--check', img], capture_output=True, text=True)
    ck(r.returncode == 0 and 'chroma' in r.stdout, '--check 正常跑通并输出彩度等量化报告（无 Pillow 或报错时此处会给出诊断）')
else:
    print('  (跳过 --check 出图实测：安装 Pillow 后可自动跑本地合成图测试，或用 LOWPOLY_TEST_IMG 指定测试图)')
if _tmp_dir is not None:
    _tmp_dir.cleanup()

print('\n== 4. 安装落位（未安装则跳过，装了其他副本记 INFO）==')
links = [os.path.expanduser('~/.workbuddy/skills/lowpoly-isometric-diorama'),
         os.path.expanduser('~/.codex/skills/lowpoly-isometric-diorama'),
         os.path.expanduser('~/.claude/skills/lowpoly-isometric-diorama')]
installed = [l for l in links if os.path.islink(l)]
if not installed:
    print('  (跳过：本机尚未安装为 skill 软链，运行 bash scripts/install.sh 后即可安装)')
else:
    for l in installed:
        if os.path.realpath(l) == os.path.realpath(PROJ):
            ck(True, '软链指向当前包目录: %s' % l)
        else:
            print('  INFO  软链指向其他副本（不影响当前包自测）: %s' % os.path.realpath(l))
        ck(os.path.exists(os.path.join(l, 'SKILL.md')), '  经软链可读到 SKILL.md')

print('\n== 5. HTML 分析报告（可选，不入公开包）==')
_rd = os.environ.get('LOWPOLY_REPORT_DIR', '')
_reports = ([os.path.join(_rd, n) for n in
             ('polygonrunway-风格反推报告.html', '生成图质检-蒙德微缩-v1.html')] if _rd else [])
_reports = [h for h in _reports if os.path.exists(h)]
if not _reports:
    print('  (跳过：本地统计 HTML 报告不入公开包，设 LOWPOLY_REPORT_DIR 可额外复核)')
for h in _reports:
    t = open(h, encoding='utf-8').read()
    name = os.path.basename(h)
    ck('__DATA__' not in t and '__AGG__' not in t, '%s 无未替换占位符' % name)
    ck(t.count('<div') == t.count('</div>'), '%s div 配平' % name)

print('\n== 6. 真源一致性 ==')
s = open(os.path.join(PROJ, 'SKILL.md'), encoding='utf-8').read()
ck('27.2%' in s, '题材表为实测口径(其他 27.2%)')
ck(s.count('25.8%') == 1 and '已作废' in s, '旧占比仅保留在"已作废"说明中')
ck('B 组｜主体固有色' in s, '配色已拆 A/B 组')
ck('样本血缘' in s, '已含数据血缘披露')
ck('已撤回' in s, 'C5 的 2.1 倍已撤回')
ck('没有倒锥形浮空岛' in s and 'no inverted-cone floating islands' in s, '禁浮空岛强肯定句在中英骨架里')
ck('[CONTAINER]，四周大面积留白，' in s, '模板容器行无"底部齐平"（避免与槽位取值重复）')
_gen = subprocess.run([sys.executable, GEN, '--subject', '自检', '--no-negative'], capture_output=True, text=True).stdout
ck(_gen.count('底部齐平') == 1, '生成结果中"底部齐平"恰好 1 次（实际 %d）' % _gen.count('底部齐平'))
ck(_gen.count('四周大面积留白') == 1, '生成结果中"四周大面积留白"恰好 1 次')
ck('[TIME]，微缩玩具感' in s, '模板无 "[TIME]光线" 叠词')
ck('[GLOW]' in s, '模板 [GLOW] 槽位存活（时段发光描述可被替换）')
_gn = subprocess.run([sys.executable, GEN, '--subject', '自检', '--time', 'night', '--no-negative'],
                     capture_output=True, text=True).stdout
ck('灯笼' in _gn, 'night 输出含夜景发光描述（GLOW 槽位真实生效）')
ck('不要黏土质感' in _gen, 'doubao 默认注入 §11 补丁（黏土否定句）')
ck('分面着色' in _gen and '主体略偏下' in _gen and '曝光适中' in _gen, '补丁面片/偏下/双向曝光句已注入')
ck('高明度画面' not in _gen and '避免过曝发白' in _gen, '提亮句已加下界（旧"高明度画面"作废，2026-10-07）')
_gm = subprocess.run([sys.executable, GEN, '--subject', '自检', '--platform', 'mj', '--no-negative'],
                     capture_output=True, text=True).stdout
ck('avoid clay' not in _gm, 'mj 默认不注入补丁（--patch on 才注入）')
_cmd = open(os.path.join(PROJ, 'templates', 'lowpoly-diorama.md'), encoding='utf-8').read()
ck('参考图模式' in _cmd and 'ROTATE_270' in _cmd, '命令含参考图模式（含竖图转正提示）')
ck('sunset' in _cmd and '--patch off' in _cmd, '命令已同步 sunset 槽位与 --patch 开关')
ck('不要假装看到了' in _cmd, '命令含"读图被拦截须如实说明"红线')

print('\n== 7. 静帧转视频模块（§12） ==')
ck('## 12. 静帧转视频' in s, '真源含 §12 静帧转视频')
VID = os.path.join(PROJ, 'scripts', 'gen_video_prompt.py')
ck(os.path.exists(VID), 'gen_video_prompt.py 存在')
_v = subprocess.run([sys.executable, VID, '--subject', '自检小屋'],
                    capture_output=True, text=True).stdout  # 默认 life=fall / cam=lock
ck('相机完全固定不动' in _v, '视频骨架已注入（相机锁死）')
ck('[' not in _v.split('【槽位】')[0], '视频提示词无未替换槽位')
ck('树叶与花瓣持续不断地' in _v, '默认主生命源为 fall（有位移，防整片冻结）')
ck('其余所有元素保持静止' not in _v, 'v2 已删除"其余静止"锁死句')
ck('轻微呼吸在运动' not in _v, 'v2 已无降幅词堆叠')
ck('### 12.7' in s, '§12.7 视频失败修复表与量化阈值存在')
ck('P2-10 已尝试并失败' in s, '§9 已记录机位角实测失败与替代协议')
_var = subprocess.run([sys.executable, GEN, '--subject', '自检', '--variants', '4', '--vary', 'palette',
                       '--no-negative'], capture_output=True, text=True).stdout
ck(_var.count('变体 palette=') == 4, '--variants 4 输出 4 个变体（实际 %d）' % _var.count('变体 palette='))
ck('palette=A' in _var and 'palette=D' in _var, '变体仅轮换指定轴（palette A→D）')
_rpt_p = os.path.join(_rd, 'polygonrunway-风格反推报告.html') if _rd else ''
if _rpt_p and os.path.exists(_rpt_p):
    _rpt = open(_rpt_p, encoding='utf-8').read()
    ck('"cx"' in _rpt and '"hiq"' in _rpt, '报告 DATA 含 cx/hiq 新字段')
    ck('data-f="centered"' in _rpt and 'data-f="lleft"' in _rpt, '报告浏览器含水平居中/顶光象限筛选')
_vc = ''
_vv = os.environ.get('LOWPOLY_TEST_VIDEO', '')
if _vv and os.path.exists(_vv):
    _vc = subprocess.run([sys.executable, VID, '--check', _vv],
                         capture_output=True, text=True).stdout
    ck('逐帧帧差(密集)' in _vc and '运动覆盖%(并集)' in _vc, '视频质检含逐帧密集口径（主判据）')
    ck('漂移探针' in _vc, '视频质检含全局漂移探针（防"漂移冒充运动"）')
    ck('滞后比 lag24/lag1' in _vc and '平坦能量占比' in _vc, '视频质检含运动质量判据（滞后比 + 平坦能量占比）')
else:
    print('  (跳过：外部用户无原作标杆视频，设 LOWPOLY_TEST_VIDEO 可额外实测视频帧差口径)')
_vmod = _ilu.spec_from_file_location('_vid_probe', VID)
_vp = _ilu.module_from_spec(_vmod)
_vmod.loader.exec_module(_vp)
ck(_vp.BASELINE_DENSE == {'fdiff': 0.0028, 'cover': 19.14} and _vp.PASS_DENSE == {'fdiff': 0.0015, 'cover': 4.0},
   '视频双口径标定与正式通过线已冻结（0.0028/19.14 → 线 0.0015/4.0）')
ck(_vp.BASELINE_QUAL == {'lagratio': 10.0, 'flat': 39.5} and _vp.PASS_QUAL == {'lagratio': 5.8, 'flatmax': 55.0},
   '运动质量判据已标定（14 个固定机位原作：滞后比 p50=10.0 线 5.8；平坦占比 p50=39.5 线 55.0）')
ck(os.path.exists(os.path.join(PROJ, 'references', 'anim_index.json')), '素材台账已入库 references/anim_index.json')
_vl = subprocess.run([sys.executable, VID, '--list'], capture_output=True, text=True).stdout
ck(all(k in _vl for k in ('rotate', 'flicker', 'walk', 'float', 'water')), '生命源五型齐全')
_cv = subprocess.run([sys.executable, VID, '--subject', '自检小屋', '--life', 'water',
                      '--life-text', '整条溪流持续奔流不停', '--sub-text', '树冠大幅摆动'],
                     capture_output=True, text=True).stdout
ck('整条溪流持续奔流不停' in _cv and '树冠大幅摆动' in _cv, '--life-text/--sub-text 可覆盖词库描述（剔除本场景没有的名词）')
ck('非词库原文' in _cv, '覆盖时在槽位行标注"非词库原文"（防误读为词库标准写法）')
ck('瀑布' not in _cv, '覆盖后不再残留词库自带的"瀑布"（防模型凭空造瀑布）')
ck('非词库原文' not in _v, '未覆盖时不出现覆盖标注')

print('\n== 8. 质检口径与死槽位（2026-10-07 P0 收口） ==')
_spec = _ilu.spec_from_file_location('_gp_probe', GEN)
_gp = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_gp)
ck('chroma' in _gp.BASELINE and 'sat' not in _gp.BASELINE,
   'BASELINE 键已正名为 chroma（无 mislabeled sat 键）')
ck(abs(_gp.BASELINE['chroma'] - 0.2402) < 1e-9, 'chroma 基线 = 0.2402（实际 %s）' % _gp.BASELINE['chroma'])
ck(abs(_gp.BASELINE['val'] - 0.437) < 1e-9, 'val 基线 = 0.437（HSL 明度实测）')
GP = open(GEN, encoding='utf-8').read()
ck('chroma' in _gp.BASELINE and set(_gp.BASELINE) ==
   {'chroma', 'val', 'cool', 'green', 'hiwarm', 'locool', 'vig', 'fill', 'crowd', 'even'},
   '基线键集合完整（10 项）')
ck(abs(_gp.BASELINE['crowd'] - 30.02) < 1e-9 and abs(_gp.BASELINE['even'] - 17.26) < 1e-9,
   '元素预算/拥挤度基线 = crowd 30.02 / even 17.26')
ck('偏高=中心被小元素塞满' in GP and '偏高=边缘均匀铺满' in GP,
   '拥挤度提示语含"元素预算"处方（减元素数 / 砍到 8–10 件）')
ck('偏低=画面发灰寡淡' in GP and '偏高=艳俗塑料' in GP, 'chroma 提示语按方向分叉')
ck('偏高=暗部过冷、发蓝' in GP and '偏低=暗部不冷' in GP, 'locool 提示语按方向分叉（修复"偏高却说暗部不冷"）')
ck('偏低=主体过小、留白过多' in GP and '偏高=主体占比过大、留白不足' in GP, 'fill 提示语按方向分叉')
ck('全像素 (max−min) 均值' in GP, '--check 表头打印口径定义（防再次漂移）')
# 变体：把方向选错的旧文案钉死（防止回流）
ck('过低=画面发灰' not in GP and '冷色占比偏离' not in GP, '旧的不分方向提示语已清除')
_s0 = open(os.path.join(PROJ, 'SKILL.md'), encoding='utf-8').read()
ck('0.240' in _s0 and '0.449 是无源遗留值' in _s0, 'SKILL.md 口径已收敛为 0.240 且标注 0.449 作废')
ck(not re.search(r'^\|\s*`?\[BASE\]`?', _s0, re.M) and not re.search(r'^\|\s*`?\[AR\]`?', _s0, re.M),
   '§2 槽位表不再声明死槽位 [BASE]/[AR]')
ck('禁止"悬浮无基座"' in _s0 and '固定 **4:3**' in _s0, '基座/画幅规则已移入表下说明（未丢失）')
_ca = open(os.path.join(PROJ, 'scripts', 'consistency_audit.py'), encoding='utf-8').read()
ck("UNWIRED = ['[PALETTE]']" in _ca, '一致性审计已移除死槽位清单')
ck('彩度 chroma' in _cmd, '命令文件指标名已同步为"彩度 chroma"')
# 冒烟：检查一份原作，chroma 应判 OK（自己的参考集不能被自己判挂）
_pref = os.environ.get('LOWPOLY_REF_IMG', '')
if os.path.exists(_pref):
    _o = subprocess.run([sys.executable, GEN, '--check', _pref], capture_output=True, text=True).stdout
    _l = [l for l in _o.splitlines() if l.startswith('chroma')]
    ck(bool(_l) and 'OK' in _l[0], '原作跑 chroma 判 OK（参考集不再自判不及格: %s）'
       % (_l[0].strip() if _l else 'no line'))
    _lc = [l for l in _o.splitlines() if l.startswith('crowd')]
    _le = [l for l in _o.splitlines() if l.startswith('even')]
    ck(bool(_lc) and 'OK' in _lc[0] and bool(_le) and 'OK' in _le[0],
       '原作跑 crowd/even 判 OK（拥挤度参考集自洽）')
else:
    print('  (跳过：原作样本不在)')


print('\n== 9. 公开包合规与清洁度 ==')
_pw = json.load(open(os.path.join(PROJ, 'references', 'perwork.json'), encoding='utf-8'))
ck(len(_pw) == 364 and all('img' not in row for row in _pw), 'perwork.json 共 364 条纯统计记录且零他人作品缩略图 img')
_sall = ''
for _root, _dirs, _files in os.walk(PROJ):
    if '.git' in _root:
        continue
    for _f in _files:
        if _f.endswith(('.md', '.py', '.json', '.sh', '.txt')):
            with open(os.path.join(_root, _f), encoding='utf-8', errors='ignore') as _fh:
                _sall += _fh.read()
ck(('/' + 'Users' + '/') not in _sall, '全部文本文件零本机用户绝对路径残留')
ck(('付费专家' + '方案') not in _sall and ('一次性' + '买断') not in _sall, '零商业付费方案残留')

print('\n================ 结果 ================')
print('FAIL 数: %d' % len(fail))
for f in fail:
    print('  - ' + f)

sys.exit(1 if fail else 0)
