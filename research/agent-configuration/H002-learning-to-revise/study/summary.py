"""Derive the public result tables from the checked H002 data."""
from pathlib import Path
import importlib.util
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/"RESULTS.md"
NAMES={"recursive":"Recursive","independent":"Independent","fresh":"Fresh program","direct":"Direct",
       "random_walk":"Random walk","review":"Fixed review","gate":"Fixed gate","probe":"Fixed probe"}
ORIGINS={"live":"Codex","s37":"Sonnet 3.7","s4":"Sonnet 4"}
COHORT={"fit":"Fit","select":"Selection","transfer-live":"Primary","transfer-s37":"Sonnet 3.7","transfer-s4":"Sonnet 4"}


def load(name):
    return json.loads((ROOT/"data"/(name+"-20261214.json")).read_text())


def table(header,rows,text=1):
    def row(cells):
        assert len(cells)==len(header)
        return "| "+" | ".join(map(str,cells))+" |"
    return "\n".join([row(header),row(["---"]*text+["---:"]*(len(header)-text)),*(row(r) for r in rows)])


def sign(v):
    return ("0.000" if abs(v)<.0005 else f"{v:+.3f}").replace("-","−")


def fmt(v):
    return f"{v:.3f}".replace("-","−")


def report():
    out=[]
    say=out.append
    r=load("results")
    p=r["panels"]["live"]
    draws=load("draws")
    account=r["accounting"]
    panels={ORIGINS[k]:v for k,v in r["panels"].items()}
    primary=load("support")["transfer-live"]["paired"]["independent"]
    grades=load("sensitivity")
    schedule=load("opportunity")
    movement=load("generations")
    history=load("memory")
    say("# H002 results and costs")
    say("[Study overview](README.md) · [Protocol](PROTOCOL.md) · [Reproduce](REPRODUCE.md) · [Numerical record](data/results-20261214.json)")
    say("Scores give net points per 100 issues. A passing delivery earns one, an incorrect or incomplete "
        "one loses one and withholding earns zero. Tables average over the same 32 searches. "
        "Each policy spends one initial proposal per issue and one review on half of them, rounding down. "
        "The fixed alternatives give priority to refused proposals. Fixed probe won the tie on selection.")
    say("## Where the difference came from")
    def one(label,s):
        return [label,int(s["calls"]),*(fmt(s[k]) for k in ("useful","incorrect","unresolved","refused","gained","lost","per100"))]
    rows=[one(NAMES[k],p["matched"][k]) for k in NAMES]
    rows.extend(one("Keep" if k=="start" else "All "+k,v) for k in ("start","review","gate","probe") for v in [p["universal"][k]])
    say(table(["Policy","Calls","Pass","Fail","Incomplete","Held","Gained","Lost","Score"],rows))
    say("Gained and lost count transitions into and out of a passing delivery relative to keeping the initial "
        "proposal. Keep and the last three rows change the budget. Incomplete counts delivered work with an "
        "unfinished audit and no observed failure. A failed mandatory group cannot authorize delivery.")
    for k in NAMES:
        item=p["matched"][k]
        assert item["target_miss"]==item["incorrect"] and item["regression"]==item["audit_incomplete"]==0
    say("On this pass every incorrect delivery under the matched budgets failed a target test. "
        "None failed a designated stable regression test or had an incomplete audit. A lost solution "
        "can still be a regression in the requested behavior, as in the Seaborn example.")
    say(table(["Recursive vs. independent","Count"],[[label,primary[key]] for label,key in (
        ("Search seeds","seeds"),("Different selected rules","rules_differ"),("Different selected policies","weights_differ"),
        ("Different routes","routes_differ"),("Seeds with changed scores","total_differs"),
        ("Issue and seed pairs","decision_pairs"),("Pairs with different actions","different_actions"),
        ("Pairs with different scores","different_utilities"),("Distinct issues affected","issues_affected"))]))
    say("## Fresh starts and retained programs")
    say("Every optimizer receives the same eight fresh starting policies per seed. The selected recursive optimizer "
        f"scores {fmt(p['common']['policies']['recursive']['per100'])}. Differences subtract the named comparator. "
        "Matches count identical final vectors out of 256. Wins, ties and losses compare the eight-start mean per seed.")
    rows=[]
    for k in ("independent","original","untouched","fresh"):
        score=p["common"]["policies"][k]["per100"]
        v=p["common"]["contrasts"]["recursive-vs-"+k]
        name={"independent":"Independent","original":"Initial optimizer","fresh":"Fresh program","untouched":"Untouched start"}[k]
        rows.append([name,fmt(score),sign(v["per100"]),v["same_policy"],*(v["seed"][q] for q in ("positive","zero","negative"))])
    say(table(["Comparator","Score","Difference","Matches","Wins","Ties","Losses"],rows))
    say("The [path analysis](data/generations-20261214.json) follows each retained program in order. "
        "Each method has 992 slot transitions. The selection winner can differ from the last retained program.")
    rows=[]
    for k in ("recursive","independent"):
        v=movement[k]
        rows.append([NAMES[k],*(v["seed_totals"][j] for j in ("up","flat","down","gained","same","lost")),sign(v["difference"])])
    say(table(["Search","Steps up","Flat","Steps down","Seeds up","Tied","Seeds down","Mean change"],rows))
    say("## Changing the replies")
    say("We locked the policies before drawing any transfer reply. In two further passes, all four responses per "
        "issue were drawn again. Each review saw its own initial proposal. The first row is the primary comparison. "
        "The mean describes repeated measurements of the same tasks. See the [full record](data/draws-20261214.json).")
    rows=[]
    for k,v in enumerate(draws["contrasts"]+[draws["mean"]]):
        rows.append([["Primary","Second","Third","Mean"][k],fmt(v["responsive"]) if k==3 else v["responsive"],
                    *(fmt(v[j]) for j in ("recursive","independent","constant")),
                    *(sign(v[j]) for j in ("endpoint","fresh","vs_initial"))])
    say(table(["Pass","Varying","Recursive","Independent","Fixed probe","Endpoint Δ","Fresh Δ","vs. initial"],rows))
    say("Varying counts issues with any difference in observed utility across actions. Endpoint and fresh differences "
        "compare recursive with independent search. The final column compares the selected recursive optimizer with "
        "the initial optimizer on common fresh starts.")
    counts=draws["variability"]["counts"]
    say(table(["Number of passes with an action effect","Issues"],[[i,counts.get("responsive_"+str(i),0)] for i in range(4)]))
    rows=[]
    for k in ("start","review","gate","probe"):
        v=draws["variability"]["by_action"][k]
        rows.append([k.title(),v["pairs"],v["same_prompt"],v["same_reply"],v["different_utility"],
                     v["changed_vs_keep"],v["net_vs_keep"]])
    say("Across-pass columns count the three pairs of passes on each of the 36 issues. The last two columns compare "
        "each arm with keeping the original within the same pass, also over 108 observations. Reply equality uses exact text digests.")
    say(table(["Arm","Pairs","Same prompt","Same reply","Different score","Changed vs. keep","Net vs. keep"],rows))
    say("## When responses vary together")
    grouping=load("recombination")["schemes"]
    say("Each block draws a common pass. Reviews compete for 18 slots across the entire batch. "
        "The [exact calculation](RECOMBINATION.md) preserves each issue's complete record. The "
        "columns subtract the named comparator from recursive search. The first two concern "
        "selected policies, the last three concern optimizers evaluated on fresh starts.")
    rows=[]
    pairs=[("endpoint","independent"),("endpoint","constant"),("fresh","independent"),
           ("fresh","original"),("fresh","untouched")]
    for key in ("batch","repository","issue"):
        v=grouping[key]
        rows.append([key.title(),f"{v['assignments']:,}",*(sign(v[j]["contrasts"][k]["per100"]) for j,k in pairs)])
    say(table(["Block","Assignments","Policy vs. independent","Policy vs. fixed","Optimizer vs. independent","Optimizer vs. initial","Optimizer vs. untouched"],rows))
    rows=[]
    for level,key in pairs:
        v=grouping["repository"][level]
        rec=v["contrasts"][key]["assignment"]
        denom=v["units"]/grouping["repository"]["assignments"]
        rows.append([level.title()+" vs. "+key,*(rec[j] for j in ("positive","zero","negative")),
                     sign(100*rec["lowest"]/denom),sign(100*rec["highest"]/denom)])
    say("Each repository draws one pass in the next table. Counts describe the 243 possible combinations of the "
        "same replies. They have no sampling interpretation for new issues. [Exact totals](data/recombination-20261214.json).")
    say(table(["Recursive contrast","Positive","Zero","Negative","Min","Max"],rows))
    say("The [post hoc calculation](REDUCTION.md) enumerates all 16 distinct inputs to the score function. "
        "Even when each issue gets its own pass, no assignment gives the recursive policy a higher score "
        "than the independent policy. The [integer frequencies](data/reduction-20261214.json) give the full distribution.")
    say("## Changing the initial proposal")
    say("The last two sources are archived SWE-agent submissions. All reviews are fresh Codex calls. The second "
        "block uses the intersection of issues across the three sources and reallocates the budget within it. "
        "Only reviewer costs are comparable across sources. These are dependent panels with different starting work.")
    rows=[]
    for group,title in (("panels","Eligible"),("overlap","Common")):
        for k,label in ORIGINS.items():
            panel=r[group][k]
            rows.append([title,label,panel["n"],panel["quota"],fmt(panel["universal"]["start"]["per100"]),
                *(fmt(panel["matched"][m]["per100"]) for m in ("recursive","independent","constant")),
                sign(panel["contrasts"]["independent"]["per100"])])
    say(table(["Set","Source","Issues","Reviews","Keep","Recursive","Independent","Fixed probe","Endpoint Δ"],rows,2))
    rows=[]
    for name,panel in list(panels.items())+[("Pass "+k,x["panel"]) for k,x in draws["additional"].items()]:
        v=panel["contrasts"]["independent"]["seed"]
        rows.append([name,v["positive"],v["zero"],v["negative"],sign(v["mean"]),fmt(v["sd"])])
    say("Paired differences across the 32 searches, recursive minus independent. Spread is the population "
        "standard deviation over the fixed seeds. The same cases recur across searches and sources.")
    say(table(["Starting work","Wins","Ties","Losses","Mean","Spread"],rows))
    say("## How much can the schedule change?")
    say("Totals before normalization. The probability of reaching the maximum is for a uniform set of reviewed "
        "issues with independently uniform review modes. [Exact counts](data/opportunity-20261214.json) and [derivation](LIMITS.md).")
    say(table(["Panel","Issues","Varying","Reviews","Scores","Low","High","Class low","Class high","Hit"],[
        [title,t["n"],t["n"]-t["constant_case"],t["budget"],t["scores"],t["minimum"],t["maximum"],*t["feature_extrema"],
         f"{100*t['hit']:.2f}%"] for name,title in COHORT.items() for t in [schedule[name]]]))
    return out,r,p,draws,grades,history,account,panels


def complete():
    out,r,p,draws,grades,history,account,panels=report()
    say=out.append
    say("## Changing the rule for delivery")
    say("Mean outcomes for the first pass. The last four columns show a receiver that requires the probe before "
        "delivery, with the original audit as the outcome. The additional requirement applies to the fallback too.")
    say(table(["Policy","Pass","Fail","Held","New pass","New fail","New held","New score"],[
        [NAMES[k],*(fmt(v[j]) for j in ("useful","incorrect","refused","new_useful","new_incorrect","new_refused","new_per100"))]
        for k in NAMES for v in [p["matched"][k]]]))
    say("## Changing the evidence used to grade a fixed delivery")
    say("The [sensitivity analysis](AUDIT-SENSITIVITY.md) assigns one label to every distinct edit, including "
        "all its repeated uses. Each row compares recursive search with a control in the first pass. Lower and upper "
        "permit one passing edit to fail. The last columns require supplemental checks while preserving admission. "
        "An unmeasured wider check leaves the original label unchanged.")
    rows=[]
    for k,label in (("endpoint","Policy vs. independent"),("simple","Policy vs. fixed probe"),
                    ("fresh","Optimizer vs. independent"),("initial","Optimizer vs. initial")):
        z=grades["live"][k]
        rows.append([label,z["changed_action"],z["changed_edit"],z["nonzero"],
                    *(sign(100*n/z["units"]) for n in (z["observed"],*z["downgrades"]["path"][1],z["probe"],z["wider"]))])
    say(table(["Contrast","Action changed","Delivery changed","Active edits","Audit","Lower","Upper","Probe","Wider"],rows))
    say("An active edit has a different total number of deliveries under the two procedures. The [full record]"
        "(data/sensitivity-20261214.json) includes all budgets with nonzero influence and results for all five panels.")
    say("## Dependence on the project mix")
    rows=[]
    contrast=p["contrasts"]["independent"]
    for site,stats in contrast["sites"].items():
        rows.append([site,stats["n"],sign(stats["per100"]),sign(stats["omit"]),sign(p["reallocate"][site]["independent"]),
                     sign(p["reallocate"][site]["constant"])])
    say(table(["Site","Issues","Within site","Omit","Omit and rerank","Reranked vs. fixed probe"],rows))
    say("The first three contrasts compare recursive and independent selection. Omit keeps the routes of the remaining "
        "issues fixed. Reranking reallocates the remaining review slots. Signs are unchanged under all five penalties "
        "for failing delivery in [the record](data/results-20261214.json). With a difference in only one repository, "
        "all 32 sign assignments give the same absolute contrast.")
    say("## Reusing edit history")
    say("Expected changes per 100 issues after forcing one edit, averaged over all menus and 32 histories. "
        "Final uses the last training policy. Reset restores the common starting policy. Rotated averages the 15 "
        "nonidentity shifts of feature names. See [the derivation](EDIT-HISTORY.md) and [exact numerators](data/memory-20261214.json).")
    rows=[]
    for name,tag in (("fit-live","Fit"),("transfer-live","Primary"),("transfer-s37","Sonnet 3.7"),("transfer-s4","Sonnet 4")):
        for key in ("direct","random_walk"):
            rows.append([tag,NAMES[key],*(sign(history[name][key][start]["summary"][a]["delta100"])
                    for start in ("final","reset") for a in ("aligned","rotated","empty"))])
    say(table(["Panel","History","Final","Rotated","Empty","Reset","Rotated","Empty"],rows,2))
    say("## Presenting the same patch in different ways")
    say("For the [paired experiment](REPRESENTATION.md), a plain reviewer saw an initial patch in each of three "
        "forms, in a separate session every time. The first comparison changes only explicit final line endings. "
        "All versions produce identical files. Retain counts empty arrays. Same counts unchanged candidate bytes. "
        "Stable includes fallbacks to the same delivery or refusal. Rejected counts review replies failing admission. "
        "Net is the sum of the signed outcomes. See the [measurements](data/presentation-20261214.json).")
    variants={"original":"Original","explicit":"Final newline","archive":"Archive format"}
    cohorts=load("presentation")["groups"]
    rows=[]
    for variant,name in variants.items():
        t=cohorts["all"]["totals"][variant]
        rows.append([name,*(t[k] for k in ("retain","same","stable","rejected","withheld","pass_count","fail","net"))])
    say(table(["Representation","Retain","Same","Stable","Rejected","Held","Pass","Fail","Net"],rows))
    rows=[]
    for k,part in (("all","All"),("repeat","Identical prompts"),("different","Different ranges")):
        g=cohorts[k]
        for a,b in (("explicit","original"),("archive","original"),("archive","explicit")):
            if k!="all" and b!="explicit":
                continue
            x=g["contrasts"][a+"-"+b]
            rows.append([part,variants[a]+" vs. "+variants[b],g["n"],*(x["retain"][q] for q in ("higher","same","lower")),
                         sign(x["retain"]["per100"]),sign(x["net"]["per100"])])
    say("Paired comparisons give counts of issues with more, equal or fewer explicit retentions. The two rightmost "
        "columns give the difference in retention in percentage points and in net points per 100. The repeat control "
        "measures ordinary variation between two replies to identical prompts.")
    say(table(["Issues","Pair","n","More","Equal","Fewer","Retention Δ","Score Δ"],rows,2))
    spec=importlib.util.spec_from_file_location("check_presentation",Path(__file__).with_name("check_presentation.py"))
    check=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    tests=check.recount()
    say("Two exploratory controls check repeated prompts and order. The first row compares a new review with its "
        "earlier plain review on the primary pass, using the same prompt. "
        f"Exact reply digests matched {tests['same_reply']} times. The last two rows compare explicit newline "
        "against original, separating cases where each came first. The last column sums the score changes before normalization.")
    diagnostics=[]
    for key,label in (("repeat_original","Original again"),("original_first","Original shown first"),
                      ("explicit_first","Explicit shown first")):
        v=tests[key]
        diagnostics.append([label,*(v[j] for j in ("n","higher","same","lower","net"))])
    say(table(["Check","Issues","More retentions","Equal","Fewer","Net change"],diagnostics))
    b=tests["balance"]
    say(f"At fixed response positions, {b['both_extremes']:,} of {b['total']:,} conditional assignments of "
        f"the two labels give an absolute difference of {b['max_gap']} retentions. "
        "The [post hoc derivation](PRESENTATION-CHECK.md) states what stays fixed and why this count has no "
        "population significance interpretation.")
    say("## Inference and time")
    say("Observed calls, tokens and seconds for constructing the response tables. Input includes cached tokens. "
        "Cost of obtaining the original archived patch is unknown. Median and 95th percentile refer to individual live calls. "
        "The elapsed column sums measured client durations. Records include startup and concurrent host activity.")
    accounting={COHORT[k]:account[k] for k in COHORT}
    for key,rpt in draws["additional"].items():
        accounting["Pass "+key]=rpt["accounting"]
    assert sum(v["calls"] for v in accounting.values())==833
    intervention=load("presentation")
    cost=intervention["cost"]
    accounting["Presentation"]=dict(cost,archived=0,seconds={"median":cost["median"]},
                                    p95_seconds=cost["p95"],tools=0,changed=0)
    totals={k:sum(v[k] for v in accounting.values()) for k in ("calls","archived","input","cached","output","model_ms")}
    def columns(label,v):
        return [label,*(f"{v[j]:,}" for j in ("calls","archived","input","cached","output")),f"{v['model_ms']/1000:,.1f}"]
    rows=[columns(name,t)+[fmt(t["seconds"]["median"]),fmt(t["p95_seconds"])] for name,t in accounting.items()]
    rows.append(columns("Total",totals)+["",""])
    say(table(["Panel","Calls","Archived","Input","Cached","Output","Elapsed","Median","p95"],rows))
    assert totals["calls"]==941 and totals["archived"]==59
    assert all(v["tools"]==v["changed"]==0 for v in accounting.values())
    say("All calls reported zero tool events and unchanged workspace snapshots. Mean costs for the 54-call primary "
        "routes are below. The last two columns stop each route before the first review that exceeds a common "
        f"realized token budget of {p['caps']['cap']:,} for second calls. Future lengths would be unknown online.")
    rows=[]
    for k in NAMES:
        v=p["matched"][k]
        c=p["caps"]["policies"][k]
        rows.append([NAMES[k],*(f"{round(v[q]):,}" for q in ("tokens","cached","output")),
                     fmt(v["model_ms"]/1000),fmt(v["check_ms"]/1000),fmt(c["revised"]),fmt(c["per100"])])
    say(table(["Policy","Tokens","Cached","Output","Client s","Checks s","Capped reviews","Capped score"],rows))
    say("## Verification on a second installation")
    retest=load("retest")
    again=[[x["proposals"],x["records"],x["cases"],len(x["differences"])] for x in retest]
    again+=[x["retest"] for x in draws["additional"].values()]
    assert intervention["digest"]==intervention["replica"]
    again.append([intervention["proposals"],intervention["groups_rerun"],intervention["outcomes"],0])
    wider=[load(x) for x in ("replica-live","replica-s37","replica-s4","draws/2/replica-live","draws/3/replica-live")]
    rows=[[label,*z] for label,z in zip(accounting,again,strict=True)]
    rows.append(["Total",*(sum(c) for c in zip(*again,strict=True))])
    say(table(["Panel","Distinct valid proposals","Groups","Case outcomes","Group differences"],rows))
    runs=sum(z["observations"] for z in wider)
    groups=sum(z["groups"] for z in wider)
    assert all(z["original"]==z["replica"] for z in wider)
    say(f"We additionally reproduced {runs:,} regression outcomes in {groups:,} wider groups. "
        "The [reproduction guide](REPRODUCE.md) separates direct execution from verifying published records. "
        "Distinct proposals are counted within each issue and panel. The same result can be reused for multiple "
        "actions. These figures count checks on the same underlying tasks, without adding independent issues.")
    return "\n\n".join(out)+"\n"


if __name__=="__main__":
    doc=complete()
    if sys.argv[1:]==["--create"]:
        with FILE.open("x") as f:
            f.write(doc)
    assert FILE.read_text()==doc
    print("Verified all generated research tables")
