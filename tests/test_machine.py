"""Checks of the comparison in machine.py: the open tool and the closed machine get the same search.
Run with: python3 -m pytest -q"""
import json
from dataclasses import replace
from pathlib import Path

import pytest

import machine as M
from dio3.process import simulate

DATA = json.loads((Path(M.__file__).with_name('machine.json')).read_text(encoding='utf-8'))
TOOLS = {(False, 300): DATA['open_tool'], (True, 300): DATA['machine'],
         (False, 200): DATA['wafer_200mm']['open_tool'], (True, 200): DATA['wafer_200mm']['machine']}
SETTINGS = ('T_C', 'rpm', 'flow_lpm', 'gas_flow_Nlpm', 'pH', 'T_contactor_C')
time = lambda cover, mm: TOOLS[cover, mm]['footprint']['time_to_clear_min']


def test_open_tool_and_machine_go_through_the_same_search(monkeypatch):
    tried = {True: [], False: []}
    case = M.tool_case

    def watched(cover, *args, **kw):
        result = case(cover, *args, **kw)
        tried[cover].append(result[0])
        return result

    monkeypatch.setattr(M, 'tool_case', watched)
    small = {**M.GRID, 'T_contactor': (283.15,), 'pH': (4.5,), 'gas_flow': (1.0, 2.0), 'q': (1.0, 2.0), 'T': (298.15, 303.15)}
    for cover in (True, False):
        assert len(M.search(cover, grid=small)) == len(M.settings(small)) == 40
    for closed, opened in zip(tried[True], tried[False]):
        # the same supply, water, spin, wafer and resist; only the gas over the film and the exhaust rate differ
        assert closed.ambient != 'air' and opened.ambient == 'air'
        assert replace(closed, ambient='air', exhaust_m3h=opened.exhaust_m3h) == opened


def test_full_search_covers_the_same_settings():
    assert DATA['search']['grid'] == {k: list(v) for k, v in M.GRID.items()}
    for t in TOOLS.values():
        assert t['searched'] == len(M.settings()) == 1800


@pytest.mark.parametrize('cover, mm', TOOLS)
def test_same_rule_finds_the_stored_points(cover, mm):
    # the part of the grid that decides: every temperature, contactor and pH at the highest flow and spin
    part = {**M.GRID, 'gas_flow': (1.0,), 'q': (2.0,), 'rpm': (1600.0,)}
    best = M.pick(M.search(cover, mm / 1000, part))
    stored = TOOLS[cover, mm]
    assert [best[k] for k in SETTINGS] == pytest.approx([stored['settings'][k] for k in SETTINGS])
    p, r, _ = M.chosen_case(cover, best, mm / 1000)
    fp = M.footprint(p, r, recovery=True)                 # both with the recovery of heat and oxygen
    assert fp.pop('energy_kWh') == pytest.approx(stored['footprint']['energy_kWh'], rel=1e-9)
    assert fp == pytest.approx({k: stored['footprint'][k] for k in fp}, rel=1e-9)


def test_cover_gains_about_8_percent_on_300_mm_and_nothing_on_200_mm():
    assert time(False, 300) / time(True, 300) == pytest.approx(1.08, abs=0.01)
    assert time(False, 200) / time(True, 200) == pytest.approx(1.00, abs=0.005)


def test_exhaust_is_an_input_and_not_a_result():
    for t in TOOLS.values():
        assert t['footprint']['exhaust_m3'] == pytest.approx(t['settings']['exhaust_m3h'] * t['footprint']['time_to_clear_min'] / 60)
    p, r, _ = M.chosen_case(True, DATA['machine']['settings'])
    at_open_rate = replace(p, exhaust_m3h=DATA['open_tool']['settings']['exhaust_m3h'])
    assert simulate(at_open_rate, profile_radii=())['time_to_clear'] == r['time_to_clear']     # the strip does not depend on it
    # at the same rate the cover saves only as much air as time
    air = M.footprint(at_open_rate, r, recovery=True)['exhaust_m3']
    assert air / DATA['open_tool']['footprint']['exhaust_m3'] == pytest.approx(time(True, 300) / time(False, 300))
