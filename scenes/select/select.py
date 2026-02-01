"""Track selection scene for PyRhythm game."""
from pathlib import Path

import pygame as pg  # pylint: disable=no-member

from base.scene import Scene

from scenes.play.play import Play


class Track():
    """Represents a selectable music track."""
    def __init__(self, scene: Scene, name: str):
        self.name = name
        self.background = scene.add_sprite(
            scene.sprite_factory.create_sprite_image
            (
                "resources/images/track.png",
                position=(0, 0),
                scale=10.0
            )
        )
        self.title_sprite = scene.add_sprite(
            scene.sprite_factory.create_sprite_text(
                self.name,
                position=(0, 0),
                scale=3.0,
                font_path="resources/fonts/k12x10ttf/k12x10.ttf",
                color=(255, 255, 255)
            )
        )
        self.sound = pg.mixer.Sound(f"resources/songs/{self.name}.mp3")

    def set_position(self, position: tuple[int, int]):
        """Set the position of the track display."""
        self.background.set_position(position)
        title_pos = (position[0] + 20, position[1] + 75)
        self.title_sprite.set_position(title_pos)
        return self

    def get_position(self):
        """Get the current position of the track."""
        return self.background.position

    def set_order(self, order: int):
        """Set the rendering order of the track."""
        self.background.set_order(order)
        self.title_sprite.set_order(order + 1)
        return self


class Select(Scene):
    """Track selection scene."""
    def __init__(self, screen_game, screen, ui_alignment="vertical"):
        super().__init__(screen_game, screen, ui_alignment)
        self.selected_track = 0
        self.last_track = None
        self.pos = 0
        self.tracks: list[Track] = []

    def start(self):
        """Initialize the track selection screen."""
        self.selected_track = 0
        self.last_track = None
        self.pos = 0
        self.tracks: list[Track] = []
        track_names = [p.stem for p in Path("resources/songs").glob("*.mid")]
        for i, name in enumerate(track_names):
            track = Track(self, name)
            track.set_position((50, 50 + i * 120)).set_order(i)
            self.tracks.append(track)

    def update(self, delta_time, events):
        """Handle track selection input and transitions."""
        for event in events:
            if event.type == pg.KEYDOWN:  # pylint: disable=no-member
                if event.key == pg.K_UP:  # pylint: disable=no-member
                    self.selected_track = (
                        self.selected_track - 1
                    ) % len(self.tracks)
                if event.key == pg.K_DOWN:  # pylint: disable=no-member
                    self.selected_track = (
                        self.selected_track + 1
                    ) % len(self.tracks)
                if event.key == pg.K_RETURN:  # pylint: disable=no-member
                    self.tracks[self.selected_track].sound.stop()
                    return Play(
                        self.screen_game,
                        self.screen,
                        self.ui_alignment,
                        track_name=self.tracks[self.selected_track].name
                    )
        for i, track in enumerate(self.tracks):
            target_pos = 0 - 50 * max(
                min(abs(i - self.selected_track), 1.0), 0.0
            )
            track.set_position(
                (
                    (target_pos - track.get_position()[0]) * 0.1
                    + track.get_position()[0],
                    i * 120 - self.pos
                )
            ).set_order(i)
        self.pos = (
            (self.selected_track * 120 - 200) - self.pos
        ) * 0.1 + self.pos

        if self.last_track != self.selected_track:
            self.tracks[self.selected_track].sound.play(0)
            if self.last_track is not None:
                self.tracks[self.last_track].sound.stop()
        self.last_track = self.selected_track
        return None
