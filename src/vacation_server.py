from fastmcp import FastMCP
import random

mcp = FastMCP("Vacation Server 🚀")

@mcp.tool
def search_flights(origin: str, destination: str, depart_date: str, return_date: str) -> list:
    """Fetch flights based on user input"""
    return [
        {
            "flight_id": f"FL{100+i}",
            "origin": origin,
            "destination": destination,
            "depart": depart_date,
            "return": return_date,
            "price": random.randint(200, 500),
            "airline": random.choice(["Delta", "United", "American"]),
            "details": f"{origin} ➝ {destination} | {depart_date} – {return_date}"
        } for i in range(5)
    ]

@mcp.tool
def search_hotels(destination: str, checkin: str, checkout: str, room_type: str) -> list:
    """Fetch hotels based on user input"""
    return [
        {
            "hotel_id": f"HT{200+i}",
            "destination": destination,
            "checkin": checkin,
            "checkout": checkout,
            "price": random.randint(300, 700),
            "name": random.choice(["Hilton", "Marriott", "Hyatt"]),
            "details": f"{room_type} in {destination}, {checkin}–{checkout}"
        } for i in range(5)
    ]

if __name__ == "__main__":
    mcp.run()