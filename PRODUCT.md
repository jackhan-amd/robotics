<!-- impeccable:product-schema 1 -->
# Physical AI with ROCm

## Purpose
Explain the tested robotics and autonomous-driving workflow across four public
repositories, with routes to evidence and reproducible recipes.

## Audience
Robotics, autonomous-driving and ML engineers evaluating ROCm.

## Platform
web

## Product truth
The four repositories cover GPU physics/rendering, policy inference and
fine-tuning, future prediction and bounded feedback evaluation. Smoke results
establish execution of a particular path. Benchmarks retain their own timing
boundaries. World-model fine-tuning and driving task-quality evaluation have no
reviewed result in this series. No pretraining or production-readiness claim.

## Content
Use English, actual workload captures and source-linked evidence. Keep hardware
identifiers generic for smokes. Identify measured benchmark devices in context.
Show how evaluation can inform data curation and another fine-tuning cycle;
label that improvement cycle as a next experiment.

## Stack
Static HTML, CSS and small progressive-enhancement JavaScript, hosted on GitHub
Pages at /robotics/. Keep source free of private compute details and credentials.

## Success
Readers understand where ROCm was exercised, choose the repository they need,
and can distinguish measured results from future experiments.

## Public presentation
Keep the existing visual identity. Use O/X execution markers and target-platform
labels. Do not publish throughput, latency or benchmark figures on the website.
Show application images and latest project links, without a revision table or
a generic next-iteration narrative.

## Reading workflow

Explain the overall workflow in blog notes, then connect each role to projects
and primary references. Model architecture is a topic of study rather than a
required source-tree layout. Pi remains a policy. Device trials are separate
experiments; this editorial workflow adds no target-device validation.
