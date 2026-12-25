# Ozone wafer cleaning

Can ozone dissolved in water strip photoresist fast enough to replace the sulfuric acid and
peroxide mix that fabs use today, and how much ozone, water and energy would that take?

I wanted numbers instead of opinions, so I built a model of the whole path: ozone leaves the
generator as gas, dissolves in water, decays in the supply line, spreads over a spinning wafer as
a thin film and diffuses through that film into the resist. Out of it come the strip rate across
the wafer, the uniformity, the time to clear, and where every bit of the ozone ends up.

Then I used the model for two designs: a test rig that could measure all of this, and a
closed-loop machine with a lid over the wafer, compared with an open tool on equal terms.

**Try it in the browser:** https://hashimishaque.com/ozone-wafer-cleaning/

![Strip rate across a 300 mm wafer, the fate of the dissolved ozone, and the settings](screenshot.png)

## Read this first

Nothing here has been built or measured by me. It is a theoretical model, put together from
published equations and data, and every source is listed at the bottom. The rig and the machine
are designs on paper.

Two things keep it honest:

- The **checks** compare the model with exact solutions and with the values it was built from.
- The **validation** compares it with published measurements that were *not* used to build it.

**The strip times are a best case, not a forecast.** On four published maps of 200 mm wafers the model
strips 1.3 to 6.4 times too fast on average (see "Does it agree with measurements?"). Comparing two
tools is safer than trusting the minutes, because both carry the same kind of error.

One number is fitted: how much resist a gram of ozone removes. That depends on the resist, so I
calibrated it against published strip rates, and you can calibrate it to your own. I used no
unpublished data and nothing from any company or research centre.

## What is in the repo

| Part | Where | In one line |
|---|---|---|
| The model | `dio3/` (Python), `model.js` (browser) | Same equations twice; the two agree to about 10⁻¹⁵ |
| The page | `index.html` | The model with sliders, all figures and tables, no server needed |
| Validation | `validation.py` | The model against published measurements |
| Test rig | `rig.py`, `cad/` | P&ID, CAD model, parts list and a test plan |
| Closed-loop machine | `machine.py`, `machine_pid.py`, `cad/` | Operating point, P&ID, process module, use per wafer |
| 3D simulation | [`simulation/`](simulation/) | The process module in 3D with the strip running live |
| Handbook | [`docs/handbook.md`](docs/handbook.md) | The long explanation: why, how, and every number worked out |

**Built with:** Python (NumPy, SciPy; Matplotlib and pytest are optional), plain JavaScript for
the browser model, [CadQuery](https://github.com/CadQuery/cadquery) for the CAD models and
drawings, and [three.js](https://threejs.org/) for the 3D simulation.

## The short version of the results

What is a lid over the wafer worth? To find out, an open tool and my closed-loop machine get the
same supply (300 g/Nm³ gas, water chilled to 10 °C, a short line), the same recovery of heat and
oxygen, and the same search over 1800 settings with the same limits. The open tool has room air
over the film; the machine has the off-gas of the contactor under a quartz lid. Each column is the
best point of its own search, for 1 µm of resist.

| Per wafer | Open tool, 300 mm | Machine, 300 mm | Open tool, 200 mm | Machine, 200 mm |
|---|---|---|---|---|
| Time to clear 1 µm of resist (min) | 2.46 | 2.28 | 1.47 | 1.47 |
| Water (L) | 5.7 | 5.3 | 3.7 | 3.7 |
| Ozone made (g) | 0.74 | 0.68 | 0.44 | 0.44 |
| Ozone made that removes resist | 11.5 % | 12.4 % | 8.5 % | 8.6 % |
| Oxygen bought (NL) | 0.98 | 0.91 | 0.59 | 0.59 |
| Electricity (kWh) | 0.113 | 0.116 | 0.084 | 0.084 |
| Exhaust air (m³) | 4.1 | 0.38 | 2.5 | 0.24 |
| Exhaust rate, set by hand (m³/h) | 100 | 10 | 100 | 10 |

- **The lid makes the strip about 8 % faster on a 300 mm wafer and gains nothing on 200 mm.**
  Without a lid, ozone escapes from the top of the film. The resist only feels that loss beyond
  about 100 mm from the centre, and a 200 mm wafer ends there.
- **The exhaust difference is an input, not a result.** I set 100 m³/h for an open chamber and
  10 m³/h for a closed one. The model does not calculate how much air a chamber needs.
- **Most of the gain needs no lid.** The test rig at its default settings takes 8.1 min, 12.9 L of
  water and 3.2 g of ozone, and only 2.6 % of that ozone removes resist. Better supply and
  settings bring any open tool to 2.46 min. Next to that rig the machine looks 3.5 times faster, but
  that compares a tuned design with an untuned one.
- **Ozone counts only while there is resist to react with.** A point that is clear takes no more, so
  the resist uses its own mass in ozone (85 mg on a 300 mm wafer) and not a gram more. In the
  machine a third of the ozone made never dissolves, a quarter escapes from the film and 30 % leaves
  with the drain.
- **I quote one strip time, 2.28 min for the machine.** It is the thickness divided by the strip rate
  at the slowest point, with resist still on the whole wafer. If the model follows the resist as it
  clears, the last of it goes after 1.86 min, because the edge gets the ozone that the clear middle
  no longer takes. I quote the longer time because I found no measurement of that speed-up, and a
  recipe that stops too early leaves resist at the edge. The choice also flatters the lid: at equal
  settings it gains 8 % in the quoted time and 4 % when the clearing is followed.
- **The 8 % is for a smooth film.** Real films have waves that stir them. If that doubled the
  effective diffusivity of ozone in the film, to take an example, the machine would need 22 % less
  time than the open tool on 300 mm and 3 % less on 200 mm. Stage 2 of the test plan would show how
  much a real film mixes.

These come from the model and the assumptions in `machine.py`. For scale: single-wafer SPM uses
about 0.45 L of H₂O₂ and 2.4 L of H₂SO₄ per wafer (ACM Research).

## The model

**Chemistry**
- Ozone solubility from Henry's law: 1.0 × 10⁻⁴ mol m⁻³ Pa⁻¹ at 25 °C with d ln H / d(1/T) = 2800 K
  (Burkholder et al. 2019, listed by Sander 2023).
- Self-decomposition: −d[O₃]/dt = k₁[O₃] + k₂[O₃]². The slow first-order decay in acid is from
  De Smedt et al. (2002), the hydroxide-driven decay near neutral pH from Ershov and Morozov
  (2009), both with their activation energies. That k₂ was checked at 7.7 and 11 mg/L; tool water
  has about 100 mg/L, ten times more, so there it is an extrapolation.
- The Staehelin-Hoigné-Bühler radical mechanism (rate constants compiled by Lesko 2004, two from
  Buxton et al. 1988). I added it to see why pH, carbonate and hydrogen peroxide change the life
  of ozone so much.
- The pH of ultrapure water holding CO₂, and the resistivity that goes with it.

**Supply and film**
- Generator gas and contactor (any fraction of equilibrium, any pressure), decay in the supply
  line, and supersaturation when the water is warmer at the nozzle than in the contactor.
- The film on the spinning wafer, h = (3νQ / 2πω²r²)^(1/3) (Emslie, Bonner and Peck 1958).
- Ozone transport across the film, marched outward from the nozzle in 48 stream tubes, with decay
  in the water, uptake at the resist and exchange with the gas above (fresh air, or a chamber
  filled with process gas). The ozone balance closes to rounding error.
- At the resist, transport and reaction in series: k_L(c_bulk − c_s) = k_s c_s. The default is an
  instant reaction; a slow one can be switched on (see "What if the resist reacts slowly?").
- A mass-transfer factor for megasonic agitation.
- A second ring of nozzles that adds fresh ozone water at a set radius (Python package only).

**What you get out**
- Strip-rate profile, mean, range and non-uniformity, and the time to clear the slowest point.
- Ozone used per wafer and the share that removes resist; ozone released into the chamber
  and its concentration in the exhaust, next to the OSHA and NIOSH limits for workplace air.
- The process window over temperature and spin speed, and the temperature at which the strip
  rate peaks when ozone is dissolved cold and heated on the way.

## Does it agree with measurements?

Partly, and the places where it does not are the interesting ones (`validation.py`; Figures 7
and 18 and the tables beside them on the page).

- **Solubility** holds up. Against nine measurements of Henry's constant since 1950 (Sander
  2023), the value I use is 0.91 times the median, and eight of the nine lie within 20 %.
- **Half-life at tool strength is open.** The rate law agrees with what tool makers quote at
  5 to 10 mg/L (MKS data sheet; ACM, US 12,334,367; Sumco, US 7,678,200). At 90 mg/L and pH 7 it
  gives under a minute, against about 15 min quoted. With CO₂ to pH 4.5 it gives 13 min. I do not
  know yet which is right, so it gets measured beside the coupons (step 1 of the
  [roadmap](ROADMAP.md)). On the wafer it hardly matters, in a tank it does (table below).
- **Strip rate:** the yield fitted to two of the three published sources predicts the third
  within a factor of 1.6.
- **Wafer maps** are where the model fails. It strips too fast on all four that I could read, and at
  every radius (Figure 18 on the page).
- **Heated wafer:** the NEC patent reports 2 and 3 times the rate. The model with the whole film
  at 60 and 80 °C gives 1.8 and 2.2 times.
- **Film:** direct simulation and experiments (Stafford et al. 2024) confirm the mean thickness.
  They also show waves at these settings. Waves speed the uptake at the resist and the loss to the
  gas alike, so a smooth film is not a safe lower bound for the strip rate.

Measured and modelled strip rate on 200 mm wafers, in nm/min, at five of the twenty radii:

| Map | Ozone | 10 mm | 30 mm | 50 mm | 70 mm | 95 mm | Model ÷ measured, mean |
|---|---|---|---|---|---|---|---|
| Pipe nozzle, open film (Abe 2013) | 140 mg/L | 186 / 652 | 99 / 479 | 63 / 423 | 50 / 389 | 42 / 359 | 6.4 |
| Glass disc over the wafer (Abe 2013) | 140 mg/L | 371 / 652 | 157 / 479 | 153 / 423 | 123 / 389 | 119 / 359 | 3.0 |
| Quartz disc (Tsukuba patent) | 104 mg/L | 518 / 659 | 393 / 484 | 303 / 426 | 252 / 391 | 170 / 358 | 1.5 |
| Stepped disc (Iso et al.) | 24.9 mg/L | 80 / 116 | 58 / 85 | 54 / 75 | 55 / 69 | 46 / 64 | 1.3 |

Three of the maps come with a caveat: a disc sat 0.5 to 3 mm above the middle of the wafer and held a
layer of water there, while my model has a thin open film. The first map has no such excuse. It is a
plain pipe over an open film, exactly what the model describes, and it is the worst of the four.
Missing settings (temperature everywhere, flow or spin for the last two) are assumed and listed in
`validation.py`; none of them closes the gap. On three of the four the ratio grows towards the edge, as
if ozone ran out on the way faster than the model says. I do not know why yet.

Ozone lost to decay while the water waits, by the rate law and with a quoted half-life:

| Where the water waits | Machine: 101 mg/L, pH 4.5, 30 °C | The same without CO₂, pH 7 | Test rig: 45 mg/L, pH 5.6, 25 °C | Half-life of 12 min, quoted by MKS for pH 7 and 30 °C |
|---|---|---|---|---|
| Half-life (min) | 6.9 | 0.43 | 7.5 | 12 |
| Film on the wafer, 0.09 s (machine) | 0.02 % | 0.3 % | 0.02 % | 0.01 % |
| Film on the wafer, 0.23 s (rig) | 0.06 % | 0.9 % | 0.05 % | 0.02 % |
| Supply line, 0.38 s (machine) | 0.09 % | 1.4 % | 0.08 % | 0.04 % |
| Supply line, 5.7 s (rig) | 1.3 % | 18 % | 1.2 % | 0.5 % |
| A tank, 60 s (an example) | 13 % | 70 % | 12 % | 5.6 % |

Going back to every source also caught mistakes of my own. The Dussault calibration point was
wrong (it is a negative resist, with megasonics), and two rate constants of the radical mechanism
were above the values of Buxton et al. (1988). With their values the half-life at pH 7 falls from
8.4 to 6.6 min. The page also lists 24 recent papers, theses and patents (2016 to 2026) and what
each one is used for.

## What if the resist reacts slowly?

The model lets ozone react the moment it reaches the resist. That fits the three published mean strip
rates at room temperature, but a reaction that takes time fits them just as well. At the resist two steps
follow each other, and both pass on the same ozone:

k_L (c_bulk − c_s) = k_s c_s, and Da = k_s / k_L

Here c_bulk is the ozone in the bulk of the film and c_s the ozone at the resist (mol/m³). k_L is how
fast ozone crosses the film and k_s how fast the resist takes it (both in m/s). Their ratio, the
Damköhler number Da, says who sets the pace: far above 1 the transport, far below 1 the reaction.

| The machine, 300 mm wafer | Instant reaction (default) | Slow reaction (example) |
|---|---|---|
| k_s at 25 °C, and its activation energy | no limit | 2 × 10⁻⁴ m/s, 48.5 kJ/mol |
| Da at mid-radius and at the edge | infinite | 1.4 and 0.85 |
| Time to clear 1 µm (min) | 2.28 | 2.17 |
| Non-uniformity | 59 % | 36 % |
| Best temperature, and within the bubble limit (°C) | 30 and 30 | 42.5 and 32.5 |
| Strip rate at 1600 over that at 500 rpm | × 1.59 | × 1.40 |
| What the lid gains at equal settings | 8 % | 6 % |
| Spinning coupon, strip rate at 2000 over 100 rpm | × 4.5 | × 3.0 |

**The slow column is an example, not a measurement.** I found no published k_s, so I took one about as
large as k_L. The activation energy is published: Lee, Park and Lim (2008) report 11.59 kcal/mol for
aqueous ozone and an i-line resist (I could only read the abstract). Both columns strip at the same
rate at the settings of Abe et al. (2003).

The time hardly changes, but the way to shorten it does: thin the film if the reaction is instant,
warm the water if it is slow. A coupon spinning in ozone water can tell which one is true, long
before any machine, so that is the first test in the [roadmap](ROADMAP.md). `reaction.py` makes the
table and Figure 17 on the page.

## The test rig

A bench that measures every number the model uses or predicts. It comes after the coupon test, and its
strip runs use 200 mm wafers ([roadmap](ROADMAP.md), steps 1 and 3).

- Piping and instruments, with parts, materials and safety interlocks.
- Sizing for the current settings: ozone made, dissolved and sent to the destruct unit; ozone in
  the exhaust and in the drain, with and without resist; UV absorbance at the nozzle; the
  resistivity that goes with the pH; the decay time; when to stop a partial strip.
- A test plan in four stages. The strip tests are a two-level design of 16 runs plus 4 centre
  points, with the model's prediction written next to each run.
- The mechanical design: an aluminium-profile frame, 1600 × 800 × 2000 mm, in three bays (gas,
  water, process). It is a parametric CAD model with STEP files, an isometric view, a general
  arrangement, a cut-away of the spin module and Section A-A, with a parts list of 27 items.
- For each part, why it is built this way and not the obvious other way.

![Piping and instruments of the test rig](rig.svg)

![The test rig from the front left, from the CAD model](cad/rig_iso.svg)

## The closed-loop machine

Four loops, each closing one loss of the open rig. Only the first one needs the lid; the other
three fit on an open tool as well, so the comparison above gives heat and oxygen recovery to both:

1. **Ozone.** The off-gas of the contactor is fed under a quartz cover 3 mm above the wafer, so
   the film sits under ozone-rich gas instead of room air.
2. **Oxygen.** The oxygen behind the destruct unit is dried and returned to the generator.
3. **Heat.** The warm drain heats the ozone water on its way to the nozzle.
4. **Water.** The drain goes back to the ultrapure-water plant after ozone removal and a TOC
   check.

On top of that the water is chilled to 10 °C before the contactor, CO₂ brings it to pH 4.5, and
the line to the nozzle is kept short.

I did not pick the operating point by hand. The model searches 1800 settings under limits for
bubbles, film thickness and cover gas, and lands on 30 °C, 1600 rpm, 2 L/min and generator gas
of 300 g/Nm³ at 1 NL/min. The same search puts the open tool at 25 °C, with the same spin, flow and
gas.

The page has the rest: a CAD model of the process module with a STEP file, a cut-away, Section
B-B with a detail of the rim, a parts list, the risks and how the rig would test them, the prior
art, and what I think is new.

![Piping and instruments of the closed-loop machine](machine_pid.svg)

![Section B-B through the process module of the machine, with detail C of the rim](cad/module_section.svg)

## 3D simulation of the process module

Drawings only go so far, so I also built the cell where the wafer is stripped as a 3D model that
runs in the browser. It plays one wafer cycle from loading to unloading, shows the film and the
gas in the gap, and computes the strip live, stepped in time. It is not a flow simulation (CFD);
the details, and how to run it, are in [`simulation/README.md`](simulation/README.md). It follows
the clearing, so its strip ends sooner than the time quoted above.

![The process module with the front cut away, and the live readouts](simulation/overview.png)

```bash
# open simulation/index.html in a browser, or
python3 -m http.server 8000      # then http://localhost:8000/simulation/
node simulation/test.js          # checks of the simulation core
```

## Running the Python package

You need Python 3.9 or newer with NumPy and SciPy. Matplotlib is only for the example, pytest
only for the tests.

```
python3 -m dio3                                         # the default room-temperature process
python3 -m dio3 --t 70 --rpm 1200 --flow 0.5 --ambient "process gas"
python3 -m dio3 --reaction slow                         # the slow reaction, an example
python3 -m dio3 --help
python3 -m pytest -q                                    # 59 checks
python3 examples/process_window.py                      # process_window.png
```

```python
from dio3 import Process, simulate

r = simulate(Process(T=298.15, rpm=500, flow_lpm=1.5))
print(r['strip_mean'] * 6e10, 'nm/min')     # m/s to nm/min
print(r['budget'])                          # where the dissolved ozone goes at the start, mol/s

from dio3.strip import strip                # the same wafer, followed until it is clear
s = strip(Process(T=298.15, rpm=500, flow_lpm=1.5))
print(s['time_to_clear'] / 60, s['time_followed'] / 60, 'min')      # the quoted time, and the followed one

# a second ring of nozzles at 50 mm with 1 L/min of the same ozone water
r = simulate(Process(T=303.15, rpm=1600, flow_lpm=2.0, ring_radius=0.05, ring_flow_lpm=1.0))

from dio3.carbonate import resistivity_co2, co2_pressure_for_ph
print(resistivity_co2(4.9), 'MOhm cm')      # resistivity meter reading for pH 4.9 set with CO2
print(co2_pressure_for_ph(4.9), 'Pa')       # CO2 partial pressure that gives that pH
```

To rebuild the page and its figures:

```
python3 make_data.py          # checks.json, mechanism.json
python3 rig.py                # rig.svg (Figure 8)
python3 machine_pid.py        # machine_pid.svg (Figure 13)
python3 machine.py            # machine.json, machine_space.svg (Figure 14); takes 2 to 3 min
python3 validation.py         # after machine.py: validation.json, validation.svg (Figure 7), wafer_maps.svg (Figure 18)
python3 reaction.py           # after machine.py: reaction.json, reaction.svg (Figure 17)
python3 build.py              # index.html
```

The CAD models are written in CadQuery (`pip install cadquery`), so the rig and the module are
code, not hand-drawn files. The STEP files they write open in FreeCAD and other CAD programs.

```
python3 cad/rig_cad.py        # cad/rig.step, cad/spin_module.step; Figures 9 to 11
python3 cad/drawings.py       # Figure 12, Section A-A through the spin module of the rig
python3 cad/module_cad.py     # cad/module.step; Figure 15
python3 cad/module_section.py # Figure 16, Section B-B through the process module of the machine
```

## Checks

`python3 -m pytest -q` runs these. The page shows the same table with live numbers.

| Check | Expected | This model |
|---|---|---|
| Ozone water from 9 wt % ozone gas at 1 atm and 25 °C (mg/L) | 10 to 30 typical (Abe et al. 2003) | 30.1 |
| Ozone solubility at 5 °C divided by that at 25 °C | 1.85 (NEC patent US 6,559,064) | 1.96 |
| pH of ultrapure water in contact with air | about 5.6 (De Smedt et al. 2002) | 5.60 |
| Resistivity of ultrapure water at 25 °C (MΩ cm) | 18.19 (Light et al. 2005) | 18.23 |
| Ozone half-life at pH 2.5, room temperature, 10 mg/L (h) | 3 to 4 (De Smedt et al. 2002) | 3.1 |
| Half-life at pH 7, 20 °C: rate law and radical mechanism (min) | 11.6 (rate law) | 7.4 (mechanism, air-level carbonate) |
| Film thickness at 75 mm, 1.5 L/min, 500 rpm, 25 °C (µm) | 88.5 (Lepehin and Riabchuk) | 88.4 |
| Well-mixed film with first-order decay: ozone left at the edge | 0.995337 (exact) | 0.995335 |
| Mean ozone flux to the resist, normal grid against 4 times finer grid | same | −0.1 % |
| Ozone balance on the wafer | 0 | 5 × 10⁻¹⁶ |
| Strip rate at 100, 500 and 1000 rpm (nm/min) | rises with spin speed | 51, 102, 133 |
| Strip rate at 10, 25 and 60 °C with the same 30 ppm (nm/min) | rises with temperature | 76, 102, 159 |
| Strip rate at 60 ppm divided by that at 30 ppm | about 2 (linear in ozone) | 2.000 |

The tests also check that the ozone used over a strip is the resist removed divided by the yield,
that a second ring of nozzles conserves ozone, that a bare wafer takes no ozone, that the film obeys
the two steps at the resist, and that the open tool and the machine go through the same search. The
constant of the Levich equation is checked by solving the flow over a spinning disc, and the decay
losses by integrating the rate law step by step. Water density and
viscosity are checked against the CRC Handbook, the ozone diffusivity against the Stokes-Einstein
relation, and the browser version against the Python package
(`python3 -m tests.golden && node crosscheck.js`; they agree to about 10⁻¹⁵).

## Calibration

The strip rate is the ozone flux into the resist multiplied by the resist volume removed per mole
of ozone. Three published room-temperature results give that yield once the settings they do not
report are assumed (`dio3/calibration.py`):

| Source | Published | Implied g of ozone per g of resist |
|---|---|---|
| Abe et al. (2003) | about 100 nm/min with 10 to 30 ppm | 0.76 |
| NEC patent US 6,559,064 | about 300 nm/min with 100 ppm on a rotating wafer | 1.05 to 1.62 |
| Dussault, Fittkau and Gottschalk (2014) | 279 nm/min for a negative resist at 80 ppm, 20 °C, 110 rpm and 1.4 L/min with megasonics, the water fed through a radial manifold; the megasonic gain of over 65 % taken out of it was measured on a positive resist | 0.83 |

I use 1.0 g/g as the default. If you have your own strip rates, `calibration.fit_yield()` and
the Resist box on the page fit the yield to them.

## Files

| File | Contents |
|---|---|
| `dio3/` | The Python package: `properties.py` (water and ozone), `decomposition.py` (rate law), `mechanism.py` (radical chain), `carbonate.py` (pH and resistivity with CO₂), `supply.py`, `film.py` (film flow and transport), `resist.py` (yield, transport and reaction in series), `process.py`, `strip.py` (the strip over time and its ozone balance), `calibration.py`, and the command line in `__main__.py` |
| `tests/` | The checks (`test_model.py`, `test_machine.py`, `test_strip.py`, `test_reaction.py`, `test_wafer_maps.py`, `test_decay.py`, `test_roadmap.py`) and the cases for the browser cross-check (`golden.py`, `golden.json`, `golden_functions.json`) |
| `examples/process_window.py` | The process window with Matplotlib |
| `model.js` | The browser version of the model |
| `template.html` | The page around it: text, figures and form |
| `make_data.py` | Writes `checks.json` and `mechanism.json`, which the page shows |
| `validation.py` | The validation against published measurements: writes `validation.json` (the inputs table and the wafer maps), `validation.svg` (Figure 7) and `wafer_maps.svg` (Figure 18) |
| `rig.py`, `rig.svg` | Draws Figure 8, the piping and instruments of the test rig |
| `machine.py` | The closed-loop machine and the open tool: one search for both, the use per wafer on 300 and 200 mm, the steps and the options; writes `machine.json` and `machine_space.svg` (Figure 14) |
| `reaction.py` | The machine with an instant and with a slow reaction at the resist: writes `reaction.json` and `reaction.svg` (Figure 17) |
| `machine_pid.py`, `machine_pid.svg` | Draws Figure 13, the piping and instruments of the machine |
| `cad/` | The CAD model (CadQuery): `rig_cad.py` (the test rig; `rig.step`, `spin_module.step`, Figures 9 to 11), `drawings.py` (Figure 12), `module_cad.py` (the process module of the machine; `module.step`, Figure 15), `module_section.py` (Figure 16), and the drawings as SVG |
| `build.py` | Puts the page together: `python3 build.py` writes `index.html` |
| `simulation/` | The 3D simulation of the process module: the page (`index.html`), its sources, its checks and how to run it (`README.md`) |
| `ROADMAP.md` | The order of the work: steps, pass marks and stop rules |
| `docs/handbook.md` | The handbook: why, how, the governing equations and how each number is calculated |
| `crosscheck.js` | Compares `model.js` with the Python package |
| `screenshot.png`, `social.png` | Screenshot for this README, and the preview image shown when the page is shared |

## Limitations

What the model does not do, so nobody has to find out the hard way:

- It strips too fast on every published wafer map I could read, 1.3 to 6.4 times on average and most of
  all near the edge.
- The film is a steady, smooth, laminar film; inertia near the centre and waves are left out, and
  the zone under the nozzle (r < 10 mm) is not modelled.
- Water and wafer are at one temperature; a heated wafer under cooler water is not modelled.
- The nozzle is fixed at the centre; swinging nozzles, sprays and immersion are not modelled.
- The decay law covers pH 2 to 8 and about 10 to 70 °C; organic acids from the resist, which can
  scavenge radicals, are ignored. It was checked at 7.7 and 11 mg/L. At the 80 to 100 mg/L used in
  tools it is an extrapolation and gives much shorter half-lives at pH 7 than tool makers quote
  (Figure 7b).
- One calibrated yield describes the resist; implanted or hard-baked resists strip differently.
- The reaction at the resist is taken as instant. A slower one fits the published rates as well and
  would move the best temperature; I found no published rate constant for it.
- The contactor efficiency is set by hand; bubble formation in supersaturated water is flagged
  but not modelled. UV-assisted ozone and peroxide chemistry is not included.
- The closed-loop machine is a design. Its numbers come from the model and from the assumptions
  listed with it; nothing of it has been built or tested. The exhaust rates are set by hand, not
  calculated. The second ring of nozzles is in the Python package only.

The order of the work, with a pass mark for each step and rules for when to stop, is in
[`ROADMAP.md`](ROADMAP.md): coupons first, then the branch they point to, and only then a rig.

## References

- Abe, H., Iwamoto, H., Toshima, T., Iino, T. and Gale, G. W. (2003). Novel photoresist stripping using ozone/vaporized water mixture. IEEE Trans. Semicond. Manuf. 16, 401-408.
- Abe, Y. (University of Tsukuba) (2013). Development of an ozone-water cleaning system with a disc-shaped nozzle (in Japanese). SAT Technology Showcase 2013, poster P-75. [science-academy.jp](https://www.science-academy.jp/showcase/12/pdf/P-075_showcase2013.pdf)
- Abe, Y. (University of Tsukuba) (2014). Development of a semiconductor cleaning system with high-concentration ozone water (in Japanese). SAT Technology Showcase 2014, poster P-76. [science-academy.jp](https://www.science-academy.jp/showcase/13/pdf/P-076_showcase2014.pdf)
- Aoune, A. and Ramshaw, C. (1999). Process intensification: heat and mass transfer characteristics of liquid films on rotating discs. Int. J. Heat Mass Transfer 42, 2543-2556.
- Applied Materials. US Patent 11,114,350 B2 (priority 2019, granted 2021): photomask resist removed by a plasma of water vapour, then of O₃ or O₂.
- Bader, H. and Hoigné, J. (1981). Determination of ozone in water by the indigo method. Water Res. 15, 449-456.
- Bang, B., Youn, J. and Kwon, K. (Semes). Dissolved ozone removal unit, apparatus for treating substrate, method of removing dissolved ozone, and method of cleaning substrate. US Patent 10,453,672 B2 (priority 2015, granted 2019).
- Bergman, E. J. and Hess, M. P. Apparatus and method for processing the surface of a workpiece with ozone. US Patent 6,267,125 B1 (priority 1997).
- Bhatelia, T. J., Utikar, R. P., Pareek, V. K. and Tade, M. O. (2009). Characterizing liquid film thickness in spinning disc reactors. 7th Int. Conf. on CFD in the Minerals and Process Industries, Melbourne. Cites Lepehin and Riabchuk (1975) and Espig and Hoyle (1965).
- Bühler, R. E., Staehelin, J. and Hoigné, J. (1984). Ozone decomposition in water studied by pulse radiolysis. 1. HO₂/O₂⁻ and HO₃/O₃⁻ as intermediates. J. Phys. Chem. 88, 2560-2564.
- Burkholder, J. B. et al. (2019). Chemical kinetics and photochemical data for use in atmospheric studies, Evaluation No. 19. JPL Publication 19-5.
- Burns, J. R. and Jachuck, R. J. J. (2005). Determination of liquid-solid mass transfer coefficients for a spinning disc reactor using a limiting current technique. Int. J. Heat Mass Transfer 48, 2540-2547.
- Buxton, G. V., Greenstock, C. L., Helman, W. P. and Ross, A. B. (1988). Critical review of rate constants for reactions of hydrated electrons, hydrogen atoms and hydroxyl radicals in aqueous solution. J. Phys. Chem. Ref. Data 17, 513-886.
- Chen, F., Lei, H., Zhang, X., Wang, W. et al. (ACM Research and Shanghai Huali Microelectronics). High performance eco-friendly SPM cleaning technology using an integrated bench single wafer cleaning system (2019 or later). [acmr.com](https://www.acmr.com/wp-content/uploads/260_High-Performance-Eco-Friendly-SPM-Cleaning-Technology-using-Integrated-Bench-Single-Wafer-Cleaning-System-20.10.04.pdf)
- Chen, J.-W. (2002). The study of photoresist removal mechanism by ozone. MSc thesis, National Chiao Tung University (in Chinese).
- De Smedt, F., De Gendt, S., Claes, M., Heyns, M. M., Vankerckhoven, H. and Vinckier, C. (2002). The increasing importance of the use of ozone in the microelectronics industry. Ozone Sci. Eng. 24, 379-390.
- Dussault, D., Fittkau, J. and Gottschalk, C. (2014). Megasonic enhanced photoresist strip with DiO₃. Solid State Phenomena 219, 187-190.
- Dussault, D., Weinhart, M., Zenger, T. and Eichinger, I. (2018). Megasonic enhanced photo resist removal using unique solvent free phase-fluids on an advanced single wafer resist processing system. AiMES 2018, Cancún.
- Emslie, A. G., Bonner, F. T. and Peck, L. G. (1958). Flow of a viscous liquid on a rotating disk. J. Appl. Phys. 29, 858-862.
- Ershov, B. G. and Morozov, P. A. (2009). The kinetics of ozone decomposition in water, the influence of pH and temperature. Russ. J. Phys. Chem. A 83, 1295-1299.
- European Union. Regulation (EU) 2024/1849 amending Regulation (EU) 2017/852 on mercury; Fraunhofer IOSB-AST, Mercury ban 2027 (information sheet on mercury UV lamps).
- Gottschalk, C. and Schweckendiek, J. (2004). Using dissolved ozone in semiconductor cleaning applications. MICRO, March 2004.
- Gurol, M. D. and Singer, P. C. (1982). Kinetics of ozone decomposition: a dynamic approach. Environ. Sci. Technol. 16, 377-383.
- Haynes, W. M. (ed.) (2016). CRC Handbook of Chemistry and Physics, 97th ed. CRC Press.
- Heit, G. and Braun, A. M. (1997). VUV-photolysis of aqueous systems: spatial differentiation between volumes of primary and secondary reactions. Water Sci. Technol. 35, 25-30.
- ISA (2009). ANSI/ISA-5.1-2009, Instrumentation symbols and identification. International Society of Automation.
- Iso, Kato, Iwasawa, Ando, Ike and Abe (fiscal 2013). Study on cleaning with ozone and ultraviolet light (in Japanese). Ibaraki Prefecture Industrial Technology Center, research report no. 42. [itic.pref.ibaraki.jp](https://www.itic.pref.ibaraki.jp/publication/doc/research/h25/vol42_05.pdf)
- Johnson, P. N. and Davis, R. A. (1996). Diffusivity of ozone in water. J. Chem. Eng. Data 41, 1485-1487.
- Kawaguchi, M. N., Zhu, J., Fischer, C., Man, X., Bandarapu, B. and Kon, S. (2017). Thermally activated gas-phase chemical reactions in a single-wafer wet clean process. 232nd ECS Meeting, National Harbor.
- Kell, G. S. (1975). Density, thermal expansivity, and compressibility of liquid water from 0 to 150 °C. J. Chem. Eng. Data 20, 97-105.
- Kestin, J., Sokolov, M. and Wakeham, W. A. (1978). Viscosity of liquid water in the range −8 °C to 150 °C. J. Phys. Chem. Ref. Data 7, 941-948.
- Kobayashi, M. and Abe, Y. (2013). Study on the flow structure between rotating disks for semiconductor photoresist stripping using high concentrated ozone water. Trans. Jpn. Soc. Mech. Eng. B 79, 1915-1926 (in Japanese). (Used from the abstract.)
- Lee, J., Park, K. and Lim, S. (2008). Improvement of photoresist removal efficiency in ozonated water cleaning system. J. Ind. Eng. Chem. 14, 100-104. (Used from the abstract.)
- Lesko, T. M. (2004). Chemical effects of acoustic cavitation. PhD thesis, California Institute of Technology, chapter 5, table 1.
- Levanov, A. V., Isaikina, O. Ya., Tyutyunnik, A. N., Antipenko, E. E. and Lunin, V. V. (2016). Molar absorption coefficient of ozone in aqueous solutions. J. Anal. Chem. 71, 549-553.
- Levich, V. G. (1962). Physicochemical Hydrodynamics. Prentice-Hall.
- Light, T. S., Licht, S., Bevilacqua, A. C. and Morash, K. R. (2005). The fundamental conductivity and resistivity of water. Electrochem. Solid-State Lett. 8, E16-E19.
- Linde. OZORA oxygen recovery unit, white paper.
- Liou, H.-T. Ozone on-line injection, reuse, and destruction system. US Patent 7,501,055 B2 (priority 2004).
- Liu, Y., Zhou, L., Zhang, L. and Hu, J. (2026). Ozone micro-nanobubbles: properties, effects, and applications. Water 18, 1189.
- Lo, J.-Y., Chen, Y.-H., Chuang, J.-P., Chiu, C.-J., Weng, P.-C. and Chen, K.-H. (WIN Semiconductors) (2021). A novel environment-protecting technique for photoresist strip, metal lift-off, and etching byproduct removal. CS MANTECH 2021.
- McCoy, O. (2022). Five things we learned about the UPW-energy relationship at UPM 2022. UltraFacility.
- Meeuwse, M., van der Schaaf, J. and Schouten, J. C. (2010). Liquid-solid mass transfer in a rotor-stator spinning disc reactor. ISCRE 21, Philadelphia.
- MKS Instruments (2022). Ozone Conversion, data sheet, rev. 10/22.
- Molina, L. T. and Molina, M. J. (1986). Absolute absorption cross sections of ozone in the 185- to 350-nm wavelength range. J. Geophys. Res. 91, 14501-14508.
- Morioka, T. (SCREEN Holdings). Substrate processing apparatus and gap washing method. US Patent 10,141,206 B2 (priority 2016, granted 2018).
- NIOSH Pocket Guide to Chemical Hazards: Ozone. [cdc.gov/niosh/npg/npgd0476.html](https://www.cdc.gov/niosh/npg/npgd0476.html)
- Oxidation Technologies. Ozone production from corona discharge. [oxidationtech.com](https://www.oxidationtech.com/blog/?p=5428)
- Proc. SPIE 6283, 62830B (2006). Sulfate-free photomask cleaning technology.
- Quickenden, T. I. and Irvin, J. A. (1980). The ultraviolet absorption spectrum of liquid water. J. Chem. Phys. 72, 4416-4428.
- Sander, R. (2023). Compilation of Henry's law constants (version 5.0.0) for water as solvent. Atmos. Chem. Phys. 23, 10901-12440.
- SCREEN Holdings. Resist removing method and resist removing apparatus. US Patent 11,342,162 B2 (priority 2017, granted 2022).
- SCREEN Holdings. US Patent 11,958,087 B2 (priority 2021, granted 2024); Suzuki, K. and Inaba, M. US Patent 12,397,326 B2 (priority 2021, granted 2025): substrate treatment with sulfuric acid and ozone gas.
- Seiwert, J. H., Brammer, U. A., Blacha, M. and Schnaiter, G. J. (MKS Instruments). Pressure-less ozonated DI-water (DIO₃) recirculation reclaim system. US Patent 9,597,613 B2 (priority 2012, granted 2017).
- SEMI S2. Environmental, health, and safety guideline for semiconductor manufacturing equipment. SEMI.
- Shimizu, Y. (NEC). Method and apparatus for removing photoresist on semiconductor wafer. US Patent 6,559,064 B1 (priority 1999).
- Shirai, Y., Sakai, T. and Jizaimaru, T. (Tohoku University and Nomura Micro Science). Method for producing ozone water. US Patent 11,295,947 B2 (granted 2022); Method of producing heated ozone water, heated ozone water, and semiconductor wafer-cleaning liquid. US Patent 11,817,309 B2 (granted 2023; priority of both 2018).
- Solid State Phenomena 346, 296-301 (2023). Reduction of process chemicals and energy use in single-wafer process applications.
- Staehelin, J. and Hoigné, J. (1982). Decomposition of ozone in water: rate of initiation by hydroxide ions and hydrogen peroxide. Environ. Sci. Technol. 16, 676-681.
- Stafford, Uzo, Piccoli, Petit and Matar (2024). Thin film flow over a spinning disc: experiments and direct numerical simulations. arXiv:2412.12730.
- Stumm, W. and Morgan, J. J. (1996). Aquatic Chemistry, 3rd ed. Wiley.
- Sumco, Echo Giken and Chlorine Engineers. US Patent 7,678,200 (priority 2002): ozone water for cleaning; half-life of ozone in pure water 10 to 30 min.
- SUSS MicroTec Photomask Equipment (Dattilo, Dietze and Singh). US Patent 11,358,172 B2 (priority 2015; published as US 2017/0087585 A1, granted 2022): substrate treatment with an aqueous medium exposed to UV light.
- Takahashi, M., Ishikawa, H., Asano, T. and Horibe, H. (2012). Effect of microbubbles on ozonized water for photoresist removal. J. Phys. Chem. C 116, 12578-12583.
- University of Tsukuba (Abe, Y., Fujimori, K. and Ike, M.). Photoresist removal device. Japanese Patent JP 5006111 B2 (filed 2007, granted 2012). [patents.google.com](https://patents.google.com/patent/JP5006111B2/en)
- Viallon, J., Lee, S., Moussay, P., Tworek, K., Petersen, M. and Wielgosz, R. I. (2015). Accurate measurements of ozone absorption cross-sections in the Hartley band. Atmos. Meas. Tech. 8, 1245-1257.
- Yamamoto, M., Taki, T., Sunada, T., Shikama, T., Nagaoka, S., Umemoto, H. and Horibe, H. (2018). Removal of polymers for KrF and ArF photoresist using hydrogen radicals containing a small amount of oxidizing radicals. J. Photopolym. Sci. Technol. 31, 419-424.
- Zhang, X., Wang, W., Chen, F. et al. (ACM Research (Shanghai)). Method and apparatus for removing particles or photoresist on substrates. US Patent 12,334,367 B2 (priority 2020, granted 2025).
- Zhao, K. (2020). Dynamics of thin liquid films over a spinning disk. PhD thesis, Imperial College London.
- Zhou, F., Zhang, X., Liu, C. and Yang, S. (2020). Stripping process development using SAPS megasonic technology. ICEPT 2020.

## License

The code is MIT licensed, see `LICENSE`. The literature values belong to the sources above, so
please cite those if you use them.

Questions, corrections and measured data are very welcome: open an issue.
