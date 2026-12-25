"""How fast does the resist react? The machine with an instant reaction at the resist, the default of the
model, and with a slow one, side by side.

    python3 reaction.py      -> reaction.json (table on the page) and reaction.svg (Figure 17)

The slow case is an example and not a measurement (dio3/calibration.py, slow_example): a rate constant
k_s of 2e-4 m/s at 25 C with the activation energy that Lee, Park and Lim (2008) report for aqueous
ozone and an i-line resist. Its yield is set so that both cases strip at the same mean rate at the
settings of Abe et al. (2003). The published rates cannot tell the two apart, but they ask for
different machines, and a small spinning coupon would show which one is right.
"""
import json
import math
from dataclasses import replace
from pathlib import Path

import numpy as np

import machine as M
from dio3 import properties as P
from dio3.calibration import LITERATURE, literature_table, slow_example
from dio3.process import Process, simulate
from dio3.resist import Resist, damkohler, levich, two_steps
from dio3.strip import strip

here = Path(__file__).resolve().parent
TEMPERATURES = [10.0 + 2.5 * i for i in range(21)]            # C, for the time to clear
MACHINE = json.loads((here / 'machine.json').read_text(encoding='utf-8'))


def run(p, **changes):
    return simulate(replace(p, **changes), profile_radii=())


def coupon_rate(resist, rpm, ozone_mg_L=25.0, T=298.15):
    """Predicted strip rate of a small disc spinning in a bath of ozone water, nm/min (step 1 of the roadmap)."""
    k_L = levich(rpm * 2 * math.pi / 60, P.ozone_diffusivity(T), P.kinematic_viscosity(T))
    return resist.yield_m3_per_mol * two_steps(P.mol_per_m3(ozone_mg_L), k_L, resist.k_wall(T))[0] * 6e10


def coupon_ratio(resist, T=298.15, fast=2000.0, slow=100.0):
    """Strip rate of the coupon at 2000 rpm over that at 100 rpm. Above 4 the water sets the pace, below 2 the
    reaction; in between both count."""
    return coupon_rate(resist, fast, T=T) / coupon_rate(resist, slow, T=T)


def case(resist):
    """One resist on the closed machine at its design point, on 300 and on 200 mm."""
    settings = MACHINE['machine']['settings']
    p = replace(M.chosen_case(True, settings)[0], resist=resist)
    small = replace(M.chosen_case(True, MACHINE['wafer_200mm']['machine']['settings'], 0.200)[0], resist=resist)
    r = run(p)
    k_s = resist.k_wall(p.T)
    at = lambda x, y: float(np.interp(x, r['film'].r, y))
    points = []
    for x in (0.04, 0.075, 0.15):
        k_L, bulk = at(x, r['k_L']), at(x, r['film'].c_mean)
        points.append({'r_mm': x * 1000, 'k_L': k_L, 'damkohler': damkohler(k_s, k_L) if math.isfinite(k_s) else None,
                       'ozone_at_resist': at(x, r['c_resist']) / bulk})
    minutes = lambda q, **ch: run(q, **ch)['time_to_clear'] / 60.0
    curve = []
    for t in TEMPERATURES:
        q, res, _ = M.chosen_case(True, {**settings, 'T_C': t})                 # the off-gas changes with the temperature
        curve.append({'T_C': t, 'time_to_clear_min': minutes(q, resist=resist), 'supersaturation': res['supply']['supersaturation']})
    fastest = min(curve, key=lambda c: c['time_to_clear_min'])
    allowed = min((c for c in curve if c['supersaturation'] <= 2.0), key=lambda c: c['time_to_clear_min'])
    mean = lambda **ch: run(p, **ch)['strip_mean']
    nec = lambda T: simulate(Process(nozzle_ppm=100.0, T=T, diameter=0.2, resist=resist), profile_radii=())['strip_mean']
    demand = [row['g_ozone_per_g_resist'] for row in literature_table(resist=resist)]
    keep = r['film'].r >= 0.01
    return {
        'name': resist.name, 'k_s_25C': resist.k_wall(298.15) if math.isfinite(k_s) else None, 'Ea_kJ_mol': resist.Ea_wall / 1000,
        'g_ozone_per_g_resist': resist.ozone_demand(), 'published_g_per_g': [min(demand), max(demand)],
        'rate_at_abe_nm_min': simulate(Process(resist=resist, **LITERATURE[0]['conditions']), profile_radii=())['strip_mean'] * 6e10,
        'points': points, 'time_to_clear_min': r['time_to_clear'] / 60.0, 'time_followed_min': strip(p)['time_followed'] / 60.0,
        'strip_mean_nm_min': r['strip_mean'] * 6e10, 'strip_min_nm_min': r['strip_min'] * 6e10,
        'strip_max_nm_min': r['strip_max'] * 6e10, 'nonuniformity': r['nonuniformity'],
        'rate_1600_over_500_rpm': mean() / mean(rpm=500.0),
        'rate_45C_over_25C_same_ozone': mean(T=318.15, nozzle_ppm=100.0) / mean(T=298.15, nozzle_ppm=100.0),
        'coupon_2000_over_100_rpm': coupon_ratio(resist),
        'fastest_T_C': fastest['T_C'], 'fastest_min': fastest['time_to_clear_min'],
        'fastest_allowed_T_C': allowed['T_C'], 'fastest_allowed_min': allowed['time_to_clear_min'],
        'cover_gain_300mm': minutes(p, ambient='air') / minutes(p) - 1.0,
        'cover_gain_200mm': minutes(small, ambient='air') / minutes(small) - 1.0,
        'heated_wafer_60C_80C': [nec(333.15) / nec(298.15), nec(353.15) / nec(298.15)],
        'curve': curve,
        'profile': [[float(x * 1000), float(v * 6e10)] for x, v in zip(r['film'].r[keep][::4], r['strip_rate'][keep][::4])],
    }


# ---------------------------------------------------------------- Figure 17
FONT = "'Times New Roman', Times, 'Liberation Serif', serif"


def figure(instant, slow, path):
    W, H = 640, 330
    o = [f'<svg id="fig17" class="plot" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="The machine with an instant and with a slow reaction at the resist" font-family="{FONT}">',
         f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>']
    T = lambda x, y, s, size=12, a='middle', extra='': o.append(
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{a}"{extra}>{s}</text>')
    L = lambda x1, y1, x2, y2, w=1.0, c='#000000', d=None: o.append(
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"'
        + (f' stroke-dasharray="{d}"' if d else '') + '/>')
    styles = ((instant, '#cc0000', None), (slow, '#0000cc', '7 4'))

    def panel(X0, X1, title, xlab, ylab, xticks, yticks, xlo, xhi, yhi):
        Y0, Y1 = 34, 246
        xs = lambda v: X0 + (X1 - X0) * (v - xlo) / (xhi - xlo)
        ys = lambda v: Y1 - (Y1 - Y0) * v / yhi
        T(X0 - 44, 18, title, 13, 'start', ' font-weight="bold"')
        o.append(f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" fill="none" stroke="#000000" stroke-width="1"/>')
        for v in xticks:
            L(xs(v), Y1, xs(v), Y1 - 5); T(xs(v), Y1 + 15, f'{v:g}')
        for v in yticks:
            L(X0, ys(v), X0 + 5, ys(v)); T(X0 - 6, ys(v) + 4, f'{v:g}', 12, 'end')
        T((X0 + X1) / 2, Y1 + 32, xlab)
        o.append(f'<text x="{X0 - 38}" y="{(Y0 + Y1) / 2}" font-size="12" text-anchor="middle" '
                 f'transform="rotate(-90 {X0 - 38} {(Y0 + Y1) / 2})">{ylab}</text>')
        return xs, ys, Y0, Y1

    def curve(points, c, d):
        o.append('<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in points) + f'" fill="none" stroke="{c}" stroke-width="1.8"'
                 + (f' stroke-dasharray="{d}"' if d else '') + '/>')
    xs, ys, Y0, Y1 = panel(56, 306, '(a) Strip rate across the wafer', 'distance from the centre (mm)', 'nm/min',
                           (0, 50, 100, 150), (0, 400, 800, 1200), 0, 150, 1250)
    for c, col, d in styles:
        curve([(xs(x), ys(v)) for x, v in c['profile']], col, d)
    xs, ys, Y0, Y1 = panel(376, 626, '(b) Time to clear 1 µm', 'process temperature (°C)', 'min', (10, 20, 30, 40, 50, 60),
                           (0, 1, 2, 3, 4), 10, 60, 4.4)
    limit = np.interp(2.0, [p['supersaturation'] for p in instant['curve']], [p['T_C'] for p in instant['curve']])
    o.append(f'<rect x="{xs(limit):.1f}" y="{Y0}" width="{xs(60) - xs(limit):.1f}" height="{Y1 - Y0}" fill="#eeeeee"/>')
    T(xs(60) - 5, Y1 - 24, 'over 2 times saturated:', 11, 'end', ' fill="#555555"')
    T(xs(60) - 5, Y1 - 10, 'bubbles likely', 11, 'end', ' fill="#555555"')
    for c, col, d in styles:
        curve([(xs(p['T_C']), ys(p['time_to_clear_min'])) for p in c['curve']], col, d)
        o.append(f'<circle cx="{xs(c["fastest_T_C"]):.1f}" cy="{ys(c["fastest_min"]):.1f}" r="4" fill="{col}"/>')
    y = 300
    for x, (c, col, d), label in ((56, styles[0], 'instant reaction, the default of the model'),
                                  (330, styles[1], 'slow reaction: an example, not a measurement')):
        L(x, y, x + 30, y, 1.8, col, d); T(x + 36, y + 4, label, 12, 'start')
    T(56, 320, 'dots: the shortest time of each', 12, 'start', ' fill="#555555"')
    o.append('</svg>')
    path.write_text('\n'.join(o) + '\n', encoding='utf-8')


def main():
    instant, slow = case(Resist()), case(slow_example())
    (here / 'reaction.json').write_text(json.dumps({'instant': instant, 'slow': slow}, ensure_ascii=False, indent=1))
    figure(instant, slow, here / 'reaction.svg')
    for k in instant:
        if k not in ('curve', 'profile', 'name'):
            print(f'{k:32s}', instant[k], '|', slow[k])


if __name__ == '__main__':
    main()
