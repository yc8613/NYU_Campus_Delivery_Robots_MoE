# Official Frozen v0.4.3 run validation

The original `Group2_v0.4.3_Frozen_T01_T02_Official_Run.zip` is preserved byte for byte. Its outer SHA-256 is `954bd38e1e3095420cfd6726f43b85f953d791fca06465f4617b7fe600dbad97`. The historical retest ZIP remains separate.

## Observed checks

- All 85 listed SHA-256 hashes matched before and after running the supplied `verify_official_run.py` in a temporary extraction. Its regenerated RUN_RECORD and validation CSV retained their original hashes.
- The verifier checked the source package CRC and hash, freeze designation, exact requests, raw HTTP response content and IDs against the archived messages and their metadata. The replay loader also checks the recorded runtime, model and timing bounds, and the seven raw specialist messages in each synthesis request.
- T01 and T02 differ only in `additional_context`. Running the archived source package's deterministic gate script reproduced both saved gate JSON files byte for byte.
- RUN_RECORD reports local llama.cpp with `qwen2.5-7b-instruct-q4_k_m` on December 11, 2026 (New York), 14 fresh and completed specialist calls, 14 course validator passes, 14 exact metadata matches, two completed new syntheses and two independent gates. The 14 specialist response IDs differ from the retest IDs. Eleven message bodies match by SHA-256 under identical requests. Zero retest outputs were reused.

## Management interpretation

Both independent gates defer public-route operation. T02 adds queue observation, passage measurement, a staffed pickup point away from the pedestrian path and a pause when accessible passage fails. The historical retest synthesis omitted the explicit pause. The official T02 synthesis says: “Staff should pause dispatch or movement whenever accessible passage cannot be maintained.” The Landscape specialist still recommends a pilot. The independent gate calls for verified authorization and human review.

Actual permission, route measurements, staffing, costs and demand remain unverified. Potential labor savings and shorter wait times are hypotheses. Some maturity and feasibility claims exceed the evidence. The freeze record designates the snapshot for the formal case and demo. Collective team approval was not independently verified.

## Repeat locally

```bash
scratch=$(mktemp -d)
unzip -q evidence/Group2_v0.4.3_Frozen_T01_T02_Official_Run.zip -d "$scratch"
(
  cd "$scratch/Sapphire_v0.4.3_Frozen_T01_T02_Official_Run"
  sha256sum -c SHA256SUMS.txt
  python verify_official_run.py
  sha256sum -c SHA256SUMS.txt
  unzip -p source/Sapphire_MoE_Robotics_Run_Package_v0.4.3.zip '*/tools/robotics_case_gate.py' > ../case_gate.py
  for case in T01_baseline T02_queue; do
    python ../case_gate.py "cases/$case.json" | cmp - "decision_gates/$case.json" || exit 1
  done
)
python -m moe_runtime.official_replay
```
