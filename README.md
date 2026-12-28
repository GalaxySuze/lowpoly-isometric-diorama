<p align="center">
  <img src="./assets/readme/hero.png" width="100%" alt="lowpoly-isometric-diorama：通过 AI Agent 工具生成 Low-Poly 等轴微缩场景生图提示词的 Skill">
</p>

<p align="center">
  <img src="./assets/readme/badge-model.svg" height="28" alt="生图模型 Seedream 5.5">
  &nbsp;
  <img src="./assets/readme/badge-version.svg" height="28" alt="版本 v1.0.0">
  &nbsp;
  <img src="./assets/readme/badge-license.svg" height="28" alt="MIT 开源许可证">
</p>

**lowpoly-isometric-diorama** 是一个通过 AI Agent 工具生成 Low-Poly 等轴微缩场景生图提示词的 Skill。

给它一句话题材（比如「雪夜森林里的灯塔小屋」）或一张参考图，它就能帮你写出可以直接用于生图的中英文提示词。请注意：**Skill 只负责写提示词和做画面检查，本身不直接画场景**。出图由你拿提示词到 **Seedream 5.5** 里完成（提示词按 Seedream 5.5 调校，其他生图模型待测试）。图满意后，它还能继续帮你写图生视频的提示词。

## 核心能力

- **风格稳定，不容易跑偏**：把等轴测正交视角、4:3 画幅、厚实方块底座、冷暗部配暖光这些决定风格的关键要求固定写进提示词，只把题材、配色、时间（白天/黄昏/夜晚）留给你换。
- **打字或给参考图都能用**：可以直接文字描述场景，也可以给一张参考图。给参考图时只借里面的物体和布局（比如有哪些房子、树、小路），不会把原图的视角和颜色照搬过来冲乱风格。
- **提前避开常见翻车效果**：提示词里已经写好避免黏土感、塑料感、画面发灰、东西堆太满的约束，不用反复试词；也支持一次生成 4 套不同配色方案供你挑。
- **图生视频提示词**：默认让镜头保持不动，让树、水、旗帜、烟这些画面元素真正移动起来（比如树枝摇摆、溪水流动），减少视频像一张静止照片、或者只靠灯光一闪一闪冒充运动的情况。
- **本地自动检查画面**：图片或视频生成后，可以用脚本检查颜色浓度、明暗、色调和画面是否太挤（视频检查元素位移幅度）。如果效果不理想，会告诉你哪一项偏了、提示词往哪个方向改。

## 测试情况与使用说明

下面是目前实际测试过的环境和注意事项，方便你判断适不适合自己：

| 项目 | 说明 |
| --- | --- |
| 测试过的 AI Agent 工具 | **WorkBuddy、Codex、Claude Code**（其他支持 Skill 的工具可自行安装尝试） |
| 生图模型 | 提示词按 **Seedream 5.5** 调校；**其他生图模型待测试**，直接套用效果可能有差异 |
| 生成提示词需要什么 | 只需电脑装有 Python 3，不用额外安装第三方库，离线就能运行 |
| 画面检查功能（可选） | 检查图片需安装 Pillow，检查视频需安装 numpy 和 Pillow；不装也不影响生成提示词 |
| 会不会自动扣费 | 不会。Skill 只在本地生成提示词文字和运行检查脚本，不内置任何平台密钥；拿提示词去生图由你自己操作 |

## 安装

目前支持以下三种 AI Agent 工具。安装脚本会把仓库链接到对应的技能目录（相当于建一个快捷方式，不重复占硬盘空间；想只装其中一个工具，可加 `--tool`，取值依次为 `workbuddy`、`codex`、`claude`）：

| AI Agent 工具 | 安装到的目录 |
| --- | --- |
| WorkBuddy | `~/.workbuddy/skills` |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |

### 方式一：运行安装脚本（推荐）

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

如果安装位置已经存在同名文件夹，脚本会先把它改名为 `.bak-时间戳` 备份好，再建立链接，**不会直接删除你原来的文件**。

### 方式二：手动建立链接

也可以手动把下载好的仓库文件夹链接到对应工具的技能目录下（文件夹名字保持 `lowpoly-isometric-diorama` 不变）：

```bash
ln -s "$(pwd)" ~/.workbuddy/skills/lowpoly-isometric-diorama   # WorkBuddy
ln -s "$(pwd)" ~/.codex/skills/lowpoly-isometric-diorama       # Codex
ln -s "$(pwd)" ~/.claude/skills/lowpoly-isometric-diorama      # Claude Code
```

> 安装完成后，请新开一个对话（或重启对应工具），让 AI 加载这个 Skill。

## 快速上手

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/workflow-dark.png">
  <img src="./assets/readme/workflow-light.png" width="100%" alt="使用流程：输入题材或参考图，由 Skill 写出提示词，再拿到 Seedream 5.5 出图并做效果检查">
</picture>

### 1. 最简单：直接跟 AI 对话

装好后，在 WorkBuddy、Codex 或 Claude Code 的对话里直接说你的想法，或把参考图发给它，比如：

> 帮我写一段「雪夜森林中的灯塔小屋」LowPoly 微缩场景的提示词，比例 4:3。

> 参考这张图片（拖进对话或给文件路径），只借里面的场景内容，帮我写一段 LowPoly 微缩场景提示词。

> 这张静态图已经做好了，帮我写一段 6 秒的图生视频提示词，主要运动是树冠摆动和水流。

### 2. 自己运行脚本（不用开 AI 对话）

生成提示词的脚本在本地离线就能跑，在终端里执行会直接打印出提示词文字，复制去生图即可：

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

想自己调整风格细节或查看更多选项，可以查看仓库里的 [`SKILL.md`](./SKILL.md)，里面整理了全部风格规则、可改的参数和常见问题的修改方法。

## 输出示例

下面是运行上面第一条命令真实生成出来的提示词（节选）。你可以把生成出的提示词直接复制到 Seedream 5.5 里出图：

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
│   ├── install.sh              # 多工具自动安装脚本
│   └── selftest.py             # 离线自包含自检脚本
├── references/                 # 统计台账 JSON（不含他人作品缩略图）
└── templates/                  # 可选的 Claude Code 斜杠命令模板
```

本地自检命令（在新克隆的目录中可直接运行）：

```bash
python3 scripts/selftest.py
```

</details>
