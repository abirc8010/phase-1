import os
import json
from git import Repo

def infer_test_context(repo_path, language):
   
    files = os.listdir(repo_path)
    
    
    meta_map = {
        "python": ("pytest" if "pytest.ini" in files else "python -m unittest discover"),
        "typescript": ("npm test" if "package.json" in files else "jest"),
        "go": "go test ./...",
        "rust": "cargo test",
        "java": "mvn test"
    }
    return meta_map.get(language.lower(), "make test")

def extract_gold_patch(repo, commit):
    
    parent = commit.parents[0]
    diff = repo.git.diff(parent.hexsha, commit.hexsha)
    return diff

def mine_complex_tasks(repo_data):
    repo_path = repo_data.get("local_path")
    if not repo_path:
        safe_name = repo_data["repo_id"].replace("/", "_")
        repo_path = os.path.join("data/repos", safe_name)
    language = repo_data["language"]
    
    print(f"[*] Mining {repo_data['repo_id']}...")
    repo = Repo(repo_path)
    tasks = []

    
    for commit in repo.iter_commits('HEAD', max_count=500):
        
        
        msg = commit.message.lower()
        if any(word in msg for word in ["fix", "bug", "feature", "resolve", "gh-"]):
            
            if len(commit.parents) > 0:
                parent = commit.parents[0]
                diff_index = parent.diff(commit)
                changed_files = [item.a_path for item in diff_index if item.a_path]
                
                
                
                if len(changed_files) >= 2:
                    tasks.append({
                        "task_id": f"{repo_data['repo_id'].replace('/', '_')}_{commit.hexsha[:8]}",
                        "repo": repo_data["repo_id"],
                        "language": language,
                        "base_commit": parent.hexsha,
                        "solution_commit": commit.hexsha,
                        "instruction": commit.message.split('\n')[0],
                        "gold_patch": extract_gold_patch(repo, commit),
                        "test_cmd": infer_test_context(repo_path, language),
                        "impacted_files": changed_files
                    })
                    
        
        if len(tasks) >= 10:
            break
            
    return tasks

def run_extraction_phase():
    print("=== Phase 1.3: Deep Mining & Gold Patch Extraction ===")
    checkpoint_in = "data/checkpoints/1_targets.json"
    checkpoint_out = "data/checkpoints/2_mined_tasks.json"
    
    if not os.path.exists(checkpoint_in):
        print("[!] Discovery checkpoint missing.")
        return

    with open(checkpoint_in, "r") as f:
        repos = [r for r in json.load(f) if r.get("status") == "cloned"]

    all_tasks = []
    for repo_info in repos:
        found = mine_complex_tasks(repo_info)
        all_tasks.extend(found)
        print(f"    [+] Found {len(found)} complex tasks in {repo_info['repo_id']}")

    with open(checkpoint_out, "w", encoding="utf-8") as f:
        json.dump(all_tasks, f, indent=4)

    print(f"\n[!] Mining Complete. Total Tasks Extracted: {len(all_tasks)}")
    print(f"[*] Saved to: {checkpoint_out}")

if __name__ == "__main__":
    run_extraction_phase()