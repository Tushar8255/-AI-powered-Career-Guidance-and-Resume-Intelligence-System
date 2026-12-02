"""Interactive AI career guidance and contextual chatbot."""

from src.ai_client import GeminiClient, AIError
from src.ai_suggestions import suggest


def interactive(report):

    print(
        "\nAI features send extracted profile fields and your "
        "questions to Google Gemini. Basic redaction is not "
        "complete anonymization. Use fictional data or review "
        "consent before proceeding."
    )

    consent = input("Allow AI processing? [y/N]: ").strip().lower()

    if consent != "y":
        print("AI processing declined. Local analysis remains available.")
        return

    try:
        client = GeminiClient()

    except AIError as exc:
        print(exc)
        return

    tasks = {
        "1": "improve",
        "2": "summary",
        "3": "projects",
        "4": "roadmap",
        "5": "skills"
    }

    history = []

    while True:

        print(
            "\n========== AI CAREER ASSISTANT ==========\n"
            "1. Resume improvements\n"
            "2. Professional summary\n"
            "3. Rewrite projects\n"
            "4. Career learning roadmap\n"
            "5. Skill recommendations\n"
            "6. Career chatbot\n"
            "0. Exit\n"
        )

        choice = input("Choice: ").strip()

        if not choice:
            continue

        if choice == "0":
            print("Career assistant closed.")
            return

        try:

            if choice in tasks:

                target = ""

                if choice in ("4", "5"):
                    target = input("Target role (optional): ").strip()

                print("\nGenerating AI response...\n")

                answer = suggest(
                    client,
                    report,
                    tasks[choice],
                    target
                )

                print(answer)

            elif choice == "6":

                print("\nCareer chatbot started.")
                print("Type /back to return to the menu.")
                print("Type /clear to reset conversation history.")

                while True:

                    question = input("\nYou: ").strip()

                    if question == "/back":
                        break

                    if question == "/clear":
                        history.clear()
                        print("Conversation history cleared.")
                        continue

                    if not question:
                        continue

                    try:

                        print("\nGenerating AI response...\n")

                        answer = suggest(
                            client,
                            report,
                            "chat",
                            question,
                            history
                        )

                        print("\nAI:", answer)

                        history.extend([
                            {"user": question},
                            {"assistant": answer}
                        ])

                        history = history[-6:]

                    except AIError as exc:

                        print(f"\nAI Error: {exc}")
                        print("Conversation history retained.")

            else:

                print("Invalid choice. Please select a number from 0 to 6.")

        except AIError as exc:

            print(f"\nAI Error: {exc}")
            print("Local analysis remains available.")