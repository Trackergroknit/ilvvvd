# Telescope Maintenance — Collimation & Optical Performance

> Methodology: **Collimation and optical-performance evaluation**.
> Sources: Suiter *Star Testing Astronomical Telescopes* (2001); Harrington *Star Ware* (2011); Kitchin *Telescopes and Techniques* (2013).

## Why collimation matters

A mis-collimated reflector or catadioptric throws away the very resolution and contrast that aperture buys. Even a small misalignment can turn a diffraction-limited optic into a soft, astigmatic image — and **collimation errors are far more common than seeing-limited performance**. Refractors are generally collimated for life, but reflectors and SCTs need checking after every transport and after thermal changes.

## Thermal equilibrium first

Before judging optics, let the telescope reach ambient temperature. A warm mirror/lens creates tube currents and a "seeing layer" inside the instrument that mimics poor seeing:
- Allow **30–60 minutes** for a small scope, longer for large mirrors.
- Use a cooling fan on large Newtonians; note the inside-to-outside temperature delta in the log.
- Re-collimate **after** thermal equalization, since temperature shifts can shift alignment.

## Collimation procedure (Newtonian)

1. **Center the secondary** under the focuser (use a Cheshire/sight-tube). The secondary's outline should appear centered and circular in the focuser.
2. **Aim the secondary at the primary** — adjust until you see the primary mirror's edge evenly reflected all around.
3. **Align the primary** with the three collimation screws: adjust until the reflection of the Cheshire crosshair / center dot is centered. Aim for the primary center-mark reflection sitting exactly behind the focuser center.
4. **Verify with a star test** at high power on a Polaris-region star (little drift).

## Star test (the definitive optical check)

Focus a bright star at high power (≈ 50× per inch of aperture) and examine the intra- and extra-focal diffraction patterns:
- **Good collimation & optics:** symmetric, concentric diffraction rings on both sides of focus.
- **Coma / mis-collimation:** the out-of-focus disk is asymmetric (a "flare"); the brighter lobe points opposite the collimation error.
- **Spherical aberration:** rings differ in brightness inside vs. outside focus.
- **Astigmatism:** the disk is elliptical and the axis rotates 90° through focus.
- **Pinched optics:** triangular/3-lobed patterns (often overtightened mirror clips).

Always test both inside and outside focus; a perfectly corrected optic looks identical on both sides.

## Maintenance routine

| Cadence | Task |
|---------|------|
| Every session (after cooldown) | Check collimation; quick star test |
| Monthly | Inspect and clean eyepieces only if needed (dust specks rarely matter); check focuser smoothness |
| Seasonally | Clean the primary only when contamination clearly affects contrast (rarely); re-collimate after transport; check mount lubrication |
| Yearly | Inspect mirror coatings for tarnish/aluminizing degradation; recoat when reflectivity visibly drops |

### Cleaning optics (only when necessary)
- Use the **least aggressive** method that works: blower bulb → lens brush → distilled water + lens tissue (for refractor objectives / eyepieces).
- For coated mirrors: distilled water with a drop of mild detergent, lay the tissue on the wet surface and drag it off — **never rub**.
- Document any cleaning in the maintenance log; aggressive cleaning shortens coating life.

## Tools

- `scripts/magnification_calc.py` — supplies the test magnification (≈50×/inch) and the resolving limits to interpret star-test results.
- `scripts/seeing_estimator.py` — separate genuine atmospheric seeing from instrument-induced aberration: if the star test improves dramatically when seeing is I–II, the optics are fine; persistent asymmetry at any seeing indicates an instrument issue.

## Output contract

When the user asks about collimation or optical performance, give: a step sequence, the expected diffraction-pattern signs for each defect, a maintenance cadence, and a note to defer star-test judgments until thermal equilibrium and good seeing. Always caution against over-cleaning.


## Sources applied

See `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. The collimation procedure and star-test defect signatures are from [#19 Suiter 2001] (star testing) and [#20 Texereau 1962] (Newtonian collimation). Resolving limits used to set the test magnification come from [#21 Kitchin 2013] / [#23 Dawes 1867]. The method to separate instrument error from seeing is grounded in [#5 Fried 1966] / [#7 Sarazin & Roddier 1990].


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
