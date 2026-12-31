import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


## source: "Japanese" for Japanese, "English" for English
async def translate(
    texts: list[str], url: str, source="Japanese", target="English"
) -> list[str]:
    async with streamable_http_client(url) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            results = []
            for text in texts:
                res = await session.call_tool(
                    "plamo-translate",
                    {
                        "stream": False,
                        "request": {
                            "messages": [{"role": "user", "content": text}],
                            "source_language": source,
                            "target_language": target,
                        },
                    },
                )
                content = res.content[0]
                if content.type != "text":
                    raise TypeError(f"Unexpected content: {content.type}")
                if res.is_error:
                    raise RuntimeError(content.text)
                results.append(content.text)
            return results


def main() -> None:
    print(
        asyncio.run(
            translate(["おはよう", "家計は火の車だ"], "http://127.0.0.1:30000/mcp")
        )
    )


if __name__ == "__main__":
    main()
