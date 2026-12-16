"""Layer specs, electrical connections, and process thicknesses for the SOI220P PDK.

Layer specs (``_layer_specs``):
    Each key is a short alias used throughout the package; the value is a
    ``pf.LayerSpec`` carrying the GDS (layer, datatype) tuple, a human-readable
    description, and a display colour.  Layers flagged ``is_info_only`` upstream (laser
    and photodiode packaging layers) are included so that the corresponding PDK cells
    load completely; they have no extrusion.  Sourced from the Cornerstone PDK process
    overview and layer file:
    https://github.com/cornerstone-uos/cornerstone-pdk/blob/main/SOI220P/process_overview.yaml
    https://github.com/cornerstone-uos/cornerstone-pdk/blob/main/SOI220P/layers.lyp

Connections (``_connections``):
    List of (layer_a, layer_b) tuples of conductive layers that connect across layer
    boundaries.  Empty: the only metal is ``contact_pad`` (heater filaments are
    resistive devices, not conductors).

Design rules (``min_width`` and ``min_spacing`` of the layer specs):
    Minimum feature width and gap of each layer, in microns, from the Cornerstone DRC deck:
    https://github.com/cornerstone-uos/cornerstone-pdk/blob/main/SOI220P/drc_rules.lydrc

Thicknesses (``_thicknesses``):
    Physical layer thicknesses in microns.  Sourced from:
    https://github.com/cornerstone-uos/cornerstone-pdk/blob/main/SOI220P/process_overview.yaml
"""

import photonforge as pf

###############
# LAYER SPECS
###############

# Klayout patterns
# Source: https://github.com/flexcompute/luxtelligence-forge/blob/main/lnoi400/layer_converter.py
patterns = {
    "I0": "solid",  # solid
    "I1": "hollow",  # hollow
    "I2": ":",  # dotted
    "I3": ".",  # coarsely dotted
    "I4": "\\\\",  # left-hatched
    "I5": "\\",  # lightly left-hatched
    "I6": "\\\\",  # strongly left-hatched dense
    "I7": "\\",  # strongly left-hatched sparse
    "I8": "//",  # right-hatched
    "I9": "/",  # lightly right-hatched
    "I10": "//",  # strongly right-hatched dense
    "I11": "/",  # strongly right-hatched sparse
    "I12": "xx",  # cross-hatched
    "I13": "x",  # lightly cross-hatched
    "I14": "+",  # checkerboard 2px
    "I15": "x",  # strongly cross-hatched sparse
    "I16": "xx",  # heavy checkerboard
    "I17": "x",  # hollow bubbles
    "I18": "x",  # solid bubbles
    "I19": "+",  # pyramids
    "I20": "+",  # turned pyramids
    "I21": "+",  # plus
    "I22": "-",  # minus
    "I23": "/",  # 22.5 degree down
    "I24": "\\",  # 22.5 degree up
    "I25": "//",  # 67.5 degree down
    "I26": "\\\\",  # 67.5 degree up
    "I27": "x",  # 22.5 cross hatched
    "I28": "x",  # zig zag
    "I29": "x",  # sine
    "I30": "+",  # special pattern for light heavy dithering
    "I31": "+",  # special pattern for light frame dithering
    "I32": "||",  # vertical dense
    "I33": "|",  # vertical
    "I34": "||",  # vertical thick
    "I35": "|",  # vertical sparse
    "I36": "|",  # vertical sparse, thick
    "I37": "=",  # horizontal dense
    "I38": "-",  # horizontal
    "I39": "=",  # horizontal thick
    "I40": "-",  # horizontal
    "I41": "-",  # horizontal
    "I42": "++",  # grid dense
    "I43": "+",  # grid
    "I44": "++",  # grid thick
    "I45": "+",  # grid sparse
    "I46": "+",  # grid sparse, thick
}

_layer_specs = {
    "grating_duv": pf.LayerSpec(
        layer=(6, 0),
        description=(
            "[Si_Etch1_DUV_DF_70nm] DUV-defined grating couplers. Dark-field: layer will be etched."
        ),
        color="#cc78ff18",
        pattern=patterns["I6"],
        min_width=0.2,
        min_spacing=0.25,
    ),
    "wg_lf": pf.LayerSpec(
        layer=(3, 0),
        description=(
            "[Si_Etch2_LF_120nm] Waveguide layer, defines both strip and rib. "
            "Light-field: layer will be protected."
        ),
        color="#ff80a818",
        pattern=patterns["I6"],
        min_width=0.35,
        min_spacing=0.2,
    ),
    "wg_df": pf.LayerSpec(
        layer=(4, 0),
        description=(
            "[Si_Etch2_DF_120nm] Waveguide layer, defines both strip and rib. "
            "Dark-field: layer will be etched."
        ),
        color="#8183ff18",
        pattern=patterns["I6"],
        min_width=0.2,
        min_spacing=0.35,
    ),
    "rib_slab": pf.LayerSpec(
        layer=(5, 0),
        description=(
            "[Si_Etch3_LF_100nm_to_BOX] Rib protect layer. Light-field: layer will be protected."
        ),
        color="#80a8ff18",
        pattern=patterns["I6"],
        min_width=0.25,
        min_spacing=0.25,
    ),
    "heater_fil": pf.LayerSpec(
        layer=(39, 0),
        description=(
            "[Heat_Fil_LF] Heater filaments (light). Light-field: layer will become metal."
        ),
        color="#9580ff18",
        pattern=patterns["I9"],
        min_width=0.6,
        min_spacing=5,
    ),
    "contact_pad": pf.LayerSpec(
        layer=(41, 0),
        description=(
            "[Heat_CP_LF] Heater contact pads (light). Light-field: layer will become metal."
        ),
        color="#80a8ff18",
        pattern=patterns["I10"],
        conductive=True,
        min_width=2,
        min_spacing=5,
    ),
    "FloorPlan": pf.LayerSpec(
        layer=(99, 0),
        description=("[FloorPlan] Cell outline"),
        color="#f3ff8018",
        pattern=patterns["I1"],
    ),
    "Label_Etch_DF": pf.LayerSpec(
        layer=(100, 0),
        description=(
            "[Label_Etch_DF] Labels (dark), "
            "Dark-field: layer will be etched"
            "Will not be checked in DRC."
        ),
        color="#8000ff18",
        pattern=patterns["I1"],
        min_width=0.25,
        min_spacing=0.25,
    ),
    # Packaging layers for laser and photodiode integration (information only).
    "LD_Trench": pf.LayerSpec(
        layer=(47, 2),
        description=(
            "[LD_Trench] Packaging: laser slot for laser integration (etched to the Si "
            "substrate, plus a 5 um Si etch). Dark-field."
        ),
        color="#80000018",
        pattern=patterns["I3"],
    ),
    "LD_BottomContacts": pf.LayerSpec(
        layer=(43, 2),
        description=(
            "[LD_BottomContacts] Packaging: bottom contacts for laser integration within the "
            "laser slot. Light-field."
        ),
        color="#ff00ff18",
        pattern=patterns["I12"],
    ),
    "PD_BBox": pf.LayerSpec(
        layer=(140, 1),
        description="[PD_BBox] Photodiode bounding box. Information only.",
        color="#9580ff18",
        pattern=patterns["I1"],
    ),
    "LD_BBox": pf.LayerSpec(
        layer=(143, 1),
        description="[LD_BBox] Laser die bounding box. Information only.",
        color="#80500018",
        pattern=patterns["I1"],
    ),
    "LD_Waveguide": pf.LayerSpec(
        layer=(144, 1),
        description="[LD_Waveguide] Laser waveguide overlay. Information only.",
        color="#0000ff18",
        pattern=patterns["I21"],
    ),
    "PD_Active": pf.LayerSpec(
        layer=(147, 1),
        description="[PD_Active] Photodiode active area. Information only.",
        color="#ff00ff18",
        pattern=patterns["I21"],
    ),
    "PD_Exclusion": pf.LayerSpec(
        layer=(150, 1),
        description="[PD_Exclusion] Photodiode exclusion area. Information only.",
        color="#80500018",
        pattern=patterns["I40"],
    ),
    "LD_Exclusion": pf.LayerSpec(
        layer=(151, 1),
        description="[LD_Exclusion] Laser die exclusion area. Information only.",
        color="#ff000018",
        pattern=patterns["I40"],
    ),
}

###############
# ELECTRICAL CONNECTIONS
###############

_connections = []


###############
# LAYER THICKNESSES
###############
_STRIP_THICKNESS = 0.22
_DUV_GRATING_ETCH_DEPTH = 0.07  # [Si_Etch1_DUV_DF_70nm] shallow grating etch

_thicknesses = {
    "box": 3.0,
    "strip": _STRIP_THICKNESS,
    "rib_slab": 0.1,
    # Silicon left in DUV-etched grating regions: 220 nm strip - 70 nm etch = 150 nm.
    "duv_gratings": round(_STRIP_THICKNESS - _DUV_GRATING_ETCH_DEPTH, 3),
    "tox": 2.0,
    "heater_fil": 0.15,
    "contact_pad": 0.22,
}

# _tolerances = {
#     "box": 0.0,
#     "strip": 0.02,
#     "rib_slab": 0.02,
#     "duv_gratings": 0.01,
#     "tox": 0.2,
#     "heater_fil": 0.01,
#     "contact_pad": 0.01,
# }
