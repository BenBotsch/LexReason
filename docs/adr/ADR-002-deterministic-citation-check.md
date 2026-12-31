# ADR-002 Deterministic check of citations

Status: accepted

Date: 2026-12-31

## Context

Language models can invent sources or cite an existing norm that does not support the statement.

## Decision

The existence of each cited location is checked in code against the snapshot. Whether the location supports the statement is measured with annotated references and expert samples.

## Consequences

One invented source in the binding suite blocks a public release. The two questions are reported separately.

## Origin

The decision was derived from the guide. The maintainer accepted it on 2026-12-31.
