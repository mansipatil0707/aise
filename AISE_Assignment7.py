from google import genai

client = genai.Client(api_key="AQ.Ab8RN6KaVwM1vyaVdGI2PHLXOeFpPnta48a59kFRUzqEUCedZg")



def generate_document(project_description, document_type):

    if document_type == "SRS":

        prompt = f"""
You are a software requirements analyst.

Generate a Software Requirements Specification (SRS)
for the following project:

Project Description:
{project_description}

Include the following sections:

1. Introduction
2. Purpose
3. Scope
4. Stakeholders
5. Functional Requirements
6. Non-Functional Requirements
7. User Roles
8. System Requirements
9. Constraints
10. Assumptions
"""

    elif document_type == "User Stories":

        prompt = f"""
You are an Agile software development expert.

Generate user stories for the following software project:

Project Description:
{project_description}

Use the format:

As a [user],
I want [functionality],
so that [benefit].

Generate at least 8 meaningful user stories.
Also include acceptance criteria for each story.
"""

    else:

        prompt = f"""
You are a software documentation expert.

Generate complete software documentation
for the following project:

Project Description:
{project_description}

Include:

1. Project Overview
2. Objectives
3. Features
4. User Roles
5. System Workflow
6. Functional Requirements
7. Non-Functional Requirements
8. Technologies
9. Future Enhancements
"""

    response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=prompt
)
    

    return response.text


def main():

    print("==============================================")
    print(" AI SOFTWARE DOCUMENTATION GENERATOR")
    print("==============================================")

    print("\nChoose the type of document:")
    print("1. Software Requirements Specification (SRS)")
    print("2. User Stories")
    print("3. Software Documentation")

    choice = input("\nEnter your choice (1-3): ").strip()

    if choice == "1":
        document_type = "SRS"

    elif choice == "2":
        document_type = "User Stories"

    elif choice == "3":
        document_type = "Software Documentation"

    else:
        print("Invalid choice.")
        return

    print("\nEnter your project description:")
    project_description = input("> ")

    if not project_description.strip():
        print("Project description cannot be empty.")
        return

    print("\nGenerating documentation...")
    print("----------------------------------------------")

    try:

        result = generate_document(
            project_description,
            document_type
        )

        print("\nGENERATED DOCUMENTATION")
        print("==============================================")
        print(result)

    except Exception as e:

        print("\nError while communicating with Gemini API.")
        print("Error:", e)


if __name__ == "__main__":
    main()
