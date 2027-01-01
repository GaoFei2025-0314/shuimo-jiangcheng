"""Yellow Crane Tower courtyards and ridge. Origins at grade, Blender -Y faces front.

Architectural references: 《黄鹤楼设计纪事》 figures 4-1-8, 10–12, 14–15 and
17–18, in the Yellow Crane Tower Management Office's digital archive.
Separate north and south editions share the eight-sided frame.
"""
from functools import partial

import park_bell
import park_cranes
import park_paifang
import park_pavilion
import park_seasons
import park_stupa
import park_yuefei


SEASONS = ('park_spring', 'park_summer', 'park_autumn', 'park_winter')
RIDGE = ('park_bell', *SEASONS, 'park_yuefei')

STUDIES = {
    'park_stupa': park_stupa, 'park_paifang': park_paifang,
    'park_pavilion': park_pavilion, 'park_pavilion_north': park_pavilion,
    'park_cranes': park_cranes,
    'park_bell': park_bell, 'park_yuefei': park_yuefei,
    **dict.fromkeys(SEASONS, park_seasons),
}

BUILDERS = {
    'park_paifang': park_paifang.build,
    'park_stupa': park_stupa.build,
    'park_cranes': park_cranes.build,
    'park_pavilion': park_pavilion.build,
    'park_pavilion_north': partial(park_pavilion.build, north=True),
    'park_bell': park_bell.build, 'park_yuefei': park_yuefei.build,
    **{key: partial(park_seasons.build, season=i) for i, key in enumerate(SEASONS)},
}
