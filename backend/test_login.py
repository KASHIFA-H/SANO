import httpx
import asyncio

async def run():
    async with httpx.AsyncClient() as client:
        r = await client.post('http://127.0.0.1:8000/api/v1/auth/login', json={'username': 'admin@sano.ai', 'password': 'Admin@1234'})
        print(r.status_code, r.text)

asyncio.run(run())
