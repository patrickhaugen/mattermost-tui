from textual.widget import Widget
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label, ListView, ListItem

class Channel(ListItem):
    # DEFAULT_CSS = """
    #     Channel {
    #         margin: 1;
    #     }
    # """
    # TODO: Add functionality for highlighting
    def __init__(self, name: str):
        item = Label(name)
        super().__init__(item)



class ChannelList(Widget):
    DEFAULT_CSS = """
    ChannelList {
        padding: 1;
        width: 30;
        border: solid purple;
    }
    """

    channel_list = ['Channel 1', 'Channel 2', ]

    def compose(self) -> ComposeResult:
        with Vertical():
            yield ListView(
                Channel("Channel 1"),
                Channel("Channel 2"),
                Channel("Channel 3"),
            )