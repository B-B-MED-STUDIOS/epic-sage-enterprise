from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import hashlib
import random
import asyncio
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Literal
import uuid
from datetime import datetime, timezone, timedelta

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

# MongoDB — env only. Defaults allow a local smoke-test boot without MongoDB;
# DB-backed routes fail gracefully until MongoDB is reachable.
mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
db_name = os.environ.get("DB_NAME", "bbmeds")
if "MONGO_URL" not in os.environ:
    logging.getLogger(__name__).warning(
        "MONGO_URL not set; defaulting to mongodb://localhost:27017 "
        "(DB-backed routes will fail until MongoDB is reachable)")
client = AsyncIOMotorClient(mongo_url)
db = client[db_name]

EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY")

app = FastAPI(title="BUILTBY M.E.D Studios — Sovereign Systems API")
api_router = APIRouter(prefix="/api")

# =========================
# Models
# =========================
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PilotIntake(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    organisation: str
    contact_name: str
    role: str
    email: str
    sector: str  # gov / defence / health / critical-infra / other
    interest: List[str] = []
    timeline: Optional[str] = None
    classification_brief: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PilotIntakeCreate(BaseModel):
    organisation: str
    contact_name: str
    role: str
    email: str
    sector: str
    interest: List[str] = []
    timeline: Optional[str] = None
    classification_brief: str


class ChatRequest(BaseModel):
    session_id: str
    provider: Literal["openai", "anthropic", "gemini"]
    model: str
    message: str
    system_prompt: Optional[str] = None


class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    role: Literal["user", "agent"]
    provider: Optional[str] = None
    model: Optional[str] = None
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# =========================
# Routes — System / Health
# =========================
@api_router.get("/")
async def root():
    return {
        "service": "BUILTBY M.E.D Studios",
        "status": "OK",
        "doctrine": "Sovereign by design. Audit by default. Long-horizon by intent.",
        "abn": "32 328 806 584",
    }


# =========================
# Routes — Pilot Intake
# =========================
@api_router.post("/pilot-intake", response_model=PilotIntake)
async def submit_pilot_intake(payload: PilotIntakeCreate):
    record = PilotIntake(**payload.model_dump())
    doc = record.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.pilot_intake.insert_one(doc)
    return record


@api_router.get("/pilot-intake", response_model=List[PilotIntake])
async def list_pilot_intake():
    rows = await db.pilot_intake.find({}, {"_id": 0}).sort("created_at", -1).to_list(200)
    for r in rows:
        if isinstance(r.get("created_at"), str):
            r["created_at"] = datetime.fromisoformat(r["created_at"])
    return rows


# =========================
# Routes — EPIC Console metrics (simulated demo data)
# =========================
# Demo data: these endpoints return seeded/simulated values for the website
# demos, not live telemetry. Every response carries data_source="simulated"
# so nothing downstream mistakes it for a real deployment.
@api_router.get("/epic/metrics")
async def epic_metrics():
    now = datetime.now(timezone.utc)
    # deterministic seed per minute so values drift but feel "live"
    random.seed(int(now.timestamp() // 5))
    return {
        "data_source": "simulated",
        "timestamp": now.isoformat(),
        "sys_auth": "OK",
        "uptime_days": 1287,
        "p95_latency_ms": round(140 + random.random() * 45, 1),
        "throughput_rps": int(8200 + random.random() * 1800),
        "active_agents": int(46 + random.random() * 12),
        "compliance_score": round(96.4 + random.random() * 3.4, 2),
        "open_directives": int(2 + random.random() * 4),
        "audit_chain_height": 824119 + int(random.random() * 50),
        "regions": [
            {"code": "NSW.HV", "label": "Hunter Valley", "agents": 14, "status": "GREEN"},
            {"code": "NSW.NCL", "label": "Newcastle Metro", "agents": 9, "status": "GREEN"},
            {"code": "NSW.SYD", "label": "Sydney", "agents": 7, "status": "AMBER"},
            {"code": "ACT.CBR", "label": "Canberra", "agents": 6, "status": "GREEN"},
            {"code": "QLD.BNE", "label": "Brisbane", "agents": 5, "status": "GREEN"},
            {"code": "VIC.MEL", "label": "Melbourne", "agents": 4, "status": "GREEN"},
        ],
        "decisions_last_60m": int(118 + random.random() * 40),
        "overrides_last_60m": int(random.random() * 3),
    }


# =========================
# Routes — WORLDVIEW nodes
# =========================
@api_router.get("/worldview/nodes")
async def worldview_nodes():
    base = [
        {"id": "N-001", "label": "Hunter Region HQ", "x": 78, "y": 38, "type": "HQ", "status": "GREEN"},
        {"id": "N-002", "label": "Newcastle Port", "x": 80, "y": 41, "type": "INFRA", "status": "GREEN"},
        {"id": "N-003", "label": "Williamtown Defence", "x": 81, "y": 39, "type": "DEFENCE", "status": "AMBER"},
        {"id": "N-004", "label": "Sydney CBD", "x": 79, "y": 49, "type": "OPS", "status": "GREEN"},
        {"id": "N-005", "label": "Canberra Federal", "x": 74, "y": 56, "type": "GOV", "status": "GREEN"},
        {"id": "N-006", "label": "Brisbane LHD", "x": 81, "y": 21, "type": "HEALTH", "status": "GREEN"},
        {"id": "N-007", "label": "Melbourne Ops", "x": 64, "y": 70, "type": "OPS", "status": "GREEN"},
        {"id": "N-008", "label": "Perth Western Gate", "x": 18, "y": 55, "type": "INFRA", "status": "GREEN"},
        {"id": "N-009", "label": "Adelaide Logistics", "x": 53, "y": 62, "type": "INFRA", "status": "AMBER"},
        {"id": "N-010", "label": "Darwin Northern Edge", "x": 47, "y": 12, "type": "DEFENCE", "status": "GREEN"},
        {"id": "N-011", "label": "Hobart Antarctic Gate", "x": 71, "y": 88, "type": "INFRA", "status": "GREEN"},
        {"id": "N-012", "label": "Hunter Energy Network", "x": 76, "y": 36, "type": "ENERGY", "status": "GREEN"},
    ]
    random.seed(int(datetime.now(timezone.utc).timestamp() // 7))
    for n in base:
        n["throughput"] = int(120 + random.random() * 980)
        n["last_sync_s"] = int(random.random() * 14)
    return {"data_source": "simulated",
            "generated_at": datetime.now(timezone.utc).isoformat(), "nodes": base}


# =========================
# Routes — S.A.G.E audit ledger
# =========================
AUDIT_ACTIONS = [
    ("POLICY.DEPLOY", "S.A.G.E"),
    ("DIRECTIVE.SIGN", "S.A.G.E"),
    ("AGENT.SPAWN", "EPIC.OS"),
    ("AGENT.RETIRE", "EPIC.OS"),
    ("PATTERN.DETECT", "EPIC"),
    ("THRESHOLD.BREACH", "EPIC"),
    ("OVERRIDE.HUMAN", "OPERATOR"),
    ("AUDIT.SEAL", "S.A.G.E"),
    ("NODE.SYNC", "WORLDVIEW"),
    ("FLOW.RECOMPUTE", "FLOWGRAPH"),
    ("ROBOT.HEARTBEAT", "UNI-SYSTEM"),
    ("FIELD.CAPTURE", "WALK-2-MAP"),
]
AUDIT_REGIONS = ["NSW.HV", "NSW.SYD", "ACT.CBR", "QLD.BNE", "VIC.MEL", "WA.PER", "SA.ADL", "NT.DRW", "TAS.HBA"]


def _build_audit_seed():
    # Deterministic-ish ledger so it looks operational
    random.seed(42)
    base_time = datetime.now(timezone.utc) - timedelta(hours=18)
    chain = []
    prev_hash = "GENESIS::SAGE::0000000000000000"
    for i in range(48):
        action, agent = random.choice(AUDIT_ACTIONS)
        region = random.choice(AUDIT_REGIONS)
        ts = base_time + timedelta(minutes=i * 22 + random.randint(0, 8))
        payload = f"{ts.isoformat()}|{action}|{agent}|{region}|{prev_hash}"
        h = hashlib.sha256(payload.encode()).hexdigest()
        chain.append({
            "height": 824071 + i,
            "ts": ts.isoformat(),
            "action": action,
            "agent": agent,
            "region": region,
            "hash": h[:24].upper(),
            "prev_hash": prev_hash[:24],
            "sealed": True,
        })
        prev_hash = h
    return chain


_AUDIT_CACHE = _build_audit_seed()


@api_router.get("/sage/audit")
async def sage_audit(limit: int = 30):
    chain = list(reversed(_AUDIT_CACHE))[:limit]
    return {"count": len(chain), "verified": True, "ledger": chain,
            "data_source": "simulated"}


# =========================
# Routes — Multi-LLM Chat
# =========================
SYSTEM_PROMPT_DEFAULT = (
    "You are the BUILTBY M.E.D Studios sovereign systems agent. "
    "You represent the studio's doctrine of sovereign-by-design, audit-by-default, "
    "long-horizon digital resilience for Australian government, defence, and critical infrastructure. "
    "Studio HQ: Hunter Region, NSW. Founder: Matt Eric Dowley. ABN 32 328 806 584. "
    "Platforms: EPIC (Ethical Predictive Intelligence Core), S.A.G.E (Sovereign Autonomous Governance Engine), "
    "EPIC.OS (multi-agent OS), WORLDVIEW (national situational awareness), UNI-SYSTEM/UNI-BALL/UNI-BOB (sovereign robotics), "
    "Walk-2-Map, CivicLens, SPMD. "
    "Answer in a precise, editorial, sovereign-government tone. Avoid hype. Be specific. Keep answers under 220 words."
)


async def _save_message(session_id: str, role: str, content: str, provider: str = None, model: str = None):
    msg = ChatMessage(session_id=session_id, role=role, provider=provider, model=model, content=content)
    doc = msg.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.chat_messages.insert_one(doc)
    return msg


@api_router.post("/chat")
async def chat(req: ChatRequest):
    if not EMERGENT_LLM_KEY:
        raise HTTPException(status_code=500, detail="LLM key not configured")

    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM library unavailable: {e}")

    await _save_message(req.session_id, "user", req.message)

    system_prompt = req.system_prompt or SYSTEM_PROMPT_DEFAULT
    try:
        chat_client = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=req.session_id,
            system_message=system_prompt,
        ).with_model(req.provider, req.model)

        # Pull prior session history (last 12) to give continuity
        history = await db.chat_messages.find(
            {"session_id": req.session_id}, {"_id": 0}
        ).sort("created_at", -1).to_list(12)
        history = list(reversed(history))

        user_msg = UserMessage(text=req.message)
        response_text = await chat_client.send_message(user_msg)
    except Exception as e:
        logger.exception("LLM call failed")
        raise HTTPException(status_code=502, detail=f"LLM call failed: {e}")

    agent_msg = await _save_message(
        req.session_id, "agent", response_text, provider=req.provider, model=req.model
    )

    return {
        "session_id": req.session_id,
        "provider": req.provider,
        "model": req.model,
        "reply": response_text,
        "message_id": agent_msg.id,
    }


@api_router.get("/chat/history/{session_id}")
async def chat_history(session_id: str, limit: int = 50):
    rows = await db.chat_messages.find(
        {"session_id": session_id}, {"_id": 0}
    ).sort("created_at", 1).to_list(limit)
    for r in rows:
        if isinstance(r.get("created_at"), str):
            try:
                r["created_at"] = datetime.fromisoformat(r["created_at"]).isoformat()
            except Exception:
                pass
    return {"session_id": session_id, "messages": rows}


# =========================
# Routes — Platform manifest
# =========================
@api_router.get("/platforms")
async def platforms():
    return {
        "platforms": [
            {"code": "EPIC", "name": "EPIC\u2122", "tagline": "Ethical Predictive Intelligence Core",
             "summary": "Interpretable, auditable, policy-aligned decision intelligence."},
            {"code": "SAGE", "name": "S.A.G.E\u2122", "tagline": "Sovereign Autonomous Governance Engine",
             "summary": "Policy lifecycle, compliance and audit operations as native primitives."},
            {"code": "EPICOS", "name": "EPIC.OS\u2122", "tagline": "AI-Native Multi-Agent Operating System",
             "summary": "Runtime orchestration, agent registration, inter-agent protocol (EAMP)."},
            {"code": "WORLDVIEW", "name": "WORLDVIEW\u2122", "tagline": "National Situational Awareness",
             "summary": "Real-time geospatial intelligence, compliance, and decision support."},
            {"code": "FLOWGRAPH", "name": "National Flow Graph", "tagline": "Infrastructure Modelling",
             "summary": "Network topology, scenario simulation, predictive resilience."},
            {"code": "UNISYS", "name": "UNI-SYSTEM\u2122", "tagline": "Sovereign Robotics Architecture",
             "summary": "Unified hardware/software stack: SCROSS + EPIC.OS + WORLDVIEW + Flow Graph."},
            {"code": "UNIBALL", "name": "UNI-BALL\u2122", "tagline": "Autonomous Field Unit",
             "summary": "Mobile, sensor-rich field robotics for civic inspection and response."},
            {"code": "UNIBOB", "name": "UNI-BOB\u2122", "tagline": "Embedded Cognitive Engine",
             "summary": "Operator-safe reasoning and human-aligned interaction for UNI-BALL."},
            {"code": "W2M", "name": "Walk-2-Map\u2122", "tagline": "Field-Layer Digital Twin",
             "summary": "Ground-truth capture feeding WORLDVIEW and the National Flow Graph."},
            {"code": "CIVICLENS", "name": "CivicLens", "tagline": "Policy Transparency Platform",
             "summary": "Structured community engagement and real-time policy visibility."},
            {"code": "SPMD", "name": "SPMD", "tagline": "Predictive Mission Deployment",
             "summary": "Multi-agent mission coordination for emergency, defence, infrastructure."},
        ]
    }


# =========================
# App wiring
# =========================
app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get(
        "CORS_ORIGINS", "http://localhost:3000,http://localhost:8001"
    ).split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
