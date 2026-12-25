"""The strip over time, and the ozone balance of a whole wafer.

process.simulate gives the strip rates while resist still covers the whole wafer. Two things follow
from them that need care:

* Ozone balance. A point that is clear takes no more ozone. Over a whole strip the resist therefore
  takes its own volume divided by the yield (resist_uptake), whatever the settings, and not the
  uptake at the start multiplied by the time to clear.
* Time to clear. simulate divides the thickness by the rate of the slowest point, as if every other
  point went on taking ozone until the end. strip() follows the resist instead: the middle clears
  first, the ozone it no longer takes flows on to the edge, and the edge is clear a little sooner.

The project quotes the first time, the full layer at the slowest point. It is the longer one of the
two, it needs only one solution of the film, and the model is not proven to be on the safe side: a
recipe set by the shorter time would leave resist at the edge if the edge did not speed up as the
model says.

strip() steps through time. In each step the film is solved for the resist that is left. A point
whose resist runs out within the step takes only what the rest of its resist can use; the ozone
beyond that stays in the water. So the ozone taken by the resist is its volume divided by the yield
at every step, and the balance of the film closes as before.
"""
import math

import numpy as np

from . import film as F
from .process import Process, simulate

FATES = ('in', 'resist', 'gas_exchange', 'decomposed', 'edge')


def resist_uptake(p: Process):
    """Ozone that the resist on one wafer takes until it is gone, mol: its volume over the yield."""
    return math.pi * p.diameter ** 2 / 4.0 * p.resist_thickness / p.resist.yield_m3_per_mol


def strip(p: Process, steps=80):
    """Follow the resist until the quoted time to clear has passed.

    steps: number of time steps in the quoted time. Returns a dictionary with

        time_to_clear   the quoted time: full layer over the rate of the slowest point, s
        time_followed   when the last resist goes if the clearing is followed, s
        r, clear_at     radii (m) and the time each one is clear (s)
        ozone           where the dispensed ozone went over the quoted time, mol (keys as in the
                        budget of the film; gas_exchange is negative when the film loses ozone)
        resist_m3       resist removed, m3, on the part of the wafer that the film model covers
    """
    start = simulate(p, profile_radii=())
    inp, r = start['film_input'], start['film'].r[1:]
    quoted, Y = start['time_to_clear'], p.resist.yield_m3_per_mol
    left = np.full(len(r), p.resist_thickness)                       # m of resist at each radius
    clear_at = np.full(len(r), math.nan)
    flux = start['film'].wall_flux[1:]                               # mol/(m2 s), from the step before
    ozone = dict.fromkeys(FATES, 0.0)
    ring = 2.0 * math.pi * r * np.diff(start['film'].r)              # area of each radial step of the film model
    t, followed, removed = 0.0, math.nan, 0.0
    while t < quoted * (1.0 - 1e-12):
        covered = left > 0.0
        dt = quoted - t
        if covered.any():
            to_go = left[covered] / (Y * flux[covered])              # s, at the rates of the step before
            dt = min(dt, quoted / steps, float(to_go.max()))
        limit = np.concatenate(([0.0], left / (Y * dt)))
        f = F.solve(inp, wall_limit=limit)
        gone = Y * f.wall_flux[1:] * dt
        done = covered & (gone >= left * (1.0 - 1e-9))
        clear_at[done] = t + np.minimum(left[done] / (Y * flux[done]), dt)
        removed += float(np.sum(ring * np.where(done, left, gone)))
        left = np.where(done, 0.0, left - gone)
        flux = np.where(left > 0.0, f.wall_flux[1:], flux)
        for k in FATES:
            ozone[k] += f.budget[k] * dt
        t += dt
        if covered.any() and not (left > 0.0).any():
            followed = t
    return {'time_to_clear': quoted, 'time_followed': followed, 'r': r, 'clear_at': clear_at, 'ozone': ozone,
            'resist_m3': removed, 'start': start}


def fates(p: Process, s):
    """Where the ozone made for one wafer goes until the quoted time to clear, as shares of it. s: from strip()."""
    sup, t = s['start']['supply'], s['time_to_clear']
    made = sup['ozone_from_generator'] * t
    o = s['ozone']
    return {
        'not_dissolved': 1.0 - sup['ozone_dissolved'] * t / made,
        'resist': o['resist'] / made,
        'gas': -o['gas_exchange'] / made,
        'decayed': (sup['ozone_decayed_in_line'] * t + o['decomposed']) / made,
        'drain': o['edge'] / made,
    }
