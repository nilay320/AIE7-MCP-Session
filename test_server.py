from fastmcp import Client


async def main():
    async with Client("server.py") as client:
        tools = await client.list_tools()
        print(f"Available tools: {tools}")
        # Use dice tool for a no-API-key smoke test
        result = await client.call_tool("roll_dice", {"notation": "2d6", "num_rolls": 3})
        print(f"Dice result: {result}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())