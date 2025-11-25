import os
import asyncio
import aiohttp
from dotenv import load_dotenv

load_dotenv(".env.local")
api_key = os.getenv("MURF_API_KEY")
print("Has key:", bool(api_key))

async def main():
    headers = {"x-api-key": api_key}
    # This is just an example endpoint; check Murf docs for the latest TTS URL if needed
    url = "https://api.murf.ai/v1/voices"  # read-only endpoint if available
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            print("Status:", resp.status)
            text = await resp.text()
            print("Body:", text[:300])

asyncio.run(main())
