# Limits of the temporal selection

State of 2026-12-31. Nothing has been measured. The tests show that the selection follows its rules, and they do not show that it finds the right law.

- **No real versions.** The repository contains no reviewed period of validity of a real provision. The selection therefore abstains for every dated case and asks for every unknown date. All versions in the tests are fictional.
- **No independent check by the pilot.** The test over the 60 variants builds its intervals from the same key dates as the cases. A complete agreement is expected and is no accuracy.
- **One transitional rule.** Only [Art. 229 § 58 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__58.html) is recorded. The maintainer has reviewed it, and no lawyer has. It covers contracts from 1 October 2021, and earlier ones lead to `unreviewed_rule`. For all other transitional provisions the day is compared with the validity only, which is not a sufficient legal check.
- **Known gap for contracts from 2022.** [Art. 229 § 72 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__72.html) submits contracts of sale concluded before 31 July 2026 to an earlier version of §§ 434 to 479 BGB. No rule covers it yet, as described in [ADR-008](../../docs/adr/ADR-008-transitional-rules.md).
- **One gold case.** It shows a correct abstention and says nothing about a correct selection. Its label comes from the guide.
- **Choice of the date.** The caller decides whether the contract, the delivery or another day counts. The code does not know which one a provision requires.
- **Reported dates.** A wrong statement about the date leads to a wrong version. The result only shows that the date was not verified.
- **Exact addresses.** A record for a section does not cover its paragraphs, and a changed address leads to abstention.
- **Open end.** A version without a known end also applies to days after the state of knowledge, so a mistyped future year is not noticed.
- **Trust in the review.** The code checks that evidence is named. It does not check whether the evidence proves the interval or whether the snapshot contains the text of this version.
