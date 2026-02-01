"""Base scene class for PyRhythm."""
from abc import ABC, abstractmethod

import pygame as pg  # pylint: disable=no-member

from base.sprite import Sprite, SpriteFactory


class Scene(ABC):
    """Abstract base class for all game scenes."""
    def set_ui_corner(self, sprite: Sprite, corner: tuple[int, int]):
        """Position sprite at a screen corner."""
        size = sprite.image.get_size()
        screen_size = self.screen.get_size()
        position = (
            screen_size[0] if corner[0] else 0,
            screen_size[1] if corner[1] else 0
        )
        position = (
            position[0] + (-size[0] if corner[0] else 0),
            position[1] + (-size[1] if corner[1] else 0)
        )
        return sprite.set_position(position)

    def set_ui_center(self, sprite: Sprite):
        """Center sprite on screen."""
        size = sprite.image.get_size()
        screen_size = self.screen.get_size()
        position = (
            screen_size[0] // 2 - size[0] // 2,
            screen_size[1] // 2 - size[1] // 2
        )
        return sprite.set_position(position)

    def __init__(self, screen_game, screen, ui_alignment="vertical"):
        """Initialize the scene."""
        self.sprites : list[Sprite] = []
        self.sprites_ui : list[Sprite] = []
        self.sprite_factory = SpriteFactory()
        self.ui_alignment = ui_alignment
        self.screen_game = screen_game
        self.screen = screen

    def add_sprite(self, sprite: Sprite) -> Sprite:
        """Add a sprite to the scene."""
        self.sprites.append(sprite)
        return sprite

    def remove_sprite(self, sprite: Sprite):
        """Remove a sprite from the scene."""
        self.sprites.remove(sprite)

    def add_sprite_ui(self, sprite: Sprite) -> Sprite:
        """Add a UI sprite to the scene."""
        self.sprites_ui.append(sprite)
        return sprite

    def remove_sprite_ui(self, sprite: Sprite):
        """Remove a UI sprite from the scene."""
        self.sprites_ui.remove(sprite)

    @abstractmethod
    def start(self):
        """Initialize scene-specific content."""

    def render(self, screen_game, screen, delta_time, events):
        """Render the scene to the screen."""
        screen_game.fill((0, 0, 0))  # Clear the game screen with black
        screen.fill((0, 0, 0))  # Clear the main screen with black
        self.sprites.sort(key=lambda s: s.order)
        for sprite in self.sprites:
            screen_game.blit(sprite.image, sprite.position)

        ratio = (
            screen.get_width() / screen_game.get_width()
            if self.ui_alignment != "vertical"
            else screen.get_height() / screen_game.get_height()
        )
        result_game = pg.transform.scale(
            screen_game,
            (
                int(screen_game.get_width() * ratio),
                int(screen_game.get_height() * ratio)
            )
        )
        result_pos = screen.get_size()
        result_pos = (
            result_pos[0] // 2 - result_game.get_width() // 2,
            result_pos[1] // 2 - result_game.get_height() // 2
        )
        screen.blit(result_game, result_pos)

        for sprite in self.sprites_ui:
            screen.blit(sprite.image, sprite.position)
        return self.update(delta_time, events)

    @abstractmethod
    def update(self, delta_time, events) -> None:
        """Update scene state and handle events."""
