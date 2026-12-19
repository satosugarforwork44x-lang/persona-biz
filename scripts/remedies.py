#!/usr/bin/env python3
"""Options when the review comes out badly: fix, shrink, sell, merge, close; and, for a worker, what to do personally.

Written for owners and workers who review their own company (perspective "self"), and shown to investors as
what management could do. The options are ranked by the state of the business, not by what the reader would
like to hear: a slow squeeze is named as such, and selling or closing in good order is listed whenever the
evidence points there. Value is usually highest early: buyers pay for customers, people and licences that are
still there, and a closure is orderly only while assets still cover debts (Slatter 1984; Robbins & Pearce 1992;
SME Agency business-succession guidelines; Guidelines for Personal Guarantees, 2013, revised 2022).
Standard library only. See references/remedies.md.
"""
from __future__ import annotations

import business_model
import product_strategy
import public_backing
from i18n import L, T, V

# Remedy by issue code: what to do about that specific weakness.
FIX = {
    "B1": "talk to ten target customers before building more; stop what nobody asks for",
    "B3": "write the unit economics with sources; stop products that lose money per unit",
    "B16": "cut promotions that buy volume at a loss; test price with a small group first",
    "B35": "raise or cut burn now, while the runway still allows a choice",
    "B36": "find why customers leave (exit interviews, cohort data) before spending on new ones",
    "B53": "write down what only the owner knows; train a second person for each key task",
    "B54": "win a second and third customer before the largest one renegotiates",
    "B55": "name a successor or a buyer within two years; talk to the public business-succession centre",
    "B56": "ask for price revisions with cost evidence (the subcontracting rules require the buyer to discuss them)",
    "B57": "fix pay and hours before hiring; the people who leave tell you why",
    "B58": "build one channel you own (direct customers, own site) beside the platform",
    "B59": "price your own hours: if the owner earns less than staff, the business pays the owner in hope",
    "B60": "shorten collection, lengthen supplier terms, cut stock; cash, not profit, ends small firms",
    "B61": "plan volume from the demand driver's forecast, not from the past",
    "B62": "join or lead the consolidation before it happens to you: merge, take over a neighbour, or sell",
    "B63": "model the next fee revision; add revenue the public price does not set",
    "B64": "publish accounts and a complaints process; get a third-party evaluation",
    "B66": "move, add parking or visibility, or plan volume for the site you have",
    "B67": "staff to the ratio with permanent people where it matters; spend add-ons on staff, visibly",
    "B68": "insure the bad year (revenue or yield insurance) or keep a cash buffer for it",
    "B69": "sell part of the output at agreed prices; plan at the mean price",
    "B70": "pass input costs on by formula, hedge, or change inputs; for indoor farms, price against field-grown",
    "B71": "split stock over sites, enforce hygiene zones, insure; know what compensation does not pay",
    "B72": "extend leases to cover the payback or invest only what pays back within the lease",
    "B73": "name a successor; plan for the 2027 foreign-worker scheme; secure seasonal labour early",
    "B74": "fix the profit formula first: price, cost per unit, volume, fixed cost; growth only after it closes",
    "B86": "agree a dated exit and a kill criterion with the public owner; judge each new round on its own return, not on what was spent",
    "B81": "find the channel and the customers first (partner, distributor, acquisition) or drop the idea",
    "B82": "choose a path for each missing capability (build, buy, partner, license in) that beats the market window",
    "B83": "plan the second and third product on a shared platform before launching the first, or license the first",
    "B84": "measure first-time buyers by age; build mental and physical availability where young buyers compare",
    "B85": "match rivals' cycle and specification at the price (platform, ODM), or move to where you still lead",
    "B78": "set the kill criterion and the date the money runs to before the next gate; name a deputy sponsor",
    "B79": "estimate what the unit takes from the core and agree who keeps the customer and the credit",
    "B80": "give the unit its own targets, short approvals, charges only for services used, and its own people",
    "B77": "bring the industry's key indicator back into range first (capital, liquidity, overruns, load factor, rent); it is what lenders and supervisors watch",
    "B75": "make the pattern's prerequisite true (retention, lock-in, contract length) or change the pattern",
    "B87": "survey who can move before fixing dates; plan backfill, remote or local roles for the rest",
    "B88": "give at least a year for a move of home, or adjust the date person by person",
    "B89": "put the employment commitment, the handling of refusal, the support package and a consultation channel in writing, with dates",
    "B90": "price the one-off cost and the loss from people who do not move; re-decide if the saving rests on attrition",
    "B91": "agree customer re-approval and bridge stock before the first production line moves; give each running programme an owner on both sites",
    "B92": "name the key people, write the know-how down and transfer it before the move, with retention pay to the hand-over date",
    "B93": "check each contract's place-of-work scope, consult the union, file what the law requires and tell the local community before the press does",
    "B94": "name a deputy for the sponsor, the office lead and the lead mentor, and write the runbook before the next cycle",
    "B95": "give every stopped or rejected proposer the reasons in writing, against the published criteria",
    "B96": "report gate passes, launches, re-application rate and first-time share; keep applicant counts as context only",
    "B97": "fix who funds and who owns a project after the last gate before the cycle opens",
    "B98": "give participants work time, make a stopped project neutral in appraisals, and take the veto away from line managers",
    "B99": "write the criteria, share them with proposers, log each decision with its reason, calibrate judges before each gate",
    "B100": "commit funding for at least the time a project needs through the gates, with a dated review instead of yearly renewal",
    "B101": "settle ownership, inventor reward and (for startups) IP and equity terms before the call opens",
    "B102": "measure re-applications and first-time proposers each year; ask those who stopped applying why",
    "B103": "train the client team and hand over the runbook during the contract, with a date when they run it alone",
    "B104": "rank every initiative by the priority of the unit it serves; give fast and slow units their own approval and release rules",
    "B105": "set a KPI and measure the baseline before approving; put the review date in the approval",
    "B106": "before switching from a vendor, name the run owner, hosting, patching and a second maintainer, and cost them for five years",
    "B107": "check what customer contracts allow, then write subprocessors, breach liability, audit and deletion on exit into the vendor contract",
    "B108": "register staff-built tools, review them for data and security, and name who takes each one over; promote the good ones",
    "B109": "agree transitional services with an end date, split the data, check which licences transfer, and set the day access is cut",
}

# Strategic options. fits: states where the option belongs; why and conditions are shown to the reader.
OPTIONS = [
    ("Fix or strengthen the core", ("stagnating", "declining", "healthy", "recovering"),
     "Only with named changes, an owner for each, a deadline and a kill criterion: if the margin has not turned by the deadline, move to the next option.",
     "the core still earns a margin per unit and the cause is fixable (price, cost, mix), not structural (demand, technology, regulation)"),
    ("Shrink to what pays", ("declining", "distressed", "stagnating", "recovering"),
     "Close or sell loss-making sites, products or segments; keep the part that earns its cost of capital. Smaller and profitable beats larger and bleeding.",
     "segment or site figures show which parts lose money"),
    ("Sell the business or a division while it has value", ("declining", "distressed", "stagnating", "recovering"),
     "Buyers pay for customers, people, licences and sites that are still there; the price falls with every year of decline. A strategic buyer may run it better (scale, channels).",
     "a buyer would gain something you cannot (scale, a region, a channel); no successor; capital needed beyond your means"),
    ("Merge with a peer or join a group", ("declining", "stagnating", "distressed"),
     "Where demand shrinks for everyone, fewer and larger providers survive; merging early lets you choose the partner.",
     "a shrinking or consolidating market (B62) or sub-scale fixed cost"),
    ("Change the business model", ("declining", "stagnating", "healthy", "recovering"),
     "Keep the customers and capabilities, change how money is made: asset-light instead of long leases, service contracts instead of one-off sales, a channel you own.",
     "the profit formula or the pattern fails (B74, B75) but customers still value the offer"),
    ("Buy time (refinance, cut burn)", ("distressed", "declining"),
     "Only worth it if the formula closes and a dated change will turn the trend; otherwise it spends the money that a sale or closure would preserve.",
     "the margin per unit is positive and the plan names what changes"),
    ("Close in good order", ("distressed", "declining"),
     "Stop while assets still cover debts: pay staff and suppliers, settle leases and guarantees. Late closure turns an orderly exit into insolvency.",
     "no buyer, losses with no fixable cause, and assets that still cover debts"),
]

WORKER = [
    ("Check your own position", "Compare your pay, hours and unpaid work with the market for your role; a declining employer usually freezes pay first."),
    ("Make your skills portable", "Document what you do, get the qualification that proves it, keep your network outside the company."),
    ("Ask the questions this review raises", "Ask management the 'Ask first' questions; how they answer tells you whether a plan exists."),
    ("Prepare an exit before you need one", "In a declining or distressed business, apply while you can choose; transfers within a buyer's group are an option if the business is sold."),
]
WORKER_RELOCATION = [  # for an employee asked to move home (scene relocation); not legal advice
    ("Read your own contract first", "The place-of-work scope in your contract or terms (in Japan written out since April 2024) decides how far a transfer order reaches; keep it with what you were told at hiring."),
    ("Put your circumstances in writing", "Childcare, care for relatives, health, a partner's job: hand them in through the consultation channel with dates, not only by word of mouth."),
    ("Ask how leaving would be classified", "Leaving because the workplace moved out of commuting range can count as leaving for the employer's reasons for unemployment benefit; ask the employer and confirm with the public employment office."),
    ("Compare staying, moving and leaving on paper", "Pay, allowances, housing, travel home, your partner's work, the children's school, severance: one table, three columns, before the reply date."),
    ("Ask through the union, in writing, with a reply date", "Questions answered yes or no or with a date are harder to deflect than requests for opinions."),
]


def options(res: dict, case: dict) -> dict:
    f = case.get("facts") or {}
    t = business_model.trajectory(f)
    state = t["state"]
    issues = [i["code"] for i in res.get("issues", [])]
    known = [i["code"] for i in res.get("issues", []) if not i.get("not_known")]
    if res.get("going_concern_failed"):
        state, t = "distressed", dict(t, why=L("the company has failed as a going concern (B46)", "会社はすでに事業を続けられなくなっている（B46）"))
    elif state == "unknown":  # B46 and B49 also hit when nobody has looked; not checked is not distress
        unchecked = {c for c, seen in (("B46", (f.get("status") or {}).get("checked")),
                                       ("B49", ((f.get("turnaround") or {}).get("liquidity") or {}).get("cash") is not None)) if not seen}
        doubt = [c for c in ("B46", "B49", "B35") if c in known and c not in unchecked]
        if doubt:
            state, t = "distressed", dict(t, why=L("going concern or liquidity in doubt (", "事業の存続か資金繰りに懸念（") + ", ".join(doubt) + ")")
        elif "B46" in issues and "B46" in unchecked:
            t = dict(t, why=(t["why"] + "; " if t.get("why") else "") + L("going concern not checked (B46)", "経営不安の有無を調べていない（B46）"))
    # what applies, in order: the state decides the strategic options; issues decide the fixes
    me = f.get("self") or {}
    small = f.get("venture_type") in ("sme", "sole_proprietor") or "small_business" in [case.get("scene"), *case.get("also_scenes", [])]
    strategic = [{"option": n, "why": w, "when": c} for n, fits, w, c in OPTIONS if state in fits or state == "unknown"]
    if res.get("going_concern_failed"):  # nothing left to turn around: what remains is who takes over what
        strategic = [{"option": "Transfer what still works", "why": "Sell units, contracts, sites and teams to operators who keep staff and customers; the insolvency practitioner or court decides, but early bidders shape it.",
                      "when": "the company has failed; parts of the business still serve customers"},
                     {"option": "Wind down the rest in order", "why": "Protect wages, pensions and customer deposits as far as the law allows; return what belongs to others; keep records for creditors.",
                      "when": "parts that no one will take over"}]
    early = state == "unknown" and bool({"new_business", "startup"} & {case.get("scene"), *case.get("also_scenes", [])})
    if early and not f.get("unit") and not res.get("going_concern_failed"):  # before a track record, shrinking or merging is not the question
        strategic = [{"option": "Pass the next gate only on evidence", "why": "Name the evidence the next stage needs (signed customers, yield, unit cost) and the date; release money stage by stage.",
                      "when": "a venture before revenue or before a track record"},
                     {"option": "Bring in a partner or anchor customer", "why": "A committed customer or partner carries part of the risk and proves demand; their terms show what the market will pay.",
                      "when": "the product works but demand is not yet committed"},
                     {"option": "Narrow to the first market that pays", "why": "One application, one customer group, one site, until it earns; spread later.",
                      "when": "too many markets or paths for the money and people available"},
                     {"option": "License or sell the technology instead", "why": "If the volume business cannot be financed or won in time, the technology may still earn through licences or a sale.",
                      "when": "the technology works but the business around it does not close"},
                     {"option": "Stop before the large spend", "why": "Stop while what has been learnt and built can still be sold or reused; the most expensive stage is the one to avoid entering blind.",
                      "when": "the evidence for the next gate is not there by its date"}] + [o for o in strategic if o["option"] == "Change the business model"]
    if f.get("unit"):  # a unit inside a company has exits a company does not
        strategic = [{"option": "Stop at the next gate", "why": "Close the unit when its kill criterion is missed; hand customers to a partner, move people back or out, and write down what was learnt.",
                      "when": "a kill criterion is missed, or the gap to the leader keeps widening"},
                     {"option": "Spin off, sell or find a partner", "why": "A buyer or partner may value the customers, data and team more than the parent does; it also frees the unit from the core's targets.",
                      "when": "the unit works but does not fit the parent's priorities or capital"},
                     {"option": "Fold into the core business", "why": "Run it as a feature or channel of the core when it mainly serves the core's customers.",
                      "when": "cannibalisation is high and the unit has no separate market"},
                     {"option": "Continue to the next gate", "why": "Only with a dated kill criterion, committed funding and the organisational fixes it needs.",
                      "when": "learning milestones met; paying customers growing"}] + [o for o in strategic if o["option"] == "Change the business model"]
        if state in ("healthy", "unknown") and "B78" not in issues:
            strategic.insert(0, strategic.pop(3))
    scenes = [case.get("scene"), *case.get("also_scenes", [])]
    blunt_extra = []
    ps = product_strategy.judge(case)  # options follow confirmed findings only, not facts that are merely missing
    shown = {c for c, (hit, _) in ps.items() if hit is True}
    if "marketing" in scenes and not res.get("going_concern_failed"):  # a product losing sales in a market still there; a failed company's options are about what is left
        gap, renew = "B85" in shown, "B84" in shown
        line = [
            {"option": "Close the product gap first", "why": "Shorten the model cycle on a shared platform or with an ODM partner; match rivals' specification at the price, or price for the gap.",
             "when": "specification or cycle behind rivals (B85)", "key": "gap"},
            {"option": "Reach new buyers where they look", "why": "An entry model or sub-brand at their price, sold and reviewed where young buyers compare (social, marketplaces, creators); measure first-time buyers, not brand liking.",
             "when": "the product is competitive but young buyers do not think of the brand (B84)", "key": "renew"},
            {"option": "Change the model: license the brand or patents", "why": "Let licensees build and sell at their cycle and cost; earn royalties on the brand and patents, with quality control in the contract.",
             "when": "the brand and patents are worth more than your ability to build the product at rivals' pace", "key": "ip"},
            {"option": "Supply the rivals instead", "why": "Sell modules, components, software or know-how to the faster makers; compete where your technology still leads.",
             "when": "your parts or software lead even though your finished product lags", "key": "supply"},
            {"option": "Earn from the installed base", "why": "Repair, upgrades, consumables, service plans for the loyal base; plan for its decline, not its growth.",
             "when": "a large, loyal installed base", "key": "base"},
            {"option": "Harvest honestly, then sell or close the line", "why": "Fewer models, premium price for the loyal base, no growth spending; sell the line or the brand while it still has value.",
             "when": "both a product gap and an ageing base, and no partner or licensee in sight", "key": "harvest"},
        ]
        order = (["gap", "ip", "supply", "renew", "base", "harvest"] if gap and renew else
                 ["gap", "ip", "supply", "base", "renew", "harvest"] if gap else
                 ["renew", "base", "ip", "supply", "gap", "harvest"])
        if state in ("declining", "distressed") and gap and renew:
            order = ["gap", "ip", "supply", "harvest", "base", "renew"]
        line.sort(key=lambda o: order.index(o["key"]))
        strategic = line
        if gap:
            blunt_extra.append("Marketing cannot sell a product that is behind rivals on specification at the same price; fix the product or change what you sell.")
        if renew:
            blunt_extra.append("A loyal base that only gets older is a slow decline, not a market: each year fewer of them buy again.")
    if "new_business" in scenes and ({"B81", "B83"} & shown):  # an idea that may not be ours to build
        idea = []
        if "B83" in shown:
            idea.append({"option": "License the technology or sell the product idea", "why": "A one-hit product does not carry a business; earn on it once through a licence or a sale to someone with a product line.",
                         "when": "no follow-on products or a slower cycle than the market (B83)"})
        if "B81" in shown:
            idea.append({"option": "Enter with a partner, or buy one", "why": "Borrow or buy the channel, customers and team you lack (see the sourcing table).",
                         "when": "the idea is good but the company lacks the channel or capabilities (B81)"})
            idea.append({"option": "Do not enter: it is not our business", "why": "Pass the idea to a partner or spin it out; spend the budget where the channel and customers already are.",
                         "when": "several fit problems at once and no partner"})
        strategic = idea + strategic
        if "B83" in shown:
            blunt_extra.append("One product with nothing behind it is a launch, not a business.")
    if "program" in scenes and not res.get("going_concern_failed"):  # a programme, not a company: options are about how it keeps running
        hit = set(known)
        prog = [
            ("B94", "Spread the load before the next cycle", "Deputies for the sponsor, office lead and lead mentor; a written runbook; no role that only one person can do.",
             "the programme hangs on one person (B94)"),
            ("B97", "Fix where winners land", "Budget and owner after the last gate agreed with the receiving units before the call opens; otherwise shrink the call.",
             "winners have nowhere to land (B97)"),
            ("B95", "Make stopping fair and visible", "Published criteria, reasons in writing to every stopped or rejected proposer, and an invitation to try again.",
             "projects stopped or rejected without reasons (B95)"),
            ("B98", "Take the cost off the participants", "Work time, a neutral appraisal when a project stops, no veto for line managers.",
             "participants carry the cost (B98)"),
            ("B103", "Hand the programme over", "Train the client team during the contract; set the date from which they run it alone.",
             "it runs only with outside help (B103)"),
            ("B102", "Pause and redesign the call", "If applicants keep falling and nobody re-applies, run one cycle smaller and ask those who stopped why before opening the next.",
             "the pipeline is not renewing (B102)"),
        ]
        strategic = [{"option": n, "why": w, "when": c} for code, n, w, c in prog if code in hit] + [
            {"option": "Run the next cycle as planned", "why": "Only when roles have deputies, winners have a landing, stops are explained and outcomes are measured.", "when": "B94–B103 pass"}]
        if {"B94", "B98"} <= hit:
            blunt_extra.insert(0, "The programme runs on the goodwill of a few people while the cost of taking part falls on them: that is how a social dilemma ends, with the carriers leaving.")
    if "it_strategy" in scenes and not res.get("going_concern_failed"):  # an IT portfolio: options are about what to fund and how to run it
        hit = set(known)
        its = [
            ("B107", "Stop customer data reaching vendors until the contract carries the customer's terms", "Check each customer contract; name subprocessors, liability, audit and deletion; pause the flow where they are missing.",
             "customer data goes to a vendor without the customer's terms (B107)"),
            ("B109", "Plan the IT separation before signing the sale", "Transitional services with an end date, a data split, licence checks and the access cut-off day.",
             "a business is being sold without an IT separation plan (B109)"),
            ("B106", "Insource only with a run plan", "An in-house build is cheaper only if hosting, patching, on-call and a second maintainer are in the cost; otherwise keep the vendor and renegotiate.",
             "an in-house switch with no one to run it (B106)"),
            ("B104", "Re-rank the portfolio by business priority", "Each unit ranks its initiatives; fast and slow units get their own rules; drop what no unit ranks.",
             "the portfolio is not tied to business priorities (B104)"),
            ("B105", "Measure before funding", "No approval without a KPI, a baseline and a review date; review what was funded last year against it.",
             "benefits are not measured (B105)"),
            ("B108", "Bring staff-built tools into the open", "A registry and a light review instead of a ban; good tools become standard, risky ones are replaced.",
             "staff-built tools are unregistered (B108)"),
        ]
        strategic = [{"option": n, "why": w, "when": c} for code, n, w, c in its if code in hit] + [
            {"option": "Fund the portfolio as planned", "why": "Only when every initiative is ranked, measured, run by someone and its data covered by contract.", "when": "B104–B109 pass"}]
        if "B106" in hit and "B107" in hit:
            blunt_extra.insert(0, "Neither side of the build-or-buy choice is covered: the in-house build has no one to run it, and the vendor route sends customer data out without the customer's terms.")
    if not small and not res.get("going_concern_failed"):  # a large group closes units, not itself: that is "shrink" or "sell"
        strategic = [o for o in strategic if o["option"] != "Close in good order"]
    owner_view = me.get("role") != "worker"
    if small and "JP" in (case.get("markets") or []) and owner_view:
        for o in strategic:
            if o["option"] == "Close in good order":
                o["why"] += " In Japan, owners with personal guarantees can settle them with the main bank under the Guidelines for Personal Guarantees."
            if o["option"].startswith("Sell"):
                o["why"] += " Public business-succession centres help find buyers for small firms."
    if state in ("declining", "distressed"):  # do not lead with the option the reader would like best
        order = ["Shrink to what pays", "Sell the business or a division while it has value", "Merge with a peer or join a group",
                 "Close in good order", "Change the business model", "Buy time (refinance, cut burn)", "Fix or strengthen the core"]
        strategic.sort(key=lambda o: order.index(o["option"]) if o["option"] in order else 99)
    segs = [s for s in f.get("segments") or [] if s.get("operating_profit") is not None and s["operating_profit"] < 0]
    if segs:
        for o in strategic:
            if o["option"] in ("Shrink to what pays", "Sell the business or a division while it has value"):
                o["targets"] = [s["name"] for s in segs]
    fixes = [{"code": c, "fix": FIX[c]} for c in issues if c in FIX] if not res.get("going_concern_failed") else []
    me = f.get("self") or {}
    blunt = []
    if state in ("declining", "distressed"):
        blunt.append(L(f"The business is {state} ({t['why']}). Carrying on as before is not one of the options.", f"事業の状態は「{V(state)}」（{V(t['why'])}）。今までどおり続けるという選択肢はない。"))
    if state == "recovering":
        blunt.append(L(f"Back in profit after losses ({t['why']}). Fragile: set the point at which you switch to shrinking or selling if the trend turns again.", f"赤字から黒字に戻った（{V(t['why'])}）。まだ不安定なので、再び悪化したら縮小か売却に切り替える線を決めておく。"))
    if me.get("personal_guarantee") and state in ("declining", "distressed"):
        blunt.append(L("You guarantee the company's debts personally: each year of losses can come out of your own assets. Talk to the main bank about the guarantee guidelines before, not after, the cash runs out.", "会社の借入を個人で保証している。赤字が続くと、自分の財産から支払うことになりうる。資金が尽きてからではなく、その前に、保証のガイドラインについてメインバンクに相談する。"))
    if "B55" in issues or (me.get("owner_age") or 0) >= 65 and not me.get("successor"):
        blunt.append(L("Without a successor the business ends with the owner; a sale or a planned closure is better decided now than by illness.", "後継者がいなければ、事業は経営者とともに終わる。売却や計画的な廃業は、病気で決まる前に今決めるほうがよい。"))
    if res.get("going_concern_failed"):
        blunt.append(L("The company has already failed as a going concern; the options are about what is left (the business, the people, the assets).", "会社はすでに事業を続けられなくなっている。選べるのは、残ったもの（事業・人・資産）をどうするかだけ。"))
    if res.get("_b86"):  # public money that cannot say no: name the exits it keeps postponing
        pub = [{"option": "Agree the exit with the public owner now", "why": "A dated kill criterion and a last round, written down with the state fund or ministry; past that date the business is sold, merged or closed.",
                "when": "public backing with several loss years and no exit (B86)"},
               {"option": "Separate the policy goal from the company", "why": "If the goal (a domestic supply, a technology) matters, fund the goal through contracts or grants open to any maker; let the company stand or fall on its own.",
                "when": "the policy goal and the company's survival have become the same thing"},
               {"option": "Sell or license the technology while it is worth something", "why": "Technology, patents and teams lose value with every year of losses; a licence or a sale to a maker with volume saves what can be saved.",
                "when": "the technology works but the company cannot make money with it"}]
        if res.get("going_concern_failed"):  # too late for an exit date: what is left is the technology
            pub = pub[2:]
        strategic = pub + [o for o in strategic if o["option"] not in {x["option"] for x in pub}]
        blunt_extra.insert(0, "Public money that cannot say no is a soft budget: the losses no longer stop the spending, so someone has to set the date when they will.")
    gone = public_backing.talent_outflow(f)
    if gone:  # the capability walks out of the door: what is not sold or licensed now leaves for free
        blunt_extra.append(L(f"The know-how is leaving with the engineers ({gone}); what is not sold or licensed now leaves for nothing.", f"技術者とともに知識が流出している（{V(gone)}）。今売るか使用許諾しなければ、何も得られずに失う。"))
        lic = [o for o in strategic if o["option"].startswith(("Sell or license the technology", "License or sell the technology", "License the technology"))]
        if lic:
            strategic = lic[:1] + [o for o in strategic if o is not lic[0]]
        else:
            strategic = [{"option": "Sell or license the technology while it is worth something", "why": "Technology, patents and teams lose value as the people who hold it leave; a licence or sale to a maker with volume saves what can be saved, and a team transfer can keep people together.",
                          "when": "engineers are already leaving for other makers"}] + strategic
    if "relocation" in scenes and not res.get("going_concern_failed"):  # a move, not a rescue: options are about how to move
        hit = set(known)
        move = [
            ("B90", "Re-decide with the attrition priced in", "Put the one-off cost and the loss from people who do not move into the case; if the saving rests on attrition, say so and decide again.",
             "the saving comes mostly from people leaving, or the loss is not priced (B90)"),
            ("B88", "Phase the move and set dates person by person", "Move the functions that can move first; give those who must change home a year, or a date fitted to their family.",
             "short notice for a move of home (B88)"),
            ("B87", "Keep remote, satellite or local roles", "Keep work that need not be on the new site (design reviews, simulation, testing, service) where people live.",
             "few expected to move, or a mostly local workforce (B87)"),
            ("B89", "Commit in writing", "Employment, the handling of refusal, the support package and the consultation channel, with the date each is shown.",
             "terms not stated (B89)"),
            ("B91", "Protect customers and running programmes first", "Re-approval, bridge stock and parallel production before the first line moves; programmes keep their owners.",
             "production or programmes move without approvals or bridge stock (B91)"),
            ("B92", "Transfer know-how before the people move or leave", "Name the key people, pay for the hand-over, write the process down, run the first lots together.",
             "know-how transfer not planned (B92)"),
        ]
        strategic = [{"option": n, "why": w, "when": c} for code, n, w, c in move if code in hit] + [
            {"option": "Go ahead as planned", "why": "Only when the move is priced, people had time and terms, and customers are covered.", "when": "B87–B93 pass"}]
        b90 = next((i["evidence"] for i in res.get("issues", []) if i["code"] == "B90"), "")
        if "B90" in hit and L("headcount reduction", "人員削減") in b90:
            blunt_extra.insert(0, "Most of the saving comes from people who will not move: this is a headcount reduction by another name, and its cost belongs in the case.")
    blunt += blunt_extra
    worker = (WORKER + ([("Others are already hiring your field", L(f"Engineers have moved to {gone}; your skills are priced in that market, not only by your employer.", f"技術者は {V(gone)} に移っている。あなたの技能の値段は、今の勤務先だけでなく市場で決まる。"))] if gone else []))
    if "relocation" in scenes:
        worker = WORKER_RELOCATION + WORKER[1:2]
    return {"state": state, "trajectory": t, "strategic": strategic, "fixes": fixes, "blunt": blunt,
            "sourcing": product_strategy.recommend_paths(f),
            "worker": worker if me.get("role") == "worker" else []}


def to_md(o: dict, case: dict) -> str:
    me = (case.get("facts") or {}).get("self") or {}
    who = {"owner": "for the owner", "worker": "for the company and for you as an employee"}.get(me.get("role"), "for management")
    out = [L(f"## What can be done ({who})", f"## できること（{V(who)}）"), "",
         L(f"State of the business: **{o['state']}**", f"事業の状態：**{'未確認' if o['state'] == 'unknown' else V(o['state'])}**") + (f" — {o['trajectory']['why']}" if o["trajectory"].get("why") else "") + ".", ""]
    if o["blunt"]:
        out += [L("**What the figures say, plainly**", "**数字が示していること（率直に）**"), ""] + [f"- {T(b)}" for b in o["blunt"]] + [""]
    if o["strategic"]:
        out += [L("| Option | What it means | When it fits | Targets |", "| 選択肢 | 内容 | 合う場合 | 対象 |"), "|---|---|---|---|"]
        out += [f"| {T(s['option'])} | {T(s['why'])} | {T(s['when'])} | {', '.join(s.get('targets', [])) or '-'} |" for s in o["strategic"]]
        out.append("")
    if o.get("sourcing"):
        out += [L("**Sourcing what is missing (build, buy, partner, license in)**", "**足りない力の手に入れ方（自作・買収・提携・使用許諾）**"), "", L("| Capability | First suggestion | Why |", "| 足りない力 | 最初の提案 | 理由 |"), "|---|---|---|"]
        out += [f"| {T(x['capability'])} | {T(x['suggest'])} | {T(x['why'])} |" for x in o["sourcing"]] + [""]
    if o["fixes"]:
        out += [L("**Fixes for the issues found**", "**見つかった問題の直し方**"), ""] + [f"- {x['code']}: {T(x['fix'])}" for x in o["fixes"]] + [""]
    if o["worker"]:
        out += [L("**For you as an employee**", "**従業員としてできること**"), ""] + [f"- {T(n)}: {T(w)}" for n, w in o["worker"]] + [""]
    out += [L("Options are ranked by the state of the business, not by preference; none is advice to act (references/remedies.md).", "選択肢は好みではなく、事業の状態に合わせて並べている。実行を勧める助言ではない（references/remedies.md）。"), ""]
    return "\n".join(out)
