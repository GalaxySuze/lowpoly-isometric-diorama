<p align="center">
  <img src="./assets/readme/hero.png" width="100%" alt="lowpoly-isometric-diorama：给它一句题材，就写出一段可直接出图的 LowPoly 等轴测微缩场景提示词">
</p>

<p align="center">
  <img src="./assets/readme/badge-model.svg" height="28" alt="生图模型 Seedream 5.5 调校">
  &nbsp;
  <img src="./assets/readme/badge-version.svg" height="28" alt="版本 v1.0.0">
  &nbsp;
  <img src="./assets/readme/badge-license.svg" height="28" alt="MIT 开源许可证">
</p>

# lowpoly-isometric-diorama

**lowpoly-isometric-diorama**：你说一句想要什么场景，它就写出一段可以直接拿去出图的 LowPoly 等轴测微缩场景提示词。

给它一句题材（比如「雪夜森林里的灯塔小屋」），或者一张参考图，它就能写出中英文两版提示词，还会顺手帮你避开黏土感、画面发灰这些常见翻车效果。提示词按 **Seedream 5.5** 调校过，换别的生图模型也能试，只是还没验证。

它只写提示词、只检查画面，**不替你出图**：拿写好的提示词去出图，满意了再回来让它写图生视频的提示词。

快速跳转：[核心能力](#核心能力) · [适用范围](#适用范围) · [安装](#安装) · [快速上手](#快速上手) · [输出示例](#输出示例) · [效果展示](#效果展示) · [常见问题](#常见问题) · [灵感来源与致谢](#灵感来源与致谢)

## 核心能力

- **风格不乱跑**：等轴测正交视角、4:3 画幅、厚实方块底座、冷暗部配暖光固定写进提示词，只把题材、配色和时段（白天 / 黄昏 / 金色时刻 / 夜晚）留给你换。
- **打字或发图都能用**：给参考图时只借里面的物体和布局，不会把原图的视角、颜色一起搬过来冲乱风格。
- **提前避开翻车**：黏土感、塑料感、画面发灰、东西堆太满，约束已经写在提示词里，不用反复试词；也能一次出 4 套配色供你挑。
- **图生视频能真动**：默认镜头不动，让树、水、旗帜、烟真正动起来，而不是靠灯光一闪一闪冒充运动。
- **出图后有据可查**：脚本能检查颜色浓度、明暗、色调和画面拥挤度（视频查元素位移幅度），偏了会告诉你提示词往哪改。

## 适用范围

| 项目 | 说明 |
| --- | --- |
| 支持的 AI Agent 工具 | WorkBuddy、Codex、Claude Code（其他支持 Skill 的工具可自行安装尝试） |
| 适配的生图模型 | 提示词按 **Seedream 5.5** 调校；其他生图模型可直接套用，效果待验证 |
| 适配的视频平台 | 即梦、可灵、Runway、Vidu（用 `--platform` 参数切换，可写提示词也可检查成片运动量） |
| 需要的环境 | 电脑装有 Python 3 即可，无需第三方库，全程离线 |

画面检查是可选项：检查图片需安装 Pillow，检查视频需安装 numpy 和 Pillow，不装也不影响写提示词。脚本只在本地生成文字和做指标计算，不联网、不内置任何平台密钥，用起来不会产生任何费用。

## 安装

目前支持以下三种 AI Agent 工具。安装脚本会把仓库链接到对应的技能目录（相当于建一个快捷方式，不重复占硬盘空间）：

| AI Agent 工具 | 安装到的目录 |
| --- | --- |
| WorkBuddy | `~/.workbuddy/skills` |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |

### 方式一：运行安装脚本（推荐）

下面的 clone 与目录名就是远端仓库名 `lowpoly-isometric-diorama`，直接照抄即可：

```bash
git clone https://github.com/GalaxySuze/lowpoly-isometric-diorama.git
cd lowpoly-isometric-diorama

# 安装到全部支持的 Agent（默认）
bash scripts/install.sh

# 或仅安装到指定工具（workbuddy / codex / claude）
bash scripts/install.sh --tool workbuddy

# 查看每个工具的安装链接状态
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

卸载时删掉刚建的这个链接即可，原仓库文件不动。装完后请新开一个对话（或重启工具），让 AI 加载这个 Skill。

## 快速上手

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/workflow-dark.png">
  <img src="./assets/readme/workflow-light.png" width="100%" alt="使用流程：输入题材或参考图，由 Skill 写出提示词，再拿到 Seedream 5.5 出图并做效果检查">
</picture>

### 1. 最简单：直接跟 AI 对话

三种最常见的开场，照着改题材就行（也可以直接把仓库 GitHub 地址发给任意支持 Skill 的 Agent 工具，让它帮你安装）：

> 帮我写一段「雪夜森林中的灯塔小屋」LowPoly 等轴测微缩场景的提示词，比例 4:3。

> 参考这张图片（拖进对话或给文件路径），只借里面的场景内容，帮我写一段 LowPoly 微缩场景提示词。

> 这张静态图已经做好了（需要先有一张静态图），帮我写一段 6 秒的图生视频提示词，主要运动是树冠摆动和水流。

想一次多看几套配色，直接补一句：**「给我 4 个配色方案」**。

### 2. 自己运行脚本（不用开 AI 对话）

生成提示词的脚本在本地离线就能跑，在终端里执行会直接打印出提示词文字，复制去生图即可：

```bash
# 生成中文提示词（以 Seedream 5.5 校准；--time 可选 day 白天 / dusk 黄昏 / golden 金色时刻 / night 夜晚）
python3 scripts/gen_prompt.py --subject "湖畔风车小镇" --time dusk

# 一次生成 4 个不同配色的变体
python3 scripts/gen_prompt.py --subject "雪山温泉旅馆" --variants 4 --vary palette

# 生成图生视频提示词（风车选 rotate 旋转；--platform 可选 jimeng / kling / runway / vidu）
python3 scripts/gen_video_prompt.py --subject "湖畔风车小镇" --life rotate --sub water --mood breathe --cam lock --dur 6 --platform jimeng

# 对已生成的图片做本地指标检查（先装 Pillow）
pip install pillow
python3 scripts/gen_prompt.py --check "/path/to/image.png"
```

常用参数速查（完整选项与说明可随时跑 `python3 scripts/gen_prompt.py --help` 和 `python3 scripts/gen_video_prompt.py --help`）：

- 静态提示词：`--time day|dusk|golden|night` ｜ `--container box|broken|organic|plot` ｜ `--palette A|B|C|D|E` ｜ `--vary accent|bg|container|palette|time` ｜ `--out zh|en`（`zh` 中文、`en` 英文，默认按平台推断）
- 视频提示词：`--life fall|rotate|water|boat|float|walk|machine|flicker` ｜ `--sub leaves|none|smoke|water` ｜ `--mood breathe|flicker|steady` ｜ `--cam lock|drift|orbit`

想自己调整风格细节，可以查看仓库里的 [`SKILL.md`](./SKILL.md)，里面整理了全部风格规则、可改的参数和常见问题的修改方法。

## 输出示例

下面是运行上面第一条命令真实生成出来的提示词（**节选**），可以直接复制到 Seedream 5.5 里出图：

```text
湖畔风车小镇，
不要黏土质感、软胶质感、果冻质感、糖果塑料感，不要粉彩马卡龙淡色，不要过度圆润的光滑曲面，
精美的 low-poly 等距微缩立体景，微缩玩具世界，
正交投影，真正的等轴测视角，约 35 度俯角，平行边保持平行，无透视汇聚，无消失点，无景深虚化，
整个场景被整整齐齐切成一块厚实的方形底板，厚度约为主体的十分之一，边缘做一到两级台阶，侧壁是几块大岩体的切面，不做密集横向条纹，底部齐平，四周大面积留白，
画面中只有这一个完整场景地块，没有倒锥形浮空岛，没有悬浮岛屿，没有任何漂浮物，
低面数几何体，硬边带圆润倒角，形体简洁圆润，树木枝干等有机件为平滑曲面，模块化重复的小物件，
```

完整提示词约 300 字，依次覆盖风格约束、视角、底座与材质几段；改哪一句会影响什么，都写在 `SKILL.md` 的修复表里。同一题材换个 `--time`（时段）或 `--palette`（配色），就能换一套光影和色彩，不用重写整段。

## 效果展示

下面是用这套提示词骨架实测出图的一组效果（同一套骨架，换题材与场景搭配）：

<table>
  <tr>
    <td width="33.3%"><img src="./assets/readme/showcase/01-bedroom.jpg" alt="星夜卧室微缩场景实测效果" width="100%"></td>
    <td width="33.3%"><img src="./assets/readme/showcase/02-sleep-pod.jpg" alt="深空休眠舱微缩场景实测效果" width="100%"></td>
    <td width="33.3%"><img src="./assets/readme/showcase/03-neon-pier.jpg" alt="海上加油站微缩场景实测效果" width="100%"></td>
  </tr>
  <tr>
    <td align="center">星夜卧室</td>
    <td align="center">深空休眠舱</td>
    <td align="center">海上加油站</td>
  </tr>
  <tr>
    <td width="33.3%"><img src="./assets/readme/showcase/04-tree-hollow.jpg" alt="森林树洞微缩场景实测效果" width="100%"></td>
    <td width="33.3%"><img src="./assets/readme/showcase/05-courtyard.jpg" alt="山水小院微缩场景实测效果" width="100%"></td>
    <td width="33.3%"><img src="./assets/readme/showcase/06-glasshouse.jpg" alt="玻璃花房微缩场景实测效果" width="100%"></td>
  </tr>
  <tr>
    <td align="center">森林树洞</td>
    <td align="center">山水小院</td>
    <td align="center">玻璃花房</td>
  </tr>
</table>

## 常见问题

- **生成的图不够像参考图或风格跑偏怎么办？**
  先确认参考图只借了「物体和布局」；再查提示词里正交视角、4:3、厚实底座三段有没有被删掉。对已经出好的图跑 `gen_prompt.py --check`，它会告诉你哪项指标偏了、往哪个方向改。
- **能不能商用？**
  代码、脚本与提示词框架按 MIT 许可证开源，你可以自由使用；但**出图本身的商用权限由你使用的生图模型（如 Seedream 5.5）服务条款决定**，商用前请确认对应模型的授权规则，并尊重原始参考作品的版权。
- **需要自己部署模型或联网吗？**
  不需要。提示词生成脚本纯本地离线运行，也不调用任何模型接口；出图时你把提示词复制到自己常用的生图工具（比如豆包网页版选择 Seedream 5.5）里即可。
- **支持哪些 AI Agent 工具？**
  已在 WorkBuddy、Codex、Claude Code 中测试过；其他支持 Skill 规范的工具，手动把仓库链接到它的技能目录一般也能加载。

## 灵感来源与致谢

早些年前自学 Blender 的时候，学得最多的教程就是 **Polygon Runway** 的 LowPoly 场景视频。

一块规整的小岛、两块切面干净的房体、几棵几何感的树，在柔和的暖光与冷色暗部里安静地立在那里，竟然也能如此的生动和鲜活。那些反复跟着教程搭模型、调视角的时光，让我愈加喜欢 LowPoly 这种低多边形等轴测微缩风格，也给了我最早的关于「少即是多」的造型与光影启蒙。直到现在，每次看到这种安安静静的小世界，依然会觉得亲切和有趣。

后来希望自己在用 AI 生成画面时也能稳定地留住这种质感，不再靠反复抽卡碰运气，才开始从各类作品中慢慢摸索色彩、构图与光影的规律，把一点点试出来的经验整理成常量，最终打磨成了这个 Skill。

对我来说，这不只是一个工具，也是给当年那段跟着教程学 Blender 的时光交的一份小小作业。**在此向 Polygon Runway 致以由衷的敬意与感谢**，感谢 Polygon Runway 的创作与分享——是他让我爱上了这种风格，也希望这个 Skill 能把这份对微缩世界的热爱分享给更多人。

## 许可证与使用边界

代码、脚本与提示词框架以 [MIT License](./LICENSE) 开源，欢迎 Star、Issue 与 Pull Request。

本项目为个人学习与社区分享性质的开源工具，与 Polygon Runway 无官方关联；风格方向属于致敬与学习，不替代原作者的教程与作品。**仓库不包含原作者的任何插画、教程视频或原图缩略图**，所有提示词规则均来自自己的搭景试错与使用总结。用于商业项目时，请遵循所使用的生图模型服务条款并尊重原作者的知识产权。

<details>
<summary>项目目录结构与本地自检（维护参考，普通使用可跳过）</summary>

```text
lowpoly-isometric-diorama/
├── SKILL.md                    # Skill 主文档：铁律、常量、槽位表、中英骨架与修复表
├── README.md
├── LICENSE
├── assets/readme/              # README 首图、徽章、效果展示图与明暗主题流程图
├── scripts/
│   ├── gen_prompt.py           # 静态提示词生成器与图片指标检查
│   ├── gen_video_prompt.py     # 图生视频提示词与视频位移检查
│   ├── consistency_audit.py    # 常量一致性核对
│   ├── install.sh              # 多工具自动安装脚本
│   └── selftest.py             # 离线自包含自检脚本
├── references/                 # 抽象统计台账 JSON（不含他人作品缩略图）
└── templates/                  # 可选的 Claude Code 斜杠命令模板
```

新克隆下来想确认仓库没坏，跑这一行：

```bash
python3 scripts/selftest.py
```

</details>
