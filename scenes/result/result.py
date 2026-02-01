"""Result scene displaying game results."""
import pygame as pg  # pylint: disable=no-member

from base.scene import Scene

from scenes.title.title import Title


class Result(Scene):
    """Scene that displays the player's score and combo after a song."""
    def __init__(self, screen_game, screen, ui_alignment="vertical"):
        super().__init__(screen_game, screen, ui_alignment)
        self.track_name = ""
        self.score = 0.0
        self.combo = 0
        self.title = None
        self.return_to_title = None

    def init(self, track_name: str, score: float, combo: int) -> 'Result':
        """Initialize result scene with track information."""
        self.track_name = track_name
        self.score = score
        self.combo = combo
        return self

    def start(self):
        """Set up the result display sprites."""
        self.title = self.add_sprite(
            self.sprite_factory.create_sprite_text(str(self.track_name))
        ).set_position((50, 50))
        self.score = self.add_sprite(
            self.sprite_factory.create_sprite_text(f"score:{self.score:.2%}")
        ).set_position((50, 100))
        self.combo = self.add_sprite(
            self.sprite_factory.create_sprite_text(f"combo:{self.combo}")
        ).set_position((50, 150))
        self.return_to_title = self.add_sprite(
            self.sprite_factory.create_sprite_text(
                "press Enter to return to the title screen"
            )
        ).set_position((50, 450))

    def update(self, delta_time, events):
        """Handle result scene input and transitions."""
        for event in events:
            if event.type == pg.KEYDOWN:  # pylint: disable=no-member
                if event.key == pg.K_RETURN:  # pylint: disable=no-member
                    return Title(
                        self.screen_game, self.screen, self.ui_alignment
                    )
        return None
