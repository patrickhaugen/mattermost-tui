from textual.widget import Widget
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.events import Click
from textual.message import Message
from textual.reactive import reactive
from textual.widgets import Label
from mattermost import MatterMostClient


class Channel(Label):
    """A custom label class to hold interactable channels"""

    DEFAULT_CSS = """
        Channel {
            width: 100%;
            color: gray;
            &:hover {
                background: white;
            }
            &.selected {
                background: $primary;
            }
            &.pending {
                color: white;
            }
        }
    """

    class Selected(Message):
        def __init__(self, channel: "Channel"):
            self.channel = channel
            self.bubble = True
            super().__init__()

    # selected = reactive(False, always_update=True)
    # TODO: Add functionality for highlighting
    def __init__(self, name: str, id: str) -> None:
        super().__init__("#" + name, id=id)
        # self.selected = selected

    def on_click(self, event: Click) -> None:
        self.log(event)
        self.post_message(self.Selected(self))


class ChannelList(Widget):
    DEFAULT_CSS = """
    ChannelList {
        padding: 1;
        
        width: 25;
        border: heavy $primary;
    }
    """

    channel_list = reactive([])
    channel = reactive("")
    connected = reactive(False)

    def compose(self) -> ComposeResult:
        with Vertical():
            for c in self.channel_list:
                yield Channel(c[0], c[1])  # , c[1] == self.channel)

    async def watch_connected(self, value: bool) -> None:
        if value:
            mm: MatterMostClient = self.app.mm
            self.channel_list = []
            channels: list[dict] = await mm.get_channels()
            for c in channels:
                cid = c.get("id")
                self.channel_list.append((c.get("name"), cid))
            await self.recompose()
            channel = self.query_one(Channel)
            self.post_message(Channel.Selected(channel))
            # self.select_channel(self.channel)

    def on_mount(self) -> None:
        self.border_title = "Channels"

    def watch_channel(self, value: str) -> None:
        self.log("Watch Channel:", value)
        if value:
            self.highlight_channel(value)

    def on_channel_selected(self, message: Channel.Selected) -> None:
        self.channel = message.channel.id

    def highlight_channel(self, channel_id: str) -> None:
        for child in self.query(Channel):
            self.log(child)
            child.remove_class("selected")
        channel = self.query("#" + channel_id)
        self.log(channel)
        channel.add_class("selected")
        channel.remove_class("pending")

    def message_posted(self, channel_id: str) -> None:
        if self.channel != channel_id:
            self.query_one("#" + channel_id).add_class("pending")
