"""
paper_data.py
=============
All 2024 election data used in the paper, hardcoded exactly as it appears
in Tables 1, 2, and 3.  Nothing is computed here — these are the raw numbers.
"""

STATE_ORDER = [
    "Hawaii", "Idaho", "Maine", "New Hampshire",
    "Rhode Island", "West Virginia", "Montana",
]

# ─── Full dataset: Tables 1, 2, 3 ────────────────────────────────────────────
#
# Each state entry has three sections:
#   "statewide"  → Table 1 numbers  (total votes, percentages)
#   "eg"         → Table 2 numbers  (wasted votes, efficiency gap)
#   "symmetry"   → Table 3 numbers  (partisan symmetry test)

TWO_DISTRICT_STATES_2024 = {

    "Hawaii": {
        "statewide": {
            "dem": 329_802, "rep": 139_508, "total": 469_310,
            "dem_pct": 70.27, "rep_pct": 29.73,
        },
        "dem_seats": 2,
        "outcome":   "2D-0R",
        "districts": [
            {"name": "HI-1", "dem": 163_921, "rep":  64_226, "total": 228_147,
             "dem_pct": 71.85, "winner": "D"},
            {"name": "HI-2", "dem": 165_881, "rep":  75_282, "total": 241_163,
             "dem_pct": 68.78, "winner": "D"},
        ],
        "eg": {
            "d1_wasted_dem":  32_113, "d1_wasted_rep":  64_226,
            "d2_wasted_dem":  37_641, "d2_wasted_rep":  75_282,
            "total_wasted_dem": 69_754, "total_wasted_rep": 139_508,
            "efficiency_gap": 0.1486, "favors": "Dem",
        },
        "symmetry": {
            "dist_dem_pcts": "71.8, 66.5",
            "statewide_dem_pct": 69.03,
            "mirror_target": 30.97,
            "delta": -38.06,
            "dists_after_mirror": "33.7, 28.4",
            "actual_seats":  "2D-0R",
            "mirror_seats":  "0D-2R",
            "is_symmetric":  True,
        },
    },

    "Idaho": {
        "statewide": {
            "dem": 244_885, "rep": 581_267, "total": 826_152,
            "dem_pct": 29.64, "rep_pct": 70.36,
        },
        "dem_seats": 0,
        "outcome":   "0D-2R",
        "districts": [
            {"name": "ID-1", "dem": 118_656, "rep": 331_150, "total": 449_806,
             "dem_pct": 26.38, "winner": "R"},
            {"name": "ID-2", "dem": 126_229, "rep": 250_117, "total": 376_346,
             "dem_pct": 33.54, "winner": "R"},
        ],
        "eg": {
            "d1_wasted_dem": 118_656, "d1_wasted_rep":  59_328,
            "d2_wasted_dem": 126_229, "d2_wasted_rep":  63_114,
            "total_wasted_dem": 244_885, "total_wasted_rep": 122_442,
            "efficiency_gap": 0.1482, "favors": "Rep",
        },
        "symmetry": {
            "dist_dem_pcts": "25.4, 31.0",
            "statewide_dem_pct": 28.03,
            "mirror_target": 71.97,
            "delta": +43.94,
            "dists_after_mirror": "69.3, 74.9",
            "actual_seats": "0D-2R",
            "mirror_seats": "2D-0R",
            "is_symmetric": True,
        },
    },

    "Maine": {
        "statewide": {
            "dem": 445_995, "rep": 348_872, "total": 794_867,
            "dem_pct": 56.11, "rep_pct": 43.89,
        },
        "dem_seats": 2,
        "outcome":   "2D-0R",
        "districts": [
            {"name": "ME-1", "dem": 249_798, "rep": 154_849, "total": 404_647,
             "dem_pct": 61.73, "winner": "D"},
            {"name": "ME-2", "dem": 196_197, "rep": 194_023, "total": 390_220,
             "dem_pct": 50.28, "winner": "D"},
        ],
        "eg": {
            "d1_wasted_dem":  77_424, "d1_wasted_rep": 154_849,
            "d2_wasted_dem":  97_011, "d2_wasted_rep": 194_023,
            "total_wasted_dem": 174_435, "total_wasted_rep": 348_872,
            "efficiency_gap": 0.2195, "favors": "Dem",
        },
        "symmetry": {
            "dist_dem_pcts": "58.7, 50.3",
            "statewide_dem_pct": 54.70,
            "mirror_target": 45.30,
            "delta": -9.40,
            "dists_after_mirror": "49.3, 40.9",
            "actual_seats": "2D-0R",
            "mirror_seats": "0D-2R",
            "is_symmetric": True,
        },
    },

    "New Hampshire": {
        "statewide": {
            "dem": 803_485, "rep": 373_882, "total": 1_177_367,
            "dem_pct": 53.47, "rep_pct": 46.53,
        },
        "dem_seats": 2,
        "outcome":   "2D-0R",
        "districts": [
            {"name": "NH-1", "dem": 218_564, "rep": 185_926, "total": 404_490,
             "dem_pct": 54.03, "winner": "D"},
            {"name": "NH-2", "dem": 211_039, "rep": 187_956, "total": 398_995,
             "dem_pct": 52.89, "winner": "D"},
        ],
        "eg": {
            "d1_wasted_dem":  92_963, "d1_wasted_rep": 185_926,
            "d2_wasted_dem":  93_978, "d2_wasted_rep": 187_956,
            "total_wasted_dem": 186_941, "total_wasted_rep": 373_882,
            "efficiency_gap": 0.2327, "favors": "Dem",
        },
        "symmetry": {
            "dist_dem_pcts": "54.0, 52.9",
            "statewide_dem_pct": 53.47,
            "mirror_target": 46.53,
            "delta": -6.94,
            "dists_after_mirror": "47.1, 46.0",
            "actual_seats": "2D-0R",
            "mirror_seats": "0D-2R",
            "is_symmetric": True,
        },
    },

    "Rhode Island": {
        "statewide": {
            "dem": 289_980, "rep": 179_232, "total": 469_212,
            "dem_pct": 61.80, "rep_pct": 38.20,
        },
        "dem_seats": 2,
        "outcome":   "2D-0R",
        "districts": [
            {"name": "RI-1", "dem": 137_796, "rep":  70_335, "total": 208_131,
             "dem_pct": 66.21, "winner": "D"},
            {"name": "RI-2", "dem": 152_184, "rep": 108_897, "total": 261_081,
             "dem_pct": 58.29, "winner": "D"},
        ],
        "eg": {
            "d1_wasted_dem":  35_167, "d1_wasted_rep":  70_335,
            "d2_wasted_dem":  54_448, "d2_wasted_rep": 108_897,
            "total_wasted_dem":  89_615, "total_wasted_rep": 179_232,
            "efficiency_gap": 0.191, "favors": "Dem",
        },
        "symmetry": {
            "dist_dem_pcts": "63.0, 58.2",
            "statewide_dem_pct": 60.42,
            "mirror_target": 39.58,
            "delta": -20.84,
            "dists_after_mirror": "42.2, 37.4",
            "actual_seats": "2D-0R",
            "mirror_seats": "0D-2R",
            "is_symmetric": True,
        },
    },

    "West Virginia": {
        "statewide": {
            "dem": 200_813, "rep": 496_681, "total": 697_494,
            "dem_pct": 28.79, "rep_pct": 71.21,
        },
        "dem_seats": 0,
        "outcome":   "0D-2R",
        "districts": [
            {"name": "WV-1", "dem":  90_038, "rep": 228_491, "total": 318_529,
             "dem_pct": 28.27, "winner": "R"},
            {"name": "WV-2", "dem": 110_775, "rep": 268_190, "total": 378_965,
             "dem_pct": 29.23, "winner": "R"},
        ],
        "eg": {
            "d1_wasted_dem":  90_038, "d1_wasted_rep":  45_019,
            "d2_wasted_dem": 110_775, "d2_wasted_rep":  55_387,
            "total_wasted_dem": 200_813, "total_wasted_rep": 100_406,
            "efficiency_gap": 0.144, "favors": "Rep",
        },
        "symmetry": {
            "dist_dem_pcts": "24.2, 29.2",
            "statewide_dem_pct": 27.76,
            "mirror_target": 72.24,
            "delta": +44.48,
            "dists_after_mirror": "68.7, 73.7",
            "actual_seats": "0D-2R",
            "mirror_seats": "2D-0R",
            "is_symmetric": True,
        },
    },

    "Montana": {
        "statewide": {
            "dem": 237_373, "rep": 350_217, "total": 587_590,
            "dem_pct": 40.40, "rep_pct": 59.60,
        },
        "dem_seats": 0,
        "outcome":   "0D-2R",
        "districts": [
            {"name": "MT-1", "dem": 143_824, "rep": 168_669, "total": 312_493,
             "dem_pct": 46.02, "winner": "R"},
            {"name": "MT-2", "dem":  93_549, "rep": 181_548, "total": 275_097,
             "dem_pct": 34.00, "winner": "R"},
        ],
        "eg": {
            "d1_wasted_dem": 143_824, "d1_wasted_rep":  71_912,
            "d2_wasted_dem":  93_549, "d2_wasted_rep":  46_774,
            "total_wasted_dem": 237_373, "total_wasted_rep": 118_686,
            "efficiency_gap": 0.202, "favors": "Rep",
        },
        "symmetry": {
            "dist_dem_pcts": "44.6, 33.9",
            "statewide_dem_pct": 39.73,
            "mirror_target": 60.27,
            "delta": +20.54,
            "dists_after_mirror": "65.1, 54.4",
            "actual_seats": "0D-2R",
            "mirror_seats": "2D-0R",
            "is_symmetric": True,
        },
    },
}
