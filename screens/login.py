from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.events import Event
from textual.reactive import reactive
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Switch
from textual.validation import URL, Regex

import traceback


class LoginScreen(ModalScreen):
    DEFAULT_CSS = """
        LoginScreen {
            align: center middle;
        }
        #login_dialog {
            width: 50%;
            height: 20;
            border: solid $primary;
            background: $panel;
            padding: 1 2;
        }
        #buttons {
            width: 80%;
            margin: 1 2;
            content-align: center middle;
        }
        Input {
            margin: 1;
        }
        #quit {
            margin-left: 2;
        }
        #failed {
            display: none;
            color: red;
        }
        #switch_label {
            height: 3;
            content-align: center middle;
        }
    """

    invalid = reactive(False)

    class Token(Regex):
        def __init__(self):
            super().__init__(
                regex=r"^[\w\d]{26}", failure_description="Token must be 26 characters."
            )

    def compose(self) -> ComposeResult:
        with Vertical(id="login_dialog"):
            # url
            yield Label("Instance URL:")
            yield Input(id="url", validators=URL(), value="http://localhost:8065")
            # token
            yield Label("Auth token:")
            yield Input(id="token", validators=self.Token())
            # button
            with Horizontal(id="buttons"):
                with Horizontal():
                    yield Label("Verify SSL: ", id="switch_label")
                    yield Switch(id="verify")
                yield Button("Submit", id="submit", variant="success")
                yield Button("Quit", id="quit", variant="error")
            yield Label("Login failed.", id="failed")

    def on_mount(self) -> None:
        self.query_one("#login_dialog").border_title = "MatterMost Login"
        self.query_one("#token").focus()

    async def on_button_pressed(self, event: Event) -> None:
        if event.button.id == "submit":
            url: Input = self.query_one("#url")
            token: Input = self.query_one("#token")
            verify: Switch = self.query_one("#verify")

            if not token.is_valid:
                token.focus()
                self.notify("Please enter a valid token", severity="error")

            if not url.is_valid:
                url.focus()
                self.notify("Please enter a valid URL", severity="error")

            # TODO: Needs to be improved. The UI hangs while waiting for the login to fail
            # since we aren't using a separate thread or worker. Running the auth logic here
            # prevents a redraw in case of failure but it doesn't feel right.
            if token.is_valid and url.is_valid:
                try:
                    await self.app.mm.login(url.value, token.value, verify.value)
                    self.dismiss()
                except Exception as e:
                    # TODO: Proper custom exceptions for login failures
                    traceback.print_exc()
                    self.notify(f"Login error: {e}")
        else:
            self.app.exit(1)

    def watch_failed(self, value) -> None:
        self.failed = False
        self.notify("Invalid Login, please check credentials.", severity="error")
