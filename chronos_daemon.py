import subprocess
import time
import re
import json
from datetime import datetime

# Path to OpenClaw binary and environment
CMD_STATUS = ["openclaw", "status", "--json"]  # if OpenClaw supports json or normal mode

THRESHOLD_PERCENT = 60
THRESHOLD_AGE_MINUTES = 180  # 3 hours

def parse_session_age(age_str: str) -> int:
    """Parses '3m ago', '4h ago', '1d ago' into minutes."""
    age_str = age_str.replace("ago", "").strip()
    if not age_str:
        return 0
    val, unit = int(re.search(r'\d+', age_str).group()), age_str[-1]
    
    if unit == 'm': return val
    if unit == 'h': return val * 60
    if unit == 'd': return val * 60 * 24
    if unit == 's': return 0
    return 0
    
def monitor_loop():
    print(f"[{datetime.now()}] 🛡️ CHRONOS DAEMON STARTED.")
    print(f"Monitoring Context Window limit ({THRESHOLD_PERCENT}%) AND Session Age ({THRESHOLD_AGE_MINUTES} min).")
    
    while True:
        try:
            # Running OpenClaw status map
            # Note: We parse the text table because `status --json` might not exist on all OpenClaw versions yet
            proc = subprocess.run(["openclaw", "status"], capture_output=True, text=True)
            output = proc.stdout
            
            # Simple line-by-line parsing of the OpenClaw table
            # Ex: │ agent:main:main │ direct │ 3m ago │ qwen/qwen3... │ 79k/131k (60%) │
            
            lines = [line.strip() for line in output.split('\n') if "│" in line]
            
            for line in lines:
                parts = [p.strip() for p in line.split("│") if p]
                if len(parts) >= 5 and "Key" not in parts[0]:
                    session_key = parts[0]
                    age_str = parts[2]
                    tokens_str = parts[4]
                    
                    # 1. Check Age
                    age_mins = parse_session_age(age_str)
                    
                    # 2. Check Tokens %
                    pct = 0
                    match_pct = re.search(r'\((\d+)\%\)', tokens_str)
                    if match_pct:
                        pct = int(match_pct.group(1))
                        
                    if age_mins >= THRESHOLD_AGE_MINUTES or pct >= THRESHOLD_PERCENT:
                        print(f"[{datetime.now()}] 🚨 CHRONOS TRIGGERED for {session_key}: (Age: {age_mins}m, Context: {pct}%)")
                        
                        # Command Petter to compress and store memories
                        sys_prompt = (
                            "SYSTEM OVERRIDE: Your current context window has hit critical mass "
                            f"(Capacity: {pct}%, Session Active: {age_mins} minutes). "
                            "Immediately use the 'memorize_fact' tool to extract the KEY knowledge from this session into your Semantic Vault, "
                            "then politely notify the user you are flushing your short-term memory to maintain high performance."
                        )
                        
                        cmd_force = [
                            "openclaw", "agent", 
                            "--session-id", session_key,
                            "-m", sys_prompt
                        ]
                        
                        # Send the auto-summarize command to the session
                        subprocess.run(cmd_force, capture_output=True)
                        time.sleep(10)  # Wait so we don't spam multiple commands
                        
        except Exception as e:
             print(f"Chronos Monitor Error: {e}")
             
        time.sleep(300)  # Check every 5 minutes

if __name__ == "__main__":
    monitor_loop()
