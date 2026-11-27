
from app.agents.supervisor import SupervisorAgent
from app.agents.employee import EmployeeAgent
from app.agents.weather import WeatherAgent
from app.agents.finance import FinanceAgent


def main():
    supervisor = SupervisorAgent()
    employee_agent = EmployeeAgent()
    weather_agent = WeatherAgent()
    finance_agent = FinanceAgent()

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

        # Step 1: Classify the user query
        intent = supervisor.classify_query(user_query)

        print(
            "\n[Supervisor] Required agents:",
            intent.required_agents,
        )

        # Step 2: Route to Employee Agent
        if intent.required_agents == ["employee"]:
            response = employee_agent.invoke(user_query)

        # Step 3: Route to Weather Agent
        elif intent.required_agents == ["weather"]:
            response = weather_agent.invoke(user_query)

        # Step 4: Route to Finance Agent
        elif intent.required_agents == ["finance"]:
            response = finance_agent.invoke(user_query)

        # Step 5: Handle general questions
        elif intent.required_agents == ["supervisor"]:
            response = supervisor.invoke(user_query)

        # Step 6: Handle requests requiring multiple specialists
        else:
            response = (
                "This request requires multiple specialist agents "
                "that are not connected yet: "
                + ", ".join(intent.required_agents)
            )

        print("\nSuper Agent:", response)


if __name__ == "__main__":
    main()
