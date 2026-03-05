from textual.app import ComposeResult
from textual.events import Key
from textual.message import Message
from textual.widget import Widget
from textual.widgets import TextArea


class PostInput(TextArea):
    DEFAULT_CSS = """
        PostInput {
            height: 1fr;
            width: 1fr;
        }
    """

    class InputPostMessage(Message):
        def __init__(self, content: str) -> None:
            self.content = content
            self.bubble = True
            super().__init__()

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(compact=True, *args, **kwargs)

    async def _on_key(self, event: Key) -> None:
        self.log(event.key)
        # override the enter key handling to submit message
        if event.key == "enter":
            event.prevent_default()
            self.action_submit_post()

    def action_submit_post(self) -> None:
        message = self.InputPostMessage(self.text)
        self.post_message(message)
        self.clear()


class InputWindow(Widget):
    DEFAULT_CSS = """
        InputWindow {
            height: 6;
            # layer: input;
            dock: bottom;
            border: heavy $primary;
            padding: 0;
        }
    """

    def __init__(self, *args, **kawargs) -> None:
        super().__init__(*args, **kawargs)

    def compose(self) -> ComposeResult:
        yield PostInput(placeholder="Enter text")

    def on_mount(self) -> None:
        self.border_title = "Post a message"
        self.border_subtitle = "Ctrl+Enter for newline"

    def on_click(self) -> None:
        self.query_one(TextArea).clear()
