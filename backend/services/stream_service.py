import asyncio

async def streamer(text: str):
    """
    Stream text word-by-word
    to simulate AI typing.
    """

    words = text.split()

    for word in words:

        yield word + " "

        await asyncio.sleep(0.05)