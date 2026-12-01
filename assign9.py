#!/usr/bin/env python3

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv is optional

from google import genai
from google.genai import types

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-flash-latest", "gemini-flash-lite-latest"]
REQUEST_TIMEOUT_MS = 60000   # give up on one request after 60 seconds
RETRIES_PER_MODEL = 2
TEST_RUN_TIMEOUT = 30        # seconds allowed for running the generated tests

TEST_SYSTEM_PROMPT = (
    "You are an expert Python QA engineer. Write a complete unit test file using the "
    "standard `unittest` module for the given Python program. Rules:\n"
    "- Import the code under test with `from {module} import *` (module name is given).\n"
    "- Cover normal cases, edge cases (empty input, zero, negative, None, large values) "
    "and error cases (use assertRaises where an exception is the correct behaviour).\n"
    "- Base expected values on what the function SHOULD do according to its name and "
    "docstring, NOT on what the buggy code currently returns, so that real bugs make "
    "tests fail.\n"
    "- Give every test a descriptive name and a one-line comment.\n"
    "- Never write three consecutive backticks inside the test code (even in strings); "
    "build them as '`' * 3 if needed.\n"
    "- End the file with `if __name__ == '__main__': unittest.main()`.\n"
    "Return ONLY the Python code in a single fenced code block."
)

BUG_SYSTEM_PROMPT = (
    "You are a senior Python engineer and static-analysis expert. Find bugs in the "
    "given program. Use Markdown with these sections:\n"
    "## Summary (number of bugs found, overall quality)\n"
    "## Bugs Found (a table: Line | Severity (High/Medium/Low) | Bug type | Description)\n"
    "## Detailed Explanation & Fix (for each bug: why it is wrong, input that triggers "
    "it, and corrected code)\n"
    "## Other Observations (style, missing validation, performance)\n"
    "Only report real problems; do not invent bugs. If the code is correct, say so."
)


class AIAssistant:
    def __init__(self, api_key=None, model=DEFAULT_MODEL):
        api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            sys.exit(
                "Error: no API key found. Set the GEMINI_API_KEY environment "
                "variable (or put it in a .env file)."
            )
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
        )
        self.model = model

    def _ask(self, system_prompt, user_prompt, temperature):
        models = [self.model] + [m for m in FALLBACK_MODELS if m != self.model]
        last_error = None
        for model in models:
            for attempt in range(RETRIES_PER_MODEL):
                print(f"[{model}] sending request (attempt {attempt + 1}/{RETRIES_PER_MODEL})...")
                try:
                    response = self.client.models.generate_content(
                        model=model,
                        contents=user_prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt,
                            temperature=temperature,
                        ),
                    )
                    if not response.text:
                        sys.exit("The model returned an empty response.")
                    self.model = model
                    return response.text
                except KeyboardInterrupt:
                    sys.exit("\nStopped by user.")
                except Exception as exc:
                    last_error = exc
                    msg = str(exc)
                    low = msg.lower()
                    if "404" in msg or "NOT_FOUND" in msg:
                        print(f"[{model}] not available, trying next model...")
                        break
                    if ("503" in msg or "UNAVAILABLE" in msg or "429" in msg
                            or "timeout" in low or "timed out" in low or "deadline" in low):
                        wait = 2 * (attempt + 1)
                        print(f"[{model}] busy or too slow, retrying in {wait}s...")
                        time.sleep(wait)
                        continue
                    sys.exit(f"Gemini API error: {exc}")
        sys.exit(
            "Gemini API error: all models are busy right now. "
            f"Please try again in a few minutes.\nLast error: {last_error}"
        )

    # ---- Feature 1: unit test generation ----
    def generate_tests(self, code, module_name):
        system = TEST_SYSTEM_PROMPT.replace("{module}", module_name)
        prompt = f"Module name: {module_name}\n\nProgram under test:\n```python\n{code}\n```"
        return self._ask(system, prompt, temperature=0.2)

    # ---- Feature 2: bug detection ----
    def detect_bugs(self, code, filename):
        numbered = "\n".join(f"{i:>4}: {line}" for i, line in enumerate(code.splitlines(), 1))
        prompt = f"Analyze the file '{filename}' for bugs:\n\n{numbered}"
        return self._ask(BUG_SYSTEM_PROMPT, prompt, temperature=0.1)


def extract_code_block(text):
    """Pull the first fenced code block out of the model's reply."""
    # Greedy: from the first opening fence to the LAST fence that sits alone on a
    # line, so backticks inside strings in the code do not cut the file short.
    match = re.search(r"^```[\w+#-]*[ \t]*\n(.*)\n```[ \t]*$", text, re.DOTALL | re.MULTILINE)
    if match:
        return match.group(1).rstrip() + "\n"
    match = re.search(r"```[\w+#-]*\n(.*?)```", text, re.DOTALL)
    return match.group(1).rstrip() + "\n" if match else text


def save(path, content):
    Path(path).write_text(content, encoding="utf-8")
    print(f"\nSaved to {path}")


def read_source(file):
    path = Path(file)
    if not path.is_file():
        sys.exit(f"Error: file not found: {file}")
    if path.suffix != ".py":
        sys.exit("Error: please give a Python (.py) file.")
    code = path.read_text(encoding="utf-8", errors="replace")
    if not code.strip():
        sys.exit("Error: the file is empty.")
    return path, code


def run_tests(test_path):
    """Run the generated unittest file and show the result."""
    print(f"\n=== Running {test_path.name} ===")
    try:
        result = subprocess.run(
            [sys.executable, str(test_path.name), "-v"],
            cwd=test_path.parent or ".",
            capture_output=True, text=True, timeout=TEST_RUN_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        print(f"Tests took longer than {TEST_RUN_TIMEOUT}s and were stopped "
              "(possible infinite loop in the program).")
        return
    print(result.stdout)
    print(result.stderr)  # unittest prints its report on stderr
    if result.returncode == 0:
        print("All tests passed.")
    elif "SyntaxError" in result.stderr or "ImportError" in result.stderr \
            or "ModuleNotFoundError" in result.stderr:
        print("The test file could not run (syntax or import problem). "
              "This is not a bug in your program - generate the tests again.")
    else:
        print("Some tests FAILED - these point to bugs in the program (or in a test).")


def cmd_tests(assistant, file, output, run):
    path, code = read_source(file)
    print(f"Generating unit tests for {path.name}...\n")
    reply = assistant.generate_tests(code, path.stem)
    test_code = extract_code_block(reply)
    print(test_code)
    try:
        compile(test_code, "generated_tests", "exec")
    except SyntaxError as exc:
        print(f"\nWarning: the generated test file has a syntax error (line {exc.lineno}). "
              "Run the option again to get a fresh version.")
        run = False
    out = Path(output) if output else path.with_name(f"test_{path.stem}.py")
    save(out, test_code)
    if run:
        run_tests(out)


def cmd_bugs(assistant, file, output):
    path, code = read_source(file)
    print(f"Detecting bugs in {path.name}...\n")
    report = assistant.detect_bugs(code, path.name)
    print(report)
    if output:
        save(output, report)


def interactive_menu(assistant):
    while True:
        print("\n=== AI Test Generator & Bug Detector ===")
        print("1. Generate unit tests for a Python file")
        print("2. Detect bugs in a Python file")
        print("3. Do both (detect bugs, generate tests and run them)")
        print("4. Exit")
        choice = input("Choose an option: ").strip()
        if choice in ("1", "2", "3"):
            file = input("Path of the Python file: ").strip()
            if not file:
                continue
            if choice == "1":
                run = input("Run the tests after generating? (y/n): ").strip().lower() == "y"
                cmd_tests(assistant, file, None, run)
            elif choice == "2":
                out = input("Save report to (blank = don't save): ").strip() or None
                cmd_bugs(assistant, file, out)
            else:
                cmd_bugs(assistant, file, "bug_report.md")
                cmd_tests(assistant, file, None, True)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


def build_parser():
    parser = argparse.ArgumentParser(description="Generate unit tests and detect bugs with Gemini.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Gemini model (default: {DEFAULT_MODEL})")
    sub = parser.add_subparsers(dest="command")

    t = sub.add_parser("tests", help="Generate unit tests for a Python file")
    t.add_argument("file", help="Python file to test")
    t.add_argument("-o", "--output", help="Test file name (default: test_<name>.py)")
    t.add_argument("--run", action="store_true", help="Run the generated tests")

    b = sub.add_parser("bugs", help="Detect bugs in a Python file")
    b.add_argument("file", help="Python file to analyze")
    b.add_argument("-o", "--output", help="Save the report (e.g. bugs.md)")
    return parser


def main():
    args = build_parser().parse_args()
    assistant = AIAssistant(model=args.model)
    if args.command == "tests":
        cmd_tests(assistant, args.file, args.output, args.run)
    elif args.command == "bugs":
        cmd_bugs(assistant, args.file, args.output)
    else:
        interactive_menu(assistant)


if __name__ == "__main__":
    main()
