
from app.agents.supervisor import SupervisorAgent
from app.agents.weather import WeatherAgent


def main():
    supervisor = SupervisorAgent()
    weather_agent = WeatherAgent()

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

        # Step 1: Supervisor classifies the query
        intent = supervisor.classify_query(user_query)

        print(
            "\n[Supervisor] Required agents:",
            intent.required_agents,
        )

        # Step 2: Route weather-only queries
        if intent.required_agents == ["weather"]:
            response = weather_agent.invoke(user_query)

        # Step 3: Handle general queries
        elif intent.required_agents == ["supervisor"]:
            response = supervisor.invoke(user_query)

        # Step 4: Other specialist workflows are not implemented yet
        else:
            response = (
                "This request requires specialist agents "
                "that are not connected yet: "
                + ", ".join(intent.required_agents)
            )

        print("\nSuper Agent:", response)


if __name__ == "__main__":
    main()
