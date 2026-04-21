# 圆锥与圆柱体积关系动画

使用 [Manim Community Edition](https://www.manim.community/) 制作的数学教学动画，直观演示**等高等底面积的圆锥体积是圆柱体积的 1/3**。

动画通过三次从圆锥倒水到圆柱的过程，展示圆柱恰好被填满，从而得出结论：**V柱 = 3 × V锥**。

## 环境要求

- Python 3.14+
- [uv](https://docs.astral.sh/uv/) (Astral 出品的 Python 包管理工具)
- 系统依赖：`cairo`、`pango`、`ffmpeg`

macOS 安装系统依赖：

```bash
brew install cairo pango ffmpeg
```

## 快速开始

```bash
# 安装 Python 依赖
uv sync

# 渲染 1080p/60fps 高清视频
uv run manim render -qh src/scene.py ConeCylinderVolume

# 渲染 480p 低清预览（更快）
uv run manim render -ql src/scene.py ConeCylinderVolume
```

输出视频位于 `media/videos/scene/` 目录下。

## 项目结构

```
├── pyproject.toml   # 项目配置 + ruff lint 配置
├── src/
│   └── scene.py     # Manim 动画场景
└── README.md
```
