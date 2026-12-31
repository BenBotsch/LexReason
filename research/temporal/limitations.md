# Limits of the temporal selection

State of 2026-12-31. Nothing has been measured. The tests show that the selection follows its rules, and they do not show that it finds the right law.

- **No real versions.** The repository contains no reviewed period of validity of a real provision. The selection therefore abstains with `missing_version` for every dated case and asks for every unknown date. All versions in the tests are fictional.
- **No independent check by the pilot.** The test over the 60 variants builds its intervals from the same key dates as the cases. A complete agreement is expected and is no accuracy.
- **No transitional rules.** The day of the contract is compared with the validity only. For [Art. 229 § 58 EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_229__58.html) and similar provisions, this is not a sufficient legal check.
- **Choice of the date.** The caller decides whether the contract, the delivery or another day counts. The code does not know which one a provision requires.
- **Reported dates.** A wrong statement about the date leads to a wrong version. The result only shows that the date was not verified.
- **Exact addresses.** A record for a section does not cover its paragraphs, and a changed address leads to abstention.
- **Open end.** A version without a known end also applies to days after the state of knowledge, so a mistyped future year is not noticed.
- **Trust in the review.** The code checks that evidence is named. It does not check whether the evidence proves the interval or whether the snapshot contains the text of this version.
