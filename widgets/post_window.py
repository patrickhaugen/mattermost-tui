from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.widget import Widget
from textual.widgets import Markdown, ListView, Label, Static
from datetime import datetime
from .emojis import EMOJIS
import re

EMOJI_REGEX = re.compile(r':([a-z0-9_]+):')

def replace_emoji(text: str) -> str:
        if EMOJI_REGEX.search(text):
            detected_emojis = EMOJI_REGEX.findall(text)
            for e in detected_emojis:
                text = text.replace(f":{e}:", EMOJIS.get(e,"\U0000FFFD"))
        return text

def format_date(timestamp: datetime) -> str:
    if timestamp.date() == datetime.today().date():
        return timestamp.strftime("%H:%M")
    return timestamp.strftime("%B %d, %Y at %I:%M %p")

class Post(Static):
    def __init__(self, text: str, poster: str, timestamp: datetime, id: str):
        self.text = text
        self.poster = poster
        self.timestamp = timestamp
        super().__init__(id=f"post-{id}")

    def compose(self):
        content = replace_emoji(self.text)
        yield Label(f"{self.poster} - {format_date(self.timestamp)}")
        yield Markdown(markdown=content)

class PostWindow(Widget):
    messages = [
        {
            "text": "Hello",
            "id": "5678",
            "poster": "user2",
            "timestamp": datetime(2020, 5,5,4,10,33)
        },
        {   
            "text": "hi :smile:",
            "id": "5352",
            "poster": "user1",
            "timestamp": datetime.now()
        },
        {
            "text": "**bold**",
            "id": "532",
            "poster": "user1",
            "timestamp": datetime.now()
        }
    ]

    def compose(self) -> ComposeResult:
        with VerticalScroll():
            for m in self.messages:
                yield Post(**m)
        
