from pathlib import Path
from urllib.parse import quote
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_THEME_COLOR
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "source" / "assets" / "mnp_banner_draft.png"
DASHBOARD = ROOT / "assets" / "dashboard.png"
CALCULATOR = ROOT / "assets" / "calculator.png"
OUT = ROOT / "deck.pptx"

W, H = 13.333, 7.5
C = {
    "navy": "10233F",
    "blue": "315FE8",
    "cyan": "5DC6C5",
    "mint": "18A986",
    "gold": "E8A83E",
    "red": "D84D5A",
    "ink": "18263B",
    "muted": "637188",
    "light": "F4F7FB",
    "line": "DCE4EE",
    "white": "FFFFFF",
    "pale_blue": "EAF0FF",
    "pale_mint": "E9F7F3",
    "pale_gold": "FFF5E4",
    "pale_red": "FCEDEF",
}
FONT = "Aptos"

def rgb(hexv):
    return RGBColor.from_string(hexv)

def rect(slide, x, y, w, h, fill, radius=True, line=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    if radius:
        try:
            shape.adjustments[0] = 0.12
        except Exception:
            pass
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def txt(slide, x, y, w, h, text, size=16, color=None, bold=False,
        align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.03,
        font=FONT, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = str(text)
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.italic = italic
    p.font.color.rgb = rgb(color or C["ink"])
    return box

def bullets(slide, x, y, w, h, items, size=15, color=None, gap=7):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "• " + item
        p.font.name = FONT
        p.font.size = Pt(size)
        p.font.color.rgb = rgb(color or C["ink"])
        p.space_after = Pt(gap)
        p.level = 0
    return box

def pill(slide, x, y, w, text, fill=C["pale_blue"], color=C["blue"], size=10):
    rect(slide, x, y, w, 0.30, fill, True)
    txt(slide, x+0.05, y+0.01, w-0.1, 0.28, text, size, color, True,
        PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, 0.01)

def header(slide, section, title, n):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(C["light"])
    rect(slide, 0, 0, W, 0.09, C["blue"], False)
    txt(slide, 0.62, 0.20, 9.5, 0.24, section.upper(), 10, C["blue"], True)
    txt(slide, 0.62, 0.50, 12.0, 0.55, title, 26, C["navy"], True)
    rect(slide, 0.62, 1.14, 12.08, 0.015, C["line"], False)
    footer(slide, n)

def footer(slide, n):
    txt(slide, 0.62, 7.12, 10.7, 0.18,
        "Финансовая модель V2 · 90 дней · 01.01–31.03.2027",
        8.3, C["muted"], False, margin=0)
    txt(slide, 12.0, 7.10, 0.68, 0.18, f"{n:02d} / 15", 8.3,
        C["muted"], False, PP_ALIGN.RIGHT, margin=0)

def card(slide, x, y, w, h, title, body="", accent=C["blue"], fill=C["white"],
         title_size=15, body_size=13, value=None):
    rect(slide, x, y, w, h, fill, True)
    rect(slide, x, y, 0.055, h, accent, False)
    txt(slide, x+0.18, y+0.14, w-0.34, 0.32, title, title_size, C["navy"], True)
    if value is not None:
        txt(slide, x+0.18, y+0.52, w-0.34, 0.55, value, 25, accent, True)
        if body:
            txt(slide, x+0.18, y+1.08, w-0.34, h-1.18, body, body_size, C["muted"])
    elif body:
        txt(slide, x+0.18, y+0.53, w-0.34, h-0.66, body, body_size, C["muted"])
    return

def picture_contain(slide, path, x, y, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    return slide.shapes.add_picture(
        str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
        width=Inches(pw), height=Inches(ph)
    )

def add_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)

# 1 — Cover
s = add_slide(prs)
s.background.fill.solid()
s.background.fill.fore_color.rgb = rgb(C["navy"])
rect(s, 0, 0, 0.16, H, C["cyan"], False)
pill(s, 0.82, 0.62, 2.15, "ПРОЕКТ ДЛЯ ОБСУЖДЕНИЯ", "213655", "C5D5FF", 9.5)
txt(s, 0.82, 1.28, 8.4, 1.45, "ИИ в маркетинге\nи продажах", 36, C["white"], True)
txt(s, 0.84, 3.10, 7.7, 0.72,
    "90-дневная программа: дисциплина расходов,\nрост конверсии и управляемые решения",
    18, "D6E0EE")
txt(s, 0.84, 4.32, 7.4, 0.45, "Для обсуждения с руководством Альфа-Мобайл", 14, "B7C6D9")
rect(s, 9.0, 1.15, 3.55, 4.65, "182F50", True)
txt(s, 9.28, 1.46, 3.0, 0.3, "ОСНОВНАЯ ТОЧКА", 10, "9DB1CA", True)
txt(s, 9.28, 1.95, 2.9, 0.56, "−20%", 30, C["white"], True)
txt(s, 9.28, 2.54, 2.95, 0.55, "цель экономии", 14, "D6E0EE")
rect(s, 9.28, 3.25, 2.95, 0.015, "38506E", False)
txt(s, 9.28, 3.56, 2.95, 0.32, "Базовый сценарий", 12, "9DB1CA", True)
txt(s, 9.28, 3.98, 2.95, 0.48, "7,33%", 26, C["cyan"], True)
txt(s, 9.28, 4.53, 2.95, 0.8, "Цель пока не подтверждена\nмодельным расчётом", 13, "D6E0EE")
txt(s, 0.84, 6.82, 7.6, 0.25, "24 декабря 2026  ·  плановый период 01.01–31.03.2027", 10, "B7C6D9")
txt(s, 9.28, 6.82, 2.95, 0.24, "Предложение / версия 1.0", 9.5, "9DB1CA")

# 2 — Executive decision
s = add_slide(prs)
header(s, "Решение", "20% — цель, а не подтверждённый результат", 2)
kpis = [
    ("Чистая экономия · base", "138 927 ₽", "7,33% от AS IS", C["blue"]),
    ("Порог цели −20%", "378 936 ₽", "20% от 1 894 680 ₽", C["navy"]),
    ("Разрыв base", "240 009 ₽", "доп. подтверждённая экономия", C["red"]),
    ("Модельный ROI", "154,36%", "не фактическая окупаемость", C["mint"]),
]
for i,(t,v,b,a) in enumerate(kpis):
    x=0.62+i*3.05
    card(s,x,1.46,2.88,1.42,t,b,a,C["white"],12,12,v)
rect(s,0.62,3.18,7.15,2.72,C["white"],True)
txt(s,0.86,3.40,6.6,0.35,"Коммерческие показатели — отдельно от экономии",16,C["navy"],True)
bullets(s,0.88,3.90,6.45,1.65,[
    "243 → 255 активаций (+12), выручка +36 750 ₽",
    "дополнительный маржинальный вклад +21 315 ₽",
    "129 высвобождённых часов; это не экономия ФОТ"
],14,C["ink"],8)
rect(s,8.02,3.18,4.68,2.72,C["pale_blue"],True)
txt(s,8.28,3.42,4.05,0.35,"Предлагаемое решение",16,C["navy"],True)
bullets(s,8.27,3.92,4.05,1.7,[
    "сначала сверить baseline и cost ledger",
    "назначить владельцев Finance / Marketing / Data",
    "пилот — только после отдельного утверждения"
],13.5,C["ink"],7)
txt(s,0.66,6.17,12.0,0.38,
    "В базовом расчёте цель −20% не подтверждена: требуется дополнительно найти и проверить пул 240 009 ₽ за тот же период.",
    13,C["red"],True)

# 3 — Portfolio
s = add_slide(prs)
header(s,"Портфель кейсов","9 подтверждённых направлений · включая отдельный S2-кейс",3)
case_data=[
 ("01","Оптимизация маркетинговых расходов","V2 cost-preserve-volume сценарии",C["blue"]),
 ("02","Marketing Intelligence","сегменты, барьеры, источники",C["mint"]),
 ("03","Sales & Conversion Intelligence","воронка и допустимая помощь",C["gold"]),
 ("04","AI Content Factory","черновики и повторное использование",C["blue"]),
 ("05","Customer Growth & Monetization","раздельные когорты и офферы",C["mint"]),
 ("06","Customer Retention","сервисные сигналы и эскалация",C["gold"]),
 ("07","AI Campaign Manager","пакет подготовки, без автозапуска",C["blue"]),
 ("08","Data & Process Modeling","AS IS/TO BE, контроль и ledger",C["mint"]),
 ("09","AI Marketing Performance Manager","S2 · отдельная аналитика, не доп. экономия",C["gold"]),
]
for i,(num,title,body,a) in enumerate(case_data):
    col=i%3; row=i//3
    x=0.62+col*4.05; y=1.38+row*1.20
    rect(s,x,y,3.83,1.06,C["white"],True)
    pill(s,x+0.16,y+0.13,0.54,num,C["pale_blue"],a,9.5)
    txt(s,x+0.84,y+0.15,2.78,0.40,title,13.0,C["navy"],True)
    txt(s,x+0.16,y+0.66,3.48,0.27,body,10.2,C["muted"])
rect(s,0.62,5.18,12.0,1.11,C["pale_gold"],True)
txt(s,0.88,5.37,11.45,0.25,"Статус S2",12,C["gold"],True)
txt(s,0.88,5.70,11.35,0.43,
    "Отдельный аналитический кейс подтверждён собственными сценарными и аналитическими файлами и notebook. Его прогноз эффективности не является дополнительным независимым источником экономии и не суммируется с V2.",
    11.7,C["ink"])

# 4 — AS IS / TO BE
s = add_slide(prs)
header(s,"Операционная модель","От разрозненных данных — к контролируемому решению",4)
rect(s,0.62,1.40,12.05,1.13,C["white"],True)
pill(s,0.85,1.62,1.08,"AS IS",C["pale_red"],C["red"],10)
txt(s,2.13,1.58,10.15,0.58,
    "Ручной сбор spend и воронок → отдельные потоки маркетинга, продаж и контента → несогласованные периоды, когорты и KPI.",
    15,C["ink"])
steps=[
 ("1","Запрос","цель, период, KPI"),
 ("2","Data gate","источник, IDs, зрелость"),
 ("3","Анализ","read-only сценарии"),
 ("4","QA","формулы, факты, дубли"),
 ("5","Human gate","решение владельца"),
 ("6","Пилот","test / control"),
 ("7","Сверка","scale / iterate / stop")
]
for i,(n,t,b) in enumerate(steps):
    x=0.62+i*1.73
    rect(s,x,3.00,1.58,1.55,C["white"],True)
    pill(s,x+0.12,3.15,0.36,n,C["pale_blue"],C["blue"],9)
    txt(s,x+0.12,3.56,1.34,0.32,t,12.2,C["navy"],True)
    txt(s,x+0.12,3.94,1.34,0.45,b,10.2,C["muted"])
    if i<6:
        txt(s,x+1.57,3.52,0.16,0.28,"›",18,C["blue"],True,PP_ALIGN.CENTER)
rect(s,0.62,4.92,12.05,1.05,C["pale_mint"],True)
txt(s,0.87,5.16,11.5,0.56,
    "TO BE: уникальные статьи расходов · одинаковые 90-дневные окна · контрольная когорта · явное человеческое решение перед бюджетом, публикацией, CRM и контактом.",
    14,C["navy"],True)
txt(s,0.66,6.28,12.0,0.28,
    "Интеграции с CRM, billing, рекламными платформами и consent store в имеющемся проекте не подтверждены.",
    11.5,C["muted"])

# 5 — Campaign Manager
s = add_slide(prs)
header(s,"Роль 1 / AI Campaign Manager","Подготовить пакет кампании — не запускать его",5)
card(s,0.62,1.43,5.88,2.50,"AS IS",
     "Бриф, сегмент, медиаплан, тексты и согласования собираются разными участниками. Проверки тарифа, региона, условий и атрибуции могут идти отдельными потоками.",
     C["gold"],C["white"],16,14)
card(s,6.79,1.43,5.88,2.50,"TO BE",
     "Единый intake → проверенные product facts → сегмент и каналы → черновики текста/лендинга → дизайн эксперимента → review pack владельцу кампании.",
     C["blue"],C["white"],16,14)
mini=[
 ("Выход","brief, media plan, copy, landing, A/B-план"),
 ("Владелец","Campaign owner + Growth / Content / Finance"),
 ("KPI","time-to-approval, mature activation, CAC, margin, complaints")
]
for i,(t,b) in enumerate(mini):
    x=0.62+i*4.05
    card(s,x,4.25,3.83,1.35,t,b,[C["blue"],C["mint"],C["gold"]][i],C["white"],12.5,11.4)
rect(s,0.62,5.90,12.0,0.72,C["pale_red"],True)
txt(s,0.86,6.06,11.5,0.36,
    "Human gate: проверить тариф, регион, сроки акции, цену после акции, MNP-условия, claims, бюджет и tracking до любой публикации.",
    12.2,C["red"],True)

# 6 — Artifact
s = add_slide(prs)
header(s,"Пример существующего артефакта","MNP-макет — черновик с незаполненными фактами",6)
if ASSET.exists():
    s.shapes.add_picture(str(ASSET), Inches(0.75), Inches(1.45), width=Inches(3.25), height=Inches(4.57))
rect(s,4.35,1.45,8.25,2.07,C["white"],True)
txt(s,4.62,1.68,7.75,0.3,"Что уже подготовлено в локальном пакете",15,C["navy"],True)
bullets(s,4.62,2.08,7.72,1.2,[
    "copy deck, storyboard, A/B-план и структура лендинга без формы",
    "media plan, sales playbook и approval checklist",
    "редактируемые SVG-макеты; публикации и рассылки не выполнялись"
],12.8,C["ink"],5)
rect(s,4.35,3.78,3.91,1.71,C["pale_gold"],True)
txt(s,4.59,4.00,3.48,0.27,"Осторожно: это не готовый оффер",12.6,C["gold"],True)
txt(s,4.59,4.38,3.42,0.86,
    "На макете стоят placeholders бренда, тарифа, цены, региона и условий. Нужна проверка источником и редактором.",
    11.6,C["ink"])
rect(s,8.48,3.78,4.12,1.71,C["pale_blue"],True)
txt(s,8.72,4.00,3.65,0.27,"Черновой сценарий кампании",12.6,C["blue"],True)
txt(s,8.72,4.38,3.58,0.86,
    "Лимит 90 000 ₽ и прогноз 39,87 активации — отдельный малый сценарий; не утверждены и не прибавляются к V2.",
    11.6,C["ink"])
txt(s,4.40,5.83,8.1,0.46,
    "Фрагмент: examples/campaign_mnp/assets/banner_preview.png · локальный черновой макет, не интерфейсный скриншот.",
    10.3,C["muted"])

# 7 — Performance Manager / S2
s = add_slide(prs)
header(s,"Кейс 9 / AI Marketing Performance Manager","S2 · отдельная аналитика, не дополнительная экономия V2",7)
card(s,0.62,1.40,5.88,1.45,"AS IS · измерение",
     "Сводки по spend, каналам и воронке могут отличаться периодом и знаменателями. S2 включает диагностику каналов, бюджета и funnel.",
     C["gold"],C["white"],14,11.4)
card(s,6.79,1.40,5.88,1.45,"TO BE · контроль",
     "Проверка source IDs и знаменателей → разбор отклонений → сценарий fixed budget → рекомендация владельцу. Бюджет и запуск остаются у человека.",
     C["blue"],C["white"],14,11.4)
card(s,0.62,3.08,3.83,1.72,"Baseline · июнь–ноябрь",
     "Spend 2 001 306 ₽ · 5 000 лидов · 587 активаций\nCAC 3 409 ₽ · CPL 400 ₽ · CR 11,74%",
     C["blue"],C["white"],12.4,10.7)
card(s,4.67,3.08,3.83,1.72,"LIVE · декабрь",
     "Spend 290 160 ₽ · 600 лидов · 75 активаций\nCAC 3 869 ₽ · CPL 484 ₽ · CR 12,5%",
     C["mint"],C["white"],12.4,10.7)
card(s,8.72,3.08,3.90,1.72,"S2 · fixed-budget forecast",
     "Статус PENDING_APPROVAL. CPL −10%, относительный CR +10% → 91,67 активации; CAC 3 165 ₽; +22,22% активаций на рубль.",
     C["gold"],C["white"],12.1,10.7)
rect(s,0.62,5.12,12.0,1.37,C["pale_red"],True)
txt(s,0.88,5.30,11.4,0.28,"Ограничения и граница эффекта",12.5,C["red"],True)
txt(s,0.88,5.67,11.35,0.64,
    "Baseline и LIVE-декабрь несопоставимы; декабрь неполный. Прогноз — сценарий эффективности, не подтверждённый эффект AI и не −20% cash saving. A/B-знаменатели не сверяются с агрегатами, поэтому причинных claims нет. S2 не суммируется с экономией портфеля V2.",
    11.4,C["ink"])

# 8 — Base bridge
s = add_slide(prs)
header(s,"Экономика / базовый сценарий","AS IS → TO BE: чистый cash saving после AI и внедрения",8)
for i,(t,v,b,a) in enumerate([
 ("AS IS","1 894 680 ₽","90 дней · все 6 групп",C["navy"]),
 ("TO BE без новых затрат","1 665 753 ₽","до AI OPEX и внедрения",C["blue"]),
 ("TO BE полный","1 755 753 ₽","AI + внедрение включены",C["mint"]),
]):
    x=0.62+i*4.05
    card(s,x,1.38,3.83,1.14,t,b,a,C["white"],11.5,10.8,v)
# Table
x0=0.67; y0=2.82
cols=[4.15,2.35,2.35,2.55]
headers=["Статья","AS IS","TO BE full","Изменение"]
cx=x0
for i,hdr in enumerate(headers):
    txt(s,cx,y0,cols[i]-0.1,0.28,hdr,11.2,C["muted"],True,PP_ALIGN.LEFT if i==0 else PP_ALIGN.RIGHT)
    cx+=cols[i]
rows=[
 ("ФОТ","799 200","799 200","0"),
 ("Digital","870 480","691 353","−179 127"),
 ("Подрядчики","180 000","117 000","−63 000"),
 ("Прочие / lifecycle","45 000","58 200","+13 200"),
 ("AI OPEX","0","30 000","+30 000"),
 ("Внедрение","0","60 000","+60 000"),
 ("ИТОГО","1 894 680","1 755 753","−138 927"),
]
for r,row in enumerate(rows):
    yy=y0+0.38+r*0.41
    if r%2==0: rect(s,x0,yy-0.02,11.43,0.38,C["white"],True)
    cx=x0
    for i,val in enumerate(row):
        col = C["navy"] if r==6 else (C["red"] if i==3 and val.startswith("+") else C["ink"])
        txt(s,cx+0.05,yy,cols[i]-0.17,0.28,val,11.8 if r==6 else 11.5,col,r==6,
            PP_ALIGN.LEFT if i==0 else PP_ALIGN.RIGHT,margin=0.01)
        cx+=cols[i]
rect(s,0.67,6.23,11.43,0.42,C["pale_mint"],True)
txt(s,0.87,6.31,11.0,0.22,
    "Валовая экономия 228 927 ₽ − AI OPEX 30 000 ₽ − внедрение 60 000 ₽ = чистая экономия 138 927 ₽.",
    11.5,C["navy"],True)

# 9 — Scenario comparison
s = add_slide(prs)
header(s,"Экономика / три альтернативы","Все варианты ниже 20% — коммерческая сохранность не доказана",9)
txt(s,0.65,1.31,12,0.26,"Общая база AS IS: 1 894 680 ₽ за 90 дней · AI OPEX 30 000 ₽ и внедрение 60 000 ₽ во всех сценариях.",
    11.6,C["muted"])
scenario_data=[
 ("Консервативный","1 852 245 ₽","132 435 ₽","42 435 ₽","2,24%","47,15%","52,72 дня","148 ч","336 501 ₽",C["gold"],C["pale_gold"]),
 ("Базовый","1 755 753 ₽","228 927 ₽","138 927 ₽","7,33%","154,36%","27,15 дня","129 ч","240 009 ₽",C["blue"],C["pale_blue"]),
 ("Оптимистичный","1 666 961 ₽","317 719 ₽","227 719 ₽","12,02%","253,02%","18,77 дня","113 ч","151 217 ₽",C["mint"],C["pale_mint"]),
]
for i,d in enumerate(scenario_data):
    name,tobe,gross,net,pct,roi,pay,hours,gap,a,bg=d
    x=0.62+i*4.05
    rect(s,x,1.75,3.83,4.82,C["white"],True)
    pill(s,x+0.18,1.94,1.58,name,bg,a,9.5)
    txt(s,x+0.18,2.34,3.48,0.55,net,24,a,True)
    txt(s,x+0.18,2.92,3.45,0.25,f"чистая экономия · {pct}",11.5,C["muted"],True)
    vals=[
       ("TO BE full",tobe),("Валовая экономия",gross),("AI OPEX / внедрение","30 000 / 60 000 ₽"),
       ("ROI модели",roi),("Payback модели",pay),("Высвобождено",hours),("Gap до −20%",gap)
    ]
    yy=3.34
    for lab,val in vals:
        rect(s,x+0.18,yy+0.29,3.44,0.01,C["line"],False)
        txt(s,x+0.18,yy,1.68,0.24,lab,10.4,C["muted"],False)
        txt(s,x+1.80,yy,1.82,0.24,val,10.7,C["navy"],True,PP_ALIGN.RIGHT)
        yy+=0.43
txt(s,0.67,6.68,11.8,0.21,
    "ROI и окупаемость — формулы модели при равномерном эффекте; это не фактический cash flow. Часы не переводятся в экономию ФОТ.",
    10.2,C["muted"])

# 10 — commercial and target gap
s = add_slide(prs)
header(s,"Коммерческие guardrails","Выручка и маржинальный вклад — отдельно от денежной экономии",10)
commercial=[
 ("Консервативный","243 → 250","+7","+18 675 ₽","+10 832 ₽","336 501 ₽",C["gold"],C["pale_gold"]),
 ("Базовый","243 → 255","+12","+36 750 ₽","+21 315 ₽","240 009 ₽",C["blue"],C["pale_blue"]),
 ("Оптимистичный","243 → 263","+20","+59 100 ₽","+34 278 ₽","151 217 ₽",C["mint"],C["pale_mint"]),
]
for i,(name,acts,delta,rev,cont,gap,a,bg) in enumerate(commercial):
    x=0.62+i*4.05
    rect(s,x,1.47,3.83,3.28,C["white"],True)
    pill(s,x+0.18,1.68,1.55,name,bg,a,9.5)
    txt(s,x+0.18,2.10,3.45,0.46,acts,25,C["navy"],True)
    txt(s,x+0.18,2.57,3.35,0.25,f"активации ({delta})",11.2,C["muted"])
    rect(s,x+0.18,2.97,3.44,0.015,C["line"],False)
    txt(s,x+0.18,3.18,1.55,0.24,"Δ выручки",10.8,C["muted"])
    txt(s,x+1.74,3.18,1.85,0.24,rev,11.6,C["navy"],True,PP_ALIGN.RIGHT)
    txt(s,x+0.18,3.57,1.55,0.42,"Доп. вклад\nдо маркетинга",10.2,C["muted"])
    txt(s,x+1.74,3.66,1.85,0.24,cont,11.6,C["navy"],True,PP_ALIGN.RIGHT)
    txt(s,x+0.18,4.24,1.55,0.23,"Gap до цели",10.8,C["muted"])
    txt(s,x+1.74,4.24,1.85,0.23,gap,11.6,a,True,PP_ALIGN.RIGHT)
rect(s,0.62,5.03,12.0,1.18,C["pale_blue"],True)
txt(s,0.88,5.26,11.45,0.28,"Как читать",13,C["blue"],True)
txt(s,0.88,5.62,11.35,0.40,
    "Дополнительная выручка и вклад не засчитываются в цель −20%. Для подтверждения сохранения результата нужны сопоставимая зрелая когорта и контролируемое измерение.",
    12.4,C["ink"])

# 11 — Conversion Manager
s = add_slide(prs)
header(s,"Роль 3 / AI Customer Conversion Manager","Воронка и точки потерь · без автоматических контактов",11)
stages=[("600","лидов"),("459","контактов"),("274","квалифицированы"),("147","заявок"),("75","активаций")]
for i,(v,lbl) in enumerate(stages):
    x=0.62+i*2.45
    rect(s,x,1.42,2.19,0.98,C["white"],True)
    txt(s,x+0.12,1.55,1.95,0.38,v,23,C["blue"],True,PP_ALIGN.CENTER)
    txt(s,x+0.12,1.96,1.95,0.22,lbl,10.8,C["muted"],True,PP_ALIGN.CENTER)
    if i<4: txt(s,x+2.15,1.72,0.25,0.3,"→",15,C["muted"],True,PP_ALIGN.CENTER)
card(s,0.62,2.73,3.46,2.28,"MNP · отдельно",
     "LIVE: 35 из 251 завершены (13,9%); 216 не завершены. MNP completion не равен активации.",
     C["gold"],C["white"],14,12.0)
card(s,4.28,2.73,4.01,2.28,"Потери в агрегатной воронке",
     "Самая крупная абсолютная потеря: contact→qualified, 459→274 (−185). Самая крупная относительная: application→activation, 147→75 (−72; ≈49%).",
     C["blue"],C["white"],13.2,11.6)
card(s,8.49,2.73,4.13,2.28,"TO BE · проверка до помощи",
     "Сначала проверить зрелость когорты, consent и доступность; затем тестировать допустимую помощь с контролем.",
     C["mint"],C["white"],13.2,11.6)
rect(s,0.62,5.32,12.0,1.12,C["pale_red"],True)
txt(s,0.86,5.50,11.45,0.72,
    "Только агрегатный draft: без причин/barrier mix. 14-дневное окно — проектное определение к проверке, зрелость когорты 1–8 декабря не подтверждена. Очередь contactable не означает consent или текущую доступность; outreach и изменение CRM не выполнялись.",
    11.8,C["red"],True)

# 12 — Architecture and real interface captures
s = add_slide(prs)
header(s,"Архитектура и интерфейс","Компоненты, локальные UI-снимки и границы интеграции",12)
boxes=[
 (0.62,1.35,2.45,0.72,"Интерфейсы","Web UI · Telegram",C["pale_blue"],C["blue"]),
 (3.35,1.35,2.45,0.72,"MAIN","intake · план · QA",C["navy"],C["white"]),
 (6.08,1.35,3.00,0.72,"Профильные роли","marketing · growth · sales · content",C["pale_mint"],C["mint"]),
 (9.37,1.35,3.24,0.72,"Выходы","отчёты · черновики · сценарии",C["white"],C["blue"])
]
for x,y,w,h,t,b,fill,a in boxes:
    rect(s,x,y,w,h,fill,True)
    tc=C["white"] if fill==C["navy"] else C["navy"]
    txt(s,x+0.12,y+0.10,w-0.24,0.22,t,11.5,tc,True)
    txt(s,x+0.12,y+0.37,w-0.24,0.25,b,8.9,tc)
for x in [3.10,5.83,9.12]:
    txt(s,x,1.58,0.18,0.25,"→",13,C["muted"],True,PP_ALIGN.CENTER)
mid=[
 (0.62,"Локальные материалы","CSV · JSON · Excel"),
 (3.69,"Knowledge / RAG","read-only · источник"),
 (6.76,"Economics model","90 дней · RUB · IDs"),
 (9.83,"QA","проверка человеком")
]
for x,t,b in mid:
    rect(s,x,2.20,2.80,0.58,C["white"],True)
    txt(s,x+0.13,2.27,2.54,0.20,t,10.4,C["navy"],True)
    txt(s,x+0.13,2.49,2.54,0.20,b,8.8,C["muted"])
txt(s,0.66,2.83,12.0,0.22,
    "Существующие captures · в обоих интерфейсах выбран оптимистичный сценарий",
    10.4,C["muted"],True)
for x,caption,path in [
    (0.62,"Dashboard · оптимистичный сценарий",DASHBOARD),
    (6.79,"Calculator · оптимистичный сценарий",CALCULATOR),
]:
    rect(s,x,3.10,5.88,3.38,C["white"],True,line=C["line"])
    txt(s,x+0.16,3.20,5.56,0.22,caption,10.8,C["navy"],True)
    if path.exists():
        picture_contain(s,path,x+0.12,3.45,5.64,2.94)
rect(s,0.62,6.57,12.0,0.31,C["pale_red"],True)
txt(s,0.82,6.60,11.62,0.22,
    "Локальные captures интерфейсов проекта, не операционные данные Альфа-Мобайл; CRM, billing и Ads не подтверждены как подключённые.",
    9.1,C["red"],True)

# 13 — Roadmap
s = add_slide(prs)
header(s,"План внедрения","90 дней: сначала база, затем пилот, потом решение",13)
road=[
 ("Дни 1–14","G0 · baseline","Владельцы, scope, уникальные расходы, словарь активации / выручки / CX.","100% статей с ID, owner, source, status",C["blue"]),
 ("Дни 15–30","G1 · data & safety","Read-only агрегаты, сверка событий, privacy/security review, обучение.","Воспроизводимая baseline-отчётность",C["mint"]),
 ("Дни 31–45","G2 · дизайн","Один use case; гипотеза, MDE/sample size, test/control, stop rules.","План зарегистрирован до теста",C["gold"]),
 ("Дни 46–75","Пилот*","Ограниченный бюджет; ручные проверки; weekly readout; guardrails.","Tracking полный; нет breach",C["blue"]),
 ("Дни 76–90","G3 · итог","Дозревание когорт, Finance reconciliation, causal review.","Scale / iterate / stop",C["mint"]),
]
for i,(period,title,body,kpi,a) in enumerate(road):
    x=0.62+i*2.43
    rect(s,x,1.48,2.25,3.87,C["white"],True)
    pill(s,x+0.15,1.68,1.5,period,C["pale_blue"],a,9.2)
    txt(s,x+0.15,2.12,1.95,0.43,title,14,C["navy"],True)
    txt(s,x+0.15,2.66,1.95,1.34,body,11.1,C["muted"])
    rect(s,x+0.15,4.18,1.93,0.01,C["line"],False)
    txt(s,x+0.15,4.34,1.93,0.72,kpi,10.8,a,True)
rect(s,0.62,5.70,12.0,0.73,C["pale_gold"],True)
txt(s,0.87,5.88,11.45,0.38,
    "* Пилот запускается только после отдельного согласования; календарь — план, не обязательство или уже идущее внедрение.",
    12.0,C["ink"],True)

# 14 — Human gates
s = add_slide(prs)
header(s,"Контроль и ответственность","Человек утверждает каждое бизнес-действие",14)
gates=[
 ("G0 · Мандат","CMO / sponsor","границы затрат, owners, права доступа, approval matrix",C["blue"],C["pale_blue"]),
 ("G1 · Данные","Finance / Data / Privacy","период, зрелость, consent/suppression, source IDs, сверка",C["mint"],C["pale_mint"]),
 ("G2 · Пилот","Process owner + Analytics","гипотеза, control, KPI, sample/MDE, stop/guardrail",C["gold"],C["pale_gold"]),
 ("G3 · Масштаб","CMO + CFO + CX","reconciliation, причинность, commercial/CX guardrails, решение",C["red"],C["pale_red"]),
]
for i,(t,owner,body,a,bg) in enumerate(gates):
    col=i%2; row=i//2
    x=0.62+col*6.15; y=1.47+row*1.95
    rect(s,x,y,5.90,1.68,C["white"],True)
    pill(s,x+0.18,y+0.17,1.72,t,bg,a,9.5)
    txt(s,x+2.10,y+0.18,3.55,0.28,owner,11.5,C["navy"],True,PP_ALIGN.RIGHT)
    txt(s,x+0.18,y+0.68,5.48,0.67,body,12.4,C["ink"])
rect(s,0.62,5.72,12.0,0.79,C["navy"],True)
txt(s,0.88,5.91,11.45,0.40,
    "ИИ готовит анализ и черновики. Человек решает: тариф и claims · бюджет · запуск · публикация · CRM · клиентский контакт.",
    12.4,C["white"],True,PP_ALIGN.CENTER)

# 15 — Close / methodology
s = add_slide(prs)
header(s,"Следующий шаг","Проверить достижимость цели на фактическом периметре",15)
rect(s,0.62,1.48,5.78,3.48,C["white"],True)
txt(s,0.88,1.72,5.2,0.35,"Что нужно до решения о −20%",16,C["navy"],True)
bullets(s,0.88,2.23,5.12,2.24,[
    "сопоставимые 90-дневные расходы, счета и уникальные IDs",
    "фактическая стоимость AI и внедрения",
    "зрелые когорты: paid activation, выручка и маржинальный вклад",
    "контрольное измерение и клиентские guardrails"
],12.6,C["ink"],8)
rect(s,6.68,1.48,5.93,3.48,C["pale_blue"],True)
txt(s,6.95,1.72,5.35,0.35,"Рекомендуемый старт",16,C["navy"],True)
txt(s,6.95,2.24,5.15,1.03,
    "Согласовать владельцев и определения → read-only baseline → выбрать один пилот → получить отдельные approvals.",
    15,C["ink"],True)
txt(s,6.95,3.70,5.15,0.76,
    "Не менять бюджет, CRM и клиентские коммуникации до отдельного решения.",
    13,C["red"],True)
rect(s,0.62,5.22,12.0,1.31,C["navy"],True)
txt(s,0.88,5.42,11.42,0.27,"Методологическое примечание",11.2,"9DB1CA",True)
txt(s,0.88,5.77,11.40,0.62,
    "Все показатели и примеры — проектная демонстрационная модель условного MVNO, не фактические данные Альфа-Мобайл. V2 — плановый сценарий на 01.01–31.03.2027; причинный эффект и сохранение результата требуют сопоставимой зрелой когорты и контролируемого измерения.",
    11.6,C["white"])
repo_url = "https://github.com/alisa748/AI-Marketing-Sales-Transformation-Hub"
github_line = txt(s,0.88,6.63,11.40,0.22,
    "GitHub (private): " + repo_url, 9.5,C["muted"])
github_line.text_frame.paragraphs[0].runs[0].hyperlink.address = repo_url
resource_links = [
    ("Документы", repo_url + "/tree/main/docs", 1.48, 0.82),
    ("Демо", repo_url + "/tree/main/artifacts/alpha_mobile_ai_transformation_2026-12-24", 2.50, 0.60),
    ("Dashboard (HTML)", repo_url + "/blob/main/" + quote("artifacts/alpha_mobile_ai_transformation_2026-12-24/06_Панель_сценариев.html", safe="/"), 3.42, 1.35),
    ("Calculator (HTML)", repo_url + "/blob/main/" + quote("artifacts/alpha_mobile_ai_transformation_2026-12-24/07_Калькулятор_экономического_эффекта.html", safe="/"), 4.96, 1.42),
    ("Jupyter", repo_url + "/tree/main/notebooks/public/v2", 6.60, 0.75),
    ("Actions", repo_url + "/actions", 7.52, 0.68),
]
txt(s,0.88,6.89,0.52,0.16,"Links:",8.0,C["muted"],True,margin=0.01)
for label, url, x, width in resource_links:
    link_box = txt(s,x,6.89,width,0.16,label,8.0,C["blue"],margin=0.01)
    run = link_box.text_frame.paragraphs[0].runs[0]
    run.hyperlink.address = url
    run.font.underline = True

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
