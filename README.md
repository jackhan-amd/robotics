# Physical AI with ROCm

A project guide for robotics, autonomous-driving and ML engineers evaluating
ROCm. The public page connects simulation, policy inference and fine-tuning,
future prediction and bounded feedback evaluation.

Visit [jackhan-amd.github.io/robotics](https://jackhan-amd.github.io/robotics/).

## Series

- [physical-ai-simulators](https://github.com/jackhan-amd/physical-ai-simulators): GPU physics, rendering and supplied-workload scaling.
- [physical-ai-policies](https://github.com/jackhan-amd/physical-ai-policies): robot and driving inference, serving and fine-tuning.
- [physical-ai-worldmodels](https://github.com/jackhan-amd/physical-ai-worldmodels): native future-generation recipes and benchmarks.
- [physical-ai-evaluation](https://github.com/jackhan-amd/physical-ai-evaluation): selected feedback checks with pinned component submodules.

[Coverage notes](coverage.md) and [machine-readable coverage](data/coverage.json)
link the page's claims to reviewed records. This guide makes no new GPU result,
world-model training or task-quality claim.

## Edit and verify

The site is static HTML, CSS and JavaScript. It needs no package installation.
`templates/index.html` holds page prose; `tools/build_catalog.py` inserts the
model inventory, example coverage and current project links.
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

## Catalog classification

The unified catalog reads `configs/project-tags.json` from each component.
Classification is separate from execution evidence: adding a tag does not mark
a project as tested. `catalog-filters.js` applies the same facet logic to all
project types. World-model previews are displayed inline.

## Reading notes

The homepage links to a conceptual workflow diagram and short articles under
`notes/`. Author prose in `templates/notes/`; the catalog build publishes those
pages and inserts the shared diagrams from `assets/diagrams/`. Articles link to
native project recipes and primary references. They do not reorganize component
repositories or expand their validation claims.

## Diagram navigation

Diagram blocks link to catalog filter combinations or workflow explanations. The mapping lives in
`data/workflow-links.json`; `Role` distinguishes policies from world models.
Filters are reflected in the URL, including on reload and browser history
navigation. Article diagrams use ordinary links to the same filtered catalog.
Task/data and planning blocks open the corresponding article sections. Planning
is not mapped to reasoning driving policies: a standalone planning agent has not
been validated. Preparation and execution can contain the same policies; their
workflow tags and highlighted result columns distinguish the reviewed paths.

The homepage links to official AMD Instinct product information, the ROCm software overview and ROCm documentation under **AMD platform resources**.

The build derives second-level contents links from static h3 headings within
each listed section. `toc.js` controls disclosure and current-location tracking
on the homepage and reading notes. Mark changing headings with `data-toc-skip`.

AMD platform resources separate data center compute from on-robot and edge
development. The workflow deployment branch links to Kria AI and Ryzers in
the on-robot resource group.

The workflow note introduces RAI and EmbodiedBench under the planning role.
It separates CPU orchestration from GPU model execution and keeps hands-on
agent integrations outside the current GPU validation catalog.

The BAM actuator note connects independent GPU checks, Microduck integration
and merged upstream test coverage. The catalog reads BAM from the reviewed
component record separately from the physics-engine registry.

Interact selects the Physics & actuation workflow across engine and component
types. This groups physics engines with BAM while preserving their separate
roles in the catalog. Rendering stays outside this selection.
