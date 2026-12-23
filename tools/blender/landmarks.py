"""The map's individual, editable landmarks, keyed by their web asset IDs."""
import importlib

import bridge
import civic
import gardens
import honglou
import suspension
import tower

STUDIES = {"honglou": honglou}

for module in (bridge, civic, gardens, suspension, tower, *STUDIES.values()):
    importlib.reload(module)

BUILDERS = {
    "tower": tower.build, "bridge": bridge.build, "qc": gardens.qc, "tv": civic.tv,
    "customs": civic.customs, "wuda": civic.wuda, "lake": gardens.lake,
    "chutian": gardens.chutian, "hongshan": gardens.hongshan, "watertower": civic.watertower,
    "museum": civic.museum, "yingwuzhou": suspension.build,
    "guiyuan": gardens.guiyuan, "qintai": gardens.qintai,
    **{key: study.build for key, study in STUDIES.items()},
}
