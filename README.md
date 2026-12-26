# 白龙·无声 · 精灵图工具

从「白龙·无声」桌宠制作流程整理出的开源 Python 工具。用自有或获授权的透明 PNG 帧打包精灵图、检查布局，并在本地查看动作循环。可在 Windows、macOS 和 Linux 上运行，使用时无需连接服务或登录账号。

## 快速开始

需要 Python 3.10 或更高版本。建议在 Python 虚拟环境中安装依赖。

```sh
python -m pip install -r requirements.txt
python pet_atlas.py pack frames out/pet.png
python pet_atlas.py check out/pet.png
python pet_atlas.py preview out/pet.png preview
```

单帧尺寸为 192 × 208，四角透明。将各组帧按下表放入 `frames/` 下的同名目录，依次命名为 `00.png`、`01.png` 等。`pack` 按固定格位原样放置像素。请在打包前自行对齐角色比例、基线和动作顺序。输出文件已存在时，`pack` 会提示使用新文件名。

| 行（从 0 开始） | 目录 | 帧数 | 用途 |
| --- | --- | ---: | --- |
| 0 | `idle` | 6 | 待机 |
| 1 | `running-right` | 8 | 向屏幕右侧移动 |
| 2 | `running-left` | 8 | 向屏幕左侧移动 |
| 3 | `waving` | 4 | 挥手 |
| 4 | `jumping` | 5 | 起跳并落回原位置 |
| 5 | `failed` | 8 | 失败反应 |
| 6 | `waiting` | 6 | 等待输入 |
| 7 | `running` | 6 | 专注工作 |
| 8 | `review` | 6 | 复核 |
| 9 | `look-0` | 8 | 0° 至 157.5° |
| 10 | `look-1` | 8 | 180° 至 337.5° |

方向从正上方开始，每 22.5° 顺时针一格。默认输出 v2（1536 × 2288，73 帧）。生成仅有前九行的旧版格式时可传入 `--version 1`（1536 × 1872，57 帧）。`check` 和 `preview` 也接受已有的静态 PNG 或 WebP 图集。预览默认每帧 160 ms，可用 `--frame-ms` 调整。

结构检查覆盖尺寸、已用格位、未用格位和透明四角。动作语义、边缘、比例和方向衔接需结合预览人工检查。GIF 为本地预览，实际显示和安装取决于所用客户端。

## 许可

仓库中的原创工具和文档采用 [MIT License](LICENSE)。原桌宠是参考 [GPT-Niang](https://github.com/T7moris/GPT-Niang) 制作的个人同人适配。该角色的素材声明为其美术规定了单独的授权范围，因此本仓库只分发工具与说明。使用时请准备有权使用的图集或帧。项目与 OpenAI、GPT-Niang 维护者无官方关联。[上游素材声明](https://github.com/T7moris/GPT-Niang/blob/main/gpt-niang-usage/assets/CHARACTER-NOTICE.txt)
