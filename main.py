from mattermost import MatterMostClient
import asyncio
from tui import MatterMostTUI


# handler = MatterMostClient()
# asyncio.run(handler.amain())

app = MatterMostTUI()
app.run()
