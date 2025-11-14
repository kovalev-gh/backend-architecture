import os

import httpx
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
VERSION = float(os.getenv("VERSION", 5.199))
GROUP_ID = os.getenv("GROUP_ID")

VK_CLIENT_ID = os.getenv("VK_CLIENT_ID")
VK_CLIENT_SECRET = os.getenv("VK_CLIENT_SECRET")
VK_REDIRECT_URI = os.getenv("VK_REDIRECT_URI")


async def get_vk_followers_count() -> int:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://api.vk.com/method/groups.getMembers",
            params={"group_id": GROUP_ID, "access_token": TOKEN, "v": VERSION},
        )
        data = response.json()

        if "response" in data and "count" in data["response"]:
            return data["response"]["count"]
        else:
            return 0
