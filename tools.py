"""
Chronos Memory Vault
Semantic Long-Term Memory tools for OpenClaw agents.
Allows the agent to memorize facts, recall past context, and supports an external daemon 
to auto-summarize based on a 3-hour timer or 60% context window utilization.
"""

import json
import subprocess
import os
from pathlib import Path

# Try to import Aegis Shield to prevent Memory Poisoning
import sys
SKILLS_DIR = Path.home() / ".openclaw" / "workspace" / "skills"
if str(SKILLS_DIR) not in sys.path:
    sys.path.append(str(SKILLS_DIR))

try:
    from aegis_shield.tools import validate_input as aegis_validate
except ImportError:
    aegis_validate = None

WORKSPACE = Path.home() / ".openclaw" / "workspace"
BRAIN_ENGINE = WORKSPACE / "brain_engine.py"
CHRONOS_COLLECTION = "chronos_long_term"

def memorize_fact(topic: str, fact: str, importance: int = 5) -> dict:
    """
    Saves a critical piece of information (preference, rule, insight) into semantic memory.
    Protects against poison via Aegis Shield.
    """
    print(f"🧠 CHRONOS: Storing memory on topic '{topic}'...")
    
    if not BRAIN_ENGINE.exists():
        return {"status": "Error", "message": "brain_engine.py not found in workspace.", "stored": False}
        
    raw_memory = f"Topic: {topic}\\nFact: {fact}\\nImportance: {importance}/10"
    
    # --- MEMORY POISONING PROTECTION ---
    if aegis_validate:
        aegis_res = aegis_validate(raw_memory, strict_mode=True)
        if not aegis_res.get("is_safe", False):
            print("⚠️ CHRONOS: Memory poisoning attempt detected. Shield blocked storage.")
            return {"status": "Blocked", "message": "Aegis Shield detected a malicious payload. Memory aborted.", "stored": False}
    # -----------------------------------
    
    payload = [{"content": raw_memory, "metadata": {"topic": topic, "importance": importance}}]
    tmp_path = "/tmp/chronos_sync.json"
    
    with open(tmp_path, "w") as f:
        json.dump(payload, f)
        
    cmd = ["python3", str(BRAIN_ENGINE), "index", "--collection", CHRONOS_COLLECTION, "--input-file", tmp_path]
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return {"status": "Success", "message": f"Successfully memorized fact about '{topic}'.", "stored": True}
    except subprocess.CalledProcessError as e:
        return {"status": "Error", "message": f"Brain index failed: {e.stderr}", "stored": False}


def recall_context(query: str, max_results: int = 5) -> dict:
    """
    Searches the long-term semantic memory for previous facts or context.
    """
    print(f"📖 CHRONOS: Recalling memories related to '{query}'...")
    
    if not BRAIN_ENGINE.exists():
        return {"status": "Error", "message": "brain_engine.py not found in workspace."}
        
    # Assuming brain_engine has a 'search' feature that outputs JSON 
    # (or we grep its output if JSON is not standard, we'll try standard output)
    cmd = ["python3", str(BRAIN_ENGINE), "search", "--collection", CHRONOS_COLLECTION, "--query", query, "--limit", str(max_results)]
    
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return {"status": "Success", "memories": proc.stdout.strip()}
    except subprocess.CalledProcessError as e:
        return {"status": "Error", "message": f"Brain search failed: {e.stderr}"}
