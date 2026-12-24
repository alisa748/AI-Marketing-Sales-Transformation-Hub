"""Deterministic analytics for the three approved demo scenarios. No external actions."""
from pathlib import Path
import json
import pandas as pd
from scipy.stats import fisher_exact
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'datasets'
OUT = ROOT / 'reports' / 'scenarios_v2'
SC = ROOT / 'scenarios' / 'v2'

def load(name, period):
    return pd.read_csv(DATA / period / (name + '.csv'))

def ratio(a,b):
    return float(a/b) if b else None

def save(name, df):
    OUT.mkdir(parents=True,exist_ok=True)
    df.to_csv(OUT / (name+'.csv'),index=False,encoding='utf-8-sig')
    return df

def channel_kpis(d, keys):
    g=d.groupby(keys,as_index=False)[['spend_rub','impressions','clicks','leads','activations','margin_90d_rub']].sum()
    for name,a,b in [('cac','spend_rub','activations'),('cpl','spend_rub','leads'),('cr','activations','leads'),('ctr','clicks','impressions')]:
        g[name]=g[a]/g[b].replace(0,float('nan'))
    g['romi_90d']=(g.margin_90d_rub-g.spend_rub)/g.spend_rub.replace(0,float('nan'))
    return g

def campaign():
    results=[]; tariffs=[]; segments=[]
    for period,brief_name in [('baseline','campaign_brief.json'),('live_update','campaign_brief_live.json')]:
        b=json.loads((SC/brief_name).read_text())
        assert sum(b['channel_share'].values())==1
        d=load("marketing_campaigns",period)
        d=d[d.region==b['region']]
        g=channel_kpis(d,['channel']).set_index('channel')
        for ch,share in b['channel_share'].items():
            a=g.loc[ch]; budget=b['budget_rub']*share
            leads=ratio(budget,a.cpl) if a.cpl and a.cpl>0 else None
            activations=leads*a.cr if leads is not None else None
            margin=activations*ratio(a.margin_90d_rub,a.activations) if activations is not None and a.activations else None
            results.append(dict(period=period,region=b['region'],channel=ch,allocated_rub=budget,historical_leads=int(a.leads),historical_activations=int(a.activations),historical_cpl=a.cpl,historical_cr=a.cr,forecast_leads=leads,forecast_activations=activations,forecast_margin_90d_rub=margin))
        t=load('competitor_tariffs',period); t=t[t.region==b['region']].groupby('operator',as_index=False).agg(offers=('offer_id','count'),median_fee_rub=('monthly_fee_rub','median'),median_data_gb=('data_gb','median'),card_requirement_share=('requires_bank_card','mean'),median_mnp_bonus_rub=('mnp_bonus_rub','median')); t.insert(0,'period',period); tariffs.append(t)
        l=load('leads',period); l=l[l.region==b['region']].groupby('segment',as_index=False).agg(leads=('lead_id','count'),activation_rate=('converted_14d','mean'),mnp_interest_share=('requested_mnp','mean')); l.insert(0,'period',period); segments.append(l)
    r=save('S1_campaign_forecast',pd.DataFrame(results)); save('S1_competitor_snapshot',pd.concat(tariffs)); save('S1_segments',pd.concat(segments)); return r

def performance():
    channels=[]; funnels=[]; totals=[]; experiments=[]; budgets=[]
    for period in ['baseline','live_update']:
        d=load('marketing_campaigns',period); d['period']=period
        channels.append(channel_kpis(d,['period','channel'])); totals.append(channel_kpis(d,['period']))
        f=load('marketing_funnel',period); stages=[len(f),int(f.qualified.sum()),int(f.application.sum()),int(f.activated.sum())]; assert stages==sorted(stages,reverse=True)
        for i,(name,n) in enumerate(zip(['lead','qualified','application','activated'],stages)):
            funnels.append(dict(period=period,stage=name,count=n,conversion_from_prior=ratio(n,stages[i-1]) if i else 1))
        a=load('ab_experiments',period)
        for exp,z in a.groupby('experiment_id'):
            g=z.groupby('variant').converted.agg(['sum','count']); c,t=g.loc['control'],g.loc['treatment']; p=fisher_exact([[int(c['sum']),int(c['count']-c['sum'])],[int(t['sum']),int(t['count']-t['sum'])]])[1]
            experiments.append(dict(period=period,experiment=exp,control_n=int(c['count']),treatment_n=int(t['count']),control_cr=c['sum']/c['count'],treatment_cr=t['sum']/t['count'],p_value=p))
        b=load('marketing_budget',period); b['period']=period; b['variance_rub']=b.actual_rub-b.planned_rub; budgets.append(b)
    save('S2_channels',pd.concat(channels)); save('S2_funnel',pd.DataFrame(funnels)); save('S2_ab',pd.DataFrame(experiments)); save('S2_budget',pd.concat(budgets)); return save('S2_summary',pd.concat(totals))

def conversion():
    barriers=[]; stages=[]; cohorts=[]; mnp=[]; feedback=[]; projections=[]
    for period in ['baseline','live_update']:
        l=load('leads',period); f=load('sales_funnel',period); m=load('mnp_requests',period); assert l.lead_id.is_unique and f.lead_id.is_unique and m.lead_id.is_unique
        j=l.merge(f[['lead_id','stage','loss_reason','activated','contacted','qualified','application']],on='lead_id',validate='one_to_one').merge(m[['lead_id','status','barrier']],on='lead_id',how='left',validate='one_to_one'); assert len(j)==len(l); assert (j.converted_14d==j.activated).all()
        for field in ['contacted','qualified','application','activated']:
            stages.append(dict(period=period,stage=field,count=int(j[field].sum()),lead_count=len(j),rate_from_lead=j[field].mean()))
        lost=j[j.activated==0].copy(); eligible=lost[lost.contactable==1].copy()
        # contactable is only a synthetic screening feature, not consent or current eligibility.
        eligible['reason']=eligible.barrier.fillna(eligible.loss_reason).fillna('unknown')
        g=eligible.groupby(['segment','stage','reason'],as_index=False).agg(screened_leads=('lead_id','count')); g.insert(0,'period',period); cohorts.append(g)
        q=m[m.status=='not_completed'].groupby('barrier',dropna=False).size().rename('requests').reset_index(); q.insert(0,'period',period); barriers.append(q)
        mnp.append(dict(period=period,requests=len(m),completed=int((m.status=='completed').sum()),completion_rate=(m.status=='completed').mean(),nonactivated=len(lost),screened_contactable=len(eligible)))
        fb=load('customer_feedback',period); h=fb.groupby('topic',as_index=False).agg(responses=('feedback_id','count'),mean_score=('nps_score','mean')); h.insert(0,'period',period); feedback.append(h)
        for rate in [.02,.05,.10]: projections.append(dict(period=period,screened_leads=len(eligible),assumed_incremental_reactivation_rate=rate,illustrative_extra_activations=len(eligible)*rate))
    save('S3_mnp_barriers',pd.concat(barriers)); save('S3_cjm',pd.DataFrame(stages)); save('S3_reactivation_cohorts',pd.concat(cohorts)); save('S3_feedback_topics',pd.concat(feedback)); save('S3_reactivation_hypotheses',pd.DataFrame(projections)); return save('S3_summary',pd.DataFrame(mnp))

def main():
    for fn in [campaign,performance,conversion]:
        result=fn(); print('PASS:',fn.__name__,len(result))
if __name__=='__main__': main()
