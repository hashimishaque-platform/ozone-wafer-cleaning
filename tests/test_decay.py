"""Checks of the range of the decay law and of the losses in the line, a tank and the film.
Run with: python3 -m pytest -q"""
import json
import math
from pathlib import Path

import numpy as np
import pytest

import validation as V
from dio3 import decomposition as Dc, film as F, properties as P

ROOT = Path(V.__file__).parent
STORED = json.loads((ROOT / 'validation.json').read_text(encoding='utf-8'))['decay_losses']
MACHINE = json.loads((ROOT / 'machine.json').read_text(encoding='utf-8'))['machine']


def test_loss_against_a_step_by_step_integration():
    # classical Runge-Kutta on -dc/dt = k1 c + k2 c^2, for the three waters of the table over a minute
    for w in STORED['waters']:
        c0, pH, T = P.mol_per_m3(w['ozone_mg_L']), w['pH'], w['T_C'] + 273.15
        f = lambda c: -Dc.rate(c, pH, T)[0]
        c, dt = c0, 60.0 / 2000
        for _ in range(2000):
            a = f(c); b = f(c + dt * a / 2); d = f(c + dt * b / 2); e = f(c + dt * d)
            c += dt * (a + 2 * b + 2 * d + e) / 6
        assert Dc.loss(c0, 60.0, pH, T) == pytest.approx(1 - c / c0, rel=1e-8)


def test_time_the_water_spends_on_the_wafer():
    Q, w, nu, R = 2.0 / 60e3, 1600 * 2 * math.pi / 60, P.kinematic_viscosity(303.15), 0.15
    r = np.linspace(5e-3, R, 200001)
    volume = np.trapezoid(2 * math.pi * r * F.film_thickness(r, Q, w, nu), r)
    assert F.residence_time(R, Q, w, nu) == pytest.approx(volume / Q, rel=1e-6)
    assert F.residence_time(R, Q, w, nu) == pytest.approx(0.086, abs=0.001)            # the machine; the 3D page shows 86 ms


def test_the_law_is_used_far_above_the_level_it_was_checked_at():
    # Ershov and Morozov (2009): 14 and 10 min reported at 7.7 and 11 mg/L, pH 6.9 to 7.0
    for c, reported in zip(Dc.K2_CHECKED_MG_L, (14.0, 10.0)):
        law = Dc.half_life(P.mol_per_m3(c), 7.0, Dc.T_BASE_REF) / 60
        assert law == pytest.approx(reported, rel=0.25)
        # their second-order rate constant from such a half-life is 1 / (c0 t), 7.4 and 7.2 L/(mol s)
        assert 1e3 / (P.mol_per_m3(c) * reported * 60) == pytest.approx(7.3, abs=0.2)
    used = MACHINE['footprint']['c_nozzle_mg_L']
    assert STORED['times_checked'] == pytest.approx(used / (sum(Dc.K2_CHECKED_MG_L) / 2), rel=1e-9) == pytest.approx(10.8, abs=0.1)
    assert used > 2.5 * STORED['runs_mg_L'][1]


def test_where_the_open_question_matters():
    rows = {r['place']: r for r in STORED['rows']}
    fresh = {r['place']: r for r in V.decay_losses()['rows']}
    for name, row in rows.items():
        assert row['loss'] == pytest.approx(fresh[name]['loss'], rel=1e-9)
        assert row['loss_quoted'] == pytest.approx(1 - 0.5 ** (row['seconds'] / 720.0), rel=1e-9)
    film = [r for n, r in rows.items() if n.startswith('Film')]
    tank = [r for n, r in rows.items() if 'tank' in n][0]
    assert all(max(r['loss'] + [r['loss_quoted']]) < 0.01 for r in film)               # on the wafer: under 1 % either way
    assert tank['loss'][1] > 0.6 > 0.1 > tank['loss_quoted']                           # in a tank the two part company
