#!/usr/bin/env python3
"""Winding sizes and fit checks for the Boost and Generator hand-wound parts.

Writes windings.json for both modules. Run: python3 make_windings.py
Calculated only. Rope sizes are estimates (26 AWG taken as 0.452 mm over enamel,
twisted ropes 61 % full), so wind a short trial first.
"""
import json, math, pathlib

HERE = pathlib.Path(__file__).resolve().parent
MU0 = 4e-7 * math.pi
STRAND, FILL, CU = 0.452, 0.61, 0.1288      # mm, -, mm2 of copper per strand

def rope(n, bundles=1):
    """Outside diameter of a twisted rope: one bundle, or three laid together."""
    d = math.sqrt(n * STRAND**2 / FILL)
    return d if bundles == 1 else 2.155 * d

def check(name, need, have):
    return {"check": name, "needed_mm": round(need, 2), "available_mm": round(have, 2),
            "spare_mm": round(have - need, 2), "ok": need <= have}

def stepped(turns, turn_w, face=35.0):
    """Width of one layer, including the sideways step made on the lead face."""
    return turns * turn_w * math.sqrt(1 + (turn_w / face)**2)

def loss_r(strands, turns, mean_turn, hot=1.31):
    return 0.01724 * hot * turns * mean_turn / 1000 / (strands * CU) * 1000   # mohm, 100 C

# U93/76/30 on a home-made bobbin -------------------------------------------------
CORE_U = {"part": "TDK B67345B0001X087", "shape": "U93/76/30 pair, N87", "Ae_mm2": 840,
          "leg": [28, 30], "window_width_nominal": 37, "window_width_min": 34.6,
          "window_depth_per_half": 48, "half_height": 76}
BOB = {"made_from": "3 mm G10", "inside": [29.0, 31.2], "outside": [35.0, 37.2], "height": 94.0,
       "flange": [66, 68], "flange_thickness": 1.6, "margin_each_end": 8.0,
       "lead_notches": "one slot 20 wide in the left and right edge of each flange, from the rim to the tube"}
ZONE = BOB["height"] - 2 * BOB["flange_thickness"] - 2 * BOB["margin_each_end"]    # 74.8
BARRIER = 0.5 + 3 * 0.07
OUTER = 2 * 0.07 + 0.5

def transformer(ref, name, pri, sec, shim, target, tol, leak, leads, cuts):
    """pri/sec: (turns, strands per rope, bundles, ropes laid side by side)"""
    dp, ds = rope(*pri[1:3]), rope(*sec[1:3])
    wp, ws = pri[3] * dp + (0.2 if pri[3] > 1 else 0), 2 * ds
    build = dp + BARRIER + ds + OUTER
    perim = 2 * sum(BOB["outside"])
    mp, ms = perim + math.pi * dp, perim + 2 * math.pi * (dp + BARRIER + ds / 2)
    np, ns = pri[1] * (3 if pri[2] == 3 else 1) * pri[3], sec[1] * (3 if sec[2] == 3 else 1)
    L = MU0 * pri[0]**2 * CORE_U["Ae_mm2"] * 1e-6 / (2 * shim * 1e-3) * 1e6
    f = [check("largest leg width in the tube", 28.5, 29.0),
         check("largest leg depth in the tube", 30.6, 31.2),
         check("bobbin in the shortest window, with shims", 94.0, 2 * 47.1 + shim),
         check("primary across the bobbin", stepped(pri[0], wp), ZONE),
         check("secondary across the bobbin", stepped(sec[0], ws), ZONE),
         check("winding build-up under the flange edge", build, (66 - 35) / 2),
         check("flange edge to the other core leg", (66 - 28) / 2, 34.6)]
    return {"ref": ref, "name": name, "core": CORE_U,
        "gap": {"shim_per_joint_mm": shim, "joints": 2}, "bobbin": BOB, "winding_zone_mm": round(ZONE, 1),
        "primary": {"turns": pri[0], "strands": np, "ropes_side_by_side": pri[3],
                    "make_up": cuts["pri_make"], "rope_od_mm": round(dp, 2), "turn_width_mm": round(wp, 2),
                    "width_used_mm": round(pri[0] * wp, 1), "copper_mm2": round(np * CU, 2),
                    "cut_m": cuts["pri"], "mean_turn_mm": round(mp), "mohm_100C": round(loss_r(np, pri[0], mp), 2),
                    "lead_face": "left"},
        "secondary": {"turns_each_half": sec[0], "strands_each": ns, "make_up": cuts["sec_make"],
                    "rope_od_mm": round(ds, 2), "width_used_mm": round(sec[0] * ws, 1),
                    "copper_mm2_each": round(ns * CU, 2), "cut_m_each": cuts["sec"], "mean_turn_mm": round(ms),
                    "mohm_100C_each": round(loss_r(ns, sec[0], ms), 2), "lead_face": "right"},
        "barrier": "one turn 0.5 mm Nomex 410 (15 mm overlap), then three full layers of 2 mil Kapton, flange to flange",
        "outer_wrap": "two layers of Kapton, one of Nomex",
        "build_out_mm": round(build, 2), "leads": leads,
        "targets": {"magnetising_uH": target, "tolerance_pct": tol, "calculated_uH": round(L, 1), "leakage_uH": leak},
        "clamp": "two 6 mm G10 plates 120 x 110, four M6 stainless rods 190 long, all outside the core",
        "fit_checks": f}

CORE_E = {"part": "TDK B66335G0000X187", "shape": "E55/28/21 pair, N87, ungapped", "Ae_mm2": 354}
FORMER = {"part": "TDK B66252B0000M001", "winding_width": 33.4, "winding_depth": 8.35,
          "tube_outside": [20.3, 23.6], "flange": [37, 44], "height": 35.4, "note": "Cut off the 14 pins"}

def inductor(ref, name, turns, layers, strands, ropes, wide, deep, shim, trim, cut, targets):
    d = rope(strands); per = turns // layers; tw = wide * d + 0.2
    f = [check("turns across the former", stepped(per, tw, 20), 33.4),
         check("build-up, allowing 15 % bulge", 1.15 * layers * (deep * d + 0.14) , 8.35)]
    return {"ref": ref, "name": name, "core": CORE_E, "bobbin": FORMER,
        "gap": {"shim_per_joint_mm": shim, "joints": 3, "trim_range_mm": trim, "note": "Same shim under all three legs. Starting value: trim by measurement"},
        "winding": {"turns": turns, "layers": layers, "strands_total": strands * ropes, "ropes": ropes,
                    "strands_per_rope": strands, "rope_od_mm": round(d, 2), "arrangement": f"{wide} wide x {deep} deep",
                    "turn_width_mm": round(tw, 2), "copper_mm2": round(strands * ropes * CU, 2), "cut_m": cut},
        "targets": targets, "fit_checks": f}

def ct(lead_od, lead):
    n, d = 200, 0.241
    r = 19.2 / 2 - 0.1 - d / 2
    one = 2 * math.pi * r * (330 / 360)
    left = 19.2 - 2 * (0.1 + d + 0.2)
    return {"ref": "CT", "name": "Tank current transformer, 1:200", "core": {"part": "TDK B64290L0048X087",
            "shape": "ring 34.0 x 20.5 x 12.5, N87, coated", "warning": "TDK is withdrawing this ring: last orders 2027-03-19"},
        "winding": {"turns": n, "layers": 1, "wire": "32 AWG heavy build", "wire_od_mm": d, "cut_m": 11, "gap_deg": 30},
        "tank_lead": lead, "targets": {"inductance_mH": 112, "tolerance_pct": 25},
        "fit_checks": [check("200 turns in one layer round the hole", n * d, one),
                       check("sleeved tank lead through the hole", lead_od, left)]}

WARN = "Prototype. Calculated only: nothing wound, measured or reviewed by an engineer."
P340 = rope(40)
boost = {"module": "Boost", "status": WARN, "units": "mm unless the name says otherwise", "parts": [
    transformer("T1", "Transformer (T2 is identical, for phase 2)", (6, 40, 1, 3), (13, 22, 1), 1.52, 12.5, 2, "0.8 to 1.3 with the bars",
        {"PRI start": "L_r1", "PRI end": "SW_B (phase 2: SW_D)", "SEC1 start": "SEC_A: D1/D3", "SEC1 end + SEC2 start": "centre tap, HV_MID", "SEC2 end": "SEC_B: D2/D4"},
        {"pri_make": "3 ropes of 40 strands, flat side by side", "sec_make": "22 strands, one rope per half", "pri": 1.5, "sec": 3.2}),
    inductor("L_r", "Resonant inductor (one per phase: L_r1, L_r2)", 3, 1, 30, 4, 2, 2, 2.0, [1.0, 3.5], 1.0,
        {"whole_loop_uH": 2.08, "tolerance_pct": 1.5, "coil_alone_uH": "about 0.8 to 1.2"}),
    ct(2.155 * P340 + 3.0, "The primary's three ropes, bundled round in 4 kV sleeving, through once")]}
boost["parts"][0]["qty"] = 2; boost["parts"][1]["qty"] = 2; boost["parts"][2]["qty"] = 2
gen = {"module": "Generator converter", "status": WARN, "units": "mm unless the name says otherwise", "parts": [
    transformer("T1", "Transformer", (12, 20, 3, 1), (6, 20, 3), 1.5, 50, 5, "2 to 5, halves within 10 %",
        {"PRI start": "L_r", "PRI end": "bridge leg B", "SEC1 start": "D1 anode", "SEC1 end + SEC2 start": "LV_BUS-", "SEC2 end": "D2 anode"},
        {"pri_make": "3 ropes of 20 strands, twisted together", "sec_make": "3 ropes of 20 strands, twisted together, per half", "pri": 2.5, "sec": 2.0}),
    inductor("L_r", "Resonant inductor", 8, 2, 30, 2, 2, 1, 1.5, [1.4, 2.0], 2.0,
        {"whole_loop_uH": 14.3, "tolerance_pct": 3, "coil_alone_uH": "about 9 to 12"}),
    ct(rope(20, 3) + 3.0, "The primary rope in 4 kV sleeving, through once")]}
for p in gen["parts"]: p["qty"] = 1

for d, where in ((boost, HERE), (gen, HERE.parents[1] / "generator_converter" / "Magnetics")):
    where.mkdir(exist_ok=True)
    (where / "windings.json").write_text(json.dumps(d, indent=1) + "\n")
    for p in d["parts"]:
        for c in p["fit_checks"]:
            print(f'{d["module"][:9]:10}{p["ref"]:4}{c["check"]:46}{c["needed_mm"]:7} / {c["available_mm"]:6}  {"ok" if c["ok"] else "DOES NOT FIT"}')
        if "primary" in p: print("   ", {k: p[a][k] for a in ("primary", "secondary") for k in p[a] if "mohm" in k or "od" in k or "copper" in k}, p["targets"], "build", p["build_out_mm"])
