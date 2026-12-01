import argparse
import os
import re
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
# If the chosen model is unavailable or busy, these are tried automatically.
FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-flash-latest", "gemini-flash-lite-latest"]

REQUEST_TIMEOUT_MS = 30000   # give up on a request after 30 seconds
RETRIES_PER_MODEL = 2

EXTENSIONS = {
    "python": ".py", "java": ".java", "javascript": ".js", "typescript": ".ts",
    "c": ".c", "cpp": ".cpp", "c++": ".cpp", "csharp": ".cs", "c#": ".cs",
    "go": ".go", "rust": ".rs", "php": ".php", "ruby": ".rb", "html": ".html",
    "sql": ".sql", "bash": ".sh",
}

GENERATE_SYSTEM_PROMPT = (
    "You are an expert software engineer. Write clean, correct, well-commented, "
    "idiomatic code that follows the language's best practices. Include input "
    "validation and error handling where appropriate. Return ONLY the code in a "
    "single fenced code block, followed by a short 'Usage' note outside the block."
)

REVIEW_SYSTEM_PROMPT = (
    "You are a senior engineer performing a rigorous code review. Structure the "
    "review in Markdown with these sections:\n"
    "## Summary\n## Bugs & Correctness\n## Security\n## Performance\n"
    "## Readability & Style\n## Suggested Improvements (with code snippets)\n"
    "## Score (out of 10)\n"
    "Reference line numbers where possible. Be specific and constructive; if a "
    "section has no issues, say so briefly."
)


class CodeAssistant:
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
                    self.model = model  # remember the model that worked
                    return response.text
                except KeyboardInterrupt:
                    sys.exit("\nStopped by user.")
                except Exception as exc:
                    last_error = exc
                    msg = str(exc)
                    low = msg.lower()
                    if "404" in msg or "NOT_FOUND" in msg:
                        print(f"[{model}] not available, trying next model...")
                        break  # next model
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

    # ---- Feature 1: code generation ----
    def generate_code(self, description, language="python"):
        prompt = f"Language: {language}\nTask: {description}"
        return self._ask(GENERATE_SYSTEM_PROMPT, prompt, temperature=0.3)

    # ---- Feature 2: code review ----
    def review_code(self, code, filename="code"):
        numbered = "\n".join(f"{i:>4}: {line}" for i, line in enumerate(code.splitlines(), 1))
        prompt = f"Review the following file '{filename}':\n\n{numbered}"
        return self._ask(REVIEW_SYSTEM_PROMPT, prompt, temperature=0.2)


def extract_code_block(text):
    """Pull the first fenced code block out of the model's reply."""
    match = re.search(r"```[\w+#-]*\n(.*?)```", text, re.DOTALL)
    return match.group(1).rstrip() + "\n" if match else text


def save(path, content):
    Path(path).write_text(content, encoding="utf-8")
    print(f"\nSaved to {path}")


def cmd_generate(assistant, description, language, output):
    print(f"Generating {language} code...\n")
    reply = assistant.generate_code(description, language)
    print(reply)
    if output is None:
        return
    if output == "auto":
        output = "generated" + EXTENSIONS.get(language.lower(), ".txt")
    save(output, extract_code_block(reply))


def cmd_review(assistant, file, output):
    path = Path(file)
    if not path.is_file():
        sys.exit(f"Error: file not found: {file}")
    code = path.read_text(encoding="utf-8", errors="replace")
    if not code.strip():
        sys.exit("Error: the file is empty.")
    print(f"Reviewing {path.name}...\n")
    review = assistant.review_code(code, path.name)
    print(review)
    if output:
        save(output, review)


def interactive_menu(assistant):
    while True:
        print("\n=== AI Code Assistant ===")
        print("1. Generate code")
        print("2. Review a code file")
        print("3. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            desc = input("Describe what the code should do: ").strip()
            lang = input("Language [python]: ").strip() or "python"
            out = input("Save to file (blank = don't save, 'auto' = auto name): ").strip() or None
            if desc:
                cmd_generate(assistant, desc, lang, out)
        elif choice == "2":
            file = input("Path of the file to review: ").strip()
            out = input("Save review to (blank = don't save): ").strip() or None
            if file:
                cmd_review(assistant, file, out)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


def build_parser():
    parser = argparse.ArgumentParser(description="Generate and review code with the Gemini API.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Gemini model (default: {DEFAULT_MODEL})")
    sub = parser.add_subparsers(dest="command")

    gen = sub.add_parser("generate", help="Generate source code from a description")
    gen.add_argument("description", help="What the code should do")
    gen.add_argument("-l", "--language", default="python", help="Target language (default: python)")
    gen.add_argument("-o", "--output", nargs="?", const="auto", help="Save code to a file")

    rev = sub.add_parser("review", help="Review an existing source file")
    rev.add_argument("file", help="Path to the source file")
    rev.add_argument("-o", "--output", help="Save the review to a file (e.g. review.md)")
    return parser


def main():
    args = build_parser().parse_args()
    assistant = CodeAssistant(model=args.model)
    if args.command == "generate":
        cmd_generate(assistant, args.description, args.language, args.output)
    elif args.command == "review":
        cmd_review(assistant, args.file, args.output)
    else:
        interactive_menu(assistant)


if __name__ == "__main__":
    main()