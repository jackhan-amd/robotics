# Coverage review

Reviewed on 23 December 2026 against the source revisions in
[data/coverage.json](data/coverage.json). The review compares accepted records,
recipe links, numerical scope and public documentation. No GPU experiment was
rerun during this documentation review.

| Repository | Accepted work represented | Evidence |
|---|---|---|
| robotics-simulators | Eight physics components and a separate GSplat renderer; twelve supplied-workload/backend paths with environment or camera scaling | [Parameters](https://github.com/jackhan-amd/robotics-simulators/blob/main/docs/benchmark-parameters.md), [recipes](https://github.com/jackhan-amd/robotics-simulators/blob/main/docs/benchmark-recipes.md) |
| robotics-policies | Eight robotics and eight driving models; all 48 inference/serving/fine-tuning catalog references resolve to reviewed same-model configurations | [Model catalog](https://github.com/jackhan-amd/robotics-policies/blob/main/configs/models.json), [reviewed records](https://github.com/jackhan-amd/robotics-policies/blob/main/configs/reviewed-smokes.json) |
| robotics-worldmodels | Vista, Cosmos and MILE; three native smoke scopes and six resident-model performance profiles | [Reviewed results](https://github.com/jackhan-amd/robotics-worldmodels/blob/main/configs/reviewed-results.json) |
| robotics-evaluation | OpenVLA/LIBERO, pi0.5/LIBERO and MILE actor/RSSM; accepted adapter hashes match the reviewed code | [Results](https://github.com/jackhan-amd/robotics-evaluation/blob/main/configs/reviewed-smokes.json) |

Inference, serving and fine-tuning remain independent validation states. Their
48 references reuse some of the 33 reviewed policy configurations; they are not
48 distinct experiments. Policy inference and adaptation cover short native or
documented paths, including a reconstructed OpenDriveVLA supervised loop.
The simulator study's 64 primary environment configurations and earlier
50-record baseline overlap in six MJWarp measurements. They must not be added
as independent totals. Raw runs and the full generated report remain local.

## Corrections during review

The policy and world-model integration pages described feedback work as planned.
They now point to the three accepted checks in robotics-evaluation. Vista's image
manifest used a Cosmos-specific scope string for two Vista frames; that metadata
now identifies the actual Vista smoke. Image pixels and numerical results did
not change. All four repository READMEs link the series and this project guide.

## Boundaries that still apply

- LIBERO physics and OSMesa rendering are CPU workloads in the two feedback checks; model inference is on GPU.
- MILE's native feedback check is learned latent imagination with diagnostic inputs, without physical driving.
- Standalone world-model timings retain their historical configuration; the packaged staging layout has no fresh standalone GPU replay.
- FluidLab measures forward simulation; GSplat measures forward rasterization. Their training or gradient performance was not measured.
- World-model fine-tuning, full pretraining, task-success rates, driving quality and production readiness have no accepted result in this series.

Longer feedback-loop performance and quality evaluation can use the documented
interfaces, but require their own reviewed inputs, metrics and execution evidence.
