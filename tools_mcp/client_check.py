"""T02, T03: client gọi server thật qua stdio, gồm một lần bị từ chối. Chạy: python -m tools_mcp.client_check"""
import asyncio
import sys

from mcp import Client, StdioServerParameters

from common.llm import ROOT


async def check():
    params = StdioServerParameters(command=sys.executable, args=["-m", "tools_mcp.server"], cwd=str(ROOT))
    out = {}
    async with Client(params) as client:
        out["tools"] = [t.name for t in (await client.list_tools()).tools]
        out["resources"] = [str(r.uri) for r in (await client.list_resources()).resources]
        out["prompts"] = [p.name for p in (await client.list_prompts()).prompts]
        for name, args in (("search_issues", {"query": "giảm giá"}), ("get_issue", {"issue_key": "SHOP-999"}),
                           ("delete_issue", {"issue_key": "SHOP-101"}), ("get_issue", {"issue_key": "SHOP-101"})):
            res = await client.call_tool(name, args)
            out[f"{name} {args}"] = (bool(res.is_error), res.content[0].text)
    return out


if __name__ == "__main__":
    for key, value in asyncio.run(check()).items():
        print(f"{key}\n    {value}")
