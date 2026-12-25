"""Checks of the reaction at the resist: transport and reaction in series, and the slow example.
Run with: python3 -m pytest -q"""
import json
import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_bvp

import reaction
from dio3 import properties as P
from dio3.calibration import LITERATURE, slow_example
from dio3.process import Process, simulate
from dio3.resist import EA_REACTION, Resist, damkohler, levich, two_steps

DATA = json.loads((Path(reaction.__file__).with_name('reaction.json')).read_text(encoding='utf-8'))
SLOW = slow_example()
run = lambda **kw: simulate(Process(**kw), profile_radii=())


def test_transport_and_reaction_in_series():
    c, k_L = 2.0, 1.5e-4
    for k_s in (1e-6, 2e-4, 1.0):
        flux, c_s = two_steps(c, k_L, k_s)
        assert flux == pytest.approx(k_L * (c - c_s)) == pytest.approx(k_s * c_s)      # the same flux through both
        assert flux == pytest.approx(c / (1 / k_L + 1 / k_s))
        assert c_s / c == pytest.approx(1 / (1 + damkohler(k_s, k_L)))
    assert two_steps(c, k_L, math.inf) == (k_L * c, 0.0)                               # instant: transport alone
    assert two_steps(c, k_L, 1e-9)[0] == pytest.approx(1e-9 * c, rel=1e-4)             # very slow: reaction alone


@pytest.mark.parametrize('resist', [Resist(), SLOW], ids=['instant', 'slow'])
def test_the_film_obeys_the_same_two_steps(resist):
    r = run(resist=resist)
    f, k_s = r['film'], resist.k_wall(298.15)
    flux = [two_steps(c, k, k_s)[0] for c, k in zip(f.c_mean, r['k_L'])]
    assert flux == pytest.approx(list(f.wall_flux), rel=1e-9)
    assert np.all((r['c_resist'] >= 0) & (r['c_resist'] < f.c_mean))
    mid = float(np.interp(0.075, f.r, r['k_L']))
    assert r['damkohler_mid'] == pytest.approx(damkohler(k_s, mid))


def test_limits_of_the_rate_constant():
    rate = lambda k_s, rpm: run(resist=Resist(k_wall_ref=k_s), nozzle_ppm=30.0, rpm=rpm)['strip_mean']
    assert rate(10.0, 500.0) == pytest.approx(run(nozzle_ppm=30.0)['strip_mean'], rel=1e-3)      # fast: the default
    assert rate(1e-7, 1000.0) == pytest.approx(rate(1e-7, 100.0), rel=5e-3)                      # slow: spin does nothing
    assert rate(math.inf, 1000.0) > 2 * rate(math.inf, 100.0)
    # both steps are linear in ozone, so twice the ozone gives twice the rate and cannot tell them apart
    for resist in (Resist(), SLOW):
        a, b = (run(resist=resist, nozzle_ppm=x)['strip_mean'] for x in (30.0, 60.0))
        assert b / a == pytest.approx(2.0, rel=0.01)


def test_activation_energy_of_lee_et_al():
    assert EA_REACTION == pytest.approx(11.59 * 4184.0, rel=1e-3)                      # 11.59 kcal/mol
    assert SLOW.Ea_wall == EA_REACTION
    ratio = math.exp(-EA_REACTION / P.R * (1 / 308.15 - 1 / 298.15))
    assert SLOW.k_wall(308.15) / SLOW.k_wall(298.15) == pytest.approx(ratio)
    assert 1896.0 * P.R / 1000 == pytest.approx(15.8, abs=0.05)                        # kJ/mol, diffusion (Johnson and Davis)


def test_slow_example_is_labelled_and_fits_the_same_published_rate():
    assert 'example' in SLOW.name and 'not a measurement' in SLOW.name
    at = LITERATURE[0]['conditions']                                                   # Abe et al. 2003
    assert run(resist=SLOW, **at)['strip_mean'] == pytest.approx(run(**at)['strip_mean'], rel=1e-9)
    assert DATA['slow']['name'] == SLOW.name
    # neither case fits the three published sources better: the same spread of a factor of about 2
    spread = {k: DATA[k]['published_g_per_g'][1] / DATA[k]['published_g_per_g'][0] for k in DATA}
    assert spread['slow'] == pytest.approx(spread['instant'], rel=0.1)


def test_side_by_side_table():
    instant, slow = DATA['instant'], DATA['slow']
    assert instant['time_to_clear_min'] == pytest.approx(reaction.MACHINE['machine']['footprint']['time_to_clear_min'], rel=1e-9)
    p = replace(reaction.M.chosen_case(True, reaction.MACHINE['machine']['settings'])[0], resist=SLOW)
    r = simulate(p, profile_radii=())
    assert slow['time_to_clear_min'] == pytest.approx(r['time_to_clear'] / 60, rel=1e-9)
    assert slow['points'][1]['damkohler'] == pytest.approx(r['damkohler_mid'], rel=1e-9)
    # what the speed of the reaction changes
    assert abs(slow['time_to_clear_min'] / instant['time_to_clear_min'] - 1) < 0.1
    assert slow['nonuniformity'] < instant['nonuniformity']
    assert slow['rate_1600_over_500_rpm'] < instant['rate_1600_over_500_rpm']
    assert slow['rate_45C_over_25C_same_ozone'] > instant['rate_45C_over_25C_same_ozone']
    assert slow['fastest_T_C'] > instant['fastest_T_C']
    assert slow['cover_gain_300mm'] < instant['cover_gain_300mm']


def test_levich_constant_from_the_flow_over_a_spinning_disc():
    # von Karman's flow over a disc, solved here: F radial, G around, H towards the disc, x = z sqrt(omega / nu)
    def ode(x, y):
        F, dF, G, dG, H = y
        return np.vstack((dF, F ** 2 - G ** 2 + dF * H, dG, 2 * F * G + dG * H, -2 * F))
    ends = lambda a, b: np.array([a[0], a[2] - 1, a[4], b[0], b[2]])
    x = np.linspace(0, 12, 200)
    guess = np.vstack((0.5 * x * np.exp(-x), 0.5 * (1 - x) * np.exp(-x), np.exp(-x), -np.exp(-x), -0.88 * (1 - np.exp(-x))))
    sol = solve_bvp(ode, ends, x, guess, tol=1e-8, max_nodes=20000)
    assert sol.success
    a = sol.sol(0.0)[1]                                                                # H = -a x^2 close to the disc
    constant = (a / 3) ** (1 / 3) / math.gamma(4 / 3)
    assert constant == pytest.approx(0.620, abs=0.001)
    assert levich(10.0, 1.9e-9, 9e-7) == pytest.approx(constant * 1.9e-9 ** (2 / 3) * 9e-7 ** (-1 / 6) * math.sqrt(10.0), rel=2e-3)
    # the coupon test: 2000 over 100 rpm
    assert reaction.coupon_ratio(Resist()) == pytest.approx(math.sqrt(20))
    assert reaction.coupon_ratio(Resist(k_wall_ref=1e-8)) == pytest.approx(1.0, abs=1e-3)
    assert reaction.coupon_ratio(SLOW) == pytest.approx(DATA['slow']['coupon_2000_over_100_rpm']) == pytest.approx(3.0, abs=0.1)
