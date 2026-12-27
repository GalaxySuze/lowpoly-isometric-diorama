# LowPoly Isometric Diorama（低多边形等轴测微缩场景 Skill）

一个给 AI 编程助手（WorkBuddy / Claude Code / CodeBuddy 等支持 Skill 的工具）使用的 **Low-Poly 等轴测微缩立体景（diorama）提示词与质检技能包**。

输入一句话题材（例如「夜晚的森林炼金术士小屋」）或一张参考图，它会按照校准过的风格常量生成可直接粘贴到豆包、Midjourney、Flux、SD 的中英提示词，并附带你做静态图转短视频的动态提示词与本地量化质检脚本。

## 效果示例（图位预留，精选后补入）

> 以下展示区预留给作者本人使用该 Skill 生成的实测作品精选图（4:3 等轴测微缩景，太空舱室、奇幻房间、湖畔城堡等题材）。示例图位已按 `01.jpg`–`06.jpg` 预留，选图后放入 `references/showcase/` 并取消下方注释即可自动展示。

<!-- SHOWCASE_GALLERY_START -->
<!-- 精选图位待作者挑选填入（本地不擅自塞入示例图）：
<p align="center">
  <img src="references/showcase/01.jpg" width="32%" alt="作品示例 1"/>
  <img src="references/showcase/02.jpg" width="32%" alt="作品示例 2"/>
  <img src="references/showcase/03.jpg" width="32%" alt="作品示例 3"/>
</p>
<p align="center">
  <img src="references/showcase/04.jpg" width="32%" alt="作品示例 4"/>
  <img src="references/showcase/05.jpg" width="32%" alt="作品示例 5"/>
  <img src="references/showcase/06.jpg" width="32%" alt="作品示例 6"/>
</p>
-->
<!-- SHOWCASE_GALLERY_END -->

## 它能帮你解决什么

随手写一句「low-poly 微缩场景」，模型常出现透视汇聚、背景跑出远景地平线、塑料玩具感或马卡龙色、倒锥浮空岛乱飘、小物件塞太满等问题。这个 Skill 把这些坑固化成可执行的纪律与脚本：

- **8 条实战铁律与 17 项风格常量**：正交投影、35.264° 等轴测、4:3 画幅、实体厚板基座、封闭空间无远景、冷环境光 + 暖顶光、低面数分面着色（flat shading）等常量锁死，只允许题材、配色、时段、基座、背景、生命源等变量轴调整。
- **多平台方言生成器**（`scripts/gen_prompt.py`）：默认输出适配豆包 / Seedream 的中文提示词（含前置黏土质感否定补丁与强肯定句约束），也支持 `--platform mj|flux|sd` 英文输出与 4 变体轮换。
- **静帧转短视频提示词模块**（`scripts/gen_video_prompt.py`）：固定机位 + 五型真实位移生命源（旋转 / 摆动 / 水流 / 行进 / 漂浮等），专治图生视频「整片冻结」或「靠明暗闪烁冒充运动」。
- **本地量化质检**（`gen_prompt.py --check`、`gen_video_prompt.py --check`）：静态图对照彩度 chroma、亮度、冷暗部占比、拥挤度给出方向化修正建议；视频按逐帧帧差与位移覆盖口径检测「假运动」。所有数值判据来自程序化统计，不凭感觉。

## 安装

### 方式一：运行自带安装脚本（推荐）

```bash
git clone https://github.com/GalaxySuze/lowpoly-isometric-diorama.git
cd lowpoly-isometric-diorama
bash scripts/install.sh          # 安装软链到 ~/.workbuddy/skills 与 ~/.claude/skills，并装 Claude Code 斜杠命令
bash scripts/install.sh --check  # 校验安装结果
```

脚本只会软链当前目录（若目标位置已有同名目录，会先自动备份成 `.bak-时间戳` 再软链，不会丢东西）。如需同时安装到 CodeBuddy / Qoder / TRAE，可加 `--all`。

### 方式二：手动软链（不跑任何脚本，最透明）

把整个仓库目录软链到你所用工具的 `skills` 目录，**目录名保持 `lowpoly-isometric-diorama`**（与 `SKILL.md` 里的 `name` 一致）：

```bash
ln -s "$(pwd)" ~/.workbuddy/skills/lowpoly-isometric-diorama
# 或者 Claude Code：
ln -s "$(pwd)" ~/.claude/skills/lowpoly-isometric-diorama
```

在 WorkBuddy 中也可以直接从技能市场搜索同名技能安装（如已上架，以市场页面为准）。

## 快速上手

### 1. 直接对 AI 说话（最常用）

把题材说清楚即可，AI 会读取本 Skill 的 `SKILL.md` 并调用生成脚本：

> 帮我做一个「雪夜里的灯塔守塔人小屋」的 low-poly 等轴测微缩场景提示词，用豆包出图。

> 参考这张图片（贴图或给路径），只取它的场景内容，帮我转成 low-poly 微缩立体景提示词。

> 这张定稿图我想做成 6 秒的小红书视频，帮我出静态转动态提示词，主运动用水流和树冠摆动。

### 2. 直接用命令行脚本（零 AI 也能跑提示词生成）

提示词生成本身**只用 Python 3 标准库**，不装任何第三方库即可运行：

```bash
# 生成豆包中文版（默认）
python3 scripts/gen_prompt.py --subject "湖畔风车小镇" --time dusk

# 生成英文版（MJ / Flux / SD 方言）
python3 scripts/gen_prompt.py --subject "forest alchemist cabin" --platform mj --time night

# 一次生成 4 个不同配色的变体
python3 scripts/gen_prompt.py --subject "雪山温泉旅馆" --variants 4 --vary palette

# 生成图生视频提示词（指定主生命源与辅助运动）
python3 scripts/gen_video_prompt.py --subject "湖畔风车小镇" --life fall --sub water --mood breathe --cam lock --dur 6
```

需要本地质检图片/视频时，额外安装 Pillow（图片质检）或 numpy + Pillow（视频质检）即可：

```bash
pip install pillow numpy   # 可选依赖；不装不影响提示词生成
python3 scripts/gen_prompt.py --check "/path/to/你的出图.png"
```

**费用与密钥说明**：本包**不绑定任何第三方绘图或视频平台密钥，不会自动调用扣费接口**。脚本只负责生成提示词和做本地图像/视频指标分析；把提示词拿到豆包网页版免费出图，或粘进你自己的出图工具即可。若宿主 AI 本身具备图片生成工具（如 `ImageGen`），由你决定是否让 AI 调用它出图。

## 自检与回归

```bash
python3 scripts/selftest.py
```

在干净的新机器上 clone 后直接运行应得到 `FAIL 数: 0`（未安装到本机 skills 目录或未提供可选测试素材时，相关项会明确标注「跳过」而不是报错）。

## 目录结构

```text
lowpoly-isometric-diorama/
├── SKILL.md                          # Skill 主文档：8 条铁律、风格常量、槽位表、中英骨架、补丁与失败修复表
├── README.md
├── LICENSE                           # MIT License
├── scripts/
│   ├── gen_prompt.py                 # 静态提示词生成器 + 图片指标 --check（标准库；--check 需 Pillow）
│   ├── gen_video_prompt.py           # 静帧转视频提示词 + 视频运动 --check（生成零依赖；--check 需 numpy/Pillow）
│   ├── consistency_audit.py          # SKILL.md 与生成脚本常量一致性核对
│   ├── anim_effect_words.py          # 本地教学视频文件名动效词频统计工具（可选复跑）
│   ├── selftest.py                   # 离线自包含回归自检（外部用户可直接跑）
│   └── install.sh                    # 软链与斜杠命令安装器（支持 --check / --all）
├── references/
│   ├── perwork.json                  # 统计样本台账（仅统计字段，不含任何他人作品缩略图）
│   ├── anim_index.json               # 场景动效样本索引
│   ├── anim_effect_words.json        # 动效词频统计结果
│   └── showcase/                     # 作者精选实测作品图位（预留）
└── templates/
    └── lowpoly-diorama.md            # 可选：Claude Code 斜杠命令模板（安装脚本会拷贝到 ~/.claude/commands/）
```

## 风格来源与版权边界（请务必阅读）

- **风格灵感来源**：本 Skill 的常量与槽位体系来自对 Polygon Runway（polygonrunway.com）公开发布的低多边形等轴测风格作品与公开教程的**程序化统计与方法归纳**（彩度、画幅、明暗、冷暖比例、构图分布等可复现测量值）。
- **不包含原作素材**：本公开包**不包含**原作者的任何插画、教程视频或原图缩略图；`references/perwork.json` 仅保留抽象统计数值。展示区的示例图（补充后）全部为作者本人使用本 Skill 提示词实测生成的作品。
- **致敬与学习，不替代原作，不冒充官方**：本项目为社区学习者整理的开源提示词工程工具，与 Polygon Runway 作者无官方关联。请尊重原作者创作，生成的作品建议注明风格灵感方向。若用于商业项目，请自行评估所用出图模型的商用条款。
- 代码、脚本与提示词框架以 **MIT License** 开源，欢迎 Star、Issue 与 Pull Request。
