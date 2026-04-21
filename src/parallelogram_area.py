"""平行四边形面积推导动画：剪拼成长方形，得到 S=ah。

渲染命令：
    uv run manim render -qh src/parallelogram_area.py ParallelogramAreaInquiry
"""

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    YELLOW,
    BackgroundRectangle,
    Create,
    DashedLine,
    DrawBorderThenFill,
    FadeIn,
    FadeOut,
    ImageMobject,
    Indicate,
    Line,
    MathTex,
    Polygon,
    Rectangle,
    Text,
    TexTemplateLibrary,
    Transform,
    VGroup,
    config,
    smooth,
)
from manim_voiceover import VoiceoverScene

from edge_tts_service import EdgeTTSService

BG_IMAGE_PATH = "media/images/background/elementary-bg.png"
CARD_FILL = "#16324F"
SHAPE_STROKE = "#2E6F86"
SHAPE_FILL = "#B9E3F1"
CUT_FILL = "#D7F1FA"
MEASURE_COLOR = "#E76F51"

TITLE_TEXT = "平行四边形面积探究"
HINT_TEXT = "转化成长方形"

BOARD_WIDTH = 8.2
BOARD_HEIGHT = 4.7
BOARD_CENTER = DOWN * 0.08

A = np.array([-3.0, -1.25, 0.0])
B = np.array([1.4, -1.25, 0.0])
D = np.array([-1.6, 1.05, 0.0])
C = np.array([2.8, 1.05, 0.0])
H = np.array([-1.6, -1.25, 0.0])
J = np.array([2.8, -1.25, 0.0])


class ParallelogramAreaInquiry(VoiceoverScene):
    """演示平行四边形通过剪拼转化成长方形，推出面积公式。"""

    def construct(self):
        self.set_speech_service(EdgeTTSService(voice="zh-CN-XiaoxiaoNeural"))
        self.add_background()
        self.add_geometry_board()
        self.show_title()
        self.build_geometry()
        self.show_parallelogram()
        self.show_conversion_hint()
        self.cut_left_triangle()
        self.rearrange_to_rectangle()
        self.show_correspondence()
        self.show_formula()
        self.wait(0.6)

    def add_background(self):
        background = ImageMobject(BG_IMAGE_PATH)
        background.scale_to_fit_width(config.frame_width)
        if background.height < config.frame_height:
            background.scale_to_fit_height(config.frame_height)
        background.move_to(ORIGIN)
        background.set_z_index(-10)
        self.add(background)

    def add_geometry_board(self):
        self.board = Rectangle(width=BOARD_WIDTH, height=BOARD_HEIGHT, stroke_width=0)
        self.board.move_to(BOARD_CENTER)

    def show_title(self):
        title = Text(TITLE_TEXT, font_size=30, color=YELLOW)
        self.title_card = self._build_card(title, buff=0.16)
        self.title_card.to_edge(UP, buff=0.28)
        self.play(FadeIn(self.title_card), run_time=0.6)

    def build_geometry(self):
        self.base_vector = B - A

        self.parallelogram = self._build_shape(Polygon(A, B, C, D), SHAPE_FILL)
        self.remaining_piece = self._build_shape(Polygon(H, B, C, D), SHAPE_FILL)
        self.cut_triangle = self._build_shape(Polygon(A, H, D), CUT_FILL)
        self.cut_triangle.set_z_index(4)

        self.rectangle = self._build_shape(Polygon(H, J, C, D), SHAPE_FILL)
        self.rectangle.set_z_index(2)

        self.height_guide = DashedLine(
            D,
            H,
            color=MEASURE_COLOR,
            dash_length=0.16,
            stroke_width=3,
        )
        self.height_guide.set_z_index(6)

        self.height_right_angle = self._build_right_angle(H)
        self.height_right_angle.set_z_index(6)

        self.base_label = MathTex("a", font_size=34, color=YELLOW)
        self.base_label.next_to(Line(A, B), DOWN, buff=0.18)
        self.base_label.set_z_index(7)

        self.height_label = MathTex("h", font_size=34, color=YELLOW)
        self.height_label.next_to(self.height_guide, LEFT, buff=0.18)
        self.height_label.set_z_index(7)

        self.rect_base_label = MathTex("a", font_size=34, color=YELLOW)
        self.rect_base_label.next_to(Line(H, J), DOWN, buff=0.18)
        self.rect_base_label.set_z_index(7)

        self.rect_height_label = MathTex("h", font_size=34, color=YELLOW)
        self.rect_height_label.next_to(Line(H, D), LEFT, buff=0.18)
        self.rect_height_label.set_z_index(7)

        self.rect_base_highlight = Line(H, J, color=MEASURE_COLOR, stroke_width=5)
        self.rect_base_highlight.set_z_index(5)

        self.rect_height_highlight = Line(H, D, color=MEASURE_COLOR, stroke_width=5)
        self.rect_height_highlight.set_z_index(5)

        hint = Text(HINT_TEXT, font_size=24, color=YELLOW)
        self.hint_card = self._build_card(hint, buff=0.12)
        self.hint_card.move_to(self.board.get_top() + DOWN * 0.45 + RIGHT * 1.45)

        relation_line1 = VGroup(
            Text("长 = 底", font_size=24, color=YELLOW),
            MathTex("a", font_size=30, color=YELLOW),
        ).arrange(RIGHT, buff=0.08)
        relation_line2 = VGroup(
            Text("宽 = 高", font_size=24, color=YELLOW),
            MathTex("h", font_size=30, color=YELLOW),
        ).arrange(RIGHT, buff=0.08)
        relation_group = VGroup(relation_line1, relation_line2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        self.relation_card = self._build_card(relation_group, buff=0.14)
        self.relation_card.to_edge(DOWN, buff=1.45)

        formula_step = MathTex(
            r"\text{面积}=\text{长}\times\text{宽}=a\times h",
            tex_template=TexTemplateLibrary.ctex,
            font_size=40,
            color=YELLOW,
        )
        self.formula_step_card = self._build_card(formula_step, buff=0.18)
        self.formula_step_card.to_edge(DOWN, buff=0.36)

        final_formula = MathTex(
            r"S=ah",
            tex_template=TexTemplateLibrary.ctex,
            font_size=54,
            color=YELLOW,
        )
        self.final_formula_card = self._build_card(final_formula, buff=0.18)
        self.final_formula_card.to_edge(DOWN, buff=0.36)

    def show_parallelogram(self):
        with self.voiceover(text="这是一个平行四边形，它的底是a，高是h。") as tracker:
            self.play(
                DrawBorderThenFill(self.parallelogram),
                Create(self.height_guide),
                FadeIn(self.height_right_angle),
                FadeIn(self.base_label),
                FadeIn(self.height_label),
                run_time=min(1.6, tracker.duration * 0.72),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_conversion_hint(self):
        with self.voiceover(
            text="如果把它转化成我们熟悉的长方形，就更容易计算面积了。"
        ) as tracker:
            self.play(
                FadeIn(self.hint_card, shift=UP * 0.1),
                run_time=min(0.8, tracker.duration * 0.35),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def cut_left_triangle(self):
        with self.voiceover(text="先沿着这条高，把左边的三角形剪下来。") as tracker:
            self.play(
                Indicate(self.height_guide, color=MEASURE_COLOR, scale_factor=1.04),
                run_time=min(0.6, tracker.duration * 0.22),
            )
            self.play(
                FadeOut(self.parallelogram),
                FadeIn(self.remaining_piece),
                FadeIn(self.cut_triangle),
                run_time=min(1.0, tracker.duration * 0.38),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def rearrange_to_rectangle(self):
        with self.voiceover(
            text="再把剪下来的三角形平移到右边，就拼成了一个长方形。"
        ) as tracker:
            self.play(
                FadeOut(self.hint_card, shift=UP * 0.08),
                self.cut_triangle.animate.shift(self.base_vector),
                run_time=min(1.6, tracker.duration * 0.55),
                rate_func=smooth,
            )
            self.play(
                FadeOut(self.remaining_piece),
                FadeOut(self.cut_triangle),
                FadeIn(self.rectangle),
                run_time=min(0.8, tracker.duration * 0.2),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_correspondence(self):
        with self.voiceover(
            text=(
                "这个长方形的长，正好等于平行四边形的底a。"
                "这个长方形的宽，正好等于平行四边形的高h。"
            )
        ) as tracker:
            self.play(
                Transform(self.base_label, self.rect_base_label),
                Transform(self.height_label, self.rect_height_label),
                Transform(self.height_guide, self.rect_height_highlight),
                Create(self.rect_base_highlight),
                run_time=min(1.3, tracker.duration * 0.45),
            )
            self.play(
                FadeIn(self.relation_card, shift=UP * 0.12),
                run_time=min(0.8, tracker.duration * 0.18),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_formula(self):
        with self.voiceover(
            text=(
                "长方形的面积等于长乘宽，所以平行四边形的面积就等于底乘高，"
                "写成公式就是S等于a h。"
            )
        ) as tracker:
            self.play(
                FadeIn(self.formula_step_card, shift=UP * 0.12),
                run_time=min(0.8, tracker.duration * 0.18),
            )
            self.play(
                FadeOut(self.relation_card),
                Transform(self.formula_step_card, self.final_formula_card),
                run_time=min(1.1, tracker.duration * 0.24),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def _build_shape(self, shape, fill_color):
        shape.set_stroke(SHAPE_STROKE, width=4.6)
        shape.set_fill(fill_color, opacity=0.38)
        shape.set_z_index(2)
        return shape

    def _build_right_angle(self, point, size=0.18):
        marker = Polygon(
            point,
            point + RIGHT * size,
            point + RIGHT * size + UP * size,
            point + UP * size,
            color=MEASURE_COLOR,
            stroke_width=2.5,
        )
        marker.set_fill(opacity=0)
        return marker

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
