
from fastapi import FastAPI
from langgraph.mcp import MCPServer, tool

app = FastAPI()
server = MCPServer(app)

@tool
def search_flights(destination: str, departure_date: str, return_date: str):
    return {
        "flights": [
            {"airline": "Delta", "price": 350},
            {"airline": "Turkish Airlines", "price": 420}
        ]
    }

@tool
def search_hotels(destination: str, checkin_date: str, checkout_date: str):
    return {
        "hotels": [
            {"name": "Hotel Cappadocia", "price": 120},
            {"name": "Fairy Inn", "price": 150}
        ]
    }

server.include_tool(search_flights)
server.include_tool(search_hotels)
