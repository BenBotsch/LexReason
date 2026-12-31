# ADR-005 Contracts of ResearchKit from a pinned commit

Status: accepted

Date: 2026-12-31

## Context

LexReason uses the dataset and split manifests of `bb-research-contracts`. Version 0.1.0 is tagged in ResearchKit, but it is not on PyPI yet.

## Decision

The package requires `bb-research-contracts==0.1.0`. Until the release is on PyPI, uv installs it from the commit of the tag `v0.1.0`. The commit is written out in `pyproject.toml` and in the lockfile.

## Consequences

A fresh clone works without a registry account and always gets the same contracts. The installation needs access to GitHub. A plain `pip install` of LexReason fails until version 0.1.0 is on PyPI. After the release, the source entry is removed and the lockfile is renewed, while the code stays the same. [LX-01-05](../planning/features/LX-01-05-temporal-mini-suite.md) requires published wheels and therefore waits for this step.

## Origin

The decision is new. The maintainer accepted it on 2026-12-31.
