"""Lab of the retrieval ladder on questions without a selectable version.

A grader sees no reason of an abstention and cannot tell it from a failure, so the report
counts the correct abstentions from the predictions.
"""

from dataclasses import replace

from studies.lex_ret_005.lab import lab

LAB = replace(lab("unsolvable", {}), graders={})
