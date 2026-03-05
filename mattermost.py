from mattermostautodriver import AsyncTypedDriver
from msgspec import json
import asyncio
import logging
from dataclasses import dataclass
import cachebox
from urllib.parse import urlsplit

logger = logging.getLogger(__name__)


@dataclass
class MMMessage:
    data: dict[str, any]
    event: str


class MatterMostClient:
    def __init__(self, queue: asyncio.Queue) -> None:
        self.driver = None
        self.running = False
        self.queue = queue
        self._cache = cachebox.LRUCache(100)

    def parse_url(self, url: str) -> dict:
        parsed = urlsplit(url)
        return {
            "url": parsed.hostname,
            "port": int(parsed.port) if parsed.port else 8065,
            "scheme": parsed.scheme or "http",
        }

    async def login(self, url: str, token: str, verify: bool) -> any:
        url_data = self.parse_url(url)
        self.driver = AsyncTypedDriver(
            {
                **url_data,
                "token": token,
                "verify": verify,
            }
        )
        return await self.driver.login()

    async def init(self):
        """Initializes the MatterMost websocket"""
        await self.driver.init_websocket(self.event_handler)

    async def event_handler(self, message: str):
        """Handles incoming MatterMost Events"""
        event: dict[str, any] = json.decode(message)
        print(event)
        event_type = event.get("event")
        if not event_type:
            return
        message = MMMessage(event=event_type, data=event.get("data"))
        await self.queue.put(message)

    async def get_channels(self) -> list[dict]:
        """Get current user's available channels"""
        channels = await self.driver.channels.get_channels_for_user("me")
        return channels

    async def get_posts_for_channel(self, channel: str) -> list[dict]:
        """Gets posts for specified channel id."""
        if channel == "":
            return []
        return await self.driver.posts.get_posts_for_channel(channel)

    async def submit_post(self, channel: str, content: str):
        """Adds the provided content to the specified channel."""
        await self.driver.posts.create_post(channel, content)

    @cachebox.cached(lambda self: self._cache)
    async def get_name_for_user(self, user_id: str):
        """Get's a username for a given user_id, cached for performance."""
        user: dict = await self.driver.users.get_user(user_id)
        return user.get("username", user_id)

    def close(self):
        self.driver.disconnect()
