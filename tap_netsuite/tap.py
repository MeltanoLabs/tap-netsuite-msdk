"""Netsuite tap class."""

from __future__ import annotations

import sys

from singer_sdk import Tap
from singer_sdk import typing as th  # JSON schema typing helpers

# TODO: Import your custom stream types here:
import requests
from tap_netsuite import streams

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override


class TapNetsuite(Tap):
    """Singer tap for Netsuite."""

    name = "tap-netsuite"

    config_jsonschema = th.PropertiesList(
        th.Property(
            "account_id",
            th.StringType(nullable=False),
            required=True,
            title="Account ID",
            description="The NetSuite account ID (realm), e.g. `1234567` or `1234567_SB1`",
        ),
        th.Property(
            "consumer_key",
            th.StringType(nullable=False),
            required=True,
            title="Consumer Key",
            description="The consumer key from the NetSuite integration record",
        ),
        th.Property(
            "consumer_secret",
            th.StringType(nullable=False),
            required=True,
            secret=True,
            title="Consumer Secret",
            description="The consumer secret from the NetSuite integration record",
        ),
        th.Property(
            "token_key",
            th.StringType(nullable=False),
            required=True,
            title="Token Key",
            description="The access token ID for token-based authentication",
        ),
        th.Property(
            "token_secret",
            th.StringType(nullable=False),
            required=True,
            secret=True,
            title="Token Secret",
            description="The access token secret for token-based authentication",
        ),
        th.Property(
            "start_date",
            th.DateTimeType(nullable=True),
            description="The earliest record date to sync",
        ),
    ).to_dict()

    @override
    def discover_streams(self) -> list[streams.NetsuiteStream]:
        """Return a list of discovered streams.

        Returns:
            A list of discovered streams.
        """
        return [
            streams.GroupsStream(self),
            streams.UsersStream(self),
        ]


if __name__ == "__main__":
    TapNetsuite.cli()
