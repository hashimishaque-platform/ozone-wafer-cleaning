# Roadmap

Find out what limits the strip before anything is built. That sets the order: desk work, then small
coupons, then the branch they point to, and only then a spin rig for 200 mm wafers. Every step has a
pass mark, set before the work starts, so that a bad result cannot be explained until it looks good.
Three steps also say when to stop.

So far all of it is desk work. No coupon has been stripped, and neither the rig nor the machine has
been built.

| Step | What to do | Pass before going on |
|---|---|---|
| 0. Desk work | Fair comparison, a slow reaction beside the instant one, all gases in the bubble limit, corrected numbers | The new headline can be explained in one minute |
| 1. Coupons and decay | 27 coupons per resist, and the decay of ozone in the same water | The surface rate is known within about 20 %, and so is the order of the decay |
| 2. The branch | What the coupons point to: the water, both, or the reaction | The chosen lever changes the rate by more than the scatter |
| 3. Spin rig, 200 mm | The film on a bare wafer, then the ozone balance, then a designed set of strip runs | The mean rate within 20 % without fitting anything new, and the profile from 40 mm outward |
| P. Particles, separate | Map the sound, set the gas, measure removal and damage | There is a pressure range that cleans and breaks no lines |
| 4. Full sequence | Strip, rinse, sound and dry on patterned wafers, against a real reference process | Each step removes something that the others leave behind |
| 5. Industrialise | Control, wear parts, qualification, statistical process control | A partner wants it |

The particle track runs beside steps 1 to 3 and joins at step 4.

**The closed lid** has no place before step 3. It gives no speed at 200 mm. If it is tested for exhaust
and safety, that happens on the finished rig, with an ozone sensor in the gap.

## 0. Desk work

- [x] Fair comparison (25 December 2026). An open tool gets the supply, the recovery units and the
      search of the closed-loop machine, on 300 and 200 mm wafers. The lid makes the strip about 8 %
      faster on 300 mm and no faster on 200 mm. The difference in exhaust is the rate that was put
      in, 100 or 10 m³/h, and not a result.
- [x] Ozone balance (25 December 2026). Ozone counts only while there is resist left to react with, so
      the ozone used is the resist removed divided by the yield: 12.4 % of the ozone made for the
      machine, 2.6 % for the rig. One strip time is quoted, 2.28 min: the full layer at the slowest
      point. With the clearing followed the last resist goes after 1.86 min, and the lid is then worth
      4 % at equal settings instead of 8 %.
- [x] Speed of the reaction (25 December 2026). Transport and reaction in series at the resist,
      k_L(c_bulk − c_s) = k_s c_s, with the Damköhler number k_s / k_L. A slow case stands beside the
      instant one; its k_s is an example, and only its activation energy is published (Lee, Park and
      Lim 2008, read in the abstract). The time to clear hardly changes, 2.28 against 2.17 min, but
      the best temperature moves from 30 to about 43 °C and spin and lid help less.
- [x] Wafer maps (25 December 2026). Four published maps of 200 mm wafers, model against measured at each
      radius (Figure 18). The model is too fast on all of them, by 1.3, 1.5, 3.0 and 6.4 times on
      average. Three were made with a disc that holds water over the wafer; the fourth has the open film
      of the model and is the worst.
- [x] Decay (25 December 2026). k₂ is kept as published. Its authors checked it at 7.7 and 11 mg/L and
      fitted runs of 14 to 38 mg/L; tool water has about 100 mg/L, ten times the checked level. A table
      gives the losses: under 1 % on the wafer whichever half-life is right, 6 to 70 % in a tank that
      holds the water for a minute.
- [x] Order of the work (25 December 2026). This file, with a test that holds its coupon table to the model.
- [ ] All gases in the bubble limit. The limit of twice the saturation counts ozone only. The water also
      carries oxygen and CO₂ from the generator gas, and bubbles form from the sum.
- [ ] The gap to the wafer maps. Which loss would the model need to meet all four maps at once: more
      ozone leaving the film, a faster decay beside the resist, a film that breaks up, or a higher
      ozone demand? Desk work can rule some of them out.

**Pass:** the headline can be explained in one minute. It reads now: with the same supply and the same
search, an open tool strips almost as fast as the closed machine. The lid gains 8 % on a 300 mm wafer
and nothing on 200 mm. The minutes are a best case, because on published wafer maps the model is 1.3 to
6.4 times too fast.

## 1. Coupons and decay

A small piece of silicon with resist turns in a bath of ozone water. Speed changes how fast ozone
arrives, by the Levich equation; temperature changes mostly how fast it reacts; the ozone level checks
that twice the ozone gives twice the rate.

- [ ] 27 coupons for each resist: 100, 500 and 2000 rpm, 10, 25 and 50 mg/L, 15, 25 and 40 °C. Stop each
      run after about 200 nm and measure the thickness before and after.
- [ ] The middle point once more with ozone microbubbles, at the same measured ozone level.
- [ ] Decay in the same water: a gas-tight cell without gas space, 5, 10, 20, 50 and 90 mg/L, pH 4.5,
      5.6 and 7, 15, 25 and 40 °C, two waters, with and without a radical catcher, two cell sizes and
      two wall materials. One data set is kept back to test the fitted law.

What the model predicts at 25 mg/L and 25 °C, in nm/min (`reaction.py`):

| | 100 rpm | 500 rpm | 2000 rpm | 2000 over 100 rpm, at 15, 25 and 40 °C |
|---|---|---|---|---|
| Instant reaction | 39 | 88 | 176 | 4.5, 4.5, 4.5 |
| Slow reaction (an example) | 46 | 89 | 141 | 2.6, 3.0, 3.6 |

At 500 rpm the two look the same. Only the speeds on both sides tell them apart.

**Pass:** the surface rate k_s is known within about 20 %, and the order of the decay is known.

**Stop:** if the reaction is slow on every resist, even at 40 °C, plain ozone water is not competitive for
bulk strip. Then only light, or thin residue instead of a full layer, is worth more work.

## 2. The branch the coupons point to

One number chooses: the strip rate at 2000 rpm over that at 100 rpm, at 25 °C.

- **Above 4: the water sets the pace.** Work on the nozzle, the flow and microbubbles. Light waits.
- **Between 2 and 4: both count.** Warmer water first, because it costs the least. Then light, as a
  factor of its own.
- **Below 2: the reaction sets the pace.** Light and heat, still on coupons. Bubbles and sound wait.

**Pass:** the chosen lever changes the rate by more than the scatter of repeated coupons.

## 3. Spin rig for 200 mm wafers

The rig and its test plan are on the page and in the handbook. The order on it:

- [ ] The film on a bare wafer: its thickness, the ozone that escapes and the ozone in the drain.
- [ ] The ozone balance with resist, against `dio3/strip.py`.
- [ ] One map with a plain pipe nozzle at 140 mg/L, 300 rpm and 1 L/min, the published test on which the
      model is 6.4 times too fast.
- [ ] The designed set of strip runs, with the yield and k_s from the coupons and nothing fitted anew.

**Pass:** the mean strip rate within 20 % without fitting anything new, and the profile from 40 mm outward.

**Stop:** if the model misses the mean rate by more than 20 % without new fitting, repair the model before
adding a module.

## P. Particle track, separate

Ozone water does not lift particles, so this needs other wafers and other instruments than the strip.

- [ ] Map the sound field over the wafer, then set the dissolved gas, then measure particle removal and
      damage to fine lines at the same points.

**Pass:** there is a pressure range that cleans and does not break lines.

## 4. Full sequence

- [ ] Strip, rinse, sound and dry on patterned wafers, against a real reference process.

**Pass:** each step removes something that the others leave behind.

**Stop:** if a step cannot show its own benefit, it is not combined with the others.

## 5. Industrialise

- [ ] Control, wear parts, qualification and statistical process control, with an equipment maker and not
      alone.

**Pass:** a partner wants it.

## Later: additions to the model

These wait until the coupons show which of them matter.

- [x] A 3D model of the process module in the browser, with the strip stepped in time
      (`simulation/`).
- [ ] Calibration from several measured points: the yield together with a surface rate constant
      and its activation energy.
- [ ] Uncertainty bands from the spread of the literature values (Henry's law, decay, diffusivity).
- [ ] The film near the centre, where inertia matters, from published asymptotic solutions, and a
      correction for waves.
- [ ] Degassing of supersaturated water at the nozzle, instead of only a warning.
- [ ] A heated wafer under cooler water: temperature across the film and its effect on decay,
      diffusion and solubility.
- [ ] A nozzle that swings across the wafer, so the strip rate becomes a time average, and the
      uniformity it gives.
- [ ] Radical scavengers in the decay law (acetic acid, and the organic acids the resist turns
      into), where rate constants are published.
- [ ] Temperature-dependent rate constants in the radical mechanism, where they are published.
- [ ] UV-assisted chemistry (UV/O₃ and UV/H₂O₂), with photon flux and absorption in the film,
      for the mercury-free UV option of the machine (222 nm lamps or UVC LEDs).
- [ ] Megasonic mass transfer from a bubble dynamics model instead of a fixed factor.
- [ ] The second ring of nozzles and the cover gas of the closed-loop machine in the browser
      version, so the machine can be tried on the page like the rig.
- [ ] A rotor-stator variant of the machine: a cover that spins a few millimetres above the wafer,
      from the transfer data of rotor-stator spinning-disc reactors (Meeuwse et al. 2010).
- [ ] Cost per wafer from the use per wafer: ultrapure water, oxygen, electricity and exhaust at
      local prices, next to single-wafer SPM.
- [ ] Immersion tanks and sprays.
- [ ] The square shape of a photomask.

## Not verified from a primary source

Left out of the model, or marked where it is used:

- k_s, the rate constant of the reaction at the resist. No published value was found; the one in the slow
  case is an example.
- The activation energy of Lee, Park and Lim (2008) comes from the abstract. Under which conditions it was
  measured is not known here.
- The strip-rate maps of Kobayashi and Abe (2013, doi 10.1299/kikaib.79.1900) and of Arai et al. (2016,
  doi 10.3811/jjmf.30.288) are left out, because the papers could not be opened to read their figures. The
  maps used instead come from the same group.
- The ozone levels behind k₂ (Ershov and Morozov 2009) were taken from an extract of the text, not from the
  printed paper.
- A patent of MKS on the half-life of ozone water with and without CO₂ (US 7,067,017) could not be opened;
  nothing is quoted from it.
