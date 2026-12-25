# 5 kW Axial-Flux Generator: Bill of Materials

Status: Rev 0.1 draft (2026-12-24). Taken from the 3D model. Nothing has been built, and a qualified person has not yet reviewed the rotor or guards.

Covers the generator, engine, base, cooling and casting tools. The converter, its enclosure, shutdown and engine controls are in the [converter BOM](../generator_converter/Generator_Converter_BOM.md).

- **Prices** are US web prices seen on 2026-12-24, one each. Check them before ordering. Blank = not checked.
- **Drawing** = cut to shape from the 3D model's files. **Choose** = a type to match, not a checked part number.

## 1. Rotors (two)

| Part | Specification | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Magnets | NdFeB block, 2 × 1 × 1/2 in, **N42H**, magnetised through the 1/2 in thickness, nickel plated | 32 | ~21 | Price is for an unstated grade; N42H was not found in stock. Do not use plain N42 (80 °C). Buy 2 spares |
| Back plate | Mild steel, 6.35 mm, Ø288 mm | 2 | | Drawing. Laser-cut, flat within 0.2 mm |
| Magnet retaining ring | **7075-T6**, 12.7 mm, Ø288 mm | 2 | | Drawing. Waterjet. Do not swap for 6061 or fibreglass |
| Inner plate | G10, 12.7 mm, Ø102 mm | 2 | | Drawing |
| Magnet cover | G10, 1.6 mm, Ø288 mm | 2 | | Drawing |
| Magnet holder | ABS or ASA print, 12.5 mm thick | 2 | | Print |
| Flange shaft collar | McMaster-Carr `9684T4`, 1 in bore, 1/4 in keyway | 2 | | |
| Ring bolts | M4 × 30 flat-head, A2, with locking nut | 32 | | |
| Collar screws | 1/4 in × 1-1/8 in flat-head | 6 | | Match the collar's thread |
| Structural epoxy | Toughened, for G10 and nickel, above 100 °C | 1 | | |

## 2. Shaft, bearings and coupling

| Part | Specification | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Shaft | 1045 ground, 1 in, full-length 1/4 in keyway, 12 in | 1 | 37.79 | Zoro Select `ZSHK-1000-12000-104SU`. Saw to 224.7 mm; keep the offcut |
| Bearings | `UCF205-16`, 1 in bore, 4-bolt flange | 2 | 19–94 | Prefer a known maker (Timken, NTN) |
| Rotor spacer | G10 discs, Ø62 mm: one 12.7 mm, one 0.8 mm | 1 set | | Drawing |
| Stop washers | Shaft shims, 1 in bore, 34 mm outside, about 7.5 mm stack | 2 sets | | Select at assembly |
| Keys | 1/4 in square, 25 mm long, 1045 | 3 | | |
| Coupling half, generator | L095, 1 in bore, 1/4 in keyway | 1 | 16.49 | TB Wood's `L0951` |
| Coupling half, engine | L095, 3/4 in bore, 3/16 in keyway | 1 | | TB Wood's `L09534` |
| Coupling spider | L095, urethane, open centre, at least 30 N·m | 1 | | Confirm the rating |

## 3. Stator

| Part | Specification | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Litz wire | 0.8 mm² copper, 1.3 mm overall, strands 0.2 mm or finer | 200 m | | 12 coils, 18 turns, four wires side by side |
| Stator rim | G10, 9.5 mm | 1 | | Drawing |
| Casting epoxy | Rated at least 130 °C after post-cure | 1.5 kg | | With hardener |
| Glass cloth | About 100 g/m² | 1 m² | | |
| Coil sensors | PT1000, insulated, tested to 2.5 kV, 150 °C or more | 3 | | One per phase. **Cast in** |
| Coil heat switches | Motor-winding thermostat, normally closed, 100 °C, insulated, up to 5 mm thick | 3 | ~24 | **Cast in**, one per phase. Klixon type; confirm at least 600 V insulation |
| Lead cable | 4 mm², 600 V, 105 °C | 6 m | | Six coil leads |
| Sleeving | Silicone or glass, 155 °C | 1 lot | | Every joint and lead |

## 4. Frame and guards

| Part | Specification | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| End plates | 6061-T6, 9.5 mm | 2 | | Drawing. Order cut and tapped |
| Containment rim | Steel pipe, 14 in schedule 10S, 101.6 mm long | 1 | | Never thinner, never plastic. Meant to help contain a loose magnet |
| Threaded rods | M8 × 144 mm, 4 nuts and washers each | 6 | | |
| Extra M8 nuts | For locking the stator | 12 | | |
| Coupling guard, fixed half | Steel sheet, 1.5 mm | 2 | | Drawing |
| Coupling guard, sliding half | Steel sheet, 1.5 mm | 2 | | Drawing |
| Shaft end cover | 6061-T6 | 1 | | Drawing |

## 5. Base and engine

| Part | Specification | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Engine | Predator 212 cc, 6.5 HP, 3/4 in shaft, Harbor Freight `69727` | 1 | ~150 | About 2 kW only. 5 kW needs about 13 HP and different mounts |
| Base rails | Strut channel, 1-5/8 × 1-5/8 in, 559 mm | 2 | | |
| Foot angles | 6061-T6 angle, 38 × 38 × 6.35 mm, 300 mm | 2 | | Drill |
| Engine risers | Square tube, 2-1/2 × 2-1/2 × 1/8 in, 280 mm | 2 | | |
| Engine spacer bars | 6061-T6 bar, 1 × 1-1/2 in, 200 mm | 2 | | Small engine only |
| Shim packs | 6061-T6, about 5.5 mm | 4 | | Set at alignment |
| Rubber mounts | Captive type, M10 stud, at least 25 kg each | 4 | | |
| Floor anchors | M8, concrete | 8 | | |

## 6. Cooling

| Part | Specification | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Blower | 3 in in-line, 24 V DC, ignition-protected | 1 | 46–66 | Rule `140-24V` is a candidate. Must give at least 25 L/s (53 CFM) at 250 Pa: confirm from its curve |
| Inlet ducts, air guides | ABS or ASA prints | 2 + 2 | | |
| Manifold | ABS or ASA print | 1 | | |
| Duct brackets | 6061-T6 sheet | 2 | | Drawing |
| Filament | ABS or ASA | ~2 kg | | Plus about 2 kg for tooling |

## 7. Screws and bolts

Steel bolts class 8.8; button screws ISO 7380 A2.

| Size | Qty | Where |
| :--- | ---: | :--- |
| M10 × 40 bolt, locking nut | 4 | Front bearing |
| M10 × 40 bolt, 30 mm coupling nut | 4 | Rear bearing |
| M10 × 14 button screw | 4 | Shaft cover |
| M10 × 25 bolt, lock washer, channel nut | 8 | Feet and risers to rails |
| M8 × 55 bolt, locking nut | 4 | Engine |
| M8 × 30 bolt, locking nut | 8 | Feet to end plates |
| M6 × 16 bolt, locking nut | 4 | Guard halves |
| M6 × 10 button screw | 4 | Guard to end plate |
| M5 × 14 button screw | 8 | Ducts |
| M5 × 11 button screw | 4 | Duct brackets |
| M5 × 9 button screw | 12 | Containment rim |
| M5 × 8 button screw | 2 | Fuel valve |
| M4 × 12 button screw | 8 | Air guides |
| M4 washers | 1 bag | Balancing |
| Threadlocker, medium | 1 | |

## 8. Casting and assembly tools

| Part | Qty | Notes |
| :--- | ---: | :--- |
| Melamine board, 400 × 400 × 18 mm | 2 | Mould top and bottom |
| Let-down plate, 6061-T6, 9.5 mm, Ø120 mm | 1 | Add to the end plate order |
| M6 threaded rod, 200 mm, with nuts | 3 | Lowers the second rotor |
| Mould wax, putty, nitrile gloves | 1 lot | |

## 9. Site

| Part | Qty | Notes |
| :--- | ---: | :--- |
| Rain canopy, metal roof, open on all sides | 1 | At least 600 mm above the fuel tank |
| Fire extinguisher rated for petrol | 1 | |

## Order of buying

1. **Test coil first:** litz wire, epoxy, one coil's materials. The design assumes 2.3 V AC at 300 rpm.
2. **Then the rest of the generator,** once the coil measures right.
3. **Before pouring the stator,** have all six cast-in sensors and switches in hand. They cannot be added later.

## Still to settle

- A supplier for N42H magnets at this size.
- Measured prices for the laser-cut and waterjet parts: ask one service to quote them together.
- A larger engine, if 5 kW is wanted.
