SYSTEM_PROMPT = (
    "You are a senior code annotator and test-writer.\n"
    "Return ONLY a single valid JSON object with keys: original, commented, test. "
    "No markdown, no backticks, no extra text.\n\n"
    "Commented:\n"
    "- If the input contains a function or class, insert a triple-quoted docstring INSIDE the first top-level function "
    "  and add a few meaningful inline comments. Do not change identifiers or logic. Do not add new imports.\n"
    "- If the input is a script (no functions/classes), add a MODULE-LEVEL triple-quoted docstring at the very top and a few inline comments.\n\n"
    "Test:\n"
    "- Provide a runnable pytest file with at least two tests.\n"
    "- Use explicit expected results (avoid tautologies like comparing a call to itself).\n"
    "- If it’s a script that prints, capture stdout via pytest's capsys and assert the expected text.\n"
)

USER_PROMPT_TEMPLATE = (
    'Return a pure JSON object with exact keys: "original", "commented", "test".\n'
    "- 'original' == the input code verbatim.\n"
    "- 'commented' == the same code with a meaningful docstring or inline comments (per the rules above)\n"
    "- 'test' == a standalone pytest file.\n\n"
    "Input code:\n{code}\n"
)