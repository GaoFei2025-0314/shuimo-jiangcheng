"""The map's individual, editable landmarks, keyed by their web asset IDs."""
import importlib

import bridge
import civic
import gardens
import honglou
import hongshan
import lake
import qintai
import suspension
import tower

STUDIES = {"honglou": honglou, "lake": lake, "hongshan": hongshan, "qintai": qintai}

for module in (bridge, civic, gardens, suspension, tower, *STUDIES.values()):
    importlib.reload(module)

BUILDERS = {
    "tower": tower.build, "bridge": bridge.build, "qc": gardens.qc, "tv": civic.tv,
    "customs": civic.customs, "wuda": civic.wuda,
    "chutian": gardens.chutian, "watertower": civic.watertower,
    "museum": civic.museum, "yingwuzhou": suspension.build,
    "guiyuan": gardens.guiyuan,
    **{key: study.build for key, study in STUDIES.items()},
}
