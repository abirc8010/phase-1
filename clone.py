import os
import json
import concurrent.futures
from git import Repo, GitCommandError, RemoteProgress
from tqdm import tqdm

class TqdmProgress(RemoteProgress):
    def __init__(self, repo_name, position):
        super().__init__()
        self.pbar = tqdm(
            total=100, 
            desc=f" {repo_name[:20]:<20}", 
            position=position, 
            leave=False,
            bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [%]'
        )
        self.last_step = 0

    def update(self, op_code, cur_count, max_count=None, message=''):
        if max_count:
            current_pct = int(cur_count / max_count * 100)
            if current_pct > self.last_step:
                self.pbar.update(current_pct - self.last_step)
                self.last_step = current_pct
                
    def finish(self):
        self.pbar.close()

def clone_repository(repo_info):
    repo_data, position = repo_info
    repo_name = repo_data["repo_id"]
    repo_url = repo_data["url"]
    safe_name = repo_name.replace("/", "_")
    target_dir = os.path.join("data/repos", safe_name)

    
    if os.path.exists(target_dir) and len(os.listdir(target_dir)) > 0:
        repo_data["status"] = "cloned"
        repo_data["local_path"] = target_dir
        return repo_data

    progresser = TqdmProgress(repo_name, position)
    
    try:
        Repo.clone_from(repo_url, target_dir, progress=progresser)
        repo_data["status"] = "cloned"
        repo_data["local_path"] = target_dir
    except GitCommandError:
        repo_data["status"] = "failed"
    finally:
        progresser.finish()
        
    return repo_data

def process_clones():
    print("=== Phase 1.2: Asynchronous Ingestion (Bulletproof) ===")
    checkpoint_file = "data/checkpoints/1_targets.json"
    
    with open(checkpoint_file, "r") as f:
        targets = json.load(f)

    tasks = [(target, i + 1) for i, target in enumerate(targets)]

    
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        
        future_to_repo = {executor.submit(clone_repository, task): task for task in tasks}
        
        
        for future in concurrent.futures.as_completed(future_to_repo):
            updated_repo = future.result()
            
            
            for i, t in enumerate(targets):
                if t["repo_id"] == updated_repo["repo_id"]:
                    targets[i] = updated_repo
                    break
            
            
            with open(checkpoint_file, "w", encoding="utf-8") as f:
                json.dump(targets, f, indent=4)
        
    print("\n" * (len(targets) + 1)) 
    print("=== Ingestion Complete! ===")

if __name__ == "__main__":
    process_clones()