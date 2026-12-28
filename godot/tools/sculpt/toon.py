"""Shared pieces of the cartoon look: settings and crisp painted markings."""
import numpy as np

import bake

INK = (0.05, 0.05, 0.08)


def style(m, melt=0.006, ink=0.007):
    m.TOON = True; m.TUFT = 0; m.RAGGED = 0.0; m.PAINT = 0.0012
    m.MELT = melt; m.INK = ink; m.LID = 26


def mark(m, color, inside, where=None, line=None, only=None):
    """Paints color where inside(p) > 0 (metres). line: width of an ink border. only: list of colours it may cover."""
    def fn(c):
        d = inside(c.p)
        ok = c.kind != 7
        if where is not None:
            ok &= where(c.p)
        if only:
            base = np.zeros(len(c.p), bool)
            for o in only:
                base |= np.abs(c.col - np.array(o, np.float32)).max(1) < 0.03
            ok &= base
        if line:
            c.col[:] = bake.mix(c.col, np.array(INK, np.float32), bake.smooth(-line - 0.0015, -line + 0.0015, d) * ok)
        c.col[:] = bake.mix(c.col, np.array(color, np.float32), bake.smooth(-0.0015, 0.0015, d) * ok)
    m.paint.append(fn)
