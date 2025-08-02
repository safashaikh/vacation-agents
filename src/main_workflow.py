from typing import Annotated
from langgraph.prebuilt import InjectedState, create_react_agent
from langgraph.graph import StateGraph
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langchain.agents import AgentType, initialize_agent
from langchain.prompts import ChatPromptTemplate

# Load tools from remote MCP server
client = MultiServerMCPClient(
    {
        "vcay": {
            # make sure you start your weather server on port 8000
            "url": "http://localhost:8000/mcp/",
            "transport": "streamable_http",
        }
    }
)

tools = client.get_tools()
model = ChatOpenAI(model="gpt-4")

# --- Flight Booking Agent ---
def flight_agent(state: Annotated[dict, InjectedState]):
    user_input = state["input"]
    budget = state.get("budget")

    flight_tool = [t for t in tools if t.name == "search_flights"]
    agent = initialize_agent(
        tools=flight_tool,
        llm=model,
        agent=AgentType.OPENAI_FUNCTIONS,
        verbose=True
    )

    result = agent.invoke(user_input).content
    if budget:
        # naive price filter: only return if below budget
        if "price" in result:
            if float(result["price"]) > float(budget) * 0.6:
                return "Flights are over budget. Please refine your dates or consider cheaper airlines."
    return {"flight_result": result}

# --- Hotel Booking Agent ---
def hotel_agent(state: Annotated[dict, InjectedState]):
    user_input = state["input"]
    budget = state.get("budget")

    hotel_tool = [t for t in tools if t.name == "search_hotels"]
    agent = initialize_agent(
        tools=hotel_tool,
        llm=model,
        agent=AgentType.OPENAI_FUNCTIONS,
        verbose=True,
    )

    result = agent.invoke(user_input).content
    if budget:
        if "price" in result:
            if float(result["price"]) > float(budget) * 0.4:
                return "Hotels are over budget. Please try a shorter stay or different location."
    return {"hotel_result": result}


# --- Agent Tool Wrappers ---
agent_tools = [flight_agent, hotel_agent]

# --- Supervisor Agent ---
supervisor = create_react_agent(model, agent_tools)

# --- Confirm With User Step ---
def confirm_choice(state: dict):
    flight = state.get("flight_result")
    hotel = state.get("hotel_result")

    prompt = ChatPromptTemplate.from_template(
        """Here are the booking options:
        
Flights: {flight}
Hotels: {hotel}

Do you want to confirm these bookings? Reply 'yes' or 'no'.
"""
    )
    msg = prompt.format_messages(flight=flight, hotel=hotel)
    result = model.invoke(msg).content.lower()

    if "yes" in result:
        return {"confirmed": True}
    else:
        return {"confirmed": False}

# --- Graph Nodes ---
graph = StateGraph(dict)

graph.add_node("Supervisor", supervisor)
graph.add_node("FlightAgent", flight_agent)
graph.add_node("HotelAgent", hotel_agent)
graph.add_node("Confirm", confirm_choice)

# --- Define Paths ---
graph.set_entry_point("Supervisor")

graph.add_edge("Supervisor", "FlightAgent")
graph.add_edge("FlightAgent", "HotelAgent")
graph.add_edge("HotelAgent", "Confirm")

graph.add_conditional_edges("Confirm", lambda x: "END" if x["confirmed"] else "Supervisor")

graph.set_finish_point("Confirm")

compiled = graph.compile()

if __name__ == "__main__":
    user_input = {
        "input": "Plan a trip to Istanbul from Sep 10 to Sep 20.",
        "budget": 1000  # total combined budget
    }

    result = compiled.invoke(user_input)
    print("\n✅ Final Result:\n", result)

