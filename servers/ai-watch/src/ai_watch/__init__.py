def main() -> None:
    """Point d'entrée de la commande `ai-watch` : lance le serveur MCP en stdio."""
    from ai_watch.server import mcp

    mcp.run()