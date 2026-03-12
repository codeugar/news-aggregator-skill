# DEBUG ONLY: historical/manual helper script.
# Not part of the official cron or skill generation pipeline.

#!/usr/bin/env python3
import json
import sys
from datetime import datetime

def generate_markdown(data):
    md = f"# 每日综合早报\n\n**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n\n"
    
    for section, items in data.items():
        if not items:
            continue
            
        md += f"## {section.replace('_', ' ').title()}\n\n"
        
        for item in items[:20]:  # Limit to top 20 per section
            title = item.get('title', 'No Title')
            url = item.get('url', '#')
            source = item.get('source', 'Unknown')
            heat = item.get('heat', '')
            time_str = item.get('time', '')
            content = item.get('content', '')
            
            md += f"### {title}\n\n"
            md += f"**来源**: {source}"
            if heat:
                md += f" | **热度**: {heat}"
            if time_str:
                md += f" | **时间**: {time_str}"
            md += f"\n\n**链接**: {url}\n\n"
            
            if content:
                preview = content[:500].replace('\n', ' ').strip()
                if len(content) > 500:
                    preview += "..."
                md += f"{preview}\n\n"
            
            md += "---\n\n"
    
    return md

if __name__ == "__main__":
    json_path = sys.argv[1] if len(sys.argv) > 1 else "reports/2026-03-11/general_briefing_unified.json"
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(generate_markdown(data))
