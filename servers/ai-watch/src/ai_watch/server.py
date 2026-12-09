from mcp.server import MCPServer

# 1. Le serveur : un nom (et une version) que le client verra pendant "initialize"
mcp = MCPServer("AI Watch", version="0.1.0")


# 2. Un tool : une fonction Python normale + un décorateur
@mcp.tool()
def add(a: int, b: int) -> int:
    """Additionne deux nombres entiers."""
    return a + b


# 3. Point d'entrée : permet de lancer le serveur directement (stdio)
if __name__ == "__main__":
    mcp.run()