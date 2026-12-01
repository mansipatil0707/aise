from google import genai

client = genai.Client(
    api_key="    ",
    http_options={"timeout": 30000}
)

while True:

    print("\nAI Software Documentation Generator")
    print("1. Generate SRS")
    print("2. Generate User Stories")
    print("3. Generate Software Documentation")
    print("4. Exit")

    choice = input("Enter your choice: ")

    if choice == "4":
        print("Thank you!")
        break

    elif choice == "1":
        document = "Software Requirements Specification (SRS)"

    elif choice == "2":
        document = "User Stories with Acceptance Criteria"

    elif choice == "3":
        document = "Software Documentation"

    else:
        print("Invalid choice")
        continue

    description = input("Enter project description: ")

    prompt = f"""
    Generate {document} for the following project:
    {description}
    Use simple language and proper format.
    """

    try:
        print("\nGenerating documentation...")

        response = client.models.generate_content(
            model="gemini-flash-lite-latest",
            contents=prompt
        )

        print("\nAI Response:")
        print(response.text)

    except Exception as e:
        print("Error:", e)
