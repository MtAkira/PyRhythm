"""Title scene for PyRhythm game."""
import pygame as pg  # pylint: disable=no-member

from base.scene import Scene
from base.sprite import TextSprite

from scenes.select.select import Select


class Title(Scene):
    """Title screen scene with menu options."""
    def __init__(self, screen_game, screen, ui_alignment="vertical"):
        super().__init__(screen_game, screen, ui_alignment)
        self.selected_button = 0
        self.text = None
        self.buttons = []

    def start(self):
        """Initialize the title screen with menu buttons."""
        self.selected_button = 0
        self.text: TextSprite = self.add_sprite(
            self.sprite_factory.create_sprite_text(
                "PyRhythm",
                position=(0, 0),
                scale=5.0,
                font_path="resources/fonts/k12x10ttf/k12x10.ttf",
                color=(255, 255, 255)
            )
        ).set_order(10)

        self.buttons = [
            self.add_sprite(
                self.sprite_factory.create_sprite_text(
                    "Start",
                    position=(0, 0),
                    scale=5.0,
                    font_path="resources/fonts/k12x10ttf/k12x10.ttf",
                    color=(255, 255, 255)
                )
            ),
            self.add_sprite(
                self.sprite_factory.create_sprite_text(
                    "End",
                    position=(0, 0),
                    scale=5.0,
                    font_path="resources/fonts/k12x10ttf/k12x10.ttf",
                    color=(255, 255, 255)
                )
            )
        ]

    def update(self, delta_time, events):
        """Handle title screen input and menu navigation."""
        for event in events:
            if event.type == pg.KEYDOWN:  # pylint: disable=no-member
                if event.key == pg.K_UP:  # pylint: disable=no-member
                    self.selected_button = (
                        self.selected_button - 1
                    ) % len(self.buttons)
                if event.key == pg.K_DOWN:  # pylint: disable=no-member
                    self.selected_button = (
                        self.selected_button + 1
                    ) % len(self.buttons)
                if event.key == pg.K_RETURN:  # pylint: disable=no-member
                    if self.selected_button == 0:
                        # Start button
                        return Select(self.screen_game, self.screen)
                    if self.selected_button == 1:
                        # End button
                        print("End button pressed")
                        return "Exit"  # Exit the scene

        self.text.set_position((250 - self.text.image.get_width() // 2, 100))
        for i, button in enumerate(self.buttons):
            button.set_position(
                (250 - button.image.get_width() // 2, 300 + i * 100)
            )
            if i == self.selected_button:
                button.set_color((255, 0, 0))
            else:
                button.set_color((255, 255, 255))
        return None
