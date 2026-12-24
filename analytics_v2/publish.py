"""Copy only explicit synthetic demo inputs and derived reports into agent workspaces."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
for suffix in ['', '-marketing-intelligence','-growth-marketing','-sales-intelligence']:
    ws=Path.home()/'.openclaw'/('workspace'+suffix)
    if not ws.is_dir(): raise SystemExit(f'Missing workspace: {ws}')
    for folder in ['scenarios/v2','reports/scenarios_v2']:
        shutil.copytree(ROOT/folder,ws/'demo_v2'/folder,dirs_exist_ok=True)
    print('PUBLISHED:',ws.name)
