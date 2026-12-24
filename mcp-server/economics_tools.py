import csv, datetime, json, os, tempfile
from pathlib import Path
from copy import deepcopy
from hub_v3 import calc, template

ROOT=Path(__file__).resolve().parent.parent
REGISTRY=Path.home()/'.hub-v3-registry'

def register(mcp):
    @mcp.tool()
    def economics_get_template() -> dict:
        """Original 90-day economics input schema. Null means unknown, not zero."""
        return deepcopy(template)

    @mcp.tool()
    def economics_get_baseline(scenario_id: str) -> dict:
        """Read synthetic process baseline observations for a scenario; no extrapolation."""
        with (ROOT/'datasets/baseline/business_process_baseline.csv').open(encoding='utf-8-sig', newline='') as f:
            rows=[r for r in csv.DictReader(f) if r['scenario_id']==scenario_id]
        return {'scenario_id':scenario_id,'status':'model','observations':rows,'count':len(rows)}

    @mcp.tool()
    def economics_calculate(data: dict) -> dict:
        """Run original 90-day economics model. All monetary inputs are RUB for the same 90 days. Do not invent missing inputs."""
        if data.get('status') not in ('model','forecast'):
            raise ValueError('Only model/forecast permitted through MCP')
        return calc(data)

    @mcp.tool()
    def economics_record(data: dict) -> dict:
        """MAIN only: save a consolidated model/forecast snapshot. One per start/status; identical retries are safe. Conflicts are not overwritten."""
        result=economics_calculate(data)
        start=datetime.date.fromisoformat(data['start']).isoformat()
        if start!=data['start']:
            raise ValueError('Use YYYY-MM-DD')
        REGISTRY.mkdir(mode=0o700,exist_ok=True)
        dest=REGISTRY/(start+'-'+data['status']+'.json')
        payload={'data':data,'result':result}
        # Publish a complete file atomically without replacing any existing entry.
        fd,tmp=tempfile.mkstemp(prefix='.economics-',dir=REGISTRY)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f:
                json.dump(payload,f,ensure_ascii=False,indent=2,allow_nan=False)
                f.flush(); os.fsync(f.fileno())
            try:
                os.link(tmp,dest)
                state='created'
            except FileExistsError:
                old=json.loads(dest.read_text(encoding='utf-8'))
                if old!=payload:
                    raise ValueError('Existing period/status snapshot differs; reconcile with MAIN; no overwrite')
                state='already_exists'
        finally:
            Path(tmp).unlink(missing_ok=True)
        return {'record_status':state,'filename':dest.name,'result':result}

    @mcp.tool()
    def economics_list_records() -> dict:
        """List separate snapshots. Never sum overlapping periods, model and forecast, or versions."""
        records=[]
        for p in sorted(REGISTRY.glob('*.json')):
            try:
                d=json.loads(p.read_text(encoding='utf-8'))
                records.append({'filename':p.name,'start':d['data']['start'],'status':d['data']['status'],'result':d['result']})
            except (ValueError,KeyError,OSError) as exc:
                records.append({'filename':p.name,'error':str(exc)})
        return {'records':records,'aggregation':'none; reconcile overlapping periods and cost IDs before aggregation'}
