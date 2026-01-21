from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Label, Footer
from widgets import *

class MatterMostTUI(App):
    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit"),
        Binding("ctrl+h", "help", "Help")
    ]
    TITLE = "MatterMost TUI"

    def compose(self) -> ComposeResult:
        yield Header("Welcome to the party pal")
        with Horizontal():
            yield TeamList()
            yield ChannelList()
            with Vertical():
                yield PostWindow()
                yield InputWindow("Edit me")
        yield Footer()
        