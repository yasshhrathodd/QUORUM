"""
QUORUM — Terminal Test
────────────────────────────────────────────────────────
Runs the full consensus pipeline directly in terminal.
No dashboard, no FastAPI, no Redis needed.
Just pure agent reasoning and consensus output.

Run with:
    python test_terminal.py
"""

import asyncio
import json
import google.generativeai as genai
from config.settings import GEMINI_API_KEY, GEMINI_MODEL
from agents.personas import PERSONAS
from consensus.arbitrator import Arbitrator

genai.configure(api_key=GEMINI_API_KEY)


async def run_agent(agent_id: str, persona: str, task: str) -> dict:
    """Run a single agent and return its proposal."""
    print(f"  [{agent_id}] Thinking...")
    model = genai.GenerativeModel(GEMINI_MODEL)

    prompt = f"{persona}\n\nTask: {task}"

    try:
        response = await asyncio.to_thread(model.generate_content, prompt)
        raw = response.text.strip()

        if raw.startswith("```"):
            parts = raw.split("```")
            raw = parts[1] if len(parts) > 1 else raw
            if raw.startswith("json"):
                raw = raw[4:]

        thought = json.loads(raw.strip())
        thought["confidence"] = max(0.0, min(1.0, float(thought["confidence"])))

        proposal = {
            "agent_id"  : agent_id,
            "task"      : task,
            "answer"    : thought.get("answer", ""),
            "reasoning" : thought.get("reasoning", ""),
            "confidence": thought.get("confidence", 0.0),
            "voted_for" : None
        }

        print(f"  [{agent_id}] Done. Confidence: {proposal['confidence']}")
        return proposal

    except Exception as e:
        print(f"  [{agent_id}] ERROR: {e}")
        return {
            "agent_id"  : agent_id,
            "task"      : task,
            "answer"    : "Failed to generate response.",
            "reasoning" : str(e),
            "confidence": 0.0,
            "voted_for" : None
        }


async def run_quorum(task: str):
    print("\n" + "="*60)
    print(f"  TASK: {task}")
    print("="*60)

    print("\n[1] Broadcasting to all agents...\n")

    # Run all 5 agents in parallel
    results = await asyncio.gather(*[
        run_agent(agent_id, persona, task)
        for agent_id, persona in PERSONAS.items()
    ])

    print("\n[2] All proposals received. Running consensus...\n")

    # Feed to arbitrator
    arbitrator = Arbitrator()
    arbitrator.proposals = list(results)
    result = await arbitrator.resolve()

    # Print each agent's proposal
    print("─"*60)
    print("  AGENT PROPOSALS")
    print("─"*60)
    for p in result["all_proposals"]:
        conf = int(p["confidence"] * 100)
        survived = p in result["survivors"]
        status = "SURVIVED" if survived else "ELIMINATED"
        print(f"\n  [{p['agent_id'].upper()}] ({conf}% confidence) [{status}]")
        print(f"  Answer: {p['answer'][:120]}...")

    # Print consensus
    print("\n" + "="*60)
    if result["conflict"]:
        print("  ⚠  HIGH CONFLICT DETECTED")
    print(f"  WINNER: {result['winner']['agent_id'].upper()}")
    print(f"  SURVIVORS: {len(result['survivors'])}/5")
    print("─"*60)
    print(f"  CONSENSUS:\n  {result['consensus']}")
    print("="*60 + "\n")


async def main():
    print("\nQUORUM — Terminal Mode")
    print("Type your task and press Enter. Type 'quit' to exit.\n")

    while True:
        task = input(">> Task: ").strip()
        if task.lower() in ("quit", "exit", "q"):
            print("Shutting down QUORUM.")
            break
        if not task:
            continue
        await run_quorum(task)


if __name__ == "__main__":
    asyncio.run(main())
