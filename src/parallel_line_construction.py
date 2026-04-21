"""过直线外一点作平行线动画：利用同位角相等作图。

渲染命令：
    uv run manim render -qh src/parallel_line_construction.py ParallelLineConstructionInquiry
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
    AnimationGroup,
    Arc,
    BackgroundRectangle,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    ImageMobject,
    Indicate,
    Line,
    MathTex,
    Rectangle,
    Rotate,
    RoundedRectangle,
    Text,
    VGroup,
    config,
)
from manim_voiceover import VoiceoverScene

from edge_tts_service import EdgeTTSService

BG_IMAGE_PATH = "media/images/background/elementary-bg.png"
CARD_FILL = "#16324F"
KNOWN_LINE = "#223843"
CONSTRUCT_LINE = "#356D8C"
ARC_COLOR = "#E76F51"
POINT_COLOR = "#B23A48"
TOOL_FILL = "#F4E1A1"
TOOL_STROKE = "#9E7B3F"
TOOL_METAL = "#5A657A"

TITLE_TEXT = "过直线外一点作平行线"
GOAL_TEXT = "过点C作AB的平行线"

BOARD_WIDTH = 8.6
BOARD_HEIGHT = 5.0
BOARD_CENTER = DOWN * 0.08
ARC_RADIUS = 0.72

A = np.array([-4.1, -1.25, 0.0])
B = np.array([2.15, -1.25, 0.0])
E = np.array([-1.15, -1.25, 0.0])
C = np.array([-0.62, 0.92, 0.0])
F = np.array([-0.33, 2.08, 0.0])
TRANSVERSAL_LOW = np.array([-1.29, -1.86, 0.0])
D_RAY_END = np.array([2.55, 0.92, 0.0])
CD_LEFT_END = np.array([-2.95, 0.92, 0.0])


class ParallelLineConstructionInquiry(VoiceoverScene):
    """演示过直线外一点作已知直线平行线。"""

    def construct(self):
        self.set_speech_service(EdgeTTSService(voice="zh-CN-XiaoxiaoNeural"))
        self.add_background()
        self.add_layout_anchor()
        self.show_title()
        self.build_geometry()
        self.show_condition()
        self.show_goal()
        self.draw_transversal()
        self.highlight_reference_angle()
        self.copy_corresponding_angle()
        self.extend_parallel_line()
        self.show_conclusion()
        self.wait(0.6)

    def add_background(self):
        background = ImageMobject(BG_IMAGE_PATH)
        background.scale_to_fit_width(config.frame_width)
        if background.height < config.frame_height:
            background.scale_to_fit_height(config.frame_height)
        background.move_to(ORIGIN)
        background.set_z_index(-10)
        self.add(background)

    def add_layout_anchor(self):
        self.board = Rectangle(width=BOARD_WIDTH, height=BOARD_HEIGHT, stroke_width=0)
        self.board.move_to(BOARD_CENTER)

    def show_title(self):
        title = Text(TITLE_TEXT, font_size=30, color=YELLOW)
        self.title_card = self._build_card(title, buff=0.16)
        self.title_card.to_edge(UP, buff=0.28)
        self.play(FadeIn(self.title_card), run_time=0.6)

    def build_geometry(self):
        self.transversal_dir = C - E
        self.transversal_unit = self.transversal_dir / np.linalg.norm(self.transversal_dir)

        self.line_ab = Line(A, B, color=KNOWN_LINE, stroke_width=4)
        self.line_ab.set_z_index(2)
        self.line_cef = Line(TRANSVERSAL_LOW, F, color=CONSTRUCT_LINE, stroke_width=4)
        self.line_cef.set_z_index(2)
        self.ray_cd = Line(C, D_RAY_END, color=CONSTRUCT_LINE, stroke_width=4)
        self.ray_cd.set_z_index(2)
        self.line_cd_left = Line(CD_LEFT_END, C, color=CONSTRUCT_LINE, stroke_width=4)
        self.line_cd_left.set_z_index(2)

        self.dot_c = self._build_dot(C, POINT_COLOR)
        self.dot_e = self._build_dot(E, CONSTRUCT_LINE)
        self.dot_f = self._build_dot(F, CONSTRUCT_LINE)
        self.dot_d = self._build_dot(D_RAY_END, CONSTRUCT_LINE)

        self.label_a = self._build_label("A", A, DOWN + LEFT * 0.2, KNOWN_LINE)
        self.label_b = self._build_label("B", B, DOWN + RIGHT * 0.2, KNOWN_LINE)
        self.label_c = self._build_label("C", C, UP + LEFT * 0.2, POINT_COLOR)
        self.label_e = self._build_label("E", E, DOWN + RIGHT * 0.15, CONSTRUCT_LINE)
        self.label_f = self._build_label("F", F, UP + RIGHT * 0.12, CONSTRUCT_LINE)
        self.label_d = self._build_label("D", D_RAY_END, RIGHT + DOWN * 0.1, CONSTRUCT_LINE)

        self.goal_card = self._build_card(Text(GOAL_TEXT, font_size=24, color=YELLOW), buff=0.12)
        self.goal_card.move_to(self.board.get_top() + DOWN * 0.5 + RIGHT * 1.4)

        self.original_arc = self._build_angle_arc(
            center=E,
            start_vector=RIGHT,
            end_vector=self.transversal_unit,
            radius=ARC_RADIUS,
            color=ARC_COLOR,
        )
        self.copied_arc = self._build_angle_arc(
            center=C,
            start_vector=RIGHT,
            end_vector=self.transversal_unit,
            radius=ARC_RADIUS,
            color=ARC_COLOR,
        )
        self.original_arc.set_z_index(5)
        self.copied_arc.set_z_index(5)

        self.point_on_lower_arc = E + RIGHT * ARC_RADIUS
        self.point_on_upper_ray = C + self.transversal_unit * ARC_RADIUS
        self.point_on_upper_arc = C + RIGHT * ARC_RADIUS
        self.original_arc_point = E + self.transversal_unit * ARC_RADIUS
        transfer_radius = np.linalg.norm(self.point_on_lower_arc - self.original_arc_point)
        transfer_angle = np.arctan2(
            self.point_on_upper_arc[1] - self.point_on_upper_ray[1],
            self.point_on_upper_arc[0] - self.point_on_upper_ray[0],
        )
        self.transfer_arc = Arc(
            radius=transfer_radius,
            start_angle=transfer_angle - 0.62,
            angle=1.24,
            arc_center=self.point_on_upper_ray,
            color=ARC_COLOR,
            stroke_width=2.6,
        )
        self.transfer_arc.set_z_index(5)
        self.transfer_mark = self._build_cross_mark(self.point_on_upper_arc, ARC_COLOR)
        self.transfer_mark.set_z_index(6)
        self.transfer_arc_start = self.transfer_arc.get_start()

        self.transversal_ruler = self._build_ruler(TRANSVERSAL_LOW, F, normal_shift=0.14)
        self.parallel_ruler = self._build_ruler(CD_LEFT_END, D_RAY_END, normal_shift=0.14)
        self.reference_compass = self._build_compass(E, self.point_on_lower_arc)
        self.copy_compass = self._build_compass(C, self.point_on_upper_arc)
        self.transfer_compass = self._build_compass(
            self.point_on_upper_ray,
            self.transfer_arc_start,
            apex_boost=0.9,
        )

        relation = VGroup(
            MathTex(r"\angle FCD=\angle CEB", font_size=34, color=YELLOW),
            Text("同位角相等，两直线平行", font_size=22, color=YELLOW),
            MathTex(r"CD\parallel AB", font_size=36, color=YELLOW),
        ).arrange(DOWN, buff=0.1)
        self.result_card = self._build_card(relation, buff=0.16)
        self.result_card.to_edge(DOWN, buff=0.35)

    def show_condition(self):
        with self.voiceover(text="已知一条直线AB，和直线外一点C。") as tracker:
            self.play(
                Create(self.line_ab),
                FadeIn(self.label_a),
                FadeIn(self.label_b),
                FadeIn(self.dot_c),
                FadeIn(self.label_c),
                run_time=min(1.5, tracker.duration * 0.72),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_goal(self):
        with self.voiceover(
            text="下面我们用直尺和圆规，过点C作直线AB的平行线。"
        ) as tracker:
            self.play(
                FadeIn(self.goal_card, shift=UP * 0.1),
                run_time=min(0.8, tracker.duration * 0.35),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def draw_transversal(self):
        with self.voiceover(
            text="先过点C作一条直线，与直线AB相交于点E，并向上延长到点F。"
        ) as tracker:
            self.play(
                FadeIn(self.transversal_ruler, shift=UP * 0.08),
                run_time=min(0.45, tracker.duration * 0.16),
            )
            self.play(
                Create(self.line_cef),
                run_time=min(1.0, tracker.duration * 0.34),
            )
            self.play(
                FadeOut(self.transversal_ruler, shift=UP * 0.08),
                FadeIn(self.dot_e),
                FadeIn(self.label_e),
                FadeIn(self.dot_f),
                FadeIn(self.label_f),
                run_time=min(0.8, tracker.duration * 0.24),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def highlight_reference_angle(self):
        with self.voiceover(
            text="这样就得到一个角，下面要在点C处作出和它相等的同位角。"
        ) as tracker:
            self.play(
                FadeOut(self.goal_card, shift=UP * 0.08),
                FadeIn(self.reference_compass, shift=UP * 0.08),
                run_time=min(0.9, tracker.duration * 0.32),
            )
            self.play(
                AnimationGroup(
                    Create(self.original_arc),
                    Rotate(
                        self.reference_compass,
                        angle=self.original_arc.angle,
                        about_point=E,
                    ),
                    lag_ratio=0,
                ),
                run_time=min(1.0, tracker.duration * 0.24),
            )
            self.play(
                FadeOut(self.reference_compass, shift=UP * 0.08),
                Indicate(self.original_arc, color=ARC_COLOR, scale_factor=1.06),
                run_time=min(0.7, tracker.duration * 0.18),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def copy_corresponding_angle(self):
        with self.voiceover(text="在点C处作角，使角FCD等于角CEB。") as tracker:
            self.play(
                FadeIn(self.copy_compass, shift=UP * 0.08),
                run_time=min(0.4, tracker.duration * 0.14),
            )
            self.play(
                AnimationGroup(
                    Create(self.copied_arc),
                    Rotate(
                        self.copy_compass,
                        angle=self.copied_arc.angle,
                        about_point=C,
                    ),
                    lag_ratio=0,
                ),
                run_time=min(0.9, tracker.duration * 0.22),
            )
            self.play(
                FadeOut(self.copy_compass, shift=UP * 0.08),
                FadeIn(self.transfer_compass, shift=UP * 0.08),
                run_time=min(0.45, tracker.duration * 0.12),
            )
            self.play(
                AnimationGroup(
                    Create(self.transfer_arc),
                    Rotate(
                        self.transfer_compass,
                        angle=self.transfer_arc.angle,
                        about_point=self.point_on_upper_ray,
                    ),
                    lag_ratio=0,
                ),
                run_time=min(0.8, tracker.duration * 0.22),
            )
            self.play(
                FadeIn(self.transfer_mark),
                FadeOut(self.transfer_compass, shift=UP * 0.08),
                FadeIn(self.parallel_ruler, shift=UP * 0.08),
                run_time=min(0.45, tracker.duration * 0.12),
            )
            self.play(
                Create(self.ray_cd),
                FadeIn(self.dot_d),
                FadeIn(self.label_d),
                run_time=min(1.0, tracker.duration * 0.28),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def extend_parallel_line(self):
        with self.voiceover(text="再把这条射线反向延长，得到直线CD。") as tracker:
            self.play(
                Create(self.line_cd_left),
                run_time=min(1.0, tracker.duration * 0.5),
            )
            self.play(
                FadeOut(self.parallel_ruler, shift=UP * 0.08),
                run_time=min(0.35, tracker.duration * 0.14),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def show_conclusion(self):
        with self.voiceover(
            text="因为同位角相等，两直线平行，所以直线CD平行于直线AB。"
        ) as tracker:
            self.play(
                FadeOut(self.transfer_arc),
                FadeOut(self.transfer_mark),
                FadeIn(self.result_card, shift=UP * 0.12),
                run_time=min(1.0, tracker.duration * 0.28),
            )
            self.play(
                Indicate(
                    VGroup(self.original_arc, self.copied_arc),
                    color=ARC_COLOR,
                    scale_factor=1.05,
                ),
                run_time=min(0.8, tracker.duration * 0.18),
            )
            self.wait(max(tracker.get_remaining_duration(), 0))

    def _build_dot(self, point, color):
        dot = Dot(point=point, radius=0.055, color=color)
        dot.set_z_index(6)
        return dot

    def _build_label(self, text, point, direction, color):
        label = Text(text, font_size=26, color=color)
        label.next_to(point, direction, buff=0.08)
        label.set_z_index(7)
        return label

    def _build_angle_arc(self, *, center, start_vector, end_vector, radius, color):
        start_angle = np.arctan2(start_vector[1], start_vector[0])
        end_angle = np.arctan2(end_vector[1], end_vector[0])
        sweep = (end_angle - start_angle) % (2 * np.pi)
        if sweep > np.pi:
            sweep -= 2 * np.pi
        arc = Arc(
            radius=radius,
            start_angle=start_angle,
            angle=sweep,
            arc_center=center,
            color=color,
            stroke_width=3,
        )
        return arc

    def _build_cross_mark(self, point, color, size=0.1):
        line1 = Line(
            point + LEFT * size + DOWN * size,
            point + RIGHT * size + UP * size,
            color=color,
            stroke_width=2.5,
        )
        line2 = Line(
            point + LEFT * size + UP * size,
            point + RIGHT * size + DOWN * size,
            color=color,
            stroke_width=2.5,
        )
        return VGroup(line1, line2)

    def _build_ruler(self, start, end, *, normal_shift=0.12):
        direction = end - start
        direction_norm = np.linalg.norm(direction)
        angle = np.arctan2(direction[1], direction[0])
        normal = np.array([-direction[1], direction[0], 0.0]) / direction_norm
        length = direction_norm + 0.72
        height = 0.34

        body = RoundedRectangle(
            corner_radius=0.07,
            width=length,
            height=height,
            fill_color=TOOL_FILL,
            fill_opacity=0.86,
            stroke_color=TOOL_STROKE,
            stroke_width=2,
        )
        usable = length - 0.42
        ticks = VGroup()
        for index in range(9):
            x_pos = -usable / 2 + index * usable / 8
            tick_height = 0.13 if index % 2 == 0 else 0.08
            tick = Line(
                np.array([x_pos, -height / 2 + 0.04, 0.0]),
                np.array([x_pos, -height / 2 + 0.04 + tick_height, 0.0]),
                color=BLACK,
                stroke_width=1.4,
            )
            ticks.add(tick)
        hole = Circle(radius=0.04, stroke_color=TOOL_STROKE, stroke_width=1.8)
        hole.move_to(np.array([-length / 2 + 0.2, 0.0, 0.0]))

        ruler = VGroup(body, ticks, hole)
        ruler.rotate(angle)
        ruler.move_to((start + end) / 2 + normal * normal_shift)
        ruler.set_z_index(9)
        return ruler

    def _build_compass(self, center, pencil_point, *, apex_boost=1.0):
        radius_vector = pencil_point - center
        radius = np.linalg.norm(radius_vector)
        normal = np.array([-radius_vector[1], radius_vector[0], 0.0]) / radius
        if normal[1] < 0:
            normal *= -1

        midpoint = (center + pencil_point) / 2
        apex_height = max(0.66, radius * apex_boost)
        apex = midpoint + normal * apex_height

        needle_leg = Line(apex, center, color=TOOL_METAL, stroke_width=4.2)
        pencil_leg = Line(apex, pencil_point, color=TOOL_STROKE, stroke_width=4.2)
        brace = Line(
            apex + (center - apex) * 0.28,
            apex + (pencil_point - apex) * 0.28,
            color=WHITE,
            stroke_width=2.2,
        )
        hinge = Circle(
            radius=0.052,
            stroke_color=TOOL_STROKE,
            stroke_width=2,
            fill_color=TOOL_FILL,
            fill_opacity=1,
        )
        hinge.move_to(apex)
        needle_tip = Dot(point=center, radius=0.036, color=TOOL_METAL)
        pencil_tip = Dot(point=pencil_point, radius=0.036, color=ARC_COLOR)

        compass = VGroup(needle_leg, pencil_leg, brace, hinge, needle_tip, pencil_tip)
        compass.set_z_index(10)
        return compass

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
