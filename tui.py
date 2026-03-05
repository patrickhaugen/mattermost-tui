from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.reactive import reactive
from textual.widgets import Header, Footer
from textual import on, work
from widgets import Channel, ChannelList, PostWindow, InputWindow, PostInput
import asyncio
from msgspec import json
from mattermost import MatterMostClient, MMMessage
from screens import LoginScreen


class MatterMostTUI(App):
    BINDINGS = [Binding("ctrl+c", "quit", "Quit"), Binding("ctrl+h", "help", "Help")]
    TITLE = "MatterMost TUI"

    channel = reactive("")
    connected = reactive(False)

    def __init__(self):
        super().__init__()
        self.message_queue = asyncio.Queue()
        self.mm = MatterMostClient(self.message_queue)

    def compose(self) -> ComposeResult:
        yield Header()
        # yield LoadingIndicator(id="main-loading")
        with Horizontal():
            # yield TeamList(id="teamlist")
            yield ChannelList(id="channellist").data_bind(
                MatterMostTUI.channel, MatterMostTUI.connected
            )
            with Vertical():
                yield PostWindow().data_bind(MatterMostTUI.channel)
                yield InputWindow()

        yield Footer()

    def check_worker(self):
        if hasattr(self, "worker"):
            self.log(self.worker.state)
        self.log(f"Queue empty?: {self.message_queue.empty()}")

    async def on_mount(self):
        self.start_mattermost()
        self.worker = self.process_events()

    @work()
    async def start_mattermost(self):
        await self.push_screen_wait(LoginScreen())
        # ls = LoginScreen()
        # while True:
        #     login_details = await self.push_screen_wait(ls)#, failed=failed))
        #     try:
        #         await self.mm.login(login_details[0], login_details[1], login_details[2])
        #         self.connected = True
        #         break
        #     except Exception as e:
        #         self.notify(f"Login Failed: {e}", severity="error")

        self.connected = True

        # Start event processing loop
        try:
            await self.mm.init()
        except Exception as e:
            self.log(e)
        finally:
            self.mm.close()

    # async def watch_loading(self):
    #     self.query_one("#main-loading").display = self.loading
    #     self.query_one("#main-window").display = not self.loading

    @work()
    async def process_events(self):
        # log = self.query_one("#log", Log)
        pw: PostWindow = self.query_one("#postwindow")
        cl: ChannelList = self.query_one("#channellist")
        while True:
            # self.log("running")
            message: MMMessage = await self.message_queue.get()
            self.log(message)
            match message.event:
                case "posted":
                    post: dict = json.decode(message.data.get("post"))
                    # need to get active channel and figure out whether to add post to channel or update channel
                    postdata = PostWindow.NewPost(
                        text=post.get("message"),
                        poster=post.get("user_id"),
                        timestamp=post.get("create_at"),
                        id=post.get("id"),
                        channel_id=post.get("channel_id"),
                    )

                    self.log(pw.post_message(postdata))
                    cl.message_posted(postdata.channel_id)
                case _:
                    pass

            # log.write_line(str(message))
            self.message_queue.task_done()

    async def on_channel_selected(self, message: Channel.Selected):
        self.channel = message.channel.id

    @on(PostInput.InputPostMessage)
    async def submit_post(self, message: PostInput.InputPostMessage):
        await self.mm.submit_post(self.channel, message.content)

    async def action_quit(self):
        self.mm.close()
        await super().action_quit()
