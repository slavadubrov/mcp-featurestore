# mcp-featurestore

A small [MCP](https://modelcontextprotocol.io/) server in Python. It lets an AI application such as Claude Desktop read and
write feature vectors in a local SQLite database.

This is the code of the article
[MCP Server Tutorial: Build with Python, uv, and FastMCP](https://slavadubrov.com/blog/2025/06/10/mcp-server-tutorial-uv-fastmcp/).
Run it as it is, or replace the SQL with your own API or database.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/tools-on-the-table.dark.svg">
  <img alt="Four views of one table: schema://main reads the header, list_features the keys, get_feature one row, and store_feature replaces a whole row" src="docs/diagrams/tools-on-the-table.svg" width="840">
</picture>

## Run it

You need [uv](https://docs.astral.sh/uv/) and Make. The server runs on your computer and needs no API key.

```bash
git clone https://github.com/slavadubrov/mcp-featurestore
cd mcp-featurestore
make setup
make test       # calls every tool through an MCP client in memory
make inspect    # opens the MCP Inspector, to call the tools by hand (needs Node.js)
```

At the first start the server creates `features.db` next to the code, with the two sample rows of the figure.

## Connect it to Claude

**Claude Desktop.** Add the server to `claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/`, Windows:
`%APPDATA%\Claude\`), with your own absolute path, and restart the application:

```json
{
    "mcpServers": {
        "featurestore": {
            "command": "uv",
            "args": [
                "run",
                "--directory",
                "/ABSOLUTE/PATH/TO/mcp-featurestore",
                "--locked",
                "mcp",
                "run",
                "featurestore_server.py"
            ]
        }
    }
}
```

**Claude Code.**

```bash
claude mcp add featurestore -- \
  uv run --directory /ABSOLUTE/PATH/TO/mcp-featurestore --locked mcp run featurestore_server.py
```

Then ask: "What is the feature vector for user_123?" The answer of a tool goes to the model provider, like the rest of the
chat.

## What the model gets back

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/wrong-key.dark.svg">
  <img alt="The model asks for a key that does not exist; the error names list_features, the model calls it and then asks for a valid key" src="docs/diagrams/wrong-key.svg" width="840">
</picture>

- An unknown key raises `ToolError`. The model gets the text and can act on it.
- Wrong arguments never reach the function. An empty vector, a word or `NaN` is refused with the reason.
- The docstring of a function is what the model reads before it picks a tool. Here it says that
  `store_feature` overwrites a key.

## Change it for your data

| To change | Edit |
| --- | --- |
| the database, the table, the sample rows | [`database.py`](database.py) |
| the tools and what they return | [`featurestore_server.py`](featurestore_server.py) |

`store_feature` can replace every row, also the sample rows. Before you connect real data, keep the approval of each call on
in the host, or remove this tool.

## Development

`make check` runs Ruff, Pyrefly, Skylos and the tests, and `make help` lists all targets. The code runs on Python 3.12 and
later; 3.14 is the default. Both Python files are identical to the listings in the article.

License: [MIT](LICENSE).
