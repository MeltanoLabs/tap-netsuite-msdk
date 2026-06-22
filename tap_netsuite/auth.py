"""Authentication handling for tap-netsuite."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from oauthlib.oauth1 import SIGNATURE_HMAC_SHA256
from requests_oauthlib import OAuth1
from singer_sdk.authenticators import APIAuthenticatorBase, SingletonMeta

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override

if TYPE_CHECKING:
    import requests


class OAuth1Authenticator(APIAuthenticatorBase, metaclass=SingletonMeta):
    """OAuth 1.0a authenticator.

    Signs each outgoing request with HMAC-SHA256 using the pre-issued consumer and
    token credentials, rather than fetching or refreshing a token.
    """

    def __init__(
        self,
        *,
        consumer_key: str,
        consumer_secret: str,
        token_key: str,
        token_secret: str,
        realm: str,
    ) -> None:
        """Create a new authenticator.

        Args:
            consumer_key: The consumer key.
            consumer_secret: The consumer secret.
            token_key: The access token key.
            token_secret: The access token secret.
            realm: The protection realm to include in the `Authorization` header.
        """
        super().__init__()
        self._oauth = OAuth1(
            client_key=consumer_key,
            client_secret=consumer_secret,
            resource_owner_key=token_key,
            resource_owner_secret=token_secret,
            realm=realm,
            signature_method=SIGNATURE_HMAC_SHA256,
        )

    @override
    def authenticate_request(
        self,
        request: requests.PreparedRequest,
    ) -> requests.PreparedRequest:
        """Sign the request with the OAuth 1.0a `Authorization` header.

        Args:
            request: A `requests.PreparedRequest` object.

        Returns:
            The signed request object.
        """
        return self._oauth(request)
