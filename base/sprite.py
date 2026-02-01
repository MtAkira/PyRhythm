"""Sprite classes for PyRhythm."""
import pygame as pg  # pylint: disable=no-member


class Sprite:
    """Base sprite class."""
    def __init__(
        self, image: pg.Surface, position: tuple[int, int] = (0, 0), order: int = 0
    ):
        """Initialize a sprite."""
        self.image: pg.Surface = image
        self.position: tuple[int, int] = position
        self.order: int = order

    def set_position(self, new_position: tuple[int, int]):
        """Set the sprite position."""
        self.position = new_position
        return self

    def set_order(self, new_order: int):
        """Set the sprite render order."""
        self.order = new_order
        return self


class StandardSprite(Sprite):
    """Sprite with scaling support."""
    def __init__(self, image, position=(0, 0), scale=1.0):
        """Initialize a standard sprite with scaling."""
        super().__init__(image, position)
        self.image_original = image
        self.image = image
        self.scale = scale
        self.set_scale(scale)

    def set_scale(self, new_scale):
        """Set the sprite scale."""
        self.scale = new_scale
        self.image = pg.transform.scale(
            self.image_original,
            (
                int(self.image_original.get_width() * new_scale),
                int(self.image_original.get_height() * new_scale)
            )
        )
        return self

    def set_order(self, new_order):
        """Set the sprite render order."""
        self.order = new_order
        return self


class TextSprite(StandardSprite):
    """Sprite for rendering text."""
    def __init__(self, text, font, color, position=(0, 0), scale=1.0):
        """Initialize a text sprite."""
        self.font = font
        self.color = color
        self.text = text
        image_original = self.font.render(self.text, True, self.color)
        super().__init__(image_original, position, scale)

    def set_text(self, new_text):
        """Update the text content."""
        self.text = new_text
        self.image_original = self.font.render(self.text, True, self.color)
        self.set_scale(self.scale)

    def set_color(self, new_color):
        """Update the text color."""
        self.color = new_color
        self.image_original = self.font.render(self.text, True, self.color)
        self.set_scale(self.scale)


class SpriteFactory:
    """Factory for creating sprites."""
    def __init__(self):
        """Initialize the sprite factory."""
        self.images = {}
        self.fonts = {}

    def create_sprite_image(
        self, image_path: str, position=(0, 0), scale=1.0
    ) -> StandardSprite:
        """Create a sprite from an image file."""
        if image_path not in self.images:
            self.images[image_path] = pg.image.load(image_path)
        image = self.images[image_path]
        sprite = StandardSprite(image, position, scale)
        sprite.set_scale(scale)
        return sprite

    font_size = 12

    def create_sprite_text(
        self,
        text: str,
        position=(0, 0),
        scale=1.0,
        font_path=None,
        color=(255, 255, 255)
    ) -> TextSprite:
        """Create a sprite from text."""
        if font_path is None:
            font = pg.font.SysFont("Arial", SpriteFactory.font_size)
        else:
            if font_path not in self.fonts:
                self.fonts[font_path] = pg.font.Font(
                    font_path, SpriteFactory.font_size
                )
            font = self.fonts[font_path]
        text_sprite = TextSprite(text, font, color, position, scale)
        text_sprite.set_scale(scale)
        return text_sprite
