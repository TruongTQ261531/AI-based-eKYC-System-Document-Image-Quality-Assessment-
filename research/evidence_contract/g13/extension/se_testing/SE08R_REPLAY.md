# SE.08-R · Validation and replay

[Execution receipt](se08r_validation.json) · [Policy aggregate](se08r_aggregate.json) · [Scientific decision](SE08R_RESULTS.md)

## What ran on 14 December 2026

The starting revision was `babd2f4fdc3670a707b94efeb0ad2bbce144ad85`. The original lock at `740859ce5169a1aca2c90781d5d03971d5349eb9` and aggregate blob `ae48ff25b78b60a4bd34d5129e28a102faa7c6f8` were unchanged. [Verification](se08r_verify.py) checked the committed lock and original normalized sources, seven asset pins, all locked version entries, MRZ package tree, roster hash, balance, image hashes and ordered chain. Each of the 720 paired checkpoint envelopes matched its lock, index and image, with verified payload digest and a common nonempty rectified fingerprint for both readers. The checkpoint-file chain in the receipt was recorded at replay time. These checks establish consistency with the archived evidence. They do not reproduce OCR execution. No reader was invoked.

| Step | Elapsed seconds | Outcome |
|---|---:|---|
| Provenance including input hashes | 41.7071 | 22 pinned source/config entries, 720 captures, 1,440 reader payloads |
| Node v26.13.1 verifier CLI | 0.2564 | All four allowlisted blobs and expected result matched |
| Frozen Python 3.11.4 analysis CLI | 64.8559 | Execution receipt, JSON and normalized bytes matched |
| SE.05 / SE.08-R Node bound CLIs | 0.3282 / 0.2100 | Both archived JSON objects matched |
| SE.08-R masked replay CLI twice | 63.1157 / 60.4782 | Identical LF bytes, all bounds passed |

These are observed elapsed times for individual operations, including CLI startup for subprocesses. The Node artifact checks aggregate arithmetic. The original Python replay recalculated the primary clustered t interval and 10,000-draw sensitivity, RQ1–RQ3, budget re-ranking and native retrospective MRZ parsing. The archived LF SHA-256 is `b868c96cbf09c9e4373b512c21be1722fe7ccb8c964b2ad8645c5d5b54eb6838`. Both new replays produced `34cb7564a8ca1f20b2210e27e6039522688b520af5cd51e575a51a73397e6d29`. Normalization replaces CRLF with LF only. No discrepancies were found.

## Candidate validation

The supplied eight synthetic checks passed before and after extension. No incompatible API, tie rule or threshold defect was found. The implementation retained the five masks and added explicit new, resolved, persistent and hidden event composition, physical-ID counts, marginal correctness, paired attenuation and additional archive reconciliation. For resolved events, error composition uses the source. For new and persistent events, it uses target errors. Mixed captures contain wrong and nonvalue fields. Presence is the union of correct and wrong-value states under the frozen valid-reference scorer. Five [additional tests](test_se08r.py) check the seven-type exception, presence semantics, missing scores and ties, mixed failures and clustered counts, threshold nesting and direction.

A separate [cross-check](se08r_crosscheck.py) rebuilt masks directly from normalized predictions, recomputed the common gate from the original quality flag and outputs, verified stored confidence against the tokens and used independent set operations with the original salted order. It matched 20 fixed-policy matrices and nine feasible ranked matrices, verifying all 11 infeasible cases. The receipt's bound triples are lower bound, observed count and upper bound. All policy movement counts reconcile by modality and type. Only aggregate counts, fixed labels and hashes are published.

## Commands

From the research checkout with its locked local environment and authorized private inputs. The first Node command can also run independently from a copy of the existing minimal candidate folder. The Python verification command itself invokes that same CLI and the original `research.evidence_contract.g13.confirmatory_analysis` once. Run the standalone Node line only when checking the artifact separately.

```powershell
node research/evidence_contract/g13/extension/minimal_artifact/candidate/verify.cjs
$py = '.venv/Scripts/python.exe'
$m = 'research.evidence_contract.g13.extension.se_testing'
& $py -B -m "$m.se08r_cached_replay" --self-test
& $py -B -m unittest -v "$m.test_se08r"
& $py -B -m "$m.se08r_verify"
```

Stop on a provenance failure. The following commands use Python subprocess byte capture so that console redirection cannot change encoding. They run the actual `se08r_cached_replay --replay` CLI and keep scratch results under the ignored local evidence tree.

```powershell
@"
from research.evidence_contract.g13.extension.se_testing.se08r_verify import BASE, OUT, MODULE, command
import json, sys
folder = BASE / "extension/se_testing"
for name in ("se05_stacked_gate_bounds", "se08r_hidden_presence_bounds"):
    data, timing = command(name, ["node", str(folder / (name+".cjs"))])
    assert data == json.loads((folder / (name+".json")).read_bytes())
    print(timing)
for name in ("cached", "cached_repeat"):
    data, timing = command(name, [sys.executable,"-B","-m",MODULE+"extension.se_testing.se08r_cached_replay","--replay"])
    assert (OUT / (name+".json")).read_bytes() == (folder / "se08r_aggregate.json").read_bytes()
    print(timing)
"@ | & $py -B -
& $py -B -m "$m.se08r_crosscheck"
```

The final command prints the aggregate overlap counts and writes private scratch `crosscheck.json`. Compare it with `direct_check` in the receipt. Elapsed times will vary. No data collection, release decision or edit to the frozen analysis is part of the replay.
