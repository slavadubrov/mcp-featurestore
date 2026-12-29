"""Call the server's tools and its resource through an in-memory MCP client."""

import json

import anyio
import pytest
from mcp import Client

import database


@pytest.fixture(autouse=True)
def own_database(tmp_path, monkeypatch):
    """Each test gets a new database with the two sample rows."""
    monkeypatch.setattr(database, "get_db_path", lambda: str(tmp_path / "features.db"))
    database.init_db()


def with_client(action):
    # The import opens the database, so it must come after own_database.
    from featurestore_server import mcp

    async def run():
        async with Client(mcp) as client:
            return await action(client)

    return anyio.run(run)


def call(name, **arguments):
    return with_client(lambda client: client.call_tool(name, arguments))


def test_the_server_offers_three_tools_and_the_schema():
    tools = with_client(lambda client: client.list_tools()).tools
    assert {tool.name for tool in tools} == {
        "get_feature",
        "store_feature",
        "list_features",
    }
    schema = with_client(lambda client: client.read_resource("schema://main"))
    assert "CREATE TABLE" in schema.contents[0].text


def test_a_lookup_returns_vector_and_metadata():
    found = call("get_feature", key="user_123")
    assert not found.is_error
    feature = json.loads(found.content[0].text)
    assert len(feature["vector"]) == 8
    assert feature["metadata"]["segment"] == "premium"


def test_the_error_for_an_unknown_key_names_the_next_tool():
    missing = call("get_feature", key="user_999")
    assert missing.is_error
    assert "Call list_features for valid keys." in missing.content[0].text


def test_a_second_store_replaces_the_whole_row():
    assert not call("store_feature", key="user_123", vector=[1.0]).is_error
    feature = json.loads(call("get_feature", key="user_123").content[0].text)
    assert feature == {"key": "user_123", "vector": [1.0], "metadata": None}


# The SDK parses a JSON string argument, and Python's parser accepts NaN.
@pytest.mark.parametrize("vector", [[], ["a"], "[1, NaN]"])
def test_a_vector_without_finite_numbers_is_not_stored(vector):
    assert call("store_feature", key="bad", vector=vector).is_error
    assert call("get_feature", key="bad").is_error
