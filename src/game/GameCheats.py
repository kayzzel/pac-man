from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .Game import Game   # only imported by type checkers, not at runtime


class GameCheats:
    """The cheat panel: toggles and adjustments, clamped to sane bounds."""

    def __init__(self, game: Game) -> None:
        """
            Description:
        Create the cheat panel of a game, every cheat turned off.

            Parameters:
        game -> the game the cheats act on
        """
        self.__game = game
        self.__is_invincible = False
        self.__is_clipping = False

    @property
    def is_invincible(self) -> bool:
        """
            Description:
        Tell whether the invincible cheat is currently enabled, in
        which case touching a ghost eats it instead of costing a life.

            Returns value:
        return True when the cheat is enabled
        """
        return self.__is_invincible

    @property
    def is_clipping(self) -> bool:
        """
            Description:
        Tell whether the clipping cheat is currently enabled, in which
        case Pac-Man passes and turns through the walls, without
        ever leaving the map.

            Returns value:
        return True when the cheat is enabled
        """
        return self.__is_clipping

    def change_lives(self, lives: int) -> None:
        """
            Description:
        Add (or remove, with a negative value) lives to the player,
        never going below 1 life.

            Parameters:
        lives -> the number of lives to add, negative to remove
        """
        if self.__game.player.nb_lives + lives < 1:
            self.__game.player.nb_lives = 1
            return
        if self.__game.player.nb_lives + lives > 2147483647:
            self.__game.player.nb_lives = 2147483647
            return
        self.__game.player.nb_lives += lives

    def change_points(self, points: int) -> None:
        """
            Description:
        Add (or remove, with a negative value) points to the score,
        never going below 0 point.

            Parameters:
        points -> the number of points to add, negative to remove
        """
        if self.__game.player.score + points < 0:
            self.__game.player.score = 0
            return
        if self.__game.player.nb_lives + points > 2147483647:
            self.__game.player.score = 2147483647
            return
        self.__game.player.score += points

    def toggle_invincible(self) -> None:
        """
            Description:
        Turn the invincible cheat on if it is off, and off if it is on.
        """
        self.__is_invincible = not self.__is_invincible

    def toggle_clipping(self) -> None:
        """
            Description:
        Turn the clipping cheat on if it is off, and off if it is on.
        """
        self.__is_clipping = not self.__is_clipping

    def go_next_level(self) -> bool:
        """
            Description:
        End the current level as if it had been cleared, so the
        game moves on to the next one.

            Returns value:
        return True when a level remains and was skipped to,
        False on the last level where nothing is changed
        """
        if self.__game.map_index < len(self.__game.map) - 1:
            self.__game.map[self.__game.map_index].collectible_count = 0
            return True
        return False

    def get_pacman_speed(self) -> int:
        """
            Description:
        Give Pac-Man's speed.

            Returns value:
        return the speed of Pac-Man, in thousandths of a cell per
        tick
        """
        return int(self.__game.player.speed * 1000)

    def set_pacman_speed(self, speed: int) -> None:
        """
            Description:
        Set Pac-Man's speed, ignoring any value outside the 1-100
        range.

            Parameters:
        speed -> the wanted speed, in thousandths of a cell per tick
        """
        if speed < 1 or speed > 100:
            return
        self.__game.player.speed = speed / 1000

    def get_ghosts_speed(self) -> int:
        """
            Description:
        Give the ghosts' speed, read from Clyde since the four
        ghosts always share the same one.

            Returns value:
        return the ghosts' speed, in thousandths of a cell per tick
        """
        return int(self.__game.ghosts["CLYDE"].speed * 1000)

    def set_ghosts_speed(self, speed: int) -> None:
        """
            Description:
        Set the speed of the four ghosts at once, ignoring any
        value outside the 1-100 range.

            Parameters:
        speed -> the wanted speed, in thousandths of a cell per tick
        """
        if speed < 1 or speed > 100:
            return
        for ghost in self.__game.ghosts.values():
            ghost.speed = speed / 1000
