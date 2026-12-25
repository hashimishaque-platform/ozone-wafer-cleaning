# Roadmap

Each step adds one piece, with its sources and a check, and keeps the browser page and the Python
package in step.

## Review of December 2026

A technical review of the model and of what this repository claims. One step at a time, each with
its own test.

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
      of the model and is the worst. Not checked yet: the maps of Kobayashi and Abe (2013, J-STAGE
      kikaib.79.1900) and Arai et al. (2016, jjmf.30.288), because the papers could not be opened to read
      their figures.
- [x] Decay (25 December 2026). k₂ is kept as published. Its authors checked it at 7.7 and 11 mg/L and
      fitted runs of 14 to 38 mg/L; tool water has about 100 mg/L, ten times the checked level. A table
      gives the losses: under 1 % on the wafer whichever half-life is right, 0.1 to 18 % in the line, 6 to
      70 % in a tank that holds the water for a minute.
- [ ] Order of the work. This list in the order desk work, coupons, the branch they point to, a
      200 mm rig, particles, the full sequence, industrialisation, with pass marks and stop rules.

## Extensions

- [ ] The decay at 50 to 150 mg/L. The rate law gives much shorter half-lives there than tool
      makers quote (Figure 7b); stage 1 of the test plan measures them, and k₂ is refitted if
      needed.
- [x] A 3D model of the process module in the browser, with the strip stepped in time
      (`simulation/`).
- [ ] The second ring of nozzles and the cover gas of the closed-loop machine in the browser
      version, so the machine can be tried on the page like the rig.
- [ ] A rotor-stator variant of the machine: a cover that spins a few millimetres above the wafer,
      from the transfer data of rotor-stator spinning-disc reactors (Meeuwse et al. 2010).
- [ ] Cost per wafer from the use per wafer: ultrapure water, oxygen, electricity and exhaust at
      local prices, next to single-wafer SPM.
- [ ] A nozzle that swings across the wafer, so the strip rate becomes a time average, and the
      uniformity it gives.
- [ ] A heated wafer under cooler water: temperature across the film and its effect on decay,
      diffusion and solubility.
- [ ] The film near the centre, where inertia matters, from published asymptotic solutions, and a
      correction for waves.
- [ ] Degassing of supersaturated water at the nozzle, instead of only a warning.
- [ ] Radical scavengers in the decay law (acetic acid, and the organic acids the resist turns
      into), where rate constants are published.
- [ ] Uncertainty bands from the spread of the literature values (Henry's law, decay, diffusivity).
- [ ] Calibration from several measured points: the yield together with a surface rate constant
      and its activation energy.
- [ ] Megasonic mass transfer from a bubble dynamics model instead of a fixed factor.
- [ ] Immersion tanks and sprays.
- [ ] UV-assisted chemistry (UV/O₃ and UV/H₂O₂), with photon flux and absorption in the film,
      for the mercury-free UV option of the machine (222 nm lamps or UVC LEDs).
- [ ] The square shape of a photomask.
- [ ] Temperature-dependent rate constants in the radical mechanism, where they are published.
