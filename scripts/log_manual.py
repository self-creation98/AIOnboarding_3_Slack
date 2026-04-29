import argparse
import json
import os
import time

def log_usage(tool, prompt):
    log_dir = ".ai-log"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "session.jsonl")
    
    entry = {
        "timestamp": int(time.time()),
        "tool": tool,
        "prompt": prompt
    }
    
    with open(log_file, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Logged AI usage for {tool}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tool", required=True)
    parser.add_argument("--prompt", required=True)
    args = parser.parse_args()
    log_usage(args.tool, args.prompt)
