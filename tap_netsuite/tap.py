"""Netsuite tap class."""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor

import requests
from singer_sdk import Tap
from singer_sdk import typing as th  # JSON schema typing helpers

from tap_netsuite.auth import OAuth1Authenticator
from tap_netsuite.client import NetsuiteStream

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override


class TapNetsuite(Tap):
    """Singer tap for Netsuite."""

    name = "tap-netsuite"
    dynamic_catalog = True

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
    def discover_streams(self):
        account_id = self.config["account_id"].lower().replace("_", "-")

        auth = OAuth1Authenticator(
            consumer_key=self.config["consumer_key"],
            consumer_secret=self.config["consumer_secret"],
            token_key=self.config["token_key"],
            token_secret=self.config["token_secret"],
            realm=self.config["account_id"],
        )

        self.logger.info("Fetching metadata catalog")

        response = requests.get(
            f"https://{account_id}.suitetalk.api.netsuite.com/services/rest/record/v1/metadata-catalog",
            auth=auth,
            timeout=300,
        )
        response.raise_for_status()

        catalog = response.json()

        def fetch_schema(item):
            name = item["name"]
            schema_link = next(link for link in item["links"] if link["rel"] == "canonical")

            self.logger.info("Fetching schema for '%s'", name)

            response = requests.get(
                schema_link["href"],
                headers={"Accept": schema_link["mediaType"]},
                auth=auth,
                timeout=300,
            )
            response.raise_for_status()
            schema = response.json()

            return name, schema

        with ThreadPoolExecutor() as executor:
            for name, schema in executor.map(fetch_schema, catalog["items"]):
                yield NetsuiteStream(tap=self, name=name, schema=schema, path=f"/{name}")


if __name__ == "__main__":
    TapNetsuite.cli()
