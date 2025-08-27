from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(command="uv", args=["run", "server.py"])
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print(f"Available tools: {[t.name for t in tools.tools]}")

            # Dice tool (no API keys required)
            dice = await session.call_tool("roll_dice", {"notation": "2d6", "num_rolls": 3})
            print(f"Dice result: {dice.content[0].text}")

            # Scientific calculator
            calc = await session.call_tool("scientific_calculator", {"expression": "2 + 3 * 4"})
            print(f"Calculator result: {calc.content[0].text}")

            # QR code
            qr = await session.call_tool("generate_qr_code", {"data": "https://example.com", "error_correction": "M"})
            print(f"QR (base64 data URL prefix): {qr.content[0].text[:30]}...")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())