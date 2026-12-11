"""Server-side versions of the trip-cost, budget and packing widgets from assets/app.js.

The browser script still replaces these boxes with the interactive versions. Writing the
same numbers into the HTML means the page is complete without JavaScript, so search engines
and slow phones see a filled page instead of "Loading…" and empty boxes.
Keep the formulas in step with trip(), budgetFrom() and packing() in assets/app.js.
"""
import html, json, math, os, re

_HERE = os.path.dirname(os.path.abspath(__file__))
MONTH_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MONTH_UR = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]


def _load_ur():
    for path in (os.path.join(_HERE, "assets", "app.js"), os.path.join(_HERE, "..", "assets", "app.js")):
        if os.path.exists(path):
            m = re.search(r"var U = (\{.*?\});\n", open(path, encoding="utf-8").read())
            if m:
                return json.loads(m.group(1))
    return {}


U = _load_ur()
e = lambda s: html.escape(str(s), quote=True)


def _t(x, ur):
    return (ur and U.get(x)) or x


def _jround(x):
    return math.floor(x + 0.5)


def fmt(n):
    return f"{int(n):,}"


def rs(n):
    return "Rs " + fmt(_jround(n / 500) * 500)


def rsk(n):
    v = _jround(n / 500) * 500 / 1000
    return "Rs " + (f"{v:,.1f}".rstrip("0").rstrip(".")) + "k"


def route_km(p, o, C):
    d = C["delta"].get(p["route"]) or C["delta"]["isb"]
    return max(30, p["km"] + (d["psh"] if o == "psh" else d["lhr"] if o == "lhr" else 0))


def trip(p, o, people, nights, mode, level, C):
    km = route_km(p, o, C)
    if mode == "car":
        t = math.ceil(people / 5) * (2 * km / C["kmPerLitre"] * C["petrol"] + 2 * km * C["tollPerKm"])
    else:
        t = _jround(km * C["coachPerKm"] / 50) * 50 * 2 * people
    rooms = math.ceil(people / C["peopleRoom"])
    hotel = rooms * nights * C["hotel"][level]
    food = people * (nights + 1) * C["food"][level]
    jeep = p["jeep"] * math.ceil(people / 6) if p.get("jeep") else 0
    total = t + hotel + food + jeep
    return {"km": km, "transport": t, "hotel": hotel, "food": food, "jeep": jeep, "rooms": rooms, "total": total, "per": total / people}


def budget_from(p, C):
    return trip(p, "isb", 2, 2, "coach", "budget", C)["per"]


def price_text(p, C, ur=False):
    return _t("From ", ur) + rsk(budget_from(p, C)) + " " + _t("pp", ur)


def calc_html(p, C, ur=False):
    """Static example for 4 people from Islamabad, 3 nights, own car, mid-range (the planner's defaults)."""
    people, nights = 4, 3
    t = trip(p, "isb", people, nights, "car", "mid", C)
    if ur:
        intro = f"مثال: اسلام آباد سے {people} افراد، {nights} راتیں، اپنی گاڑی، درمیانہ معیار۔"
        rows = [(f"پیٹرول + ٹول، آنا جانا ({fmt(t['km'] * 2)} کلومیٹر، پیٹرول {C['petrol']} روپے فی لیٹر)", t["transport"]),
                (f"ہوٹل: {t['rooms']} کمرے × {nights} راتیں", t["hotel"]),
                (f"کھانا: {people} × {nights + 1} دن", t["food"])]
        note = f"{e(C['updated'])} کے نرخوں پر اندازہ۔ جون تا اگست اور عید پر ہوٹل 30 تا 50 فیصد مہنگے ہوتے ہیں۔ ٹکٹ، کشتی رانی اور خریداری الگ ہیں۔" + (" ہوائی سفر بھی ممکن ہے: پہنچنے کا طریقہ دیکھیں۔" if p.get("fly") else "")
    else:
        intro = f"Example: {people} people from Islamabad, {nights} nights, own car, mid-range hotels."
        rows = [(f"Fuel + tolls, return ({fmt(t['km'] * 2)} km, petrol Rs {C['petrol']}/L)", t["transport"]),
                (f"Hotel: {t['rooms']} room{'s' if t['rooms'] > 1 else ''} × {nights} night{'s' if nights > 1 else ''}", t["hotel"]),
                (f"Food: {people} × {nights + 1} days", t["food"])]
        note = f"Estimates with {e(C['updated'])} rates. Hotels cost 30–50% more in June–August and on Eid. Entry tickets, boating and shopping are extra." + (" Flying is also possible: see Getting there." if p.get("fly") else "")
    if t["jeep"]:
        rows.append((_t("Local jeep hire (estimate)", ur), t["jeep"]))
    body = "".join(f'<tr><td>{e(a)}</td><td class="num">{rs(b)}</td></tr>' for a, b in rows)
    return (f'<p class="note">{e(intro)}</p><div class="c-out"><div class="table"><table><tbody>{body}</tbody></table></div>'
            f'<div class="total"><span>{e(_t("Estimated total · ", ur))}<strong>{rs(t["per"])}</strong> {e(_t("per person", ur))}</span><b>{rs(t["total"])}</b></div>'
            f'<p class="note">{note}</p></div>')


def packing(p, m, ur=False):
    T = lambda x: _t(x, ur)
    winter, shoulder, summer, monsoon = m in (10, 11, 0, 1), m in (2, 3, 9), m in (4, 5, 6, 7), m in (6, 7)
    g = [(T("Always"), [T("CNIC (passport for foreigners) + photocopies"), T("Cash: ATMs thin out after main towns"), T("Power bank and car charger"), T("First-aid kit and your regular medicines"), T("Sunscreen, sunglasses, cap"), T("Water bottle and snacks"), T("Rubbish bag: carry your litter back")])]
    cold = []
    if p["alt"] >= 1800 or winter:
        cold += [T("Warm jacket and a sweater"), T("Warm cap")]
    if (p["alt"] >= 2500 and (winter or shoulder)) or p["alt"] >= 3500 or (winter and p["alt"] >= 1800):
        cold += [T("Heavy down jacket"), T("Gloves and woollen socks"), T("Thermal inner wear"), T("Lip balm and moisturiser")]
    if cold:
        g.append((T("For the cold"), cold))
    if winter and p["alt"] >= 1800:
        g.append((T("Snow & ice"), [T("Shoes with good grip or snow boots"), T("Snow chains for the car"), T("Blanket and extra food in the car"), T("Check road closures before leaving")]))
    if summer and p["alt"] < 1600:
        g.append((T("For the heat"), [T("Light cotton clothes"), T("ORS sachets"), T("Wide hat or umbrella for sun")]))
    if monsoon:
        g.append((T("Monsoon (Jul–Aug)"), [T("Raincoat or umbrella"), T("Waterproof bag for phone and papers"), T("Extra day in your plan for landslides")]))
    if re.search(r"jeep|hike|trek|walk", p["vehicle"] + " " + p["reach"], re.I):
        g.append((T("Jeep & hiking"), [T("Comfortable walking shoes"), T("Small daypack"), T("Motion-sickness tablets for jeep tracks"), T("Cash for jeep hire (agree the price first)")]))
    if re.search(r"no signal|weak|none|patchy|limited", p["network"], re.I):
        g.append((T("No signal zone"), [T("Download offline maps before you go"), T("Tell someone your route and return time"), T("Torch or headlamp"), T("Write emergency numbers on paper")]))
    if re.search(r"camp", p["stay"], re.I):
        g.append((T("Camping"), [T("Warm sleeping bag"), T("Torch and spare batteries"), T("Mat or extra blanket")]))
    if p["alt"] >= 3000:
        g.append((T("High altitude"), [T("Climb slowly and drink plenty of water"), T("Ask a doctor before the trip about altitude-sickness medicine"), T("Go down if headache or breathlessness gets worse")]))
    return g


def best_month(p):
    """First month marked best ("2") in the place's season string, else the first open month."""
    for mark in ("2", "1"):
        if mark in p["months"]:
            return p["months"].index(mark)
    return 6


def packs_html(p, ur=False):
    m = best_month(p)
    month = (MONTH_UR if ur else MONTH_EN)[m]
    intro = f"{month} میں سفر کے لیے (بہترین موسم):" if ur else f"For a trip in {month} (best season):"
    groups = "".join(f"<div><h4>{e(h)}</h4><ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul></div>" for h, items in packing(p, m, ur))
    return f'<p class="note">{e(intro)}</p><div class="packs">{groups}</div>'


def reports_sum_html(ur=False):
    text = "ابھی کوئی جائزہ نہیں۔ اپنے سفر کا تجربہ سب سے پہلے بتائیں۔" if ur else "No traveller reviews yet. Be the first to share how your trip went."
    return f'<p class="note">{text}</p>'
