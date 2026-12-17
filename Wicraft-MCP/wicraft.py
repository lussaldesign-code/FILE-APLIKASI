import os, asyncio, getpass, json, sys
import httpx
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

server = FastMCP("Wicraft", host="127.0.0.1", port=8765, stateless_http=True)
server_id = os.getenv("ALSTORE_SERVER_ID", "").strip()
url = f"https://panel.alstore.space/api/client/servers/{server_id}/resources"
key = os.getenv("ALSTORE_API_KEY","").strip()

@server.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True))
async def status_wicraft() -> dict:
    """Baca status, CPU, RAM, disk dan waktu aktif server Minecraft Wicraft."""
    if len(server_id) != 8 or any(c not in "0123456789abcdef" for c in server_id):
        raise ValueError("Periksa ALSTORE_SERVER_ID.")
    if not key or not key.isascii() or not key.isprintable():
        raise ValueError("Periksa ALSTORE_API_KEY.")
    try:
        async with httpx.AsyncClient(timeout=10, trust_env=False) as client:
            response = await client.get(url,headers={"Authorization":"Bearer "+key,"Accept":"application/json"})
        if response.status_code != 200:
            hint = {401:"Periksa API Key.",403:"Periksa izin atau batas IP.",404:"Periksa ID server.",429:"Coba lagi nanti."}
            raise RuntimeError(f"HTTP {response.status_code} "+hint.get(response.status_code,"Periksa panel."))
        data = response.json()["attributes"]
        r = data["resources"]
        state = data["current_state"]
        return dict(server=server_id,status=state if state in ("running","starting","stopping","offline") else "unknown",
                    cpu_persen=float(r["cpu_absolute"]),ram_MiB=round(r["memory_bytes"]/1048576,2),
                    disk_MiB=round(r["disk_bytes"]/1048576,2),uptime_detik=int(r["uptime"])//1000 if r.get("uptime") is not None else None)
    except httpx.HTTPError:
        raise RuntimeError("Panel tidak dapat dijangkau.") from None
    except (ValueError,TypeError,KeyError,AttributeError):
        raise RuntimeError("Format respons panel tidak sesuai.") from None

if __name__ == "__main__":
    if "--cek" in sys.argv:
        key = key or getpass.getpass("API Key Alstore (ketikan disembunyikan): ").strip()
        try:
            print(json.dumps(asyncio.run(status_wicraft()),indent=2))
        except (ValueError,RuntimeError) as err:
            sys.exit(str(err))
    else:
        server.run(transport="streamable-http" if "--http" in sys.argv else "stdio")
