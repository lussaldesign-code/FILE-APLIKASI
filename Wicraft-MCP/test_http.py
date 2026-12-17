import httpx
import asyncio,os,sys,subprocess,socket,time
from mcp.client.streamable_http import streamable_http_client
from mcp import ClientSession
async def main():
    async with httpx.AsyncClient(trust_env=False) as client, streamable_http_client("http://127.0.0.1:8765/mcp",http_client=client) as (i,o,_):
        async with ClientSession(i,o) as c:
            await c.initialize()
            assert [t.name for t in (await c.list_tools()).tools]==["status_wicraft"]
            assert (await c.call_tool("status_wicraft",{})).isError
if __name__=="__main__":
    p=subprocess.Popen([sys.executable,"wicraft.py","--http"],env=dict(os.environ,ALSTORE_API_KEY=""))
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1",8765),.2).close()
                break
            except OSError:time.sleep(.1)
        assert p.poll() is None
        asyncio.run(main())
        print("HTTP OK")
    finally:
        p.terminate()
        p.wait()
