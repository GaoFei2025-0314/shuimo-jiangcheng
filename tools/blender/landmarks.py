"""The map's individual, editable landmarks, keyed by their web asset IDs."""
import importlib

import bridge
import civic
import gardens
import honglou
import hongshan
import lake
import museum
import qintai
import suspension
import tower
import wuda

STUDIES = {"honglou": honglou, "lake": lake, "hongshan": hongshan, "qintai": qintai, "wuda": wuda, "museum": museum}

for module in (bridge, civic, gardens, suspension, tower, *STUDIES.values()):
    importlib.reload(module)

BUILDERS = {
    "tower": tower.build, "bridge": bridge.build, "qc": gardens.qc, "tv": civic.tv,
    "customs": civic.customs,
    "chutian": gardens.chutian, "watertower": civic.watertower,
    "yingwuzhou": suspension.build,
    "guiyuan": gardens.guiyuan,
    **{key: study.build for key, study in STUDIES.items()},
}
