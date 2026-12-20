"""A minimal Kiro-style requirements checker.

The model translates the text into logic, the Z3 solver proves the conflicts and
gaps, and the model puts the findings back into plain words. cli.py runs the three
stages (plan.md, section 4, has the picture):

    spec text --formalize.py--> formal.json --checks.py--> findings --explain.py--> report.md
                  (LLM + Z3)                  (Z3 only)                 (LLM)

If you're new to the code, read it in this order: llm.py, logic.py, formalize.py,
probe.py, checks.py, explain.py, cli.py. Then change.py (for --change), and
catalog.py and code_check.py (for --catalog). refine.py is an optional review of
the text by the model, off by default.
"""
