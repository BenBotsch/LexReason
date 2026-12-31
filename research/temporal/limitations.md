# Limits of the temporal selection

State of 2026-12-31. The only measurements are the [mini suite](../../reports/temporal-v1.md) and the [difficult inputs](../../reports/robustness-v1.md), both on fictional laws, and no value exists for real law. The tests show that the selection follows its rules, and they do not show that it finds the right law.

- **No real versions.** The repository contains no reviewed period of validity of a real provision. The selection therefore abstains for every dated case and asks for every unknown date. All versions in the tests are fictional.
- **No independent check by the pilot.** The test over the 60 variants builds its intervals from the same key dates as the cases. A complete agreement is expected and is no accuracy.
- **No evidence from the mini suite.** Its law, questions and labels were built in this project to exercise the rules. The advantage of the temporal selection is therefore expected, and 8 constructed groups say nothing about real questions or about hybrid search.
- **Contradictions only as statements.** A later statement has to be recorded with its date and source. Nothing finds a contradiction in the text of a message or a document, and no component that reads such a text has been tested with foreign instructions.
- **Two transitional rules.** The rule for [Art. 229 § 58 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__58.html) was reviewed by the maintainer and not by a lawyer. It covers contracts from 1 October 2021, and earlier ones lead to `unreviewed_rule`. The rule for [Art. 229 § 72 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__72.html) was reviewed in the same way and covers contracts from 1 January 2022 up to and including 30 July 2026. For all other transitional provisions the day is compared with the validity only, which is not a sufficient legal check.
- **Financed purchases.** A financed purchase from before 20 November 2026 receives no version of the BGB or the EGBGB, because the order of Art. 229 §§ 71 and 72 EGBGB is open. The check uses the day of the sale and does not notice a loan that was concluded later. It also rejects instalments that § 71 may not cover. [ADR-014](../../docs/adr/ADR-014-financed-purchases.md) explains the check.
- **Repairability.** The selection does not notice that § 434 (3) sentence 2 BGB starts later for contracts between businesses. [ADR-009](../../docs/adr/ADR-009-sections-in-the-scope.md) explains this point.
- **One gold case.** It shows a correct abstention and says nothing about a correct selection. Its label comes from the guide.
- **Choice of the date.** The caller decides whether the contract, the delivery or another day counts. The code does not know which one a provision requires.
- **Reported dates.** A wrong statement about the date leads to a wrong version. The result only shows that the date was not verified.
- **Exact addresses.** A record for a section does not cover its paragraphs, and a changed address leads to abstention.
- **Open end.** A version without a known end also applies to days after the state of knowledge, so a mistyped future year is not noticed.
- **Trust in the review.** The code checks that evidence is named. It does not check whether the evidence proves the interval or whether the snapshot contains the text of this version.
