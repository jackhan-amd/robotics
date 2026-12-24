# Physical AI project guide

Use the latest project instructions for setup, example inputs and execution.
The public website presents capabilities and application images without
throughput, latency or benchmark figures.

| Project | Workflows |
|---|---|
| [physical-ai-simulators](https://github.com/jackhan-amd/physical-ai-simulators) | Engine setup, simulation and rendering examples |
| [physical-ai-policies](https://github.com/jackhan-amd/physical-ai-policies) | Robot and driving-model execution, service interfaces and fine-tuning |
| [physical-ai-worldmodels](https://github.com/jackhan-amd/physical-ai-worldmodels) | Released-checkpoint future prediction |
| [physical-ai-evaluation](https://github.com/jackhan-amd/physical-ai-evaluation) | Selected action and observation feedback examples |

O identifies a verified execution path. X identifies a path not verified. The
page combines inference and service checks under execution; each model project
keeps their interface boundaries separate. Fine-tuning applies to learned model
weights and is separate from physics-engine simulation.

Images identify actual recorded inputs or saved model outputs. A recorded camera
input is not a predicted future. Some headless checks have no saved scene image;
the page marks those images as not captured instead of substituting another run.

The target platform is MI300X (gfx942). ROCm software versions remain associated
with their recorded model configuration. Runtime data and original logs are kept
outside the published source tree.
