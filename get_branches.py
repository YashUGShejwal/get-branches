import csv
import os
from github import Github, Auth
import sys

# 1. SETUP
# Run 'gh auth token' in your terminal and paste it here
TOKEN = "token" 
ORG = "Curio-Studio"

# Use the new Auth method to avoid the DeprecationWarning
auth = Auth.Token(TOKEN)
g = Github(auth=auth)

report = []

print(f"🚀 Starting scan for: {ORG}...")

try:
    organization = g.get_organization(ORG)
    
    # Debug: Check if we can even see the repos
    repos = list(organization.get_repos())
    print(f"📊 Found {len(repos)} repositories in {ORG}.")

    if len(repos) == 0:
        print("❌ 0 repos found. Check if your TOKEN has 'repo' and 'read:org' permissions.")
        sys.exit()

    for repo in repos:
        print(f"🔍 Checking: {repo.name}")
        default_branch = repo.default_branch
        
        try:
            branches = repo.get_branches()
            for branch in branches:
                if branch.name == default_branch:
                    continue
                
                # Get commit info
                commit = repo.get_commit(branch.commit.sha)
                author = commit.commit.author.name
                date = commit.commit.author.date.strftime("%Y-%m-%d")
                
                # Compare to default branch
                comparison = repo.compare(default_branch, branch.name)
                ahead = comparison.ahead_by
                behind = comparison.behind_by

                report.append({
                    "Repo": repo.name,
                    "Branch": branch.name,
                    "Author": author,
                    "Last Commit": date,
                    "Ahead (Unmerged)": ahead,
                    "Behind": behind,
                    "Suggestion": "DELETE" if ahead == 0 else "KEEP/CHECK"
                })
        except Exception as e:
            print(f"  ⚠️ Skipping {repo.name}: {e}")

    # Write to CSV
    if report:
        keys = report[0].keys()
        with open('stale_branches_report.csv', 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(report)
        print(f"\n✅ Done! Report saved to {os.getcwd()}\\stale_branches_report.csv")
    else:
        print("\nEmpty report. No branches (other than main) were found.")

except Exception as e:
    print(f"🛑 Error: {e}")