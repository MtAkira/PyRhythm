"""Main entry point for PyRhythm game."""
import pygame as pg  # pylint: disable=no-member
import scenes.title.title as title_scene

def main():
    """Initialize and run the main game loop."""
    pg.init()  # pylint: disable=no-member
    game_screen = pg.Surface((500, 500))
    screen = pg.display.set_mode(
        (1920, 1080), pg.RESIZABLE  # pylint: disable=no-member
    )
    scene = title_scene.Title(game_screen, screen)
    scene.start()

    pg.display.set_caption("PyRhythm")
    clock = pg.time.Clock()

    running = True
    while running:
        events = pg.event.get()
        for event in events:
            if event.type == pg.QUIT:  # pylint: disable=no-member
                running = False
            if event.type == pg.VIDEORESIZE:  # pylint: disable=no-member
                print(f"Window resized to: {event.w}x{event.h}")
                screen = pg.display.set_mode(
                    (event.w, event.h), pg.RESIZABLE  # pylint: disable=no-member
                )
        game_screen.fill((0, 0, 0))  # Fill the screen with black
        scene_next = scene.render(game_screen, screen, 1.0 / 60.0, events)
        if scene_next == "Exit":
            running = False
        elif scene_next is not None:
            scene = scene_next
            scene.start()

        pg.display.flip()  # Update the display
        clock.tick(60)  # Limit to 60 FPS

    pg.quit()  # pylint: disable=no-member


if __name__ == "__main__":
    main()
