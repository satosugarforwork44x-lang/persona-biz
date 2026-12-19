#!/usr/bin/env python3
"""Fit with the company, sourcing what is missing, product cycles, customer renewal, cadence against rivals: B81-B85.

Two situations share these checks.
1. A new-business unit weighing a new business: does it fit this company (a channel that reaches the buyers,
   customers in common, capabilities on hand), how to source what is missing (build, buy, partner, license in),
   and can it follow its first product with the next ones, or is it a one-hit product?
2. Marketing for an existing product whose sales are fading while the market is still there: rivals renew
   faster, the technology dates, the brand is known to older buyers only, and new buyers do not come.

Sources: Teece 1986 and 2010 (complementary assets, profiting from innovation); Capron & Mitchell 2012
(build, borrow or buy); Christensen 1997 (incumbents and new entrants); Sharp 2010 and Romaniuk & Sharp 2016
(growth comes from new and light buyers, mental and physical availability); Keller 1993 (brand equity);
Fine 1998 (clockspeed); Chesbrough 2006 (licensing in and out). Standard library only. See
references/product_strategy.md.
"""
from __future__ import annotations

import json
from pathlib import Path
from statistics import median
from i18n import L, T, V

OVERLAP = 0.3  # less than 30 % of target buyers already buy from the company (assumption)
CYCLE = 1.5  # own product cycle more than 1.5x the market's or rivals' (assumption)
NEW_BUYERS = 0.2  # less than 20 % of sales from first-time buyers (assumption)
AGE_GAP = 10  # buyers' median age 10 or more years above the market's (assumption)
YOUTH_AWARENESS = 0.5  # awareness in the youngest cohort below half that in the oldest (assumption)
PATHS = ("build", "buy", "partner", "license_in", "hire")
CATALOGUE = Path(__file__).resolve().parent.parent / "examples" / "industries.json"


def thresholds(f: dict) -> dict:
    """Thresholds for B83-B85: built-in defaults, then the product category's row in the catalogue
    (facts.product_category, else facts.industry.type), then facts.renewal_thresholds."""
    t = {"cycle_ratio": CYCLE, "new_buyers_min": NEW_BUYERS, "age_gap": AGE_GAP, "youth_awareness": YOUTH_AWARENESS,
         "market_cycle_months": None, "category": "default"}
    try:
        cat = json.loads(CATALOGUE.read_text(encoding="utf-8")).get("renewal", {})
    except (OSError, ValueError):
        cat = {}
    key = f.get("product_category") or (f.get("industry") or {}).get("type")
    row = cat.get(key) if key in cat and key != "note" else None
    if row:
        t.update({k: v for k, v in row.items() if k in t}, category=key)
    t.update({k: v for k, v in (f.get("renewal_thresholds") or {}).items() if k in t})
    return t


def company_fit(f: dict) -> tuple[bool | None, str]:
    """B81: is this business a fit for this company: a channel that reaches the buyers, customers in common,
    a brand that carries over, the decision maker reachable?"""
    fit = f.get("fit") or {}
    if not fit:
        return None, L("fit with the company not described (facts.fit: channel to the target buyers, customer overlap, capabilities, brand)", "自社に合うかが書かれていない（facts.fit：買い手への販路、顧客の重なり、足りない力、ブランド）")
    why = []
    if fit.get("channel_to_target") is False and not fit.get("channel_plan"):
        why.append(L("no sales channel (commercial route) to the target buyers and no plan to get one", "買い手への販路（商流）がなく、作る計画もない"))
    ov, note = fit.get("customer_overlap"), []
    if ov is not None and ov < OVERLAP and fit.get("channel_to_target") is not True:
        if fit.get("channel_plan"):  # few buyers in common is a newcomer's start, workable with a channel of its own
            note.append(L(f"only {ov:.0%} of target buyers already buy from us; the channel plan ({fit['channel_plan']}) has to carry it", f"買い手のうち既存客は {ov:.0%} だけ。販路の計画（{V(fit['channel_plan'])}）頼みになる"))
        else:
            why.append(L(f"only {ov:.0%} of target buyers already buy from us: we start like a newcomer, without a newcomer's speed", f"買い手のうち既存客は {ov:.0%} だけ：新規参入と同じ出発点で、新興企業の速さもない"))
    if fit.get("brand_fit") is False:
        why.append(L("the brand does not carry over (or would be harmed)", "ブランドが通用しない（または傷つく）"))
    if fit.get("decision_maker_reachable") is False:
        why.append(L("we do not reach the person who decides the purchase", "購入を決める人に接点がない"))
    miss = (fit.get("capabilities") or {}).get("missing") or []
    if miss:  # missing capabilities are B82's question (how to source them); listed here for context only
        note.append(L(f"capabilities to source (B82): {', '.join(c if isinstance(c, str) else c.get('name', '?') for c in miss)}", f"外から手に入れる力（B82）：{V(', '.join((c if isinstance(c, str) else c.get('name', '?') for c in miss)))}"))
    return bool(why), "; ".join(why + note) or L("channel, customers, brand and capabilities fit the company", "販路・顧客・ブランド・必要な力が自社に合う")


def sourcing(f: dict, outside_in: bool = False) -> tuple[bool | None, str]:
    """B82: every missing capability has a path (build, buy, partner, license in, hire) with time and cost,
    and the path is quicker than the market window."""
    fit = f.get("fit") or {}
    miss = (fit.get("capabilities") or {}).get("missing") or []
    if not fit:
        return None, L("missing capabilities not listed", "足りない力が書かれていない")
    if not miss:
        return False, L("no missing capability listed", "足りない力の記載なし")
    why = []
    window = fit.get("window_months")
    if outside_in and not any(isinstance(c, dict) and c.get("path") for c in miss):
        return None, L("sourcing paths are not public: ask how each missing capability will be obtained, and by when", "手に入れる方法は公開されていない：足りない力をどうやって、いつまでに得るかを聞く")
    for c in miss:
        c = {"name": c} if isinstance(c, str) else c
        path = c.get("path")
        if path not in PATHS:
            why.append(L(f"{c['name']}: no sourcing path chosen", f"{V(c['name'])}：手に入れる方法を決めていない"))
        elif window and c.get("months") and c["months"] > window:
            why.append(L(f"{c['name']}: {path} takes {c['months']} months, the window is {window}", f"{V(c['name'])}：{V(path)} に {V(c['months'])} か月、市場の機会は {V(window)} か月"))
    return bool(why), "; ".join(why) or L("each missing capability has a path within the window", "足りない力は、どれも期限内に得る方法がある")


def recommend_paths(f: dict) -> list[dict]:
    """A first suggestion per missing capability (for the options section), from simple rules:
    a blocking patent -> license in; a missing channel -> partner or buy a distributor; a team and its
    customers needed fast -> buy (acqui-hire); slow to build and not core -> partner; core and time allows -> build."""
    fit = f.get("fit") or {}
    window = fit.get("window_months")
    out = []
    for c in (fit.get("capabilities") or {}).get("missing") or []:
        c = {"name": c} if isinstance(c, str) else c
        kind = c.get("kind", "")
        build_m = c.get("build_months")
        if c.get("path") in PATHS:  # a path already chosen: judge it, do not replace it
            late = window and c.get("months") and c["months"] > window
            out.append({"capability": c["name"], "suggest": L(f"{c['path']} (chosen)", f"{V(c['path'])}（選択済み）") + (L(" — slower than the window", " — 市場の機会に間に合わない") if late else ""),
                        "why": (L(f"takes {c['months']} months against a {window}-month window: add a second path (partner, buy) or accept a later entry", f"{V(c['months'])} か月かかり、機会は {V(window)} か月：別の方法（提携・買収）を加えるか、参入の遅れを受け入れる")
                                if late else L("chosen path fits the window", "選んだ方法は期限に間に合う"))})
            continue
        if kind == "patent" or c.get("blocking_ip"):
            s, why = L("license in (or design around)", "使用許諾を受ける（または回避設計）"), L("a third party's patent blocks the product; a licence is faster than litigation or redesign", "他社の特許が製品をふさいでいる。訴訟や再設計より使用許諾のほうが速い")
        elif kind == "channel":
            s, why = L("partner, or buy a distributor", "提携、または販売会社の買収"), L("a channel is relationships and contracts, slow to build and quick to borrow", "販路は人間関係と契約で、作るのは遅く、借りるのは速い")
        elif kind in ("team", "technology") and window and build_m and build_m > window:
            s, why = L("buy (M&A or acqui-hire) or license in", "買収（人材の獲得を含む）または使用許諾"), L(f"building takes {build_m} months, longer than the {window}-month window", f"自作に {V(build_m)} か月かかり、機会の {V(window)} か月より長い")
        elif c.get("core"):
            s, why = "build", L("core to the business: keep it in house so it cannot be copied or withdrawn", "事業の中心なので、まねや打ち切りを防ぐために社内に持つ")
        else:
            s, why = "partner", L("not core: borrow it and keep the option to buy later", "中心ではないので借り、後で買う余地を残す")
        out.append({"capability": c["name"], "suggest": s, "why": why})
    return out


def product_cycle(f: dict) -> tuple[bool | None, str]:
    """B83: can the business follow its first product with the next ones at the market's pace,
    or is it a one-hit product?"""
    pc = f.get("product_cycle") or {}
    if not pc:
        return None, L("product cycle not described (own and market cycle, follow-on products, platform reuse)", "製品の周期が書かれていない（自社と市場の周期、後継品、共通の土台）")
    why, t = [], thresholds(f)
    own, mkt = pc.get("own_cycle_months"), pc.get("market_cycle_months")
    note = ""
    if mkt is None and t["market_cycle_months"]:
        mkt, note = t["market_cycle_months"], L(f" (usual for {t['category']}; give the market's own figure)", f"（{V(t['category'])} の一般値。対象市場の値を入れる）")
    if own and mkt and own > t["cycle_ratio"] * mkt:
        why.append(L(f"own cycle {own} months against the market's {mkt}{note}: each model arrives older than the rivals'", f"自社の周期 {V(own)} か月、市場は {V(mkt)}{V(note)}：出すたびに他社より古い"))
    if pc.get("pipeline_count") == 0:
        why.append(L("no follow-on product in the pipeline: one hit, then nothing to sell", "後継品の予定がない：一度当たっても、次に売るものがない"))
    if pc.get("platform_reuse") is False:
        why.append(L("no shared platform: every product starts from scratch, so the cycle cannot shorten", "共通の土台がない：毎回一から作るので、周期を縮められない"))
    return bool(why), "; ".join(why) or L("follow-on products at the market's pace on a shared platform", "共通の土台で、市場に合う速さの後継品がある")


def customer_renewal(f: dict) -> tuple[bool | None, str]:
    """B84: are new buyers coming, or is the loyal base just getting older?"""
    cb = f.get("customer_base") or {}
    if not cb:
        return None, L("buyer base not described (share of first-time buyers, buyers' and market's median age, awareness by age)", "買い手の層が書かれていない（初回購入の割合、買い手と市場の年齢の中央値、年代別の認知）")
    why, t = [], thresholds(f)
    nb = cb.get("new_customer_share")
    if nb is not None and t["new_buyers_min"] is not None and nb < t["new_buyers_min"]:
        why.append(L(f"first-time buyers {nb:.0%} of sales: growth comes from new and light buyers, not from loyalty", f"初めて買う人は売上の {nb:.0%}：成長は、常連ではなく新規や、たまに買う人から生まれる"))
    ba, ma = cb.get("buyer_median_age"), cb.get("market_median_age")
    if ba and ma and t["age_gap"] is not None and ba - ma >= t["age_gap"]:
        why.append(L(f"buyers' median age {ba} against the market's {ma}: the base ages out", f"買い手の年齢の中央値 {V(ba)}、市場は {V(ma)}：客層が高齢化して減る"))
    aw = cb.get("awareness_by_age") or {}
    if len(aw) >= 2 and t["youth_awareness"] is not None:
        ks = sorted(aw, key=lambda k: int(str(k).split("-")[0].rstrip("+")))
        young, old = aw[ks[0]], aw[ks[-1]]
        if old and young < t["youth_awareness"] * old:
            why.append(L(f"awareness {young:.0%} among {ks[0]} against {old:.0%} among {ks[-1]}: young buyers do not think of the brand", f"認知度は {V(ks[0])} で {young:.0%}、{V(ks[-1])} で {old:.0%}：若い人の選択肢に入っていない"))
    return bool(why), "; ".join(why) or L("new buyers coming in at the market's age", "新しい買い手が市場並みの年齢で入っている")


def cadence(f: dict) -> tuple[bool | None, str]:
    """B85: model changes and specification against rivals: is the product dating?"""
    rv = f.get("rivals") or []
    own = f.get("own_product") or {}
    if not rv or not own:
        return None, L("rivals' model-change cycle, price and specification not compared", "競合の製品周期・価格・仕様と比べていない")
    why, t = [], thresholds(f)
    cyc = [r["cycle_months"] for r in rv if r.get("cycle_months")]
    if cyc and own.get("cycle_months") and own["cycle_months"] > t["cycle_ratio"] * median(cyc):
        why.append(L(f"model change every {own['cycle_months']} months against rivals' {median(cyc):g}", f"新型は {V(own['cycle_months'])} か月ごと、競合は {median(cyc):g} か月ごと"))
    spec = [r["spec_index"] for r in rv if r.get("spec_index") is not None]
    price = [r["price_index"] for r in rv if r.get("price_index") is not None]
    if spec and price and own.get("spec_index") is not None and own.get("price_index") is not None:
        if own["spec_index"] < median(spec) and own["price_index"] >= median(price):
            why.append(L(f"specification {own['spec_index']:g} below rivals' {median(spec):g} at a price of {own['price_index']:g} against {median(price):g}: "
                       "the brand is being asked to pay for the gap", f"仕様は {own['spec_index']:g} で競合の {median(spec):g} を下回り、価格は {own['price_index']:g}（競合 {median(price):g}）：差をブランドで埋めようとしている"))
    return bool(why), "; ".join(why) or L("cycle and specification keep up with rivals", "周期と仕様は競合に並んでいる")


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    f = case.get("facts") or {}
    return {"B81": company_fit(f), "B82": sourcing(f, case.get("perspective") == "outside_in"), "B83": product_cycle(f), "B84": customer_renewal(f), "B85": cadence(f)}
