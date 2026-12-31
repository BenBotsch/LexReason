"""Lab of the dense search and the rank fusion on the questions with evidence spans."""

from studies.lex_ret_002 import lab as second
from studies.lex_ret_003.lab import extend
from studies.lex_ret_003.strategy import Task

LAB = extend(second.LAB, Task(second.DATA / "law.json", second.budget(), spans=True))
