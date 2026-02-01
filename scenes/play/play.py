"""Main gameplay scene for PyRhythm."""
from abc import ABC, abstractmethod
from collections import deque
from enum import Enum
from math import cos

import pygame as pg  # pylint: disable=no-member

from base.scene import Scene

from scenes.play import midi_to_chart


class Judgement(Enum):
    """Enum representing different hit judgements."""
    PERFECT = 0
    GREAT = 1
    GOOD = 2
    MISS = 3


class Note(ABC):
    """Abstract base class for game notes."""

    def __init__(self, lane: int, time: float, scene: Scene):
        self.lane = lane
        self.time = time
        self.position = (0, 0)
        self.scene = scene
        self.sprite = scene.add_sprite(
            scene.sprite_factory.create_sprite_image(
                "resources/images/note.png",
                position=self.position,
                scale=0.475
            )
        ).set_order(20)

    def set_position(self, position: tuple[int, int]):
        """Set the position of the note."""
        self.position = position
        self.sprite.set_position(position)
        return self

    def hit(self, time: float) -> Judgement:
        """Calculate judgement based on hit timing."""
        delta = abs(self.time - time)
        if delta < 0.05:
            return Judgement.PERFECT
        if delta < 0.1:
            return Judgement.GREAT
        if delta < 0.2:
            return Judgement.GOOD
        return Judgement.MISS

    def update(self, time: float):
        """Update note position based on current time."""
        self._update(time)

    @abstractmethod
    def _update(self, time: float):
        pass

class TapNote(Note):
    """A tap note that scrolls vertically."""

    def _update(self, time: float):
        self.set_position(
            (
                50 + self.lane * 100,
                self.scene.scroll_speed * (self.time - time) * -1 + 480
            )
        )


class ScaleNote(Note):
    """A note that scales in/out for visual effect."""

    def __init__(self, lane: int, time: float, scene: Scene, y: int):
        super().__init__(lane, time, scene)
        self.y = y

    def _update(self, time: float):
        scale = (
            max(1 - pow(cos((time - self.time) * 3.141592 * 1.5), 5.0), 0)
            + 0.5
        )
        width = 100 * 2 * scale
        height = 20 * scale
        self.set_position(
            (
                50 + self.lane * 100 - width / 2 + 100 / 2,
                self.y - height / 2 + 10 / 2
            )
        )
        self.sprite.set_scale(scale)
        if self.time - time > 0.5 / 1.5:
            self.sprite.set_position((-1000, -1000))


class Play(Scene):
    """Main gameplay scene."""

    def __init__(
        self,
        screen_game,
        screen,
        ui_alignment="vertical",
        track_name="TrackA"
    ):
        super().__init__(screen_game, screen, ui_alignment)
        self.track_name = track_name
        self.music_started = False
        # Initialize all attributes to avoid W0201 warnings
        self.judgements = [0] * 4
        self.judgement_shower = None
        self.judgement_scale = 6.0
        self.title = None
        self.score_shower = None
        self.score = 0
        self.combo = 0
        self.combo_shower = None
        self.start_time = None
        self.music_start_delay = 2.0
        self.prep_time = 0.0
        self.notes_incoming = deque()
        self.notes_spawned = []
        self.scroll_speed = 700.0
        self.note_count = 0
        self.lanes = []

    def start(self):
        """Initialize the gameplay scene."""
        self.judgements = [0] * 4
        self.judgement_shower = self.add_sprite_ui(
            self.sprite_factory.create_sprite_text(
                self.track_name,
                font_path="resources/fonts/k12x10ttf/k12x10.ttf"
            )
        ).set_scale(6.0)
        self.judgement_scale = 6.0
        self.title = self.add_sprite_ui(
            self.sprite_factory.create_sprite_text(
                self.track_name,
                font_path="resources/fonts/k12x10ttf/k12x10.ttf"
            )
        ).set_scale(6.0)
        self.score_shower = self.add_sprite_ui(
            self.sprite_factory.create_sprite_text(
                self.track_name,
                font_path="resources/fonts/k12x10ttf/k12x10.ttf"
            )
        ).set_scale(6.0)
        self.score = 0
        self.combo = 0
        self.combo_shower = self.add_sprite_ui(
            self.sprite_factory.create_sprite_text(
                self.track_name,
                font_path="resources/fonts/k12x10ttf/k12x10.ttf"
            )
        ).set_scale(6.0)

        # 音楽ファイルをロード（まだ再生しない）
        pg.mixer.music.load(f"resources/songs/{self.track_name}.mp3")

        # 開始時刻を記録（音楽再生開始時に設定）
        self.start_time = None
        self.music_start_delay = 2.0  # 音楽開始前の待機時間（秒）
        self.prep_time = pg.time.get_ticks() / 1000.0  # 準備開始時刻

        self.notes_incoming: deque[midi_to_chart.NoteData] = deque()
        self.notes_spawned: list[Note] = []
        self.scroll_speed = 700.0  # pixels per second

        chart = midi_to_chart.midi_to_chart(
            f"resources/songs/{self.track_name}.mid"
        )
        self.note_count = len(chart)
        self.score = 0

        example_notes = chart
        self.notes_incoming = deque(example_notes)

        self.lanes = []
        for i in range(4):
            lane = (
                self.add_sprite(
                    self.sprite_factory.create_sprite_image(
                        "resources/images/lane.png", (0, 0)
                    )
                )
                .set_scale(10.0)
                .set_order(10)
                .set_position((50 + i * 100, 0))
            )
            self.lanes.append(lane)

    def update(self, delta_time, events):
        """Update gameplay state and handle input."""
        self.set_ui_center(self.judgement_shower).set_position(
            (self.title.position[0], 400)
        )
        self.judgement_shower.set_scale(
            6.0 if self.judgement_scale > 0.5 else 0.0
        )
        self.judgement_scale -= delta_time * 5.0
        self.judgement_scale = max(self.judgement_scale, 0.0)
        self.set_ui_center(self.title).set_position(
            (self.title.position[0], 50)
        )
        self.set_ui_center(self.score_shower).set_position(
            (self.title.position[0], 150)
        )
        self.score_shower.set_text(f"{self.score:.2%}")
        self.set_ui_center(self.combo_shower).set_position(
            (self.title.position[0], 100)
        )
        self.combo_shower.set_text(str(self.combo))

        current_real_time = pg.time.get_ticks() / 1000.0

        # 音楽開始のタイミング制御
        if not self.music_started:
            if current_real_time - self.prep_time >= self.music_start_delay:
                pg.mixer.music.play(1)
                self.start_time = current_real_time  # 音楽再生開始時刻を記録
                self.music_started = True
                print(f"Music started at {self.start_time}")

        # 音楽が開始されていない場合は譜面時間を負の値に
        if self.start_time is None:
            time = -(
                self.music_start_delay - (current_real_time - self.prep_time)
            )
        else:
            time = current_real_time - self.start_time

        # ノートのスポーン処理
        while True:
            if len(self.notes_incoming) == 0:
                break
            note_data = self.notes_incoming[0]  # Peek at the first note data
            appended = False

            # 10秒先までのノートをスポーン
            if time + 10.0 >= note_data.time:
                if note_data.type == "tap":
                    note = self.notes_incoming.popleft()
                    new_note = TapNote(note.lane, note.time, self)
                    self.notes_spawned.append(new_note)
                    appended = True
                if note_data.type == "scale":
                    note = self.notes_incoming.popleft()
                    new_note = ScaleNote(note.lane, note.time, self, note.y)
                    self.notes_spawned.append(new_note)
                    appended = True
            if not appended:
                break

        keys: list[bool] = [False] * 4

        for event in events:
            if event.type == pg.KEYDOWN:  # pylint: disable=no-member
                if event.key == pg.K_d:  # pylint: disable=no-member
                    keys[0] = True
                if event.key == pg.K_f:  # pylint: disable=no-member
                    keys[1] = True
                if event.key == pg.K_j:  # pylint: disable=no-member
                    keys[2] = True
                if event.key == pg.K_k:  # pylint: disable=no-member
                    keys[3] = True
                if event.key == pg.K_ESCAPE:  # pylint: disable=no-member
                    # pylint: disable=import-outside-toplevel
                    from scenes.result.result import Result
                    return Result(
                        self.screen_game,
                        self.screen,
                        self.ui_alignment
                    ).init(self.track_name, self.score, self.combo)

        # ノートの更新と判定
        notes_to_remove = []
        scores = [5, 3, 1, 0]
        for note in self.notes_spawned:
            if keys[note.lane]:
                keys[note.lane] = False
                judgement = note.hit(time)
                self.remove_sprite(note.sprite)
                notes_to_remove.append(note)
                self.judgement_shower.set_text(judgement.name)
                self.judgement_scale = 6.0
                self.judgements[judgement.value] += 1
                self.score += scores[judgement.value] / (5 * self.note_count)
                if judgement == Judgement.MISS:
                    self.combo = 0
                else:
                    self.combo += 1
            elif note.time + 0.2 < time:  # ミス判定を0.2秒に延長
                self.remove_sprite(note.sprite)
                notes_to_remove.append(note)
                self.judgement_shower.set_text(Judgement.MISS.name)
                self.judgement_scale = 6.0
                self.judgements[Judgement.MISS.value] += 1
                self.combo = 0
            else:
                note.update(time)

        # リストから削除
        for note in notes_to_remove:
            self.notes_spawned.remove(note)

        if len(self.notes_incoming) + len(self.notes_spawned) == 0:
            # pylint: disable=import-outside-toplevel
            from scenes.result.result import Result
            return Result(
                self.screen_game, self.screen, self.ui_alignment
            ).init(self.track_name, self.score, self.combo)
        return None
