# Genset Enclosure: Layout and Openings

Matches the [3D model](https://claude.ai/artifact/Lmi3vuCMfAyCZ9tM7RBiBo). Sizes in mm. Nothing here has been built. "Class" means a type to match; check the maker's drawing before cutting a hole for it.

## What it is
- One gasketed steel box over the generator, lid up, hinged on the engine side. Outside about 555 wide with heatsink and fans, 406 deep, 254 tall.
- **Two outside connections only:** one 5-pin CAN plug and one 2-pole 96 V plug, both on the rear (away from the engine).
- Engine and generator wires leave through six glands on the engine side, or come up through the lead duct. They stay on the machine.
- The box stands on four rubber mounts on a welded cradle. The cradle stands on the end plates' shoulders and is strapped to them.
- Modelled weight 31.5 kg without wiring; allow 35 to 40 kg. Two people to lift.

Parts and fasteners: [BOM, Section 9](./Generator_Converter_BOM.md#9-enclosure-mounts-and-engine-brackets).

## Inside: positions
X is across the shaft (heatsink at -X), Y is along it (engine at -Y). 0,0 is the middle of the box.

| Zone | Parts | X | Y |
|---|---|---|---|
| Panel, left front | 2 film capacitors 57.5 x 35 x 50; 2 electrolytics 35 dia x 53 | -210..-112 | -159..-71 |
| Panel, left | Transformer T1, 110 x 164 x 69, lying flat | -187..-77 | -68..96 |
| Panel, front | Resonant inductor 60 x 80 x 46; capacitor bank 160 x 30 | -105..-45; -40..120 | -160..-80; -162..-132 |
| Panel, centre | Lead opening; 9-way terminal strip with star point; current transformer | -38..38; 50..74; -73..-41 | -116..-70; -125..-35; -65..-45 |
| Panel, middle | 8 output capacitors 25 dia x 45, 1 film capacitor | -61..52 | -25..83 |
| Panel, right middle | Main contactor Q_ISOL (EV200) | 75..137 | 10..90 |
| Panel, rear | 100 A Class-T fuse and holder | 20..140 | 100..150 |
| Panel, right: DIN rail 280 long | From the engine side: 3-pole AC fuses, rectifier DC fuse, 24 V supply fuse, speed relay (45 wide), safety relay (22.5), ignition relay (16), servo supply, terminals | 145..235 | -139..142 |
| Shelf, 180 above the floor | Signal board 176 x 160 with control card, gate drives toward the heatsink | -215..72 | -125..65 |
| Heatsink's inner face | 4 switch modules, output diode module, bridge rectifier 94 x 35 x 30 | -254..-224 | -134..119 |
| Engine-side wall | 2 Mean Well RSD-150D-24, 189 x 77 x 36 each | -200..200 | -201..-165 |
| Right wall | 80 mm stirring fan; lid switch in the stop loop | 227..252 | -91..40 |

Shelf: 287 x 190 x 2 aluminium 6061, laser-cut, on 4 M5 hex spacers 165 long, 8 M5 x 10 screws.

## Openings in the box
| Opening | Size | Side | Centre |
|---|---|---|---|
| Coil leads | 72 x 42 | Floor | 0, -93 |
| Duct screws | 4 off 5.5 | Floor | +-44, -121 and -65 |
| Rubber mounts | 4 off 9 | Floor | +-125, -136 and +123 |
| Glands | 6 off 20.5 | Floor | X -100, -60, -20, 20, 60, 100; Y -186 |
| Earth strap | 6.5 | Floor | 75, -161.4 |
| Drain | 12.5 | Floor | -232, -184 |
| Heatsink | 276 x 212 | Left | Y 0, height 126 |
| Heatsink screws | 12 off 5.5 | Left | See the model's drawing |
| Isolator | 24 | Rear | X -170, height 128 |
| Stop, reset | 22.5 each | Rear | X -40 and 20, height 212 |
| CAN plug | 16.5 | Rear | X 60, height 140 |
| 96 V plug | 46 x 30, cut to the real plug | Rear | X 150, height 140 |
| Second stop | 22.5 | Right | Y 110, height 205 |
| Heat shield | 4 off 5.5 | Engine side | X +-220, heights 30 and 222 |

## Not drawn
Wires, copper bars, lugs, rubber edging, heatsink gasket, thermal compound, each module's own mounting screws, fan-plate screws, and holes in the panel for the parts' own screws.

## Checked, and not checked
- No parts overlap; box to engine stand-in 133. The real engine's tank and muffler are not modelled, so measure that gap.
- Cradle: estimated pass, 2.4 times against a target of 2, for a 40 kg box shaken at 5 g, with welds and vibration cutting its strength to a third. Mounts, bolts, straps, box floor and end plates were not tested.
- Cooling is a hand estimate only: about 200 W in the heatsink, 50 to 60 W inside the box, box air about 20 to 25 C above outside. Measure it on the bench.
- Resonance of the box on its mounts was not checked.

## Before buying or cutting

- **Real engine:** measure the gap to the box with the tank and muffler fitted. Make a card template for the servo bracket.
- **Petrol:** the box contains parts that can spark and sits close to the fuel tank. Have someone qualified review this and the shutdown wiring.
- **Third stop button:** both stops on the box are near the line of the spinning rotor. Put another in the CAN cable's permit wires, at least 2 m away.
- **Starting:** the box's 24 V comes from the 96 V bus, so the genset cannot start on a dead bus.
- **End plates:** use the new drawing. Plates cut to the old one do not fit the cradle.
