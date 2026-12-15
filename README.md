# Flow Video Studio (`flow-video-studio`)

一套专为 **Google Antigravity + Google Flow** 打造的**高效、高质、工业化 AI 视频创作工作流 Skill**，完整覆盖从创意立项、视觉圣经、7 段式 + 4 层原生音频提示词、自动化积分预算校验、浏览器调度、跨镜头一致性控制，到本地 FFmpeg 终混母带的全流程。

An industrialized, high-efficiency, and high-quality Antigravity + Google Flow video production skill powered by **Omni Flash 1.2**, **Veo 3.1 Lite**, **Nano Banana 3**, **SceneBuilder**, **Flow Tools**, **Flow Music (Lyria 3 Pro)**, and **FFmpeg**.

---

## 核心亮点 / Why This Workflow

1. **高效分工（Manual Mode 提速）**：
   - **Antigravity** 承担导演策划、角色圣经（`bible.json`）、分镜脚本（`storyboard.json`）、预检审计、浏览器自动化与 FFmpeg 后期。
   - **Google Flow** 运行在 **Manual Mode（关闭 Flow Agent）** 下执行渲染，避免 Flow Agent 单轮 ~2 分钟的等待延迟和每日对话配额限制。
2. **省积分不省画质（Draft-First & 智能路由）**：
   - **Stage 3 试拍**：强制 `360p` + `x1` 单份出图，超过 4 镜先跑 **Rule-of-3 Pilot**（前 3 镜探路）。
   - **Stage 4 成片分流**：主镜头/对白/首尾帧用 **Omni Flash 1.2**；8 秒 `720p` 空镜/B-roll 自动建议切换 **Veo 3.1 Lite**（仅 `10` 积分，省 `14` 积分/镜）；订阅用户 `≤10s` 片段享免费 `1080p` 放大。
3. **跨镜头强一致（Asset-First + 尾帧续接）**：
   - 先用 **Nano Banana 3**（支持最高 14 张参考图、HEX 色值锁定、局部物体编辑）生成角色三视图和首尾关键帧，再配合 `Ingredients to Video` / `Frames to Video` 与**尾帧续接（Last-Frame Chaining）**实现无缝转场。
4. **原生 4 层同步音频**：
   - 每条分镜强制包含音景（`Dialogue` 引号台词 + `SFX:` + `Ambient noise:` + 可选 `Score:`），避免无音频指令导致模型随机生成杂音。

---

## 三种执行模式 / Execution Modes

| 模式 | 适用场景 | 行为说明 |
| :--- | :--- | :--- |
| **Mode A：检查点浏览器自动化** *(默认)* | 桌面端已登录 Google Flow | 使用 Antigravity 内置 `browser` 子代理操作 `flow.google.com`，消耗积分前先读取 `Generating will use <N> credits` 并请你确认 |
| **Mode B：全自动流水线** | 明确指定「全自动 / auto mode / full-auto」 | 端到端自动完成资产上传、试拍、成片与下载；遇登录、2FA、CAPTCHA 或积分墙仍自动安全暂停 |
| **Mode C：离线提示词包 + 本地合成** | 远程云端沙盒无法交互登录 Flow 时 | 输出已通过校验的 `bible.json`、`storyboard.json`、`storyboard.md`、参考关键帧、可复制 Flow 提示词表与 FFmpeg 合成指令 |

---

## 六阶段流程概览 / 6-Stage Pipeline

```text
Stage 0: 规格锁定 (16:9 / 9:16, 6–10s/镜, Plan档位, 执行模式)
   ↓
Stage 1: 视觉圣经 + 分镜 + validate_storyboard.py 自动校验与积分审计
   ↓
Stage 2: Asset-First 资产锁定 (Nano Banana 3 / 2 Lite 角色三视图 & 关键帧)
   ↓
Stage 3: 360p x1 低成本试拍 + Rule-of-3 前 3 镜质检 + 尾帧续接
   ↓
Stage 4: 720p 成片分级渲染 + 1080p/4K 放大 + Flow Tools & Lyria 3 Pro 精修
   ↓
Stage 5: assemble_video.py 本地 24fps/-14 LUFS 母带混音 + QA 拼图验收
```

---

## 目录结构 / Repository Structure

```text
flow-video-studio/
├── README.md
├── .gitignore
├── plugin.json                     # Antigravity 插件清单 (支持 agy plugin install)
├── .agents/
│   └── skills.json                 # 关联为项目仓库时自动加载 skills/flow-video-studio
└── skills/
    └── flow-video-studio/
        ├── SKILL.md                # 核心工作流指令
        ├── references/
        │   ├── prompt-architecture.md      # 7 段式公式、4 层音频、6 套模板与排障表
        │   ├── flow-ui-automation.md       # Flow 自动化规范、模型与最新积分矩阵
        │   ├── consistency-and-editing.md  # 角色一致性、尾帧续接、Flow Tools 与 QA 标准
        │   └── storyboard-template.md      # bible.json / storyboard.json Schema 与案例
        └── scripts/
            ├── validate_storyboard.py      # 分镜 Schema、运镜冲突、Token 与积分预算预检
            └── assemble_video.py           # FFmpeg 探测、尾帧提取、混音合成与 QA 拼图
```

---

## 在 Antigravity 中安装与使用 / Installation & Usage

### 方式一：关联到 Antigravity 项目（推荐，云端/本地自动生效）
将本仓库 `guaimiao666/flow-video-studio` 挂载到你的 Antigravity Project 中，仓库内的 `.agents/skills.json` 会自动引导 Antigravity 加载 `skills/flow-video-studio`，无需额外复制文件。

### 方式二：作为 Antigravity 插件安装
```bash
agy plugin install https://github.com/guaimiao666/flow-video-studio
```

### 方式三：手动复制到本地工作区或全局 Skill 目录
```bash
# 仅当前仓库生效
cp -r skills/flow-video-studio <your-project>/.agents/skills/

# 全局所有项目生效
cp -r skills/flow-video-studio ~/.gemini/config/skills/
```

---

## 命令行工具速查 / CLI Tools Quickstart

### 1. 分镜与积分预算预检 (`validate_storyboard.py`)
```bash
python3 skills/flow-video-studio/scripts/validate_storyboard.py path/to/storyboard.json --plan pro --strict
```
自动检查：画幅合法性（`16:9` / `9:16`）、套餐时长限制、音频提示缺失、>1024 Token 超限、矛盾运镜修饰词、`60fps` 误写、否定词陷阱，并输出 Draft (`360p`) + Final (`720p`) 积分预算与 `Veo 3.1 Lite` 省积分建议。

### 2. FFmpeg 后期合成与尾帧提取 (`assemble_video.py`)
```bash
# 查看所有下载片段编码与音轨详情
python3 skills/flow-video-studio/scripts/assemble_video.py probe clips/

# 提取第 1 镜尾帧用于 Flow Frames-to-Video 无缝续接
python3 skills/flow-video-studio/scripts/assemble_video.py extract-last-frame clips/s01.mp4 keyframes/s01_last.png

# 统一 24fps、-14 LUFS 响度均衡、BGM 混音与字幕烧录
python3 skills/flow-video-studio/scripts/assemble_video.py assemble \
  --clips clips/s01.mp4 clips/s02.mp4 clips/s03.mp4 \
  --output final.mp4 --aspect 9:16 --crossfade 0.4 --bgm music/theme.mp3 --normalize-audio

# 生成 4x3 视觉 QA 拼图
python3 skills/flow-video-studio/scripts/assemble_video.py contact-sheet --video final.mp4 --output qa_sheet.png
```
*(本地执行合成需预先安装 `ffmpeg` / `ffprobe`；支持 `--dry-run` 预览完整命令。)*

---

## Antigravity 调用示例 / Example Prompts

- **检查点模式（默认，稳健省积分）**：
  > 「使用 `flow-video-studio` 技能，为我的独立游戏创作一条 24 秒 `9:16` 竖屏宣传短片（Google AI Pro 档位）。先生成视觉圣经和分镜并完成积分校验，再到 Flow 按 360p 试拍。」
- **全自动浏览器模式（桌面端已登录 Flow）**：
  > 「用 `flow-video-studio` 全自动模式（auto mode）在 Google Flow 制作一个 3 镜头的赛博雨夜短片（`16:9`），完成 360p 试拍、1080p 导出并用 FFmpeg 合成终版。」
- **离线提示词包模式（Mode C）**：
  > 「按 `flow-video-studio` 的 Mode C，策划一条 30 秒极简科技产品广告（`16:9`），输出校验通过的 `bible.json`、`storyboard.json`、可直接粘贴进 Flow 的提示词和 FFmpeg 合成指令。」
