"""Checks of ROADMAP.md: the steps in their order with pass marks and stop rules, and the numbers it quotes.
Run with: python3 -m pytest -q"""
import json
import re
from pathlib import Path

import pytest

import reaction
from dio3.calibration import slow_example
from dio3.resist import Resist

ROOT = Path(reaction.__file__).parent
TEXT = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
STEPS = ['0. Desk work', '1. Coupons and decay', '2. The branch the coupons point to', '3. Spin rig for 200 mm wafers',
         'P. Particle track, separate', '4. Full sequence', '5. Industrialise']
SECTIONS = dict(re.findall(r'^## (.+?)\n(.*?)(?=^## |\Z)', TEXT, re.M | re.S))


def test_steps_in_order_with_pass_marks():
    assert [title for title in SECTIONS if title in STEPS] == STEPS
    table = [row.split('|')[1].strip()[:2] for row in TEXT.splitlines() if re.match(r'\| [0-9P]\. ', row)]
    assert table == [s[:2] for s in STEPS]
    for step in STEPS:
        assert SECTIONS[step].count('**Pass:**') == 1, step


def test_stop_rules():
    stops = {step: re.search(r'\*\*Stop:\*\*(.*?)\n\n', SECTIONS[step], re.S) for step in STEPS}
    assert [step[:1] for step in STEPS if stops[step]] == ['1', '3', '4']
    text = lambda step: ' '.join(stops[step].group(1).split())
    assert 'slow on every resist, even at 40 °C' in text(STEPS[1])
    assert 'more than 20 % without new fitting' in text(STEPS[3])
    assert 'cannot show its own benefit' in text(STEPS[5])


def test_nothing_is_claimed_to_be_built():
    assert 'neither the rig nor the machine has\nbeen built' in TEXT
    for step in STEPS[1:]:
        assert '[x]' not in SECTIONS[step]                                  # only desk work is done


def test_coupon_table_follows_from_the_model():
    rows = {m[0]: m[1:] for m in re.findall(r'^\| (Instant|Slow) reaction.*?\| (\d+) \| (\d+) \| (\d+) \| ([\d., ]+) \|$', SECTIONS[STEPS[1]], re.M)}
    for name, resist in (('Instant', Resist()), ('Slow', slow_example())):
        *rates, ratios = rows[name]
        assert [int(x) for x in rates] == [round(reaction.coupon_rate(resist, rpm)) for rpm in (100, 500, 2000)]
        assert [float(x) for x in ratios.split(',')] == [round(reaction.coupon_ratio(resist, T=t + 273.15), 1) for t in (15, 25, 40)]
    # the thresholds of step 2: an instant reaction lies above 4, and a rate constant ten times below the example under 2
    assert reaction.coupon_ratio(Resist()) > 4 > reaction.coupon_ratio(slow_example()) > 2
    assert reaction.coupon_ratio(Resist(k_wall_ref=2e-5, Ea_wall=48.5e3, T_ref=298.15)) < 2


def test_numbers_of_the_desk_work():
    machine = json.loads((ROOT / 'machine.json').read_text(encoding='utf-8'))
    maps = json.loads((ROOT / 'validation.json').read_text(encoding='utf-8'))['wafer_maps']
    desk = ' '.join(SECTIONS[STEPS[0]].split())
    m = machine['machine']
    assert f"quoted, {m['footprint']['time_to_clear_min']:.2f} min" in desk
    assert f"goes after {m['time_followed_min']:.2f} min" in desk
    assert f"{100 * m['footprint']['ozone_used_fraction']:.1f} % of the ozone made" in desk
    ratios = sorted(x['ratio_mean'] for x in maps)
    assert 'by {:.1f}, {:.1f}, {:.1f} and {:.1f} times'.format(*ratios) in desk
    assert f'{ratios[0]:.1f} to {ratios[-1]:.1f} times too fast' in desk
