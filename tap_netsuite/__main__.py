"""Netsuite entry point."""

from __future__ import annotations

from tap_netsuite.tap import TapNetsuite

TapNetsuite.cli()
