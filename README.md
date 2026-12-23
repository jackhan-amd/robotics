# Robotics on ROCm

A project guide for robotics, autonomous-driving and ML engineers evaluating
ROCm. The public page connects simulation, policy inference and fine-tuning,
future prediction and bounded feedback evaluation.

Visit [jackhan-amd.github.io/robotics](https://jackhan-amd.github.io/robotics/).

## Series

- [robotics-simulators](https://github.com/jackhan-amd/robotics-simulators): GPU physics, rendering and supplied-workload scaling.
- [robotics-policies](https://github.com/jackhan-amd/robotics-policies): robot and driving inference, serving and fine-tuning.
- [robotics-worldmodels](https://github.com/jackhan-amd/robotics-worldmodels): native future-generation recipes and benchmarks.
- [robotics-evaluation](https://github.com/jackhan-amd/robotics-evaluation): selected feedback checks with pinned component submodules.

[Coverage notes](coverage.md) and [machine-readable coverage](data/coverage.json)
link the page's claims to reviewed records. This guide makes no new GPU result,
world-model training or task-quality claim.

## Edit and verify

The site is static HTML, CSS and JavaScript. It needs no package installation.
`templates/index.html` holds page prose; `tools/build_catalog.py` inserts the
policy inventory, simulator snapshot and reviewed repository revisions.
Clone the four component repositories as siblings of this checkout, then run:

```bash
python3 tools/build_catalog.py --workspace-root /path/to/checkouts
python3 tools/check_site.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000` to preview. Commit the generated `index.html` and
`data/coverage.json` with template changes. GitHub Pages serves the repository
root on `main`; `.nojekyll` keeps the plain static layout intact.

Preserve numerical values, source pins and capture provenance during prose edits.
Keep credentials, deployment settings and raw runs outside the published tree.
See [licenses and image credits](LICENSES.md).
