<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="LowPoly 微缩场景 Skill：面向 AI Agent 工具的等轴测微缩立体景提示词生成与质检工具包，以 Seedream 5.5 生图模型校准">
</p>

<p align="center">
  <img src="./assets/readme/badge-model.svg" height="28" alt="生图模型 Seedream 5.5">
  &nbsp;
  <img src="./assets/readme/badge-version.svg" height="28" alt="版本 v1.0.0">
  &nbsp;
  <img src="./assets/readme/badge-license.svg" height="28" alt="MIT 开源许可证">
</p>

**lowpoly-isometric-diorama** 是一个给 AI Agent 工具使用的 Low-Poly 等轴测微缩立体景（diorama）提示词与质检 Skill（已在 WorkBuddy、Codex、Claude Code 中测试过）。

输入一句话题材或一张参考图，它会按照校准过的风格常量生成中英提示词，并附带你做静态图转短视频的动态提示词与本地量化质检脚本。提示词以 **Seedream 5.5 生图模型**为校准基准，其他生图模型待测试。

## 核心能力

- **稳定的风格常量体系**：固化正交投影、35.264° 等轴测俯角、4:3 画幅、实体厚板基座、封闭空间无远景与冷暖光影对比等核心常量，仅开放题材、配色、时段等变量槽位供调整。
- **多模式槽位生成**：支持纯文字题材与参考图两种输入方式；参考图仅提取场景内容元素，不继承原图透视、配色浓度与时段，风格语言由常量统一接管。
- **面向 Seedream 5.5 校准的提示词输出**：内置针对生图模型常见偏差（软胶与黏土质感、暗部偏灰、元素超载）的前置约束与强肯定句改写，并支持一次生成多个配色变体。
- **图生视频动态提示词模块**：采用固定机位与真实位移生命源设计，针对图生视频中的画面静止或仅靠亮度闪烁产生的假运动提供规避方案。
- **本地量化质检脚本**：静态图检查彩度、亮度、暗部冷色与元素拥挤度；视频检查逐帧位移与运动覆盖指标，并给出按偏离方向区分的调整建议。

## 适用与验证边界

为便于判断是否适合你的使用场景，明确列出当前的测试与验证范围：

| 项目 | 当前范围与状态 |
| --- | --- |
| Agent 运行环境 | 已在 **WorkBuddy、Codex、Claude Code** 中测试过 |
| 生图模型 | 以 **Seedream 5.5 生图模型**为校准基准；**其他生图模型待测试** |
| 提示词生成依赖 | Python 3 标准库，无需安装第三方包，离线本地运行 |
| 本地质检可选依赖 | 静态图质检需 Pillow；视频质检需 numpy 与 Pillow（未安装不影响提示词生成） |
| 密钥与计费 | 本包不内置第三方绘图或视频平台密钥，也不会自动调用扣费接口；出图与视频生成由你自行在相应工具中完成 |

## 安装

支持以下 Agent 工具，安装脚本会将本技能包软链至对应的技能目录（指定单个工具时，`--tool` 参数值依次为 `workbuddy`、`codex`、`claude`）：

| Agent 工具 | 技能目录 |
| --- | --- |
| WorkBuddy | `~/.workbuddy/skills` |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |

### 方式一：通过安装脚本安装（推荐）

```bash
git clone https://github.com/GalaxySuze/lowpoly-isometric-diorama.git
cd lowpoly-isometric-diorama

# 安装到全部支持的 Agent（默认）
bash scripts/install.sh

# 或仅安装到指定工具（workbuddy / codex / claude）
bash scripts/install.sh --tool workbuddy

# 校验安装状态
bash scripts/install.sh --check
```

安装脚本使用软链保持单一文件来源。若目标位置已存在同名目录，会先自动备份为 `.bak-时间戳` 再建立软链，不会直接删除原有文件。

### 方式二：手动软链安装

也可以直接将整个仓库目录软链到对应工具的技能目录，目录名保持 `lowpoly-isometric-diorama`：

```bash
ln -s "$(pwd)" ~/.workbuddy/skills/lowpoly-isometric-diorama   # WorkBuddy
ln -s "$(pwd)" ~/.codex/skills/lowpoly-isometric-diorama       # Codex
ln -s "$(pwd)" ~/.claude/skills/lowpoly-isometric-diorama      # Claude Code
```

> 安装完成后，请新建或重启对应的 Agent 会话以加载本 Skill。

## 快速上手

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/workflow-dark.png">
  <img src="./assets/readme/workflow-light.png" width="100%" alt="LowPoly 微缩场景 Skill 从题材或参考图输入、提示词生成、Seedream 5.5 出图、本地质检到图生视频的操作流程图">
</picture>

### 1. 直接用自然语言调用

安装后在支持的 AI Agent 会话中直接说明题材或提供参考图即可：

> 帮我生成一个「雪夜森林中的灯塔守塔人小屋」的 LowPoly 等轴测微缩场景提示词，比例 4:3。

> 参考这张图片（提供路径或附件），只提取它的场景内容，帮我转成 LowPoly 微缩立体景提示词。

> 这张静态图已经定稿，帮我生成一段 6 秒的图生视频提示词，主运动用树冠摆动和水流。

### 2. 通过脚本命令直接运行

提示词生成器可脱离 AI 会话独立运行，仅依赖 Python 3 标准库：

```bash
# 生成中文提示词（以 Seedream 5.5 校准）
python3 scripts/gen_prompt.py --subject "湖畔风车小镇" --time dusk

# 一次生成 4 个不同配色的变体
python3 scripts/gen_prompt.py --subject "雪山温泉旅馆" --variants 4 --vary palette

# 生成图生视频提示词（指定主生命源与辅助运动）
python3 scripts/gen_video_prompt.py --subject "湖畔风车小镇" --life fall --sub water --mood breathe --cam lock --dur 6

# 对已生成的图片做本地指标检查（需安装 Pillow）
pip install pillow
python3 scripts/gen_prompt.py --check "/path/to/image.png"
```

完整的槽位取值、提示词骨架说明与翻车修复表见仓库内的 [`SKILL.md`](./SKILL.md)。

## 输出示例

以下为运行 `python3 scripts/gen_prompt.py --subject "湖畔风车小镇" --time dusk` 得到的中文提示词正文节选（真实运行输出）：

```text
湖畔风车小镇，
不要黏土质感、软胶质感、果冻质感、糖果塑料感，不要粉彩马卡龙淡色，不要过度圆润的光滑曲面，
精美的 low-poly 等距微缩立体景，微缩玩具世界，
正交投影，真正的等轴测视角，约 35 度俯角，平行边保持平行，无透视汇聚，无消失点，无景深虚化，
整个场景被整整齐齐切成一块厚实的方形底板，厚度约为主体的十分之一，边缘做一到两级台阶，侧壁是几块大岩体的切面，不做密集横向条纹，底部齐平，四周大面积留白，
画面中只有这一个完整场景地块，没有倒锥形浮空岛，没有悬浮岛屿，没有任何漂浮物，
低面数几何体，硬边带圆润倒角，形体简洁圆润，树木枝干等有机件为平滑曲面，模块化重复的小物件，
```

## 灵感来源与致谢

很久之前自学 Blender 的时候，看得最多的教程就是 **Polygon Runway**。

一块规整的小岛地、几栋切面干净的小房子、几棵几何感的树，在柔和的暖光与冷色暗部里安静地立在那里——那时候反复跟着教程搭模型、调整视角的日子，让我第一次真正喜欢上了 lowpoly 这种低多边形等轴测微缩风格，也给了我最早的关于「少即是多」的造型与光影启蒙。直到今天，每次看到这种安安静静的小世界，依然会觉得亲切、着迷。

后来希望自己在用 AI 生成画面时也能稳定地留住这种质感，不再靠反复抽卡碰运气，才开始用统计分析去反推它的色彩、构图与光影规律，把一点点试出来的经验整理成常量，最终打磨成了这个 Skill。

对我来说，这不只是一个工具，也是给当年那段跟着教程学 Blender 的时光交的一份小小作业。**在此向 Polygon Runway 致以由衷的敬意与感谢**，感谢他的创作与分享——是他让我爱上了这种风格，也希望这个 Skill 能把这份对微缩世界的热爱分享给更多人。

### 版权与使用边界

- 本项目为个人学习与社区分享性质的开源工具，与 Polygon Runway 作者无官方关联。风格方向属于致敬与学习，不替代原作者的教程与作品。
- **本仓库不包含原作者的任何插画、教程视频或原图缩略图**；`references/perwork.json` 仅保留抽象的统计字段。
- 代码、脚本与提示词框架以 [MIT License](./LICENSE) 开源。用于商业项目时，请遵循所使用的生图模型服务条款并尊重原作者的知识产权。

## 许可证

本项目以 [MIT License](./LICENSE) 开源发布，欢迎 Star、Issue 与 Pull Request。

<details>
<summary>项目目录结构与本地自检（维护参考）</summary>

```text
lowpoly-isometric-diorama/
├── SKILL.md                    # Skill 主文档：铁律、常量、槽位表、中英骨架与修复表
├── README.md
├── LICENSE
├── assets/readme/              # README 主图与明暗主题流程图（含可编辑 SVG 源文件）
├── scripts/
│   ├── gen_prompt.py           # 静态提示词生成器与图片指标检查
│   ├── gen_video_prompt.py     # 图生视频提示词与视频位移检查
│   ├── consistency_audit.py    # 常量一致性核对
│   ├── install.sh              # 多 Agent 软链安装脚本
│   └── selftest.py             # 离线自包含自检脚本
├── references/                 # 统计台账 JSON（不含他人作品缩略图）
└── templates/                  # 可选的 Claude Code 斜杠命令模板
```

本地自检命令（在新克隆的目录中可直接运行）：

```bash
python3 scripts/selftest.py
```

</details>
