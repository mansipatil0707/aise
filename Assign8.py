from google import genai

client = genai.Client(
    api_key="    ",
    http_options={"timeout": 30000}
)

while True:

    print("\nAI Code Assistant")
    print("1. Code Generation")
    print("2. Code Review")
    print("3. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        language = input("Enter programming language: ")
        description = input("Enter problem description: ")

        prompt = f"Generate {language} code for {description}. Return only code."

    elif choice == "2":
        print("Enter your code (Type END when finished):")

        code = ""

        while True:
            line = input()

            if line.strip() == "END":
                break

            code += line + "\n"

        prompt = f"""
        Review the following code:
        {code}

        Identify errors, suggest improvements
        and provide corrected code.
        Keep the explanation simple.
        """

    elif choice == "3":
        print("Thank you for using AI Code Assistant!")
        break

    else:
        print("Invalid choice")
        continue

    try:
        print("\nGenerating response...")

        response = client.models.generate_content(
            model="gemini-flash-lite-latest",
            contents=prompt
        )

        print("\nAI Response:")
        print(response.text)

    except Exception as e:
        print("Error:", e)
