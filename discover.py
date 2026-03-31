import os
import json
from dotenv import load_dotenv
from github import Github
import time


load_dotenv()
TOKEN = os.getenv("GITHUB_TOKEN")

def discover_repositories(target_count_per_lang=5, max_per_org=2):
    if not TOKEN or TOKEN == "your_github_personal_access_token_here":
        print("[!] ERROR: Real GitHub token required in .env file.")
        return

    print("=== Phase 1.1: Diverse Repository Discovery ===")
    g = Github(TOKEN)
    
    
    languages = ["python", "typescript", "go", "java", "rust"]
    
    
    os.makedirs("data/checkpoints", exist_ok=True)
    output_file = "data/checkpoints/1_targets.json"
    
    discovered_repos = []
    
    org_tracker = {} 

    for lang in languages:
        print(f"\n[*] Scanning for top {lang.capitalize()} repositories...")
        
        query = f"stars:>5000 size:>50000 pushed:>2025-01-01 language:{lang} -topic:list -topic:awesome"
        
        try:
            repos = g.search_repositories(query=query, sort="stars", order="desc")
            lang_count = 0
            
            for repo in repos:
                if lang_count >= target_count_per_lang:
                    break
                
                
                owner = repo.full_name.split('/')[0].lower()
                
                
                if org_tracker.get(owner, 0) >= max_per_org:
                    print(f"    [-] Skipping {repo.full_name} (Hit max limit of {max_per_org} for org '{owner}')")
                    continue
                
                
                name_lower = repo.name.lower()
                if any(bad_word in name_lower for bad_word in ["interview", "book", "tutorial", "roadmap"]):
                    continue

                
                discovered_repos.append({
                    "repo_id": repo.full_name,
                    "url": repo.clone_url,
                    "language": repo.language,
                    "stars": repo.stargazers_count,
                    "status": "pending_clone" 
                })
                
                
                org_tracker[owner] = org_tracker.get(owner, 0) + 1
                lang_count += 1
                
                print(f"    [+] Locked: {repo.full_name} ({repo.stargazers_count:,} stars)")
                
            
            time.sleep(2)
            
        except Exception as e:
            print(f"[!] API Error while fetching {lang}: {e}")

    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(discovered_repos, f, indent=4)
        
    print(f"\n=== Discovery Complete ===")
    print(f"[*] Successfully locked {len(discovered_repos)} diverse repositories.")
    print(f"[*] Checkpoint saved to: {output_file}")

if __name__ == "__main__":
    
    
    discover_repositories(target_count_per_lang=3, max_per_org=2)