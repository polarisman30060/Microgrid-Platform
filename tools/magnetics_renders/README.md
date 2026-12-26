# Winding pictures

Makes the `_assembled`, `_exploded` and `_section` pictures in each module's `Magnetics/` folder.

`specs.py` holds the numbers, copied from each module's `windings.json`. If a winding changes, change both.

1. Put `three.module.js` (three.js 0.170) in this folder.
2. `python3 specs.py`
3. `node shoot.js` (needs Playwright). Pictures go to `out/<module>/`.
