import pyray as pr

from pyray import get_screen_width as sw
from pyray import get_screen_height as sh
from typing import Callable, Any

from .View import View
from .Scores_view import Scores_view
from .Save_score_view import Save_score_view
from .Options_menu import Options_menu
from ..widgets import Text, ButtonPanel, TextPanel, ClickableIcon, Input_box

from src.game.Game import Game

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.App import App
    from .Game_view import Game_view


CHEAT_PASSWORD: str = "password"
PASSWORD_MSG_TIME: int = 40

BORDER_THICK: int = 5
BORDER_COLOR: pr.Color = pr.DARKBLUE

LOCK_CLOSED_PATH: str = "assets/icons/lock_closed.jpg"
LOCK_OPEN_PATH: str = "assets/icons/lock_open.jpg"


class Pause_menu(View):

    """
    A view that's used as a modal view by another view
    (mainly Game_view) and presents the user with different options
    aswell as cheat options if the user enters the correct password.
    """

    def __init__(
        self,
        app: "App",
        game: Game,
        global_view: "Game_view"
    ) -> None:

        """
        Initializes the pause menu's main attributes,
        such as the current game playing and the Game_view
        serving as the global view (the pause menu being the modal view).

        Parameters
        ----------
        app: app
            The main app handling everything.
        game: Game
            The game currently playing.
        global_view: Game_view
            The view that oversees this pause menu.
        """

        self.game: Game = game
        self.global_view: "Game_view" = global_view
        self.show_cheat_panel: bool = False

        super().__init__(app)

    @property
    def w(self) -> int:

        """
        An override of the parent View's property,
        because the pause menu's width is not the whole screen.

        Returns
        -------
        int
            The width of the pause menu.
        """

        return int(sw() - sw() // 8)

    @property
    def h(self) -> int:

        """
        An override of the parent View's property,
        because the pause menu's height is not the whole screen.

        Returns
        -------
        int
            The height of the pause menu.
        """

        return int(sh() - sh() // 8)

    def _update_left_panel(self) -> None:

        """
        Builds the left panel of the pause menu,
        with buttons for all the different options for the user to select
        (resume, exit, save, etc).
        """

        panel_width: int = self.w // 2 - self.w // 8
        panel_height: int = self.h - self.h // 3

        button_actions: dict[
            str,
            tuple[Callable[..., Any], Any]
        ] = {
            "Resume": (self.global_view.pause_or_resume, None),
            "Options": (self.app.change_view, Options_menu(self.app)),
            "Scores": (
                self.app.change_view,
                Scores_view(
                    self.app,
                    self.game.map[self.game.map_index].name
                )
            ),
            "Save and exit": (
                self.app.change_view,
                Save_score_view(self.app, self.game)
            ),
            "Exit": (self.global_view.exit_game, "main_menu")
        }

        self.left_panel: ButtonPanel = ButtonPanel(
            (
                self.x + BORDER_THICK + self.w // 20
                + (self.w // 2 - panel_width) // 2
            ),
            -2,
            panel_width,
            panel_height,
            button_actions,
            (10, 2, 0.1)
        )
        self.widgets.append(self.left_panel)

    @property
    def invincible_state(self) -> str:

        """
        Returns the current invincible state for the cheats
        as a string to be used for the corresponding button's label.

        Returns
        -------
        str
            'on' if the invincible mode is activated else 'off'.
        """

        return (
            "on" if self.game.cheats.is_invincible
            else "off"
        )

    @property
    def clipping_state(self) -> str:

        """
        Returns the current clipping state for the cheats
        as a string to be used for the corresponding button's label.

        Returns
        -------
        str
            'on' if the clipping mode is activated else 'off'.
        """

        return (
            "on" if self.game.cheats.is_clipping
            else "off"
        )

    def _update_cheat_panel(self) -> None:

        """
        Builds the cheat panel widgets after the user has unlocked it,
        with labels describing the cheats and their associated buttons.
        """

        if not self.show_cheat_panel:
            return

        labels: dict[str, str] = {
            "nb_lives": f"number of lives ({self.game.player.nb_lives})",
            "score": f"score ({self.game.player.score})",
            "pacman_speed": f"pac-man speed ({
                self.game.cheats.get_pacman_speed()
            })",
            "ghosts_speed": f"ghosts speed ({
                self.game.cheats.get_ghosts_speed()
            })",
            "invincible_mode": f"invincible mode ({self.invincible_state})",
            "nowalls_mode": f"pass through walls ({self.clipping_state})"
        }

        panel_width: int = self.w - self.left_panel.w - BORDER_THICK
        panel_height: int = self.left_panel.h

        self.cheat_panel: TextPanel = TextPanel(
            self.left_panel.posx + self.left_panel.w + BORDER_THICK,
            self.left_panel.posy + self.h // 20,
            panel_width // 2,
            (panel_height // 3) * 2,
            list(labels.values()),
            (0, 2, 0.1),
            panel_width // 12
        )
        self.input_boxes: dict[str, Input_box] = {
            parameter: Input_box(
                self.cheat_panel.posx + self.cheat_panel.w + panel_width // 8,
                self.cheat_panel.labels[labels[parameter]].posy,
                panel_width // 8,
                self.cheat_panel.font_size,
                (self.change_parameter, parameter),
                10,
                [i for i in range(48, 58)] + [43, 45]
            ) for parameter in list(labels.keys())[:-2]
        }
        self.onoff_buttons: dict[str, ButtonPanel] = {
            parameter: ButtonPanel(
                self.cheat_panel.posx + self.cheat_panel.w + panel_width // 8,
                self.cheat_panel.labels[labels[parameter]].posy,
                panel_width // 12,
                self.cheat_panel.font_size,
                {cur_value: (self.change_onoff, parameter)},
                (0, 2, 0.1),
                -2
            ) for parameter, cur_value in {
                "invincible_mode": self.invincible_state,
                "nowalls_mode": self.clipping_state
            }.items()
        }
        lvl_but_w: int = panel_width // 5
        lvl_but_x: int = (panel_width - panel_width // 6 - (
            lvl_but_w * 2 + panel_width // 12
        )) // 2
        self.next_lvl_button: ButtonPanel = ButtonPanel(
            self.cheat_panel.posx + lvl_but_x,
            self.cheat_panel.posy + self.cheat_panel.h + panel_height // 12,
            lvl_but_w,
            int(self.cheat_panel.font_size * 1.5),
            {"next level": (self.change_level, 1)}
        )
        lvl_but_x += lvl_but_w + panel_width // 12
        self.prev_lvl_button: ButtonPanel = ButtonPanel(
            self.cheat_panel.posx + lvl_but_x,
            self.next_lvl_button.y,
            lvl_but_w,
            int(self.cheat_panel.font_size * 1.5),
            {"previous level": (self.change_level, -1)}
        )
        self.level_buttons: list[ButtonPanel] = [
            self.next_lvl_button,
            self.prev_lvl_button
        ]
        self.widgets.append(self.cheat_panel)
        self.widgets += list(self.input_boxes.values())
        self.widgets += list(self.onoff_buttons.values())
        self.widgets += self.level_buttons

    def change_level(self, direction: int = 0) -> None:

        """
        Changes the current level, either going forward or backwards.

        Parameters
        ----------
        direction: int
            -1 if going back to the previous level, 1 if going to the next one.
        """

        if direction == -1:
            return
        elif direction == 1:
            if not self.game.cheats.go_next_level():
                return
        else:
            return

        self.global_view.reset_game()
        self.global_view.pause_or_resume()
        self.global_view._update(True)

    def change_parameter(self, parameter: str) -> None:

        """
        Changes the number of lives/points
        or the speed of the entities
        for the game cheats.

        Parameters
        ----------
        parameter: str
            The parameter to add/remove (lives or score).
        """

        function: Callable[..., Any]
        if parameter == "nb_lives":
            function = self.game.cheats.change_lives
            self.global_view.life_icon_init = False
        elif parameter == "score":
            function = self.game.cheats.change_points
        elif parameter == "pacman_speed":
            function = self.game.cheats.set_pacman_speed
        elif parameter == "ghosts_speed":
            function = self.game.cheats.set_ghosts_speed
        elif (
            parameter not in self.input_boxes.keys()
            or not self.input_boxes[parameter].input.isdigit()
        ):
            return
        function(int(self.input_boxes[parameter].input))
        self._update_cheat_panel()

    def change_onoff(self, parameter: str) -> None:

        """
        Changes the state of the invincible and clipping modes
        for the game cheats.

        Parameters
        ----------
        parameter: str
            The parameter to toggle ('invincible_mode' or 'nowalls_mode').
        """

        function: Callable[..., Any]
        if parameter == "invincible_mode":
            function = self.game.cheats.toggle_invincible
        elif parameter == "nowalls_mode":
            function = self.game.cheats.toggle_clipping
        elif parameter not in self.onoff_buttons.keys():
            return
        function()
        self._update_cheat_panel()

    def reset_input(self) -> None:

        """
        Resets the password input box to default (no input).
        """

        self.show_input: bool = False
        self.show_message: str = ""
        self.lock_icon.y = -2

    def _update_lock_and_password(self) -> None:

        """
        Builds the lock icon and the password input box widgets
        for the right panel of the pause menu (cheat panel).
        """

        lock_width: int = self.w // 2 // 3

        self.lock_icon: ClickableIcon = ClickableIcon(
            self.x + self.w // 2 + (self.w // 2 - lock_width) // 2,
            -2,
            LOCK_CLOSED_PATH,
            (self.show_input_box, None),
            (lock_width, lock_width),
            True
        )

        input_width: int = self.w // 2 - self.w // 8

        self.input_password: Input_box = Input_box(
            self.x + self.w // 2 + (self.w // 2 - input_width) // 2,
            self.h // 3 + self.lock_icon.h + 10,
            input_width,
            self.h // 8,
            (self.validate_password, None),
            20,
            (32, 125)
        )
        self.widgets += [self.lock_icon, self.input_password]
        self.reset_input()

    def show_input_box(self) -> None:

        """
        Changes the state of 'show_input' (showing the input box)
        aswell as the lock icon's y position on the screen
        after the user has clicked on the lock icon
        located on the right of the pause menu.
        """

        self.show_input = not self.show_input

        if not self.show_input:
            self.input_password.input = ""

        self.lock_icon.y = (
            -2
            if self.lock_icon.y == -3
            else -3
        )

    def validate_password(self) -> None:

        """
        Checks whether or not the password entered by the user
        is the correct one, and setting the 'show_message' value
        accordingly, aswell as changing the lock icon's image
        and input box's text color.
        """

        self.frame_counter: int = 0

        if self.input_password.input == CHEAT_PASSWORD:

            self.show_cheat_panel = True
            self.show_message = "Well done, little cheater :)"
            self.input_password.text_color = pr.GREEN
            self.input_password.cursor_color = pr.DARKGREEN
            self.lock_icon._load_image(LOCK_OPEN_PATH)
            self._update_cheat_panel()

        else:

            self.show_message = "Password incorrect, try again"
            self.input_password.text_color = pr.RED
            self.input_password.cursor_color = pr.MAROON

    def _update(self, forced: bool = False) -> None:

        """
        Updates the menu, checking if the window has been resized,
        and re-building the widgets if needed.

        Parameters
        ----------
        forced: bool (default False)
            Whether or not the view MUST be updated.
        """

        if not pr.is_window_resized() and not forced:
            return

        super()._update(True)
        self._update_left_panel()
        self._update_cheat_panel()
        self._update_lock_and_password()

    def display_view(self) -> None:

        """
        Updates and displays the menu,
        drawing the outline and middle separation line,
        aswell as displaying the lock icon/cheat panel
        on the right based on if the user has unlocked it or not.
        """

        self._update()

        outline: tuple[int, int, int, int] = (
            self.x, self.y, self.w, self.h
        )
        pr.draw_rectangle(*outline, pr.BLACK)
        pr.draw_rectangle_lines_ex(outline, BORDER_THICK, BORDER_COLOR)

        self.left_panel.display_widget()

        if self.show_cheat_panel and self.frame_counter >= PASSWORD_MSG_TIME:

            self.show_input = False
            self.cheat_panel.display_widget()
            for input_box in self.input_boxes.values():
                input_box.display_widget()
            for button in self.onoff_buttons.values():
                button.display_widget()
            for lvl_but in self.level_buttons:
                lvl_but.display_widget()

        else:

            self.lock_icon.display_widget()

            if self.show_message:

                self.display_message()

            if self.show_input:

                self.input_password.display_widget()

    def display_message(self) -> None:

        """
        Displays a message if the frame counter has not yet
        reached the amount of time of display.
        Also changes the input box's text color back to normal
        and resets the lock icon after the message display is over.
        """

        if self.frame_counter < PASSWORD_MSG_TIME:

            message: Text = Text(
                self.show_message,
                self.x + self.w // 2,
                (
                    self.input_password.posy
                    + self.input_password.h
                    + self.h // 10
                ),
                self.h // 15,
                self.w // 2 - self.w // 6,
                self.input_password.text_color
            )
            message.x += (self.w // 2 - message.width) // 2
            message.display_widget()
            self.frame_counter += 1

        else:

            self.show_message = ""
            self.input_password.text_color = (
                self.input_password.base_colors[1]
            )
            self.input_password.cursor_color = (
                self.input_password.base_colors[2]
            )
            self.lock_icon._load_image(LOCK_CLOSED_PATH)
