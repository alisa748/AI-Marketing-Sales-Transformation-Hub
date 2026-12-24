from pathlib import Path
import csv, json, math, collections, sys, importlib.util
from datetime import date, timedelta

def locate_root():
    for p in [Path.cwd(), *Path.cwd().parents, Path.home()/"AI-Marketing-Sales-Hub"]:
        if (p/"hub_v3.py").is_file() and (p/"datasets/live_update").is_dir(): return p
    raise RuntimeError("Open JupyterLab in AI-Marketing-Sales-Hub")
ROOT=locate_root()
MODEL=ROOT/"datasets/financial_model_v2"
def read_csv(p):
    with p.open(encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))
def total(rows,key): return sum(float(r[key]) for r in rows if r.get(key) not in (None,""))
def audit_history():
    for part in ("baseline","live_update"):
        root=ROOT/"datasets"/part
        budget=read_csv(root/"marketing_budget.csv"); campaigns=read_csv(root/"marketing_campaigns.csv")
        leads=read_csv(root/"leads.csv"); customers=read_csv(root/"customers.csv"); funnel=read_csv(root/"sales_funnel.csv"); mnp=read_csv(root/"mnp_requests.csv")
        print("\n",part,"rows",len(campaigns),len(leads),len(customers),len(mnp))
        for ch in sorted({r["channel"] for r in budget}):
            b=total([r for r in budget if r["channel"]==ch],"actual_rub"); cc=[r for r in campaigns if r["channel"]==ch]; s=total(cc,"spend_rub"); n=total(cc,"activations")
            print(ch, "budget ledger",round(b,2),"campaign spend",round(s,2),"delta",round(b-s,2),"campaign CAC",round(s/n,2) if n else None)
        print("Campaign / funnel activations",total(campaigns,"activations"),total(funnel,"activated"))
        print("Campaign leads / lead rows",total(campaigns,"leads"),len(leads))
        leadids={r["lead_id"] for r in leads}; print("Funnel unmatched lead IDs",len({r["lead_id"] for r in funnel}-leadids))
        print("MNP statuses",dict(collections.Counter(r["status"] for r in mnp)))
        active=[r for r in customers if r["active"]=="1"]; print("Active rows / snapshot ARPU",len(active),round(total(active,"arpu_rub")/len(active),2) if active else None)
        asof=date(2026,12,23); mature=[r for r in leads if date.fromisoformat(r["lead_date"])<=asof-timedelta(days=14)]; print("14d mature lead count as of 2026-12-23",len(mature),"conversion",total(mature,"converted_14d")/len(mature) if mature else None)
        print("Do not sum budget and campaign spend; snapshot/attribution discrepancies require reconciliation.")
    p=ROOT/"datasets/model_measurements_v1/process_measurements_model_v1.csv"
    rows=read_csv(p); n=3*total(rows,"monthly_volume"); before=sum(3*float(r["monthly_volume"])*float(r["as_is_minutes"])/60 for r in rows); after=sum(3*float(r["monthly_volume"])*float(r["to_be_minutes"])/60 for r in rows)
    print("\nProcess model rows/tasks/hours",len(rows),n,before,after)
    if not (math.isclose(n,162) and math.isclose(before,666) and math.isclose(after,508)):
        print("WARNING: reported process summary differs; reconcile before adopting V2 inputs.")
    else: print("Process summary matches (nonoverlap still requires review).")
    source=read_csv(ROOT/"datasets/live_update/marketing_budget.csv")
    base=read_csv(MODEL/"channel_reference.csv")
    actual={r["channel"]:float(r["actual_rub"]) for r in source}
    assert set(actual)=={r["channel"] for r in base},"Changed channel scope"
    assert all(math.isclose(actual[r["channel"]],float(r["dec_reported_rub"]),abs_tol=.01) for r in base),"Changed LIVE budget reference"
    print("December channel budget reference verified.")

def validate_model():
    sys.path.insert(0,str(ROOT))
    from hub_v3 import calc
    results=[]
    for s in ("conservative","base","optimistic"):
        d=json.loads((MODEL/f"economics_input_{s}_90d.json").read_text())
        expected=json.loads((MODEL/f"economics_result_{s}_90d.json").read_text())
        result=calc(d); assert result==expected, f"Calculator output differs: {s}"
        assert result["as_is"]==d["budget"] and not result["confirmed_goal"]
        results.append((s,result))
        print(s,"AS IS",result["as_is"],"TO BE",result["to_be_full"],"net",result["net"],"saving pp",result["contribution_pp"],"checks",result["commercial_checks"])
    print("Validated all 3 model alternatives; no registry write.")
    return results

if __name__=="__main__":
    audit_history()
    validate_model()
