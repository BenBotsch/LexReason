"""Lab of the retrieval ladder on questions that need an exception in another section."""

from bb_bench import Grader

from studies.lex_ret_005.lab import EXCEPTION_RECALL, exception_recall, lab

LAB = lab("exceptions", {EXCEPTION_RECALL: Grader(exception_recall, missing=0)})
