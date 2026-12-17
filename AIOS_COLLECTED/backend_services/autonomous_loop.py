import asyncio
from backend.services.orchestrator import run_aios

class AutonomousLoop:
    def __init__(self):
        self.running = True

    async def start(self):
        while self.running:
            try:
                run_aios("increase tamilnadu sales and detect fraud")
                await asyncio.sleep(300)
            except Exception as e:
                print("AUTO ERROR:", e)
                await asyncio.sleep(10)

loop = AutonomousLoop()