# ADR-004 Constructed pilot over four norm changes

Status: accepted

Date: 2026-12-31

## Context

The guide asks for 20 constructed base cases with three date variants each and for a split by base case and by family of norm changes. It names one norm change only, the reform of the law of sale on 1 January 2022. With a single norm change, a split by norm change is impossible.

## Decision

The pilot uses four changes of the law with five base cases each. For each of them, a transitional provision ties the applicable version to a key date.

| Norm change | Provision | First day of the new version | Partition |
|---|---|---|---|
| `sale-of-goods-2022` | [Art. 229 § 58 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__58.html) | 2022-01-01 | development |
| `building-contract-2018` | [Art. 229 § 39 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__39.html) | 2018-01-01 | development |
| `consumer-rights-2014` | [Art. 229 § 32 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__32.html) | 2014-06-13 | test |
| `law-of-obligations-2002` | [Art. 229 § 5 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__5.html) | 2002-01-01 | test |

The four provisions were read on the official site on 2026-12-31. The reform of 2022 is part of the development data, because the first gold case and the demo are built with it. The split was fixed before any system was measured.

A base case is stored once and without a contract date. The variants set the day before the key date, the key date itself and an unknown date. All other known dates lie on or after the key date, so a system that confuses the delivery with the contract selects the wrong version in the first variant whenever the delivery date is known.

The case file has the state `verified` for facts, which only a reviewed file may use. A transfer of risk is never derived from a delivery, and it cannot be verified with the source of the delivery date alone.

## Consequences

The 60 examples are 20 groups. They stand for only two independent norm changes per partition, so an interval over groups does not describe how well a result carries over to further norm changes.

The files state no expected version. Reference labels follow with LX-01-03 and LX-01-04. The norm change, the case identifier, the family and the file name reveal how a case was built, and they must never be given to a system under test.

No lawyer has reviewed the cases or the assignment of the disputes to the provisions. In particular, `building-contract-2018` and `law-of-obligations-2002` depend on the day on which the obligation arose, and the pilot assumes that this is the day of the contract.

## Origin

The number of cases and the variants come from chapter 5 of the guide. The choice of the three further norm changes and the split are new. The maintainer accepted the decision on 2026-12-31.
