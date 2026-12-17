import os
os.environ["ALSTORE_SERVER_ID"]="abcdef12"
import asyncio, httpx, sys
from unittest.mock import patch
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import wicraft as w
async def test():
    async with stdio_client(StdioServerParameters(command=sys.executable,args=["wicraft.py"],env={"ALSTORE_API_KEY":""})) as (i,o):
        async with ClientSession(i,o) as c:
            await c.initialize()
            assert [t.name for t in (await c.list_tools()).tools]==["status_wicraft"]
            assert (await c.call_tool("status_wicraft",{})).isError
    w.key="dummy"
    for code in [200,401,403,404,429]:
        res=httpx.Response(code,json={"attributes":{"current_state":"running","resources":{"memory_bytes":1048576,"disk_bytes":0,"cpu_absolute":2,"uptime":3000}}})
        with patch.object(httpx.AsyncClient,"get",return_value=res) as get:
            try:
                result=await w.status_wicraft()
                assert code==200 and result["ram_MiB"]==1 and result["uptime_detik"]==3
            except RuntimeError as err:
                assert str(code) in str(err)
            assert get.call_args.args[0].endswith("/abcdef12/resources")
    print("OK")
asyncio.run(test())
