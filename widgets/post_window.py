from textual import on
from textual.app import ComposeResult
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import RichLog, LoadingIndicator
from datetime import datetime
from .emojis import EMOJIS
from rich.markup import escape
from rich.text import Text as Rt
from textwrap import TextWrapper
import re
from mattermostautodriver import AsyncTypedDriver

EMOJI_REGEX = re.compile(r":([a-z0-9_]+):")


def replace_emoji(text: str) -> str:
    """Replace emoji-like strings with UTF-8 versions"""
    if EMOJI_REGEX.search(text):
        detected_emojis = EMOJI_REGEX.findall(text)
        for e in detected_emojis:
            text = text.replace(f":{e}:", EMOJIS.get(e, "\U0000fffd"))
    return text


def format_date(timestamp: datetime) -> str:
    if timestamp.date() == datetime.today().date():
        return timestamp.strftime("%H:%M")
    return timestamp.strftime("%B %d, %Y at %I:%M %p")


class PostWindow(Widget):
    DEFAULT_CSS = """
    PostWindow {
        border: heavy $primary;
        background: $background;
    }
    """

    class NewPost(Message):
        def __init__(
            self, text: str, poster: str, timestamp: str, id: str, channel_id: str
        ):
            self.text = text
            self.poster = poster
            self.timestamp = datetime.fromtimestamp(float(timestamp) / 1000)
            self.id = id
            self.channel_id = channel_id
            super().__init__()

    channel = reactive("")
    loading = reactive(True)

    def __init__(self) -> None:
        self.last_poster = ""
        self.wrapper = TextWrapper(initial_indent="  ", subsequent_indent="  ")
        super().__init__(id="postwindow")

    def compose(self) -> ComposeResult:
        yield LoadingIndicator()
        yield RichLog(id="postlist")

    def format_content(self, text: str) -> str:
        return "\n".join(self.wrapper.wrap(escape(replace_emoji(text))))

    async def add_post(self, post: "PostWindow.NewPost") -> None:
        if self.channel == post.channel_id:
            rlog: RichLog = self.query_one(RichLog)

            self.wrapper.width = rlog.content_size.width or 70
            color = self.app.theme_variables.get("accent")
            content = self.format_content(post.text)
            user = await self.app.mm.get_name_for_user(post.poster)
            text = Rt()
            if post.poster != self.last_poster:
                text.append(user, style=f"bold {color}")
                text.append(f" - {format_date(post.timestamp)}\n", style="dim")
                # rlog.write(f"\n[bold yellow]{post.poster}[/] - {format_date(post.timestamp)}")
            # rlog.write(f"{content}")
            text.append(f"{content}")
            rlog.write(text)
            self.last_poster = post.poster

    async def load_posts(self) -> None:
        self.log("Loading posts for: ", self.channel)
        mm: AsyncTypedDriver = self.app.mm
        post_data: dict = await mm.get_posts_for_channel(self.channel)
        if not post_data:
            return
        order: list[str] = post_data.get("order")
        posts: dict = post_data.get("posts")
        for post_id in reversed(order):
            post: dict = posts.get(post_id)
            await self.add_post(
                PostWindow.NewPost(
                    text=post.get("message"),
                    poster=post.get("user_id"),  # todo: need to translate
                    timestamp=post.get("create_at"),
                    id=post.get("id"),
                    channel_id=post.get("channel_id"),
                )
            )

    async def watch_channel(self) -> None:
        self.log("PostWindow.channel changed")
        self.loading = True
        self.query_one(RichLog).clear()
        await self.load_posts()
        self.loading = False

    async def watch_loading(self) -> None:
        self.query_one(LoadingIndicator).display = self.loading
        self.query_one(RichLog).display = not self.loading

    @on(NewPost)
    async def process_post(self, message: NewPost) -> None:
        self.log("on method")
        await self.add_post(message)
