"""Tests standard tap features using the built-in SDK tests library."""

import datetime

from singer_sdk.testing import get_tap_test_class

from tap_netsuite.tap import TapNetsuite

SAMPLE_CONFIG = {
    "account_id": "1234567_SB1",
    "consumer_key": "consumer_key",
    "consumer_secret": "consumer_secret",
    "token_key": "token_key",
    "token_secret": "token_secret",
    "start_date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
}


# Run standard built-in tap tests from the SDK:
TestTapNetsuite = get_tap_test_class(
    tap_class=TapNetsuite,
    config=SAMPLE_CONFIG,
)


# TODO: Create additional tests as appropriate for your tap.
