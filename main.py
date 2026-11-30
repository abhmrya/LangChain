
from app.agents.supervisor import SupervisorAgent
from app.agents.employee import EmployeeAgent
from app.agents.weather import WeatherAgent
from app.agents.finance import FinanceAgent
from app.agents.knowledge import KnowledgeAgent


def main():
    # Initialize the Supervisor and specialist agents.
    supervisor = SupervisorAgent()
    employee_agent = EmployeeAgent()
    weather_agent = WeatherAgent()
    finance_agent = FinanceAgent()
    knowledge_agent = KnowledgeAgent()

    print("Enterprise AI Super Agent")
    print("Type 'exit' to quit.")

    while True:
        user_query = input("\nYou: ").strip()

        if user_query.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not user_query:
            print("Please enter a question.")
            continue

        # Store document sources when the Knowledge Agent responds.
        sources = []

        # Step 1: Classify the user query.
        intent = supervisor.classify_query(user_query)

        print(
            "\n[Supervisor] Required agents:",
            intent.required_agents,
        )

        # Step 2: Route to Employee Agent.
        if intent.required_agents == ["employee"]:
            response = employee_agent.invoke(user_query)

        # Step 3: Route to Weather Agent.
        elif intent.required_agents == ["weather"]:
            response = weather_agent.invoke(user_query)

        # Step 4: Route to Finance Agent.
        elif intent.required_agents == ["finance"]:
            response = finance_agent.invoke(user_query)

        # Step 5: Route to Knowledge Agent.
        elif intent.required_agents == ["knowledge"]:
            result = knowledge_agent.answer(user_query)

            response = result["answer"]
            sources = result["sources"]

        # Step 6: Handle general questions.
        elif intent.required_agents == ["supervisor"]:
            response = supervisor.invoke(user_query)

        # Step 7: Handle requests requiring multiple specialists.
        else:
            response = (
                "This request requires multiple specialist agents "
                "that are not connected yet: "
                + ", ".join(intent.required_agents)
            )

        print("\nSuper Agent:", response)

        # Step 8: Display document sources when available.
        if sources:
            print("\nKnowledge Sources:")

            for source in sources:
                print(
                    f"- File: {source['source']} | "
                    f"Page: {source['page']}"
                )


if __name__ == "__main__":
    main()
