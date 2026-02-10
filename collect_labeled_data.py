import argparse
import time
import subprocess
import pandas as pd
import os
from feature_extractor import AuditFeatureExtractor

def collect_data(label, duration, script_name="ultimate_safe_malicious.py", output_file="labeled_data.csv"):
    extractor = AuditFeatureExtractor()
    data_points = []
    
    print(f"[*] Starting Data Collection for LABEL={label}...")
    print(f"[*] Duration: {duration} seconds")
    
    # Start tailing audit.log
    # We use tail -f -n 0 to only get NEW lines
    proc = subprocess.Popen(['tail', '-F', '-n', '0', '/var/log/audit/audit.log'], 
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    start_time = time.time()
    
    # If Label=1 (Malicious), launch the attack script
    attack_proc = None
    if label == 1:
        print(f"[!] Launching Attack Simulation: {script_name}...")
        # Assume venv python is available or use system python if compatible
        import sys
        if os.path.exists(script_name):
             attack_proc = subprocess.Popen([sys.executable, script_name])
        else:
             print(f"Error: Script {script_name} not found!")
             return
    
    try:
        buffer = []
        last_flush = time.time()
        
        while time.time() - start_time < duration:
            line = proc.stdout.readline()
            if line:
                buffer.append(line)
            
            # Process every 1 second
            if time.time() - last_flush >= 1.0:
                if buffer:
                    features = extractor.process_window(buffer)
                    features['label'] = label
                    data_points.append(features)
                    buffer = [] # Clear buffer
                    print(f"Captured window: {features['syscall_rate']} syscalls")
                last_flush = time.time()
                
    except KeyboardInterrupt:
        print("\nStopping collection...")
    finally:
        proc.terminate()
        if attack_proc:
            print("[!] Stopping Attack Simulation...")
            attack_proc.terminate()
            # Clean up dummy files if any remain
            subprocess.run(['rm', '-rf', 'dummy_files'])
            
    # Save to CSV
    df = pd.DataFrame(data_points)
    
    # Append if file exists, else create
    if os.path.exists(output_file):
        df.to_csv(output_file, mode='a', header=False, index=False)
        print(f"[+] Appended {len(df)} rows to {output_file}")
    else:
        df.to_csv(output_file, index=False)
        print(f"[+] Created {output_file} with {len(df)} rows")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", type=int, required=True, choices=[0, 1], help="0 for Normal, 1 for Malicious")
    parser.add_argument("--duration", type=int, default=60, help="Duration in seconds")
    parser.add_argument("--script", type=str, default="ultimate_safe_malicious.py", help="Path to attack script (for label 1)")
    args = parser.parse_args()
    
    collect_data(args.label, args.duration, args.script)
