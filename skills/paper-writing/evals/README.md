# Eval suites

Four cases for `claude plugin eval`, one per path through the skill: a Q1 abstract rewrite, an `assess` run, a
Q4 conclusions rewrite that should trigger the upward-mismatch protocol, and a `polish` of a single paragraph.

**The fixtures are not here.** Each case assumes the working directory is a real manuscript project: LaTeX
sections under `sections/`, every number as a generated macro, and a bibliography. The prompts name files such
as `sections/00abstract.tex` deliberately, because what these cases test is the skill's behaviour on a project
that already has conventions, not on a toy. Point them at a project of your own with that layout; the
`examples/case-study` project in this repository has the same shape, with its own section files.
