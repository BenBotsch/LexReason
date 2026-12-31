# ADR-001 Half-open validity intervals and abstention

Status: accepted

Date: 2026-12-31

## Context

The boundary day decides which version of a norm applies. A missing or overlapping version is easy to hide behind a plausible search hit.

## Decision

Validity is stored as `[valid_from, valid_to)` and system knowledge as `[known_from, known_to)`. Missing and overlapping versions fail closed with a reason code.

## Consequences

The boundary day selects the new version. The system abstains in cases in which a search engine would return a hit.

## Origin

The decision was derived from the guide. The maintainer accepted it on 2026-12-31.
