import os
import json

def run_formatter():
    print("=== Phase 1.4: SWE-bench Standard Formatting ===")
    input_file = "data/checkpoints/2_mined_tasks.json"
    output_dir = "data/tasks"
    
    if not os.path.exists(input_file):
        print("[!] Error: Mined tasks checkpoint missing. Run mine.py first.")
        return

    with open(input_file, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    if not tasks:
        print("[!] No tasks found in the JSON file. Nothing to format.")
        return

    os.makedirs(output_dir, exist_ok=True)
    print(f"[*] Converting {len(tasks)} raw tasks into SWE-bench isolated environments...")

    formatted_count = 0
    for task in tasks:
        
        task_dir = os.path.join(output_dir, task["task_id"])
        os.makedirs(task_dir, exist_ok=True)

        
        
        with open(os.path.join(task_dir, "problem.md"), "w", encoding="utf-8") as f:
            f.write(f"

        
        
        with open(os.path.join(task_dir, "gold.patch"), "w", encoding="utf-8") as f:
            f.write(task.get("gold_patch", ""))

        
        
        manifest = {
            "task_id": task["task_id"],
            "repo": task["repo"],
            "language": task["language"],
            "base_commit": task["base_commit"],
            "solution_commit": task["solution_commit"],
            "test_cmd": task["test_cmd"],
            "impacted_files": task.get("impacted_files", [])
        }
        with open(os.path.join(task_dir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=4)
            
        formatted_count += 1

    print(f"\n[+] SUCCESS: Generated {formatted_count} standardized task environments.")
    print(f"[*] Location: {os.path.abspath(output_dir)}")
    print("=== PHASE 1 COMPLETE ===")

if __name__ == "__main__":
    run_formatter()