# ADR-013 Federal Law Gazette as the first further source

Status: accepted

Date: 2026-12-31

## Context

The selection abstains for every dated real case, because no earlier version of a provision is documented. The [examination of the sources](../../research/sources/official-sources.md) found no official source that offers earlier consolidated versions to software today. The legal information portal announces them for early 2028.

## Decision

Recht des Bundes comes first. The connector retrieves named issues of the Federal Law Gazette only, starting with the law on the right to repair of 2026, and waits 30 seconds between requests. An issue serves as evidence for the promulgation and the start of validity. It never becomes a consolidated version on its own.

The first retrieval happens only after the maintainer has read the terms of use and recorded the result. The portal follows when it offers versions and a licence. Rechtsprechung im Internet stays blocked while its operator excludes automated access.

## Consequences

The start of a version from 2026 can be proven with an official source. The changes of 2002, 2014, 2018 and 2022 stay without evidence, so cases from these years still lead to abstention. The gazette is published as PDF, so its text needs a parser and a review.

## Origin

The guide names the sources without an order. The order and the limits were new assumptions, and the maintainer accepted them on 2026-12-31.
