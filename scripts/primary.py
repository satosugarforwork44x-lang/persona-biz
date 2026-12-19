#!/usr/bin/env python3
"""Primary industry checks (farming, livestock, indoor farming, fishing, aquaculture, forestry): B68-B73.

Nature sets the volume, the market sets the price, imports set the input cost, and the land, water or
quota decides whether the business may produce at all. A plan that takes a good year's yield at a peak
year's price hides all four. Standard library only. See references/primary.md.
"""
from __future__ import annotations

from statistics import mean, pstdev
from i18n import L, T, V

PLAN_PCTL = 0.75  # a plan above the 75th percentile of the yield or price history is optimistic (assumption)
PEAK = 0.95  # a plan price within 5 % of the historic peak is anchored on the peak (assumption)
DOWNSIDE = 0.2  # a worst year 20 % below the mean needs insurance or a buffer (assumption)
PRICE_CV = 0.15  # price variation above 15 % (coefficient of variation) is volatile (assumption)
CONTRACTED = 0.3  # less than 30 % of sales at agreed prices leaves the price open (assumption)
INPUT_SHARE = 0.4  # purchased feed, fertiliser, fuel or energy above 40 % of cost (assumption)
FOREIGN = 0.3  # more than 30 % of the workforce on foreign-worker schemes (assumption)
SEASONAL = 0.5  # more than half of the labour seasonal (assumption)
SUCCESSION_AGE = 65  # owner age from which a successor must be named (assumption; average farmer age is near 68-69)
ANIMALS = ("livestock", "poultry", "aquaculture")


def _n(x: float) -> str:
    """Readable number: thousands separators for large values, three significant digits for small ones."""
    return f"{x:,.0f}" if abs(x) >= 100 else f"{x:.3g}"


def _series(d: dict | None) -> list[float]:
    return [float(v) for _, v in sorted((d or {}).items(), key=lambda kv: int(kv[0]))]


def _pctl(xs: list[float], q: float) -> float:
    s = sorted(xs)
    if not s:
        return 0.0
    i = q * (len(s) - 1)
    lo, hi = int(i), min(int(i) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def yield_risk(p: dict) -> tuple[bool | None, str]:
    """B68: the plan's volume against the yield history; downside cover."""
    y = p.get("yield") or {}
    hist, plan = _series(y.get("history")), y.get("plan")
    ins = p.get("insurance") or {}
    if not hist or plan is None:
        return None, L("yield history (10 years if possible) and planned yield not given; ask for the worst year and how it was covered", "収量の記録（できれば10年）と計画の収量が書かれていない。最も悪い年と、その補い方を聞く")
    m, lo = mean(hist), min(hist)
    why = []
    if plan > _pctl(hist, PLAN_PCTL):
        why.append(L(f"planned yield {_n(plan)} above the 75th percentile of {len(hist)} years ({_n(_pctl(hist, PLAN_PCTL))}; mean {_n(m)})", f"計画の収量 {V(_n(plan))} は、{V(len(hist))} 年間の上位25%の線を超える（{V(_n(_pctl(hist, PLAN_PCTL)))}、平均 {V(_n(m))}）"))
    down = (m - lo) / m if m else 0
    if down > DOWNSIDE and not (ins.get("revenue") or ins.get("yield")):
        why.append(L(f"worst year {down:.0%} below the mean with no revenue or yield insurance", f"最も悪い年は平均より {down:.0%} 少なく、収入や収量の保険がない"))
    return bool(why), "; ".join(why) or L(f"planned yield {_n(plan)} within the history (mean {_n(m)}, worst {_n(lo)}); downside covered", f"計画の収量 {V(_n(plan))} は過去の範囲内（平均 {V(_n(m))}、最低 {V(_n(lo))}）。不作への備えもある")


def price_risk(p: dict) -> tuple[bool | None, str]:
    """B69: the plan's price against the price history; share sold at agreed prices."""
    pr = p.get("price") or {}
    hist, plan = _series(pr.get("history")), pr.get("plan")
    if not hist or plan is None:
        return None, L("price history and planned price not given; ask which year's price the plan uses", "価格の記録と計画の価格が書かれていない。計画がどの年の価格かを聞く")
    m = mean(hist)
    cv = pstdev(hist) / m if m and len(hist) > 1 else 0
    why = []
    if plan >= PEAK * max(hist):
        why.append(L(f"planned price {_n(plan)} at the historic peak ({_n(max(hist))}); the mean is {_n(m)}", f"計画の価格 {V(_n(plan))} は過去最高（{V(_n(max(hist)))}）並み。平均は {V(_n(m))}"))
    elif plan > _pctl(hist, PLAN_PCTL):
        why.append(L(f"planned price {_n(plan)} above the 75th percentile ({_n(_pctl(hist, PLAN_PCTL))})", f"計画の価格 {V(_n(plan))} は上位25%の線（{V(_n(_pctl(hist, PLAN_PCTL)))}）を超える"))
    cs = pr.get("contracted_share")
    if cv > PRICE_CV and (cs is None or cs < CONTRACTED) and not (p.get("insurance") or {}).get("revenue"):
        why.append(L(f"price varies {cv:.0%} year to year and {('only ' + format(cs, '.0%')) if cs is not None else 'an unknown share'} is sold at agreed prices, with no revenue insurance", f"価格は年ごとに {cv:.0%} 変動し、契約価格で売る割合は{('わずか ' + format(cs, '.0%')) if cs is not None else '不明'}。収入の保険もない"))
    return bool(why), "; ".join(why) or L(f"planned price {_n(plan)} near the mean {_n(m)}; variation {cv:.0%}", f"計画の価格 {V(_n(plan))} は平均 {V(_n(m))} に近い。変動 {cv:.0%}")


def input_risk(p: dict) -> tuple[bool | None, str]:
    """B70: purchased inputs (feed, fertiliser, fuel, electricity) and whether their cost can be passed on.
    For indoor farming: energy cost per unit against what field-grown produce sells for."""
    inp, en = p.get("inputs") or {}, p.get("energy") or {}
    if not inp and not en:
        return None, L("cost share of feed, fertiliser, fuel and energy not given", "飼料・肥料・燃料・電力の費用の割合が書かれていない")
    why = []
    sh = inp.get("share_of_cost")
    imported = [i["name"] for i in inp.get("items") or [] if i.get("imported")]
    if sh is not None and sh > INPUT_SHARE and not (inp.get("pass_through") or inp.get("hedged")):
        why.append(L(f"purchased inputs {sh:.0%} of cost", f"購入する資材が費用の {sh:.0%}") + (L(f" ({', '.join(imported)} imported: exchange rate and world prices)", f"（{V(', '.join(imported))} は輸入：為替と国際価格に左右される）") if imported else "")
                   + L(", not passed on or hedged", "。価格転嫁もヘッジもない"))
    if en.get("cost_per_unit") is not None and en.get("field_price_per_unit"):
        if en["cost_per_unit"] > en["field_price_per_unit"]:
            why.append(L(f"energy alone {en['cost_per_unit']:g} per unit against a field-grown price of {en['field_price_per_unit']:g}: the premium has to hold for every unit", f"電力だけで1単位 {en['cost_per_unit']:g}、露地物の価格は {en['field_price_per_unit']:g}：すべての単位で割高な価格を保つ必要がある"))
    if not why and sh is None and en.get("cost_per_unit") is None:
        return None, (L("cost share of purchased inputs not given", "購入する資材の費用の割合が書かれていない") + (L(f" ({', '.join(imported)} imported)", f"（{V(', '.join(imported))} は輸入）") if imported else "")
                      + L("; ask how much of the cost they are and whether prices pass them on", "。費用に占める割合と、価格に転嫁できるかを聞く"))
    return bool(why), "; ".join(why) or L("input costs covered by pass-through, hedging or a margin over field-grown prices", "資材費は転嫁・ヘッジ・露地物との価格差でまかなえる")


def bio_risk(p: dict) -> tuple[bool | None, str]:
    """B71: disease, pests and losses of the stock itself (avian influenza, swine fever, foot-and-mouth, red tide):
    one outbreak can mean culling the whole site."""
    kind = p.get("kind")
    b = p.get("biosecurity") or {}
    if kind not in ANIMALS and not b:
        return False, L("no animal stock; crop pests fall under yield (B68)", "家畜はいない。作物の病害虫は収量（B68）で見る")
    if not b:
        return None, L("sites, biosecurity plan, outbreaks in the area and insurance or compensation not given", "拠点、防疫計画、周辺の発生、保険や補償が書かれていない")
    why = []
    if (b.get("sites") or 1) <= 1:
        why.append(L("one site: one outbreak stops all production", "拠点が1か所：1回の発生で生産がすべて止まる"))
    if not b.get("plan"):
        why.append(L("no biosecurity plan (hygiene zones, vehicle and visitor control, wild-bird and wildlife barriers)", "防疫計画がない（衛生区域、車両と来訪者の管理、野鳥と野生動物の対策）"))
    if not b.get("insurance"):
        why.append(L("no livestock mutual aid, insurance or check of what public compensation covers (it pays for culled animals, not lost sales)", "家畜共済や保険がなく、公的補償の範囲も確かめていない（補償は殺処分した家畜が対象で、失った売上は対象外）"))
    if b.get("outbreaks_nearby"):
        why.append(L(f"outbreaks nearby: {'; '.join(b['outbreaks_nearby'])}", f"近隣での発生：{V('; '.join(b['outbreaks_nearby']))}"))
    return bool(why), "; ".join(why) or L("several sites, a biosecurity plan and cover in place", "複数の拠点、防疫計画、補償がある")


def rights_risk(p: dict) -> tuple[bool | None, str]:
    """B72: the right to produce: farmland lease against payback, eligibility to own farmland, water rights,
    fishing rights or quota, forest boundaries."""
    ld = p.get("land") or {}
    if not ld:
        return None, L("land tenure, lease terms, water rights or quota not given", "土地の権利、賃借の条件、水利権や漁獲枠が書かれていない")
    why = []
    if ld.get("lease_years_left") is not None and ld.get("payback_years") and ld["lease_years_left"] < ld["payback_years"]:
        why.append(L(f"lease ends in {ld['lease_years_left']} years, investment pays back in {ld['payback_years']}", f"賃借は残り {V(ld['lease_years_left'])} 年、投資の回収は {V(ld['payback_years'])} 年"))
    if ld.get("eligible_owner") is False:
        why.append(L("company may not own farmland (not an eligible farmland-owning corporation): lease only", "会社は農地を所有できない可能性がある（農地所有適格法人ではない）：賃借だけ"))
    if ld.get("water_rights") is False:
        why.append(L("no secured water rights", "水利権を確保していない"))
    if p.get("kind") in ("fishery", "aquaculture") and not ld.get("quota_or_right"):
        why.append(L("fishing right or catch quota not stated", "漁業権か漁獲枠が書かれていない"))
    if p.get("kind") == "forestry" and ld.get("boundaries_fixed") is False:
        why.append(L("forest boundaries not fixed", "森林の境界が確定していない"))
    return bool(why), "; ".join(why) or L("tenure and rights cover the payback period", "土地の権利が、投資の回収期間より長い")


def workforce_risk(p: dict) -> tuple[bool | None, str]:
    """B73: who will do the work: owner age and successor, foreign-worker schemes, seasonal labour."""
    w = p.get("workforce") or {}
    if not w:
        return None, L("owner age, successor, foreign and seasonal share of labour not given", "経営者の年齢、後継者、外国人と季節労働の割合が書かれていない")
    why = []
    if (w.get("owner_age") or 0) >= SUCCESSION_AGE and not w.get("successor"):
        why.append(L(f"owner {w['owner_age']} with no named successor", f"経営者 {V(w['owner_age'])} 歳で、後継者が決まっていない"))
    if (w.get("foreign_share") or 0) > FOREIGN and not w.get("scheme_change_plan"):
        why.append(L(f"{w['foreign_share']:.0%} of the work on foreign-worker schemes with no plan for scheme changes (Japan: technical intern training gives way to the employment-for-skill-development system from April 2027, in which workers may change employer: pay and conditions must keep them)", f"作業の {w['foreign_share']:.0%} を外国人材の制度に頼り、制度変更への計画がない（日本では2027年4月に技能実習から育成就労に移り、本人が転職できるようになる。待遇で引き留める必要がある）"))
    if (w.get("seasonal_share") or 0) > SEASONAL and not w.get("seasonal_source"):
        why.append(L(f"{w['seasonal_share']:.0%} seasonal labour with no secured source", f"季節労働が {w['seasonal_share']:.0%} で、確保の見込みがない"))
    return bool(why), "; ".join(why) or L("workforce and succession covered", "人手と後継者の見通しがある")


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    p = (case.get("facts") or {}).get("primary") or {}
    return {"B68": yield_risk(p), "B69": price_risk(p), "B70": input_risk(p), "B71": bio_risk(p), "B72": rights_risk(p), "B73": workforce_risk(p)}
