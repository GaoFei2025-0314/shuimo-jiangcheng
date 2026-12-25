"""The map's individual, editable landmarks, keyed by their web asset IDs."""
import importlib

import bridge
import chutian
import civic
import customs
import gardens
import guishan
import guiyuan
import honglou
import hongshan
import lake
import museum
import qingchuan
import qintai
import suspension
import tiemen
import tower
import watertower
import wuda

STUDIES = {"honglou": honglou, "lake": lake, "hongshan": hongshan, "qintai": qintai, "wuda": wuda, "museum": museum, "guiyuan": guiyuan, "tiemen": tiemen}

for module in (bridge, chutian, civic, customs, gardens, guishan, qingchuan, suspension, tower, watertower, *STUDIES.values()):
    importlib.reload(module)

BUILDERS = {
    "tower": tower.build, "bridge": bridge.build, "qc": gardens.qc, "tv": guishan.build,
    "customs": customs.build,
    "chutian": chutian.build, "watertower": watertower.build,
    "yingwuzhou": suspension.build,
    **{key: study.build for key, study in STUDIES.items()},
}
