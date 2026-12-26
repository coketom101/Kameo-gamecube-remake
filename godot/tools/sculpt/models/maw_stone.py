"""Part of the Bramblemaw boss, see maw.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maw  # noqa: E402


def build():
    return maw.build("maw_stone")
