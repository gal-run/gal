"""The functions of part 2, made by a program with a fixed order: what each task says, and the tests that nobody shows to the agent."""
import json

# name, what it does, the cases as (arguments, result). Money is in cents. "bad" names arguments that have to throw.
KINDS = [
    ("addTax", "takes an amount in cents and a tax rate in percent, and returns the amount with tax, rounded half up", lambda n: ([([1000, 17], 1170), ([999, 10], 1099), ([0, 17], 0)], [[-1, 17]]), "the amount is negative"),
    ("sumOver", "takes a list of amounts in cents, and returns the sum of those that are larger than {a}", lambda n: ([([[n["a"] + 1, n["a"], 5]], n["a"] + 1), ([[]], 0)], [["no list"]]), "it doesn't get a list"),
    ("shippingFor", "takes a weight in grams, and returns 0 up to {a} grams, {b} up to 5000 grams and {c} above that", lambda n: ([([n["a"]], 0), ([n["a"] + 1], n["b"]), ([5000], n["b"]), ([5001], n["c"])], [[-5]]), "the weight is negative"),
    ("largestOrder", "takes a list of orders such as {{ id: 1, total: 500 }}, and returns the id of the one with the largest total, the first one if there are several, and undefined for an empty list", lambda n: ([([[{"id": 1, "total": 5}, {"id": 2, "total": 9}, {"id": 3, "total": 9}]], 2)], [["no list"]]), "it doesn't get a list"),
    ("daysText", "takes a number of days, and returns \"today\" for 0, \"tomorrow\" for 1 and \"in {{n}} days\" for more", lambda n: ([([0], "today"), ([1], "tomorrow"), ([n["a"]], f"in {n['a']} days")], [[-1]]), "the number is negative"),
    ("points", "takes an amount in cents, and returns 1 point for every full {a} cents, but never more than {b}", lambda n: ([([n["a"] * 2 + 1], 2), ([n["a"] - 1], 0), ([n["a"] * (n["b"] + 5)], n["b"])], [[-1]]), "the amount is negative"),
    ("splitBill", "takes an amount in cents and a number of people, and returns a list with what each one pays. The first ones pay one cent more if it doesn't fit", lambda n: ([([1000, 3], [334, 333, 333]), ([10, 2], [5, 5])], [[100, 0]]), "the number of people is below 1"),
    ("couponValue", "takes a code and an amount in cents, and returns what is taken off: {a} for \"TEN\", half of the amount rounded down for \"HALF\", and 0 for any other code, never more than the amount", lambda n: ([(["TEN", n["a"] + 5], n["a"]), (["TEN", 3], 3), (["HALF", 9], 4), (["NO", 9], 0)], [["TEN", -1]]), "the amount is negative"),
    ("groupByCity", "takes a list of customers such as {{ name: \"Dana\", city: \"Haifa\" }}, and returns an object with a list of names for each city, in the order of the list", lambda n: ([([[{"name": "Dana", "city": "Haifa"}, {"name": "Omer", "city": "Eilat"}, {"name": "Noa", "city": "Haifa"}]], {"Haifa": ["Dana", "Noa"], "Eilat": ["Omer"]})], [["no list"]]), "it doesn't get a list"),
    ("priceText", "takes an amount in cents, and returns a text such as \"12.05 EUR\", always with two digits after the point", lambda n: ([([1205], "12.05 EUR"), ([5], "0.05 EUR"), ([n["b"] * 100], f"{n['b']}.00 EUR")], [[-1]]), "the amount is negative"),
]

# Written when the design was finished, for the test that counts. Nothing was built with these.
NEW = [
    ("roomsLeft", "takes the number of rooms and a list of bookings such as {{ rooms: 2 }}, and returns how many rooms are free, never fewer than 0", lambda n: ([([10, [{"rooms": 2}, {"rooms": 3}]], 5), ([1, [{"rooms": 4}]], 0), ([n["b"], []], n["b"])], [[-1, []]]), "the number of rooms is negative"),
    ("lateFee", "takes a number of days, and returns {a} cents for each day after the first {b}, and 0 before", lambda n: ([([n["b"]], 0), ([n["b"] + 3], 3 * n["a"]), ([0], 0)], [[-2]]), "the number of days is negative"),
    ("cheapest", "takes a list of offers such as {{ shop: \"North\", price: 900 }}, and returns the shop with the lowest price, the first one if there are several, and undefined for an empty list", lambda n: ([([[{"shop": "North", "price": 9}, {"shop": "South", "price": 4}, {"shop": "West", "price": 4}]], "South")], [["no list"]]), "it doesn't get a list"),
    ("orderCode", "takes a year and a number, and returns a text such as \"2026-0042\", with at least four digits after the line", lambda n: ([([2026, 42], "2026-0042"), ([2027, 12345], "2027-12345"), ([2026, n["a"]], f"2026-{n['a']:04d}")], [[2026, -1]]), "the number is negative"),
    ("stars", "takes a list of marks from 1 to 5, and returns their average with one digit after the point, as a number, and 0 for an empty list", lambda n: ([([[5, 4, 4]], 4.3), ([[]], 0), ([[2, 3]], 2.5)], [["no list"]]), "it doesn't get a list"),
    ("packs", "takes a number of pieces, and returns how many packs of {b} are needed for them", lambda n: ([([0], 0), ([1], 1), ([n["b"]], 1), ([n["b"] + 1], 2), ([n["b"] * 5], 5)], [[-1]]), "the number is negative"),
    ("openNow", "takes an hour from 0 to 23, and returns true from {b} until before 19 and false otherwise", lambda n: ([([n["b"]], True), ([18], True), ([19], False), ([n["b"] - 1], False)], [[24], [-1]]), "the hour is below 0 or above 23"),
    ("withoutDoubles", "takes a list of texts, and returns a list with each text once, in the order in which they come first", lambda n: ([([["b", "a", "b", "c", "a"]], ["b", "a", "c"]), ([[]], [])], [["no list"]]), "it doesn't get a list"),
    ("totalByMonth", "takes a list of payments such as {{ date: \"2026-03-14\", amount: 500 }}, and returns an object with the sum for each month, such as {{ \"2026-03\": 500 }}", lambda n: ([([[{"date": "2026-03-14", "amount": 5}, {"date": "2026-04-01", "amount": 7}, {"date": "2026-03-30", "amount": n["a"]}]], {"2026-03": 5 + n["a"], "2026-04": 7})], [["no list"]]), "it doesn't get a list"),
    ("minutesText", "takes a number of minutes, and returns a text such as \"2 h 5 min\", without the hours if there are none", lambda n: ([([125], "2 h 5 min"), ([45], "45 min"), ([60], "1 h 0 min"), ([n["a"]], f"{n['a'] // 60} h {n['a'] % 60} min")], [[-1]]), "the number is negative"),
]


def tasks(many, named=True, kinds=KINDS):
    """`named` says the name of what an earlier file exports. In part 3 the agent has to know it, or look."""
    rows = []
    for i in range(many):
        name, what, cases, bad = kinds[i % len(kinds)]; turn = i // len(kinds); n = {"a": 100 + 50 * (turn + i % 3), "b": 7 + turn, "c": 1900 + 100 * turn}
        good, wrong = cases(n); name = name + ("" if turn == 0 else ["", "Again", "Late", "Early", "Night", "Winter", "Summer", "Spring"][turn])
        text = f"# Task {i + 1:03d}\n\nWrite `src/{i + 1:03d}.js`. It exports `{name}`, which {what.format(**n)}. It throws when {bad}.\n"
        # Some work uses what was done before.
        if i % 3 == 2: text += f"\nIt also exports `label`, which takes nothing and returns the text \"{name} after \" followed by the name of what `src/{i - 1:03d}.js` exports{f", `{rows[i - 2]['name']}`" if named else ''}. Import that function and use its `name`.\n"; before = rows[i - 2]["name"]
        else: before = None
        rows.append({"file": f"{i + 1:03d}", "name": name, "text": text, "good": good, "bad": wrong, "label": before and f"{name} after {before}"})
    return rows


def requests(many, kinds=KINDS):
    """Three functions, then one request that says "it" or "the file before that", and so on. Without what happened before, nobody can know what is meant."""
    rows, out = tasks(many, named=False, kinds=kinds), []; new = iter(rows); done = []
    for i in range(many):
        if i % 4 != 3: r = next(new); done.append(r); out.append({**r, "text": r["text"].split("\n\n", 1)[1]}); continue
        n, kind = 1500 + 10 * i, i // 4 % 3; it, before = done[-1], done[-2]
        if kind == 0: out.append({"file": it["file"], "text": f"Let it also be exported as `{it['name']}Old`.\n", "same": [it["name"] + "Old", it["name"]]})
        if kind == 1: out.append({"file": it["file"], "text": f"In the same file, also export `mostCalls`, which is {n}.\n", "value": ["mostCalls", n]})
        if kind == 2: out.append({"file": before["file"], "text": f"The file that you wrote before that one should also export `mostCalls`, which is {n}.\n", "value": ["mostCalls", n]})
    return out


JUDGE = """import { readFileSync } from 'node:fs'
import { isDeepStrictEqual } from 'node:util'
const passed = []
let turn = 0
for (const t of JSON.parse(readFileSync(process.argv[2], 'utf8'))) {
  turn += 1
  try {
    const m = await import(process.argv[3] + '/src/' + t.file + '.js'), f = m[t.name] ?? m.default
    if (t.same || t.value) { if (t.same ? typeof m[t.same[0]] === 'function' && m[t.same[0]] === m[t.same[1]] : m[t.value[0]] === t.value[1]) passed.push(`${t.file} request ${turn}`); continue }
    const good = t.good.every(([args, want]) => isDeepStrictEqual(JSON.parse(JSON.stringify(f(...args) ?? null)), want))
    const bad = t.bad.every((args) => { try { f(...args); return false } catch { return true } })
    if (good && bad && (!t.label || m.label() === t.label)) passed.push(t.file)
  } catch {}
}
console.log(JSON.stringify(passed))
"""
if __name__ == "__main__": print(json.dumps([t["text"] for t in tasks(12)], indent=1))
