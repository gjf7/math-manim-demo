"""圆锥与圆柱体积关系动画（纯 2D + 语音旁白）：倒三次水刚好填满。

圆锥：尖朝下、开口朝上（像杯子），装水后向圆柱方向倾斜倒入。

渲染命令：
    uv run manim render -qh src/scene.py ConeCylinderVolume
"""

import numpy as np
from manim import (
    DOWN,
    Intersection,
    ORIGIN,
    LEFT,
    RIGHT,
    UP,
    YELLOW,
    AnimationGroup,
    BackgroundRectangle,
    CubicBezier,
    Dot,
    Ellipse,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    ImageMobject,
    LaggedStart,
    MathTex,
    MoveAlongPath,
    Polygon,
    Rectangle,
    Restore,
    Succession,
    Text,
    TexTemplateLibrary,
    Transform,
    VGroup,
    Write,
    config,
    smooth,
)
from manim_voiceover import VoiceoverScene

from edge_tts_service import EdgeTTSService

BG_IMAGE_PATH = "media/images/background/elementary-bg.png"
WATER = "#4A90D9"
WATER_LIGHT = "#92D4FF"
WATER_DARK = "#3576B7"
STREAM_HIGHLIGHT = "#D6F4FF"
CONE_GREEN = "#58C4A7"
CYL_BLUE = "#6CB4EE"
CARD_FILL = "#16324F"

RIM_HEIGHT = 0.42
TILT_ANGLE = 0.72


VOICEOVER_POUR = {
    1: "我们先在圆锥中装满水，然后倒入圆柱。第一次倒完，水只填到了圆柱的三分之一。",
    2: "再装满一次圆锥，第二次倒入圆柱。水面到了三分之二的位置。",
    3: "最后再来一次，第三次把圆锥的水倒入圆柱。圆柱刚好被倒满了！",
}


class ConeCylinderVolume(VoiceoverScene):
    """演示等高等底的圆锥体积 x 3 = 圆柱体积（纯 2D + 语音旁白）。"""

    W = 2.0
    H = 3.0
    CYL_X = -2.8
    CONE_X = 2.8
    BASE_Y = -1.5

    def construct(self):
        self.set_speech_service(EdgeTTSService(voice="zh-CN-XiaoxiaoNeural"))
        self.add_background()
        self.show_question()
        self.show_shapes()
        self.pour_water_three_times()
        self.show_conclusion()

    def add_background(self):
        background = ImageMobject(BG_IMAGE_PATH)
        background.scale_to_fit_width(config.frame_width)
        if background.height < config.frame_height:
            background.scale_to_fit_height(config.frame_height)
        background.move_to(ORIGIN)
        background.set_z_index(-10)
        self.add(background)

    def _build_card(self, content, *, buff=0.16):
        card_bg = BackgroundRectangle(
            content,
            color=CARD_FILL,
            fill_opacity=0.62,
            buff=buff,
        )
        card_bg.set_stroke(YELLOW, width=1.2, opacity=0.2)
        card_bg.set_z_index(20)
        content.set_z_index(21)
        return VGroup(card_bg, content)

    # ── 辅助：构建 2D 圆柱 ───────────────────────────────────

    def _build_cylinder(self, x, color, opacity=0.2):
        body = Rectangle(
            width=self.W,
            height=self.H,
            fill_opacity=opacity,
            fill_color=color,
            stroke_color=color,
            stroke_width=2,
        ).move_to([x, self.BASE_Y + self.H / 2, 0])
        body.set_z_index(5)
        ell_top = Ellipse(width=self.W, height=0.45, color=color, stroke_width=2).move_to(
            body.get_top()
        )
        ell_top.set_z_index(7)
        ell_bot = Ellipse(width=self.W, height=0.45, color=color, stroke_width=2).move_to(
            body.get_bottom()
        )
        ell_bot.set_stroke(opacity=1)
        ell_bot.set_z_index(6)
        return VGroup(body, ell_top, ell_bot)

    def _build_split_ellipse(
        self,
        *,
        width,
        height,
        center,
        upper_color,
        lower_color,
        fill_opacity=1.0,
        outline_color=None,
        outline_width=0,
        outline_opacity=1.0,
    ):
        ellipse = Ellipse(width=width, height=height).move_to(center)
        clip_width = width + 0.3
        clip_height = height + 0.3

        upper_clip = Rectangle(width=clip_width, height=clip_height, stroke_width=0)
        upper_clip.move_to(np.array(center) + UP * (clip_height / 2))
        lower_clip = Rectangle(width=clip_width, height=clip_height, stroke_width=0)
        lower_clip.move_to(np.array(center) + DOWN * (clip_height / 2))

        upper_half = Intersection(ellipse.copy(), upper_clip)
        upper_half.set_fill(upper_color, opacity=fill_opacity)
        upper_half.set_stroke(width=0)

        lower_half = Intersection(ellipse.copy(), lower_clip)
        lower_half.set_fill(lower_color, opacity=fill_opacity)
        lower_half.set_stroke(width=0)

        parts = VGroup(upper_half, lower_half)
        if outline_color is not None and outline_width > 0:
            outline = Ellipse(width=width, height=height).move_to(center)
            outline.set_fill(opacity=0)
            outline.set_stroke(outline_color, width=outline_width, opacity=outline_opacity)
            parts.add(outline)
        return parts

    # ── 辅助：构建 2D 圆锥（尖朝下，开口朝上）────────────────

    def _build_cone(self, x, color, opacity=0.2):
        top_y = self.BASE_Y + self.H
        tl = [x - self.W / 2, top_y, 0]
        tr = [x + self.W / 2, top_y, 0]
        apex = [x, self.BASE_Y, 0]
        body = Polygon(
            tl,
            tr,
            apex,
            fill_opacity=opacity,
            fill_color=color,
            stroke_color=color,
            stroke_width=2,
        )
        body.set_z_index(5)

        opening = Ellipse(
            width=self.W,
            height=RIM_HEIGHT,
            color=color,
            stroke_width=2,
        )
        opening.move_to([x, top_y, 0])
        opening.set_z_index(7)

        return VGroup(body, opening)

    # ── 辅助：构建圆锥内水（尖朝下的蓝色三角形 + 顶部水面椭圆）─

    def _build_water_in_cone(self):
        cx = self.CONE_X
        top_y = self.BASE_Y + self.H
        edge_inset = 0.03
        tl = [cx - self.W / 2 + edge_inset, top_y - 0.03, 0]
        tr = [cx + self.W / 2 - edge_inset, top_y - 0.03, 0]
        apex = [cx, self.BASE_Y + 0.04, 0]
        tri = Polygon(tl, tr, apex, fill_opacity=0.6, fill_color=WATER, stroke_width=0)
        ell = Ellipse(
            width=self.W - edge_inset * 2,
            height=0.40,
            fill_opacity=0.6,
            fill_color=WATER,
            stroke_width=0,
        ).move_to([cx, top_y - 0.03, 0])
        water = VGroup(tri, ell)
        water.set_z_index(2)
        return water

    # ── 辅助：构建圆柱内水 ──────────────────────────────────

    def _build_water_in_cyl(self, level_h):
        cx = self.CYL_X
        water_width = self.W - 0.04
        body = Rectangle(
            width=water_width,
            height=level_h,
            fill_opacity=0.6,
            fill_color=WATER,
            stroke_width=0,
        ).move_to([cx, self.BASE_Y + level_h / 2, 0])
        ell_top = self._build_split_ellipse(
            width=water_width,
            height=0.40,
            center=body.get_top(),
            upper_color=WATER_LIGHT,
            lower_color=WATER_DARK,
            fill_opacity=0.6,
        )
        ell_bottom = self._build_split_ellipse(
            width=water_width,
            height=0.40,
            center=body.get_bottom(),
            upper_color=WATER_LIGHT,
            lower_color=WATER_DARK,
            fill_opacity=0.6,
        )
        ell_bottom.set_z_index(2)
        body.set_z_index(2.1)
        ell_top.set_z_index(2.2)
        water = VGroup(ell_bottom, body, ell_top)
        return water

    def _build_stream_path(self, pour_start, pour_end):
        ctrl1 = pour_start + LEFT * 0.16 + DOWN * 0.2
        ctrl2 = pour_end + RIGHT * 0.12 + UP * 0.18
        return CubicBezier(pour_start, ctrl1, ctrl2, pour_end)

    def _build_pour_droplets(self, pour_start, guide_curve):
        droplets = VGroup()
        for radius in np.linspace(0.085, 0.045, 6):
            droplet = Dot(point=pour_start, radius=float(radius), color=WATER, stroke_width=0)
            droplet.set_opacity(0.95)
            droplet.set_z_index(3)
            droplets.add(droplet)

        droplet_anims = [
            Succession(
                FadeIn(droplet, scale=0.5, run_time=0.05),
                MoveAlongPath(droplet, guide_curve, run_time=0.38),
                FadeOut(droplet, scale=0.5, run_time=0.08),
            )
            for droplet in droplets
        ]
        return droplets, LaggedStart(*droplet_anims, lag_ratio=0.07)

    # ── 阶段 1：问题 + 几何体 ───────────────────────────────

    def show_question(self):
        question = Text(
            "等底等高的圆柱、圆锥的体积有什么关系呢？",
            font_size=30,
            color=YELLOW,
        )
        question.to_edge(UP, buff=0.35)
        self.question = self._build_card(question, buff=0.18)
        with self.voiceover(
            text="同学们，等底等高的圆柱和圆锥，它们的体积有什么关系呢？让我们通过一个倒水实验来找出答案。"
        ) as tracker:
            self.play(
                FadeIn(self.question[0]),
                Write(self.question[1]),
                run_time=tracker.duration,
            )

    def show_shapes(self):
        self.cyl_shape = self._build_cylinder(self.CYL_X, CYL_BLUE, opacity=0.15)
        self.cone_shape = self._build_cone(self.CONE_X, CONE_GREEN, opacity=0.15)

        self.cyl_label = Text("圆柱", font_size=26, color=CYL_BLUE).next_to(
            self.cyl_shape, DOWN, buff=0.25
        )
        self.cyl_label.set_z_index(10)
        self.cone_label = Text("圆锥", font_size=26, color=CONE_GREEN).next_to(
            self.cone_shape, DOWN, buff=0.25
        )
        self.cone_label.set_z_index(10)

        with self.voiceover(text="这是一个圆柱，这是一个与它等底等高的圆锥。") as tracker:
            self.play(
                GrowFromCenter(self.cyl_shape),
                GrowFromCenter(self.cone_shape),
                run_time=tracker.duration * 0.6,
                rate_func=smooth,
            )
            self.play(
                FadeIn(self.cyl_label),
                FadeIn(self.cone_label),
                run_time=tracker.duration * 0.3,
            )

    # ── 阶段 2-4：三次倒水 ──────────────────────────────────

    def pour_water_three_times(self):
        self.water_level = 0.0
        self.cyl_water = None
        for i in range(3):
            self._pour_once(i + 1)

    def _pour_once(self, iteration: int):
        water_in_cone = self._build_water_in_cone()

        count_text = Text(f"第 {iteration} 次", font_size=28, color=STREAM_HIGHLIGHT)
        count_text.next_to(self.cyl_shape, LEFT, buff=0.5)
        count_label = self._build_card(count_text, buff=0.12)

        with self.voiceover(text=VOICEOVER_POUR[iteration]):
            self.play(
                FadeIn(water_in_cone, shift=UP * 0.15),
                FadeIn(count_label),
                run_time=0.65,
            )
            self.wait(0.2)

            self.cone_shape.save_state()
            self.cone_label.save_state()

            lift_target = np.array([self.CYL_X + 1.95, self.BASE_Y + self.H + 0.18, 0])
            shift_vec = lift_target - np.array(self.cone_shape.get_center())
            self.play(
                self.cone_shape.animate.shift(shift_vec),
                self.cone_label.animate.shift(shift_vec),
                water_in_cone.animate.shift(shift_vec),
                run_time=0.9,
                rate_func=smooth,
            )
            self.wait(0.1)

            tilt_pivot = self.cone_shape.get_center() + RIGHT * 0.62 + DOWN * 0.08
            self.play(
                self.cone_shape.animate.rotate(TILT_ANGLE, about_point=tilt_pivot),
                water_in_cone.animate.rotate(TILT_ANGLE, about_point=tilt_pivot),
                run_time=0.8,
                rate_func=smooth,
            )
            self.wait(0.1)

            opening = self.cone_shape[1]
            pour_start = opening.get_bottom() + LEFT * 0.04 + DOWN * 0.02
            pour_end = self.cyl_shape[1].get_center() + RIGHT * 0.46 + DOWN * 0.02
            stream_path = self._build_stream_path(pour_start, pour_end)
            droplets, droplet_anims = self._build_pour_droplets(pour_start, stream_path)
            self.add(droplets)

            new_level = self.H * iteration / 3.0
            new_water = self._build_water_in_cyl(new_level)

            if self.cyl_water is None:
                thin_water = self._build_water_in_cyl(0.03)
                self.add(thin_water)
                self.cyl_water = thin_water

            self.play(
                AnimationGroup(
                    droplet_anims,
                    FadeOut(water_in_cone, run_time=1.05),
                    Transform(self.cyl_water, new_water, run_time=1.15),
                    lag_ratio=0,
                ),
                run_time=1.15,
                rate_func=smooth,
            )
            self.remove(droplets)
            self.water_level = new_level
            self.wait(0.15)

            self.play(
                Restore(self.cone_shape),
                Restore(self.cone_label),
                run_time=0.85,
                rate_func=smooth,
            )
            self.wait(0.15)

        self.play(FadeOut(count_label), run_time=0.3)
        self.wait(0.3)

    # ── 阶段 5：结论 ─────────────────────────────────────────

    def show_conclusion(self):
        self.play(FadeOut(self.question), run_time=0.5)

        conclusion = MathTex(
            r"V_{\text{圆锥}}=\frac{1}{3}V_{\text{圆柱}}=\frac{1}{3}Sh",
            tex_template=TexTemplateLibrary.ctex,
            font_size=52,
            color=YELLOW,
        )
        conclusion.to_edge(UP, buff=0.45)
        conclusion = self._build_card(conclusion, buff=0.18)
        with self.voiceover(
            text="三次圆锥的水恰好倒满整个圆柱。所以圆柱的体积等于三倍的圆锥体积。也就是说，圆锥的体积是圆柱的三分之一。"
        ) as tracker:
            self.play(
                FadeIn(conclusion[0]),
                Write(conclusion[1]),
                run_time=min(1.5, tracker.duration * 0.4),
            )
            self.wait(tracker.get_remaining_duration())
