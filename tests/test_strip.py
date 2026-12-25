"""Checks of the strip over time (dio3/strip.py) and of the ozone balance of a whole wafer.
Run with: python3 -m pytest -q"""
import json
import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

import machine as M
from dio3 import film as F, properties as P
from dio3.process import simulate
from dio3.resist import Resist
from dio3.strip import strip, fates, resist_uptake

DATA = json.loads((Path(M.__file__).with_name('machine.json')).read_text(encoding='utf-8'))
TOOLS = [DATA['open_tool'], DATA['machine'], DATA['wafer_200mm']['open_tool'], DATA['wafer_200mm']['machine']]
RIG = replace(M.rig()[0], n_layers=32, n_steps=200)
MACHINE = replace(M.chosen_case(True, DATA['machine']['settings'])[0], n_layers=32, n_steps=200)
CASES = {'rig': RIG, 'machine': MACHINE, 'thick resist': replace(MACHINE, resist_thickness=3e-6),
         'finite surface rate': replace(RIG, resist=Resist(k_wall_ref=5e-5))}


@pytest.mark.parametrize('name', CASES)
def test_ozone_used_is_the_resist_removed_divided_by_the_yield(name):
    p = CASES[name]
    s = strip(p, steps=40)
    o = s['ozone']
    assert o['resist'] == pytest.approx(s['resist_m3'] / p.resist.yield_m3_per_mol, rel=1e-9)
    assert o['resist'] == pytest.approx(resist_uptake(p), rel=0.01)            # the whole layer, no more and no less
    # the rest of the ozone is accounted for as well
    assert o['in'] + o['gas_exchange'] == pytest.approx(o['resist'] + o['decomposed'] + o['edge'], rel=1e-12)
    assert sum(fates(p, s).values()) == pytest.approx(1.0, rel=1e-12)
    # the uptake at the start times the time to clear counts ozone that finds no resist
    assert s['start']['budget']['resist'] * s['time_to_clear'] > 1.1 * o['resist']


def test_use_per_wafer_stops_counting_when_the_resist_is_gone():
    grams = lambda mm: math.pi / 4 * (mm / 1000) ** 2 * 1e-6 * 1200 * 1000     # 1 um of resist, at 1 g of ozone per gram
    rig = DATA['rig']['footprint']
    assert rig['ozone_used_fraction'] * rig['ozone_g'] == pytest.approx(grams(300), rel=1e-9)
    for t in TOOLS:
        assert t['footprint']['ozone_used_fraction'] * t['footprint']['ozone_g'] == pytest.approx(grams(t['settings']['wafer_mm']), rel=1e-9)
        assert t['ozone_fates']['resist'] == pytest.approx(t['footprint']['ozone_used_fraction'], rel=0.01)
        assert sum(t['ozone_fates'].values()) == pytest.approx(1.0, rel=1e-9)
    assert rig['ozone_used_fraction'] == pytest.approx(0.026, abs=0.001)
    assert DATA['machine']['footprint']['ozone_used_fraction'] == pytest.approx(0.124, abs=0.001)


def test_quoted_time_is_the_longer_one():
    s = strip(MACHINE, steps=40)
    assert s['time_to_clear'] == pytest.approx(simulate(MACHINE, profile_radii=())['time_to_clear'], rel=1e-12)
    assert s['time_followed'] < s['time_to_clear']
    assert np.all(np.isfinite(s['clear_at'])) and s['clear_at'][-1] == pytest.approx(s['time_followed'], rel=0.03)
    assert np.all(np.diff(s['clear_at']) > -0.03 * s['time_to_clear'])          # the middle first, the edge last
    for t in [DATA['rig'], *TOOLS]:
        quoted = t['footprint']['time_to_clear_min']
        assert 0.8 * quoted < t['time_followed_min'] < quoted
    # what the choice means for the cover, at equal settings
    m, w = DATA['machine'], DATA['machine_without_cover']
    assert w['time_to_clear_min'] / m['footprint']['time_to_clear_min'] == pytest.approx(1.08, abs=0.01)
    assert w['time_followed_min'] / m['time_followed_min'] == pytest.approx(1.035, abs=0.01)


def test_a_clear_wafer_takes_no_ozone():
    inp = simulate(MACHINE, profile_radii=())['film_input']
    cleared = F.solve(inp, wall_limit=np.zeros(inp.n_steps + 1))
    bare = F.solve(replace(inp, k_wall=0.0))
    assert cleared.budget['resist'] == 0.0
    assert cleared.budget == pytest.approx(bare.budget, rel=1e-12, abs=1e-20)
    # a limit that is never reached changes nothing
    free, full = F.solve(inp, wall_limit=np.full(inp.n_steps + 1, math.inf)), F.solve(inp)
    assert free.budget == full.budget


def test_water_takes_no_more_ozone_than_the_generator_makes():
    gas = DATA['machine']['settings']['gas_g_per_Nm3']                         # g/Nm3, the same as mg/NL
    c = DATA['machine']['footprint']['c_nozzle_mg_L']
    for ring in DATA['rings']:
        q = DATA['machine']['settings']['flow_lpm'] + ring['ring_flow_lpm']
        assert q * c < 0.7 * gas * ring['gas_flow_Nlpm']
