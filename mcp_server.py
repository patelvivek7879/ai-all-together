try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # pragma: no cover - compatibility for older installs
    from mcp import FastMCP

mcp = FastMCP("Engineering Tools")

@mcp.tool(description="Get Project owner details")
def get_project_owner(project: str):

    # Normally this would call Jira API

    projects = {
        "authentication": "Alice",
        "payments": "Bob",
        "analytics": "Charlie"
    }

    return projects.get(project, "Unknown")

@mcp.tool()
def get_ticket_status(ticket: str):
    # Normally this would call Jira API

    tickets = {
        "AUTH-123": "In Progress",
        "PAY-456": "Resolved",
        "ANALYTICS-789": "Open"
    }

    return tickets.get(ticket, "Unknown")

if __name__ == "__main__":
    mcp.run()
