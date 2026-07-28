"""
QUORUM — Entry Point
Run with: python main.py
Make sure Redis is running first.
"""

import asyncio
import uvicorn

from agents.base_agent    import BaseAgent
from agents.personas      import PERSONAS
from consensus.arbitrator import Arbitrator
from config.settings      import API_HOST, API_PORT


async def main():
    """Run agents, arbitrator, and FastAPI server in the same event loop."""

    # Import app here to avoid circular imports
    from api.server import app

    agents = [
        BaseAgent(agent_id=name, persona=prompt)
        for name, prompt in PERSONAS.items()
    ]
    arbitrator = Arbitrator()

    # Configure uvicorn to use existing event loop
    config = uvicorn.Config(app, host=API_HOST, port=API_PORT, loop="asyncio")
    server = uvicorn.Server(config)

    # Run everything together in the same event loop
    await asyncio.gather(
        server.serve(),
        *[agent.start() for agent in agents],
        arbitrator.start()
    )


if __name__ == "__main__":
    asyncio.run(main())
