# QUORUM
### Distributed Multi-Agent Consensus System

> Many voices. One truth.

QUORUM is a distributed AI system where multiple independent agents receive the same task, reason in isolation using different personas, and converge on a verified consensus answer through a voting mechanism — with no central orchestrator.

---

## Architecture

```
User Input
     ↓
Task Broadcaster (Redis)
     ↓
┌──────────────────────────────────────┐
│  Planner  Critic  Validator          │
│  Ethicist  Synthesizer               │
│  (all receive same task, think solo) │
└──────────────────────────────────────┘
     ↓
Arbitrator (Raft-inspired consensus)
     ↓
Final Verified Output
     ↓
Live Dashboard (WebSocket)
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Reasoning | Google Gemini API |
| Inter-Agent Messaging | Redis Pub/Sub |
| Consensus | Raft-inspired voting |
| Shared Memory | ChromaDB |
| API | FastAPI + WebSockets |
| Dashboard | Vanilla HTML/JS |

---

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/yasshhrathodd/quorum
cd quorum

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
cp .env.example .env
# Add your GEMINI_API_KEY to .env

# 4. Start Redis (separate terminal)
redis-server

# 5. Run QUORUM
python main.py

# 6. Open dashboard
# http://localhost:8000
```

---

## Agent Personas

| Agent | Role |
|---|---|
| Planner | Optimistic, proposes bold solutions |
| Critic | Skeptical, finds flaws and risks |
| Validator | Neutral, verifies facts and logic |
| Ethicist | Evaluates moral and safety implications |
| Synthesizer | Finds common ground, acts as tiebreaker |

---

## Consensus Algorithm

**Round 1** — Any proposal with confidence below threshold (0.5) is eliminated.

**Round 2** — Surviving agents vote on each other's proposals. Majority wins. Tie → Synthesizer's answer is used.

**Conflict Detection** — If confidence spread across agents exceeds 0.4, a HIGH CONFLICT flag is raised and logged.

---

## Built by
Yash | BTech Computer Technology | 2028
GitHub: github.com/yasshhrathodd
