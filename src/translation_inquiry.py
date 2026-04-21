"""平移探究动画：不规则四边形经过平移后的性质。

渲染命令：
    uv run manim render -qh src/translation_inquiry.py TranslationQuadrilateralInquiry
"""

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    WHITE,
    YELLOW,
    BackgroundRectangle,
    Create,
    Dot,
    DrawBorderThenFill,
    FadeIn,
    FadeOut,
    ImageMobject,
    LaggedStart,
    Line,
    NumberPlane,
    Polygon,
    Rectangle,
    Text,
    VGroup,
    config,
    smooth,
)
from manim_voiceover import VoiceoverScene

from edge_tts_service import EdgeTTSService

BG_IMAGE_PATH = "media/images/background/elementary-bg.png"
CARD_FILL = "#16324F"
ORIGINAL_COLOR = "#2F4858"
IMAGE_COLOR = "#3399D8"
SEGMENT_COLOR = "#F08A5D"

TITLE_TEXT = "平移探究"
MATCH_TEXT = "形状、大小完全相同"
CONCLUSION_TEXT = "这些线段都是水平的，所以互相平行\n每组对应点之间的距离都是四格，所以长度相等"

GRID_X_RANGE = [-6, 6, 1]
GRID_Y_RANGE = [-4, 4, 1]
GRID_UNIT = 0.58
GRID_CENTER = DOWN * 0.22

BASE_COORDS = [
    (-5, -1),  # A
    (-4, 2),   # B
    (-2, 1),   # C
    (-1, -2),  # D
]
TRANSLATION_COORDS = (4, 0)
VERTEX_NAMES = ["A", "B", "C", "D"]
LABEL_DIRECTIONS = {
    "A": LEFT + DOWN,
    "B": LEFT + UP,
    "C": RIGHT + UP,
    "D": RIGHT + DOWN,
}


class TranslationQuadrilateralInquiry(VoiceoverScene):
    """演示不规则四边形经过平移后的图形性质。"""

    def construct(self):
        self.set_speech_service(EdgeTTSService(voice="zh-CN-XiaoxiaoNeural"))
        self.add_background()
        self.add_grid_board()
        self.show_title()
        self.build_geometry()
        self.show_original_polygon()
        self.show_translation()
        self.show_overlap()
        self.show_vertices()
        self.show_corresponding_segments()
        self.wait(0.6)

    def add_background(self):
        background = ImageMobject(BG_IMAGE_PATH)
        background.scale_to_fit_width(config.frame_width)
        if background.height < config.frame_height:
            background.scale_to_fit_height(config.frame_height)
        background.move_to(ORIGIN)
        background.set_z_index(-10)
        self.add(background)

    def add_grid_board(self):
        board_width = GRID_UNIT * (GRID_X_RANGE[1] - GRID_X_RANGE[0])
        board_height = GRID_UNIT * (GRID_Y_RANGE[1] - GRID_Y_RANGE[0])

        self.grid_board = Rectangle(
            width=board_width,
            height=board_height,
            fill_color=WHITE,
            fill_opacity=0.96,
            stroke_color=BLACK,
            stroke_width=1.2,
        )
        self.grid_board.move_to(GRID_CENTER)
        self.grid_board.set_z_index(-3)

        self.grid_plane = NumberPlane(
            x_range=GRID_X_RANGE,
            y_range=GRID_Y_RANGE,
            x_length=GRID_UNIT * (GRID_X_RANGE[1] - GRID_X_RANGE[0]),
            y_length=GRID_UNIT * (GRID_Y_RANGE[1] - GRID_Y_RANGE[0]),
            axis_config={"stroke_opacity": 0},
            background_line_style={
                "stroke_color": BLACK,
                "stroke_width": 1.2,
                "stroke_opacity": 0.52,
            },
            faded_line_style={
                "stroke_color": BLACK,
                "stroke_width": 0.8,
                "stroke_opacity": 0,
            },
        )
        self.grid_plane.move_to(self.grid_board.get_center())
        self.grid_plane.set_z_index(-2)
        self.add(self.grid_board, self.grid_plane)

    def show_title(self):
        title = Text(TITLE_TEXT, font_size=32, color=YELLOW)
        self.title_card = self._build_card(title, buff=0.16)
        self.title_card.to_edge(UP, buff=0.28)
        self.play(FadeIn(self.title_card), run_time=0.6)

    def build_geometry(self):
        self.base_points = np.array(
            [self.grid_plane.c2p(x, y) for x, y in BASE_COORDS],
            dtype=float,
        )
        self.translation_shift = self._grid_vector(*TRANSLATION_COORDS)
        self.image_points = self.base_points + self.translation_shift

        self.original_polygon = self._build_polygon(
            self.base_points,
            stroke_color=ORIGINAL_COLOR,
            fill_opacity=0.14,
        )
        self.image_polygon = self._build_polygon(
            self.base_points,
            stroke_color=IMAGE_COLOR,
            fill_opacity=0.22,
        )
        self.image_polygon.set_opacity(0)

        self.match_card = self._build_card(
            Text(MATCH_TEXT, font_size=26, color=YELLOW),
            buff=0.16,
        )
        self.match_card.to_edge(DOWN, buff=0.42)

        self.conclusion_card = self._build_card(
            Text(CONCLUSION_TEXT, font_size=22, color=YELLOW, line_spacing=0.8),
            buff=0.18,
        )
        self.conclusion_card.to_edge(DOWN, buff=0.38)

        self.original_dots, self.original_labels = self._build_vertex_annotations(
            self.base_points,
            VERTEX_NAMES,
            color=ORIGINAL_COLOR,
        )
        self.image_dots, self.image_labels = self._build_vertex_annotations(
            self.image_points,
            [f"{name}'" for name in VERTEX_NAMES],
            color=IMAGE_COLOR,
        )
        self.segment_groups = self._build_corresponding_segments()

    def show_original_polygon(self):
        with self.voiceover(text="这是一个四边形。") as tracker:
            self.play(
                DrawBorderThenFill(self.original_polygon),
                run_time=min(1.0, tracker.duration * 0.75),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_translation(self):
        self.add(self.image_polygon)
        with self.voiceover(
            text="现在把四边形向右平移，得到平移后的图形。"
        ) as tracker:
            self.play(
                self.image_polygon.animate.shift(self.translation_shift).set_opacity(1),
                run_time=min(1.8, tracker.duration * 0.7),
                rate_func=smooth,
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_overlap(self):
        with self.voiceover(
            text=(
                "把平移后的图形移回去，我们发现它能和原来的图形完全重合。"
                "说明经过平移后，图形的形状和大小都没有改变。"
            )
        ) as tracker:
            self.play(
                FadeIn(self.match_card, shift=UP * 0.12),
                self.image_polygon.animate.shift(-self.translation_shift).set_fill(
                    opacity=0.32
                ),
                run_time=min(1.5, tracker.duration * 0.42),
                rate_func=smooth,
            )
            self.wait(0.2)
            self.play(
                self.image_polygon.animate.shift(self.translation_shift).set_fill(
                    opacity=0.22
                ),
                run_time=min(1.2, tracker.duration * 0.26),
                rate_func=smooth,
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_vertices(self):
        vertex_groups = [
            self.original_dots,
            self.original_labels,
            self.image_dots,
            self.image_labels,
        ]
        with self.voiceover(
            text=(
                "再来看各个顶点，原来的顶点分别是A、B、C、D，"
                "平移后对应的是A撇儿、B撇儿、C撇儿、D撇儿。"
            )
        ) as tracker:
            self.play(
                FadeOut(self.match_card, shift=DOWN * 0.08),
                LaggedStart(
                    *[FadeIn(group, shift=UP * 0.08) for group in vertex_groups],
                    lag_ratio=0.08,
                ),
                run_time=min(1.6, tracker.duration * 0.68),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_corresponding_segments(self):
        with self.voiceover(
            text=(
                "把每一组对应点连接起来，可以看到这些线段方向相同，都是水平的，所以它们互相平行。"
                "再看一看，每组对应点之间的距离都是四格，所以这些线段长度相等。"
            )
        ) as tracker:
            self.play(
                LaggedStart(*[Create(segment) for segment in self.segment_groups], lag_ratio=0.08),
                run_time=min(1.8, tracker.duration * 0.48),
            )
            self.play(
                FadeIn(self.conclusion_card, shift=UP * 0.12),
                run_time=min(0.8, tracker.duration * 0.15),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def _build_polygon(self, points, *, stroke_color, fill_opacity):
        polygon = Polygon(
            *points,
            stroke_color=stroke_color,
            stroke_width=4,
            fill_color=stroke_color,
            fill_opacity=fill_opacity,
        )
        polygon.set_z_index(2)
        return polygon

    def _build_vertex_annotations(self, points, names, *, color):
        dots = VGroup()
        labels = VGroup()
        for point, name in zip(points, names):
            base_name = name.replace("'", "")
            dot = Dot(point=point, radius=0.06, color=color)
            dot.set_z_index(7)

            label = Text(name, font_size=24, color=color)
            label.next_to(dot, LABEL_DIRECTIONS[base_name], buff=0.12)
            label.set_z_index(8)

            dots.add(dot)
            labels.add(label)
        return dots, labels

    def _build_corresponding_segments(self):
        segment_groups = VGroup()
        for start, end in zip(self.base_points, self.image_points):
            segment = Line(
                start=start,
                end=end,
                color=SEGMENT_COLOR,
                stroke_width=4,
            )
            segment.set_z_index(5)
            segment_groups.add(segment)
        return segment_groups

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

    def _grid_vector(self, dx, dy):
        return self.grid_plane.c2p(dx, dy) - self.grid_plane.c2p(0, 0)
