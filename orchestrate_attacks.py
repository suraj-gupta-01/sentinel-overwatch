"""
ATTACK ORCHESTRATOR
===================
Runs a 10-minute attack sequence for training data collection.

Sequence:
1. Ransomware (1.5 mins)
2. Fork Bomb (1.5 mins)
3. Crypto Miner (1.5 mins)
4. Privilege Escalation (1.5 mins)
5. Reverse Shell (1.5 mins)
6. Data Exfiltration (1.5 mins)
7. ALL ATTACKS PARALLEL (1.0 min)

Total Duration: 10 minutes (600 seconds)
"""
import os
import time
import subprocess
import yaml # Not used but good practice
from multiprocessing import Process

# List of attack scripts
ATTACKS = [
    "attacks/sim_ransomware.py",
    "attacks/sim_forkbomb.py",
    "attacks/sim_cryptominer.py",
    "attacks/sim_privesc.py",
    "attacks/sim_reverseshell.py",
    "attacks/sim_data_exfil.py"
]

def run_script(script_path, duration):
    """Run a single script for a specified duration"""
    print(f"\n[*] Starting {script_path} for {duration} seconds...")
    try:
        # Start process
        proc = subprocess.Popen(["python3", script_path])
        time.sleep(duration)
        proc.terminate()
        proc.wait()
        print(f"[*] Stopped {script_path}")
    except Exception as e:
        print(f"[!] Error running {script_path}: {e}")

def run_all_parallel(duration):
    """Run all attacks in parallel"""
    print(f"\n[!!!] STARTING ALL ATTACKS IN PARALLEL for {duration} seconds...")
    procs = []
    
    for script in ATTACKS:
        try:
            p = subprocess.Popen(["python3", script])
            procs.append(p)
        except Exception as e:
            print(f"[!] Error starting {script}: {e}")
            
    time.sleep(duration)
    
    print("[*] Stopping all parallel attacks...")
    for p in procs:
        p.terminate()
        p.wait()

def main():
    print("="*60)
    print("ATTACK ORCHESTRATION SEQUENCER")
    print("Total Duration: 10 Minutes")
    print("="*60)
    
    # Phase 1: Sequential Execution (1.5 mins each = 90s)
    # 6 attacks * 1.5 = 9 mins
    SEQ_DURATION = 90 
    
    for script in ATTACKS:
        run_script(script, SEQ_DURATION)
        # Small cooldown between switches
        time.sleep(2)
        
    # Phase 2: Parallel Chaos (1 min)
    PARALLEL_DURATION = 60
    run_all_parallel(PARALLEL_DURATION)
    
    print("\n[+] Orchestration Complete.")

if __name__ == "__main__":
    main()
