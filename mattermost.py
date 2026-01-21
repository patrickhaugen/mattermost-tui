from mattermostautodriver import AsyncTypedDriver
from msgspec import json
from pprint import pprint
import asyncio
import logging

logger = logging.getLogger(__name__)

UNPROCESSED_EVENTS = []

async def process_post(event: dict):
    print(event)
    try:
        data = event['data']
    except KeyError:
        return
    
    post = json.decode(data['post'])
    print(f"{data['sender_name']} in {data['channel_name']}: {post['message']}")

async def my_event_handler(message):
    event: dict[str, any] = json.decode(message)
    event_type = event.get('event')
    if not event_type:
        return

    match event_type:
        case 'posted':
            await process_post(event)
        case _:
            if event.get('event') not in UNPROCESSED_EVENTS:
                UNPROCESSED_EVENTS.append(event.get('event'))

class MatterMostClient:
    def __init__(self):
        self.driver = AsyncTypedDriver({
            "url": "localhost",
            "token": "im7frzxw97fcddjerq5ehka84r",
            "scheme": 'http',
            "port": 8065,
            "verify": False,
            # "debug": True,
        })

    async def amain(self):
        print(">>> Login:", await self.driver.login())

        task = asyncio.create_task(self.driver.init_websocket(my_event_handler))

        while True:
            await task

        # print("Websocket connected, closing main thread in 5 seconds")
        # await asyncio.sleep(5)
        # print("Disconnecting")

        self.driver.disconnect()

        # Will disconnect as soon as a message is sent by the Mattermost server
        # which can be a rather long time on a mostly inactive server
        # await task
        # alternatively use:
        task.cancel()