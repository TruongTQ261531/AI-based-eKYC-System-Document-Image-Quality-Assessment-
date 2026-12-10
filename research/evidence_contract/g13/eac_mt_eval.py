"""Run the offline G13.12 qualification and emit only aggregate evidence."""
import json

import cv2
import numpy as np
import scipy

from .eac_mt_methods import EXPERIMENTS, SEEDS, arm_evaluation
from .eac_mt_pilot import ARMS, from_cache
from .qualification import HERE, digest


def main():
    cv2.setNumThreads(1)
    rows, pilot = from_cache()
    keys = ("manifest_sha256", "raw_checkpoint_chain_sha256", "physical_ids", "captures",
            "token_order_checks", "capture_swap_checks", "new_ocr_calls")
    provenance = {p: {a: {k: r[k] for k in keys} for a, r in item.items()} for p, item in pilot.items()}
    files = ("eac_mt_core.py", "eac_mt_eval.py", "eac_mt_graph.py", "eac_mt_methods.py", "eac_mt_pilot.py",
             "EAC_MT_PROTOCOL.md", "field_adapter.py", "qualification_modular_aggregate.json")
    receipt = dict(
        evidence=provenance, results={arm: arm_evaluation(rows[arm]) for arm in ARMS},
        code_sha256={f: digest(HERE / f) for f in files}, seeds=SEEDS,
        candidates=[dict(name=s[0], view=s[1], input_groups=s[2], omitted_interaction=s[3], grid=s[4])
                    for s in EXPERIMENTS],
        runtime=dict(opencv=cv2.__version__, numpy=np.__version__, scipy=scipy.__version__),
    )
    print(json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
