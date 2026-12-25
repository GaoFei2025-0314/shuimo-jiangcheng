"""West forecourt assets. Origins are at grade; Blender -Y is the front.

Architectural references: 《黄鹤楼设计纪事》 figures 4-1-8, 10–12, 14–15 and
17–18, in the Yellow Crane Tower Management Office's digital archive.
Separate north and south editions share the eight-sided frame.
"""
from functools import partial

import park_cranes
import park_paifang
import park_pavilion
import park_stupa


STUDIES = {
    'park_stupa': park_stupa, 'park_paifang': park_paifang,
    'park_pavilion': park_pavilion, 'park_pavilion_north': park_pavilion,
    'park_cranes': park_cranes,
}

BUILDERS = {
    'park_paifang': park_paifang.build,
    'park_stupa': park_stupa.build,
    'park_cranes': park_cranes.build,
    'park_pavilion': park_pavilion.build,
    'park_pavilion_north': partial(park_pavilion.build, north=True),
}
