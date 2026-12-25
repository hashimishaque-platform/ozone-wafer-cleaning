"""Checks of the comparison with published wafer maps (validation.py, Figure 18).
Run with: python3 -m pytest -q"""
import json
from pathlib import Path

import pytest

import validation as V

ROOT = Path(V.__file__).parent
STORED = {m['key']: m for m in json.loads((ROOT / 'validation.json').read_text(encoding='utf-8'))['wafer_maps']}
MAPS = {m['key']: m for m in V.MAPS}


def area_mean(values, start=10):
    use = [(r, v) for r, v in zip(V.MAP_RADII, values) if r >= start and v is not None]
    return sum(r * v for r, v in use) / sum(r for r, _ in use)


def test_every_map_names_its_source_and_what_is_assumed():
    assert set(MAPS) == set(STORED) == {'pipe', 'glass', 'quartz', 'stepped'}
    for m in V.MAPS:
        assert m['source'] and m['url'].startswith('https://') and 'temperature' in m['not_stated']
        values = m.get('left_nm') or m['rate_nm_min']
        assert len(values) == len(V.MAP_RADII) == 20
        assert all(v is None or 0 < v < V.MAP_START_NM for v in values)
    assert 'flow' in MAPS['quartz']['not_stated'] and 'spin and flow' in MAPS['stepped']['not_stated']


def test_values_read_agree_with_what_the_poster_says():
    # the poster states that the disc about doubles the cleaning, and that less resist goes further from the inlet
    disc, pipe = V.measured_rate(MAPS['glass']), V.measured_rate(MAPS['pipe'])
    assert area_mean(disc) / area_mean(pipe) == pytest.approx(2.1, abs=0.1)
    for rate in (disc, pipe):
        at = dict(zip(V.MAP_RADII, rate))
        assert at[0] > at[10] > at[20] > at[50] > at[85]


@pytest.mark.parametrize('key', MAPS)
def test_stored_comparison_follows_from_the_values_and_the_model(key):
    m, stored = MAPS[key], STORED[key]
    measured, model = V.measured_rate(m), V.modelled_rate(m)
    for i, row in enumerate(stored['rows']):
        assert row['r_mm'] == V.MAP_RADII[i] and row['measured'] == pytest.approx(measured[i])
        if row['r_mm'] < 10:
            assert row['model'] is None                                          # under the nozzle the model says nothing
        else:
            assert row['model'] == pytest.approx(model[i], rel=1e-9)
            assert row['ratio'] == (None if measured[i] is None else pytest.approx(model[i] / measured[i], rel=1e-9))
            assert row['ratio'] is None or row['ratio'] > 1                      # too fast at every radius
    assert stored['ratio_mean'] == pytest.approx({'pipe': 6.4, 'glass': 3.0, 'quartz': 1.5, 'stepped': 1.3}[key], abs=0.05)
    # neither a cooler water nor a slow reaction nor a thicker start brings the mean down to 1.1
    assert min(stored['ratio_mean_if'].values()) > 1.1
