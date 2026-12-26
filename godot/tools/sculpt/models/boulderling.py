"""Boulderling (original design): the elemental Thornling grown from the shared bulb in bramble.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bramble  # noqa: E402


def build():
    return bramble.build("boulderling")
