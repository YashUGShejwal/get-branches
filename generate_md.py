import csv
from datetime import datetime

csv_file = 'stale_branches_report.csv'
md_file = 'Branch_Cleanup_Report.md'

# Data storage
data = []
total_repos = set()
safe_to_delete_count = 0
stale_unmerged_count = 0

try:
    with open(csv_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
            total_repos.add(row['Repo'])
            
            # Count for summary
            if row['Suggestion'] == 'DELETE':
                safe_to_delete_count += 1
            else:
                stale_unmerged_count += 1

    # Start Building the Markdown String
    md = []
    md.append(f"# 🧹 GitHub Branch Audit Report: Curio-Studio")
    md.append(f"*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    md.append("\n---\n")

    # 📊 SUMMARY DASHBOARD
    md.append("## 📊 Executive Summary")
    md.append(f"- **Total Repositories Scanned:** {len(total_repos)}")
    md.append(f"- **Total Extra Branches Found:** {len(data)}")
    md.append(f"- **✅ Safe to Delete:** {safe_to_delete_count} (Already merged into main)")
    md.append(f"- **⚠️ Action Required:** {stale_unmerged_count} (Unmerged work or stale dev branches)")
    md.append("\n---\n")

    # 📋 DETAILED TABLE
    md.append("## 📋 Detailed Branch Breakdown")
    md.append("Below is the list of all non-default branches across the organization.")
    md.append("\n")
    
    # Table Header
    md.append("| Repo | Branch | Last Author | Last Commit | Ahead | Behind | Suggestion |")
    md.append("| :--- | :--- | :--- | :--- | :---: | :---: | :--- |")

    # Table Rows
    for row in data:
        # Add some visual flair to the Suggestion column
        status = "✅ **DELETE**" if row['Suggestion'] == 'DELETE' else "⚠️ **REVIEW**"
        
        line = f"| {row['Repo']} | `{row['Branch']}` | {row['Author']} | {row['Last Commit']} | {row['Ahead (Unmerged)']} | {row['Behind']} | {status} |"
        md.append(line)

    md.append("\n\n---\n*This report was generated automatically via Python & GitHub API.*")

    # Save the file
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write("\n".join(md))

    print(f"✨ Visual Markdown report generated: {md_file}")

except FileNotFoundError:
    print(f"❌ Error: {csv_file} not found. Run the branch scanner script first!")
except Exception as e:
    print(f"🛑 An error occurred: {e}")