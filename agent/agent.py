import time
import requests
import platform
import uuid
import os
import subprocess
import json
import sys

# Flush stdout automatically
sys.stdout.reconfigure(line_buffering=True)

# Configuration
BACKEND_URL = os.getenv("AGENT_BACKEND_URL", "http://localhost:8000")
POLL_INTERVAL = int(os.getenv("AGENT_POLL_INTERVAL", "10"))
AGENT_ID_FILE = "agent_id.txt"

def get_agent_id():
    if os.path.exists(AGENT_ID_FILE):
        with open(AGENT_ID_FILE, "r") as f:
            return f.read().strip()
    new_id = str(uuid.uuid4())
    with open(AGENT_ID_FILE, "w") as f:
        f.write(new_id)
    return new_id

AGENT_ID = get_agent_id()

def register():
    payload = {
        "id": AGENT_ID,
        "hostname": platform.node(),
        "ip": "1.1.1.1", # TODO: Get real IP
        "os": f"{platform.system()} {platform.release()}"
    }
    try:
        print(f"[*] Registering Agent {AGENT_ID} to {BACKEND_URL}...")
        res = requests.post(f"{BACKEND_URL}/agent/register", json=payload)
        if res.status_code == 200:
            print("[+] Registration successful.")
            return True
        else:
            print(f"[-] Registration failed: {res.text}")
            return False
    except Exception as e:
        print(f"[-] Connection error: {e}")
        return False

def execute_task(task):
    print(f"[*] Recieved Task: {task}")
    task_id = task['id']
    script_name = task['script']
    
    script_path = os.path.join("hardening", script_name)
    
    if not os.path.exists(script_path):
        return "FAILURE", "Script not found locally."
    
    try:
        # Execute script
        result = subprocess.run([script_path], capture_output=True, text=True, shell=True)
        status = "SUCCESS" if result.returncode == 0 else "FAILURE"
        log = result.stdout + "\n" + result.stderr
        return status, log
    except Exception as e:
        return "FAILURE", str(e)


def run_compliance_checks():
    """Runs all scripts in checks/ and reports status."""
    checks_dir = "checks"
    results = {}
    passed_count = 0
    total_count = 0

    if not os.path.isdir(checks_dir):
        return

    for script in os.listdir(checks_dir):
        if script.endswith(".sh"):
            total_count += 1
            script_path = os.path.join(checks_dir, script)
            try:
                subprocess.check_call([script_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                results[script] = True
                passed_count += 1
            except subprocess.CalledProcessError:
                results[script] = False
            except Exception as e:
                print(f"[-] Check error {script}: {e}")
                results[script] = False
    
    score = int((passed_count / total_count) * 100) if total_count > 0 else 0
    
    try:
        payload = {
            "id": AGENT_ID,
            "compliance_score": score,
            "compliance_detail": results
        }
        res = requests.post(f"{BACKEND_URL}/agent/compliance", json=payload)
        if res.status_code == 200:
            print(f"[*] Compliance Report Sent: {score}%")
    except Exception:
        pass

def poll_for_tasks():
    try:
        res = requests.post(f"{BACKEND_URL}/agent/heartbeat", json={"id": AGENT_ID})
        if res.status_code == 200:
            data = res.json()
            tasks = data.get("tasks", [])
            for task in tasks:
                status, log = execute_task(task)
                
                # Report back
                report = {
                    "id": AGENT_ID,
                    "task_id": task['id'],
                    "status": status,
                    "log": log
                }
                requests.post(f"{BACKEND_URL}/agent/report", json=report)
                print(f"[*] Reported task {task['id']}: {status}")
    except Exception as e:
        print(f"[-] Poll error: {e}")

if __name__ == "__main__":
    print("--- 0xArmor Agent Starting ---")
    time.sleep(5) 
    
    while not register():
        time.sleep(5)
    
    last_check_time = 0
    check_interval = 60 

    while True:
        try:
            poll_for_tasks()

            if time.time() - last_check_time > check_interval:
                run_compliance_checks()
                last_check_time = time.time()
                
            time.sleep(POLL_INTERVAL)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(POLL_INTERVAL)
