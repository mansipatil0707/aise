
import os
import time
from google import genai
from google.genai import types

# Initialize Gemini API
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise SystemExit(
        "API key not found. Set GEMINI_API_KEY in the terminal first."
    )

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(timeout=30000)
)

MODEL = "gemini-3.8-flash"


# Read multiline Python code from the user
def read_code():
    print("\nPaste your Python code below.")
    print("Type END on a new line when finished.\n")

    lines = []

    while True:
        line = input()

        if line.strip() == "END":
            break

        lines.append(line)

    return "\n".join(lines)


# Call Gemini with a small retry for temporary overload
def ask_gemini(prompt):
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt
            )

            if response.text:
                return response.text

            return "The AI did not return any text. Please try again."

        except Exception as error:
            error_text = str(error)

            temporary_error = (
                "503" in error_text
                or "UNAVAILABLE" in error_text
                or "429" in error_text
                or "RESOURCE_EXHAUSTED" in error_text
            )

            if temporary_error and attempt < 2:
                print("Gemini is temporarily busy. Retrying...")
                time.sleep(2 * (attempt + 1))
            else:
                return (
                    "Gemini API request failed.\n"
                    "Check your API key, model availability, "
                    "internet connection, or API quota.\n"
                    f"Details: {error_text}"
                )


# Generate unit test cases
def generate_unit_tests(code):
    prompt = f"""
You are an experienced Python software tester.

Analyze the following Python program and generate unit test cases.

SOURCE CODE:
{code}

Requirements:
1. Use Python's built-in unittest framework.
2. Identify the functions that should be tested.
3. Include normal, boundary, and invalid-input cases where relevant.
4. State the expected result of each important test.
5. Provide complete, runnable test code.
6. Explain how to run the tests.
7. Do not invent functions or expected behaviour unsupported
   by the provided code. State any assumptions clearly.
"""

    return ask_gemini(prompt)


# Detect potential bugs
def detect_bugs(code):
    prompt = f"""
You are an experienced Python code reviewer.

Analyze the following Python program for potential bugs.

SOURCE CODE:
{code}

Provide a structured report with:
1. Summary of the program
2. Potential syntax errors
3. Runtime errors
4. Logical errors
5. Boundary cases and invalid inputs
6. Performance or code quality issues
7. Explanation of each identified issue
8. Suggested corrections
9. Corrected version of the code, if needed

Do not claim that code was executed or tested.
Distinguish confirmed issues from potential issues.
If no issue is apparent, mention that.
"""

    return ask_gemini(prompt)


# Main application
def main():
    print("=" * 50)
    print(" AI UNIT TEST GENERATOR & BUG DETECTOR")
    print("=" * 50)

    while True:
        print("\n1. Generate Unit Test Cases")
        print("2. Detect Bugs in Python Code")
        print("3. Exit")

        choice = input("\nEnter your choice (1-3): ").strip()

        if choice == "3":
            print("Exiting application.")
            break

        if choice not in ("1", "2"):
            print("Invalid choice. Please enter 1, 2, or 3.")
            continue

        code = read_code()

        if not code.strip():
            print("Code cannot be empty.")
            continue

        if choice == "1":
            print("\nGenerating unit test cases...")
            result = generate_unit_tests(code)
            print("\nUNIT TEST GENERATION REPORT")
        else:
            print("\nAnalyzing code for potential bugs...")
            result = detect_bugs(code)
            print("\nBUG DETECTION REPORT")

        print("=" * 50)
        print(result)
        print("=" * 50)


if __name__ == "__main__":
    main()
