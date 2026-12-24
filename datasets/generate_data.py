#!/usr/bin/env python3
"""Synthetic telecom demo, no real operator or personal data. Python 3.10+, stdlib."""
import argparse,csv,json,random,calendar,math
from pathlib import Path
from collections import defaultdict,Counter
from datetime import date,timedelta

SCHEMA={
'customers': 'customer_id|Идентификатор абонента;lead_id|Лид привлечения, пусто для старой базы;activation_date|Дата подключения;region|Регион;segment|Сегмент;plan|Тариф;monthly_fee_rub|Абонентская плата, руб/мес;arpu_rub|Модельный ARPU, руб/мес;active|Активен на дату среза',
'leads':'lead_id|Идентификатор лида;campaign_id|Кампания привлечения;lead_date|Дата регистрации;region|Регион;segment|Сегмент;channel|Канал;visits|Число визитов до скоринга;engagement_score|Активность 0–100 до скоринга;intent|Заявленное намерение;contactable|Доступность контакта, 0/1;requested_mnp|Интерес к MNP, 0/1;converted_14d|Подключение за 14 дней, пусто если неизвестно;outcome_date|Дата подключения при конверсии',
'marketing_campaigns':'campaign_id|Идентификатор кампании;month|Месяц YYYY-MM;channel|Канал;region|Регион;spend_rub|Фактические модельные расходы, руб;impressions|Показы;clicks|Клики;leads|Уникальные лиды;qualified|Квалифицированные лиды;activations|Наблюдаемые подключения;revenue_90d_rub|Модельная ожидаемая выручка за 90 дней от наблюдаемых подключений;margin_90d_rub|Модельная маржа за 90 дней до маркетинговых расходов',
'marketing_funnel':'lead_id|Идентификатор лида;campaign_id|Кампания;lead_date|Дата регистрации;qualified|Квалифицирован, 0/1;application|Заявка, 0/1;activated|Наблюдаемое подключение, 0/1',
'sales_funnel':'lead_id|Идентификатор лида;campaign_id|Кампания;lead_date|Дата регистрации;contacted|Контакт установлен, 0/1;qualified|Квалифицирован, 0/1;application|Заявка, 0/1;activated|Подключение, 0/1;stage|Последняя достигнутая стадия;loss_reason|Причина потери или пусто',
'mnp_requests':'request_id|Идентификатор заявки MNP;lead_id|Идентификатор лида;request_date|Дата намерения MNP;status|Статус переноса;barrier|Причина барьера или пусто',
'customer_feedback':'feedback_id|Идентификатор отзыва;customer_id|Идентификатор абонента;feedback_date|Дата отзыва;nps_score|Оценка рекомендации 0–10;topic|Тема;comment|Синтетическая текстовая обратная связь',
'competitor_tariffs':'offer_id|Идентификатор оффера;observed_date|Дата модельного наблюдения;operator|Вымышленный оператор;region|Регион;monthly_fee_rub|Цена, руб/мес;data_gb|Пакет интернета, ГБ;minutes|Минуты;requires_bank_card|Требуется банковская карта, 0/1;mnp_bonus_rub|Бонус MNP, руб;source_type|Тип источника',
'ab_experiments':'exposure_id|Идентификатор независимого участника;experiment_id|Эксперимент;exposure_date|Дата показа;variant|control или treatment;converted|Конверсия, 0/1',
'marketing_budget':'month|Месяц;channel|Канал;planned_rub|Плановые расходы, руб;actual_rub|Фактические модельные расходы, руб',
'business_process_baseline':'observation_id|Идентификатор замера;scenario_id|Один из трех сценариев;minutes_as_is|Время операции до AI, мин;hourly_cost_rub|Стоимость часа, руб;quality_pass|Прошла контроль качества, 0/1;monthly_volume|Модельный объем операций в месяц;ai_cost_per_run_rub|Модельная переменная стоимость AI за операцию, руб',
}
FIELDS={k:[x.split('|')[0] for x in v.split(';')] for k,v in SCHEMA.items()}
REGIONS=['Москва','Санкт-Петербург','Казань','Екатеринбург','Новосибирск']; CHANNELS=['search','social','affiliate','bank_app','organic']; SEGMENTS=['семейный','экономный','digital','премиум']; PLANS=[('Start',390),('Smart',590),('Max',890)]

def generate(seed=20261223):
 r=random.Random(seed); base=defaultdict(list); live=defaultdict(list)
 def add(d,k,*v): d[k].append(dict(zip(FIELDS[k],v)))
 def customer(d,i,lead,dt,region,segment):
  plan,fee=r.choice(PLANS); add(d,'customers',f'C{i:05}',lead,dt,region,segment,plan,fee,round(fee*r.uniform(.95,1.25),2),1)
 cid=0; lid=0; campid=0; mid=0
 for i in range(1,10001):
  # old customer pool is trimmed later to keep exactly 10,000 base customers
  customer(base,i,'',date(2026,1,1)+timedelta(days=r.randrange(150)),r.choice(REGIONS),r.choice(SEGMENTS))
 existing=list(base['customers']); base['customers']=[]; cid=10000
 for month,n,ncamp,d in [(6,780,50,base),(7,800,50,base),(8,820,50,base),(9,840,50,base),(10,860,50,base),(11,900,50,base),(12,600,25,live)]:
  camps=[]; grouped=defaultdict(list)
  for j in range(ncamp):
   campid+=1; camps.append((f'CAM{campid:04}',CHANNELS[j%5],REGIONS[(j//5)%5]))
  for j in range(n):
   lid+=1; c,ch,reg=camps[j%ncamp]; seg=r.choice(SEGMENTS); dt=date(2026,month,r.randint(1,8 if month==12 else 14)); visits=r.randint(1,9); eng=r.randint(5,100); intent=r.choices(['low','medium','high'],[.35,.4,.25])[0]; contact=int(r.random()<.83); mnp=int(r.random()<.40)
   contacted=int(contact and r.random()<.92); qualified=int(contacted and r.random()<(.40+.004*eng)); app=int(qualified and r.random()<(.45+.20*(intent=='high')))
   p=.23+.004*eng+.10*(intent=='high')+.06*(ch=='bank_app')-.12*(month==12 and ch=='social')
   conv=int(app and r.random()<min(.95,p)); outcome=dt+timedelta(days=r.randint(1,14)) if conv else ''; lead=f'L{lid:05}'
   # Missing feature values only; IDs and outcomes remain valid.
   add(d,'leads',lead,c,dt,reg,seg,ch,visits,eng if r.random()>.025 else '',intent,contact,mnp,conv,outcome)
   add(d,'marketing_funnel',lead,c,dt,qualified,app,conv)
   stage='activated' if conv else 'application' if app else 'qualified' if qualified else 'contacted' if contacted else 'new'
   loss='' if conv else r.choice(['price','competitor','no_response','process_friction'])
   add(d,'sales_funnel',lead,c,dt,contacted,qualified,app,conv,stage,loss)
   if conv:
    cid+=1; customer(d,cid,lead,outcome,reg,seg); arpu=d['customers'][-1]['arpu_rub']
   else: arpu=0
   grouped[c].append((qualified,conv,arpu))
   if mnp:
    mid+=1; add(d,'mnp_requests',f'MNP{mid:05}',lead,dt,'completed' if conv else 'not_completed','' if conv else r.choice(['card_requirement','document_mismatch','price','process_friction','unknown']))
  for c,ch,reg in camps:
   rows=grouped[c]; leads=len(rows); clicks=leads*r.randint(12,26); impressions=clicks*r.randint(15,40); spend=round(clicks*r.uniform(10,32)*(1.4 if month==12 and ch=='social' else 1),2); rev=round(sum(x[2] for x in rows)*3,2)
   add(d,'marketing_campaigns',c,f'2026-{month:02}',ch,reg,spend,impressions,clicks,leads,sum(x[0] for x in rows),sum(x[1] for x in rows),rev,round(rev*.58,2))
  for ch in CHANNELS:
   actual=round(sum(x['spend_rub'] for x in d['marketing_campaigns'] if x['month']==f'2026-{month:02}' and x['channel']==ch),2)
   add(d,'marketing_budget',f'2026-{month:02}',ch,round(actual*r.uniform(.88,1.12),2),actual)
 base['customers']=existing[:10000-len(base['customers'])]+base['customers']
 for d,count,start in [(base,1500,date(2026,6,1)),(live,150,date(2026,12,1))]:
  pool=base['customers'] if d is base else base['customers']+live['customers']; end=date(2026,11,30) if d is base else date(2026,12,23)
  for i in range(count):
   cust=r.choice(pool); earliest=max(start,date.fromisoformat(str(cust['activation_date']))); dt=earliest+timedelta(days=r.randint(0,(end-earliest).days)); score=r.randint(0,10); topic=r.choice(['price','coverage','mnp','support','app']); comment={'price':'Стоимость тарифа','coverage':'Качество покрытия','mnp':'Перенос номера','support':'Работа поддержки','app':'Удобство приложения'}[topic]+(' — доволен' if score>=9 else ' — есть замечания' if score<=6 else ' — нейтрально')
   add(d,'customer_feedback',f'FB{(0 if d is base else 1500)+i+1:05}',cust['customer_id'],dt,score,topic,comment)
 for d,count,dt,offset in [(base,100,date(2026,11,30),0),(live,20,date(2026,12,20),100)]:
  for i in range(count):
   op=['Вымышленный А','Вымышленный Б','Вымышленный В','Вымышленный Г'][i%4]; fee=r.choice([350,450,550,650,850])+ (50 if d is live and i%3==0 else 0)
   add(d,'competitor_tariffs',f'O{offset+i+1:04}',dt,op,REGIONS[(i//4)%5],fee,r.choice([10,20,30,50]),r.choice([200,400,600,1000]),int(i%4==0),r.choice([0,100,300,500]),'synthetic')
 for d,count,offset,dt in [(base,10000,0,date(2026,11,1)),(live,1000,10000,date(2026,12,1))]:
  for i in range(count):
   variant='control' if i%2==0 else 'treatment'; p=.08 if variant=='control' else (.105 if d is base else .095)
   add(d,'ab_experiments',f'E{offset+i+1:05}','EXP_CTA_01' if d is base else 'EXP_CTA_02',dt+timedelta(days=r.randrange(20)),variant,int(r.random()<p))
 for s,minutes,volume,ai in [('S1',150,20,45),('S2',100,40,25),('S3',12,1000,3)]:
  for i in range(10): add(base,'business_process_baseline',f'{s}-{i+1:02}',s,round(minutes*r.uniform(.75,1.25),1),1200,int(r.random()<.95),volume,ai)
 return base,live

def verify(base,live):
 all_data={k:base[k]+live[k] for k in FIELDS}; leads={x['lead_id']:x for x in all_data['leads']}; campaigns={x['campaign_id']:x for x in all_data['marketing_campaigns']}; customers={x['customer_id']:x for x in all_data['customers']}; assert len(leads)==5600 and len(campaigns)==325 and len(base['customers'])==10000
 assert len(customers)==len(all_data['customers']); assert all(x['campaign_id'] in campaigns for x in leads.values()); assert all(x['customer_id'] in customers for x in all_data['customer_feedback']); assert all(x['lead_id'] in leads for x in all_data['mnp_requests']); assert all(not x['lead_id'] or leads[x['lead_id']]['converted_14d']==1 for x in customers.values()); assert sum(x['converted_14d'] for x in leads.values())==sum(bool(x['lead_id']) for x in customers.values())
 for d in [base,live]:
  sf={x['lead_id']:x for x in d['sales_funnel']}; assert len(sf)==len(d['leads']); assert all(x['activated']<=x['application']<=x['qualified']<=x['contacted'] for x in sf.values()); assert sum(x['activations'] for x in d['marketing_campaigns'])==sum(x['converted_14d'] for x in d['leads']); assert abs(sum(x['spend_rub'] for x in d['marketing_campaigns'])-sum(x['actual_rub'] for x in d['marketing_budget']))<.01
  for x in d['marketing_campaigns']:
   subset=[l for l in d['leads'] if l['campaign_id']==x['campaign_id']]; assert len(subset)==x['leads']; assert sum(l['converted_14d'] for l in subset)==x['activations']; assert x['impressions']>=x['clicks']>=x['leads']>=x['qualified']>=x['activations']
 return {'status':'PASS','checks':['unique customer/lead/campaign keys','foreign keys','activation reconciliation','funnel monotonicity','campaign-level lead and activation counts','budget reconciliation'],'base_counts':{k:len(base[k]) for k in FIELDS},'live_counts':{k:len(live[k]) for k in FIELDS}}

def write(root,seed):
 base,live=generate(seed); report=verify(base,live); root.mkdir(parents=True,exist_ok=True)
 for name,data in [('baseline',base),('live_update',live)]:
  folder=root/name; folder.mkdir(exist_ok=True)
  for k in FIELDS:
   if not data[k]: continue
   with (folder/f'{k}.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=FIELDS[k]); w.writeheader(); w.writerows(data[k])
  campaigns=data['marketing_campaigns']; spend=sum(x['spend_rub'] for x in campaigns); act=sum(x['activations'] for x in campaigns); margin=sum(x['margin_90d_rub'] for x in campaigns); report[name+'_metrics']={'spend_rub':round(spend,2),'leads':len(data['leads']),'activations':act,'CAC_rub':round(spend/act,2),'lead_to_activation':round(act/len(data['leads']),6),'modeled_ROMI_90d':round((margin-spend)/spend,6)}
 with (root/'data_dictionary.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f); w.writerow(['table','field','description']); w.writerows((k,*x.split('|')) for k,v in SCHEMA.items() for x in v.split(';'))
 (root/'quality_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--output',type=Path,default=Path(__file__).parent); p.add_argument('--seed',type=int,default=20261223); args=p.parse_args(); write(args.output,args.seed)
