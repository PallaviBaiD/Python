"""web.py - browser version of the tracker (Flask). Run: python web.py  then open http://127.0.0.1:5000"""

from datetime import date, datetime
from flask import Flask, jsonify, request  # Flask = tiny web framework; jsonify builds JSON replies
from manager import ExpenseManager
from models import CATEGORIES
import ai
import analysis

app = Flask(__name__)  # the web application object
mgr = ExpenseManager()  # one shared manager (single-user local app)


def row(e, outliers):  # turn an Expense into JSON-friendly data for the browser
    d = e.to_dict()
    d["outlier"] = e.id in outliers  # tell the page to highlight it
    return d


@app.get("/api/state")  # the page calls this to get everything it needs to draw itself
def state():
    df = analysis.to_dataframe(mgr.expenses)
    outliers = set(analysis.find_outliers(df)["id"]) if not df.empty else set()
    today = date.today()
    budget, spent, remaining = mgr.budget_status(today.year, today.month)
    return jsonify(
        expenses=[row(e, outliers) for e in sorted(mgr.expenses, key=lambda x: x.date, reverse=True)],
        by_category=mgr.totals_by_category(), total=mgr.total(), categories=CATEGORIES,
        budget=budget, spent=spent, remaining=remaining, month=today.strftime("%B %Y"),
        ai_mode="claude" if ai.ai_enabled() else "rules",
    )


@app.post("/api/expenses")
def add():
    data = request.get_json()  # JSON body sent by the page
    try:
        d = datetime.strptime(data["date"], "%Y-%m-%d").date()
        e = mgr.add(float(data["amount"]), data["category"], data["description"].strip(), d)
    except (ValueError, KeyError) as err:  # bad input -> 400 error with a message
        return jsonify(error=str(err)), 400
    return jsonify(e.to_dict()), 201


@app.delete("/api/expenses/<int:expense_id>")  # <int:...> captures the id from the URL
def delete(expense_id):
    return (jsonify(ok=True) if mgr.delete(expense_id) else (jsonify(error="not found"), 404))


@app.post("/api/budget")
def budget():
    try:
        mgr.set_budget(float(request.get_json()["budget"]))
    except (ValueError, KeyError) as err:
        return jsonify(error=str(err)), 400
    return jsonify(ok=True)


@app.post("/api/suggest")  # AI: guess the category from the description
def suggest():
    category, source = ai.suggest_category(request.get_json().get("description", ""))
    return jsonify(category=category, source=source)


@app.get("/api/insights")  # AI: written review of spending
def insights():
    today = date.today()
    text, source = ai.insights(mgr, mgr.budget_status(today.year, today.month))
    return jsonify(text=text, source=source)


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Smart Expense Tracker</title>
<style>
 :root{--bg:#f4f6f9;--card:#fff;--ink:#1d2733;--mute:#6b7785;--line:#e3e8ee;--accent:#3a7ca5}
 *{box-sizing:border-box} body{margin:0;font:15px system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--ink)}
 header{padding:18px 28px;background:var(--ink);color:#fff;display:flex;justify-content:space-between;align-items:center}
 header h1{margin:0;font-size:20px} .pill{font-size:12px;padding:3px 10px;border-radius:99px;background:#ffffff26}
 main{display:grid;grid-template-columns:320px 1fr;gap:18px;padding:18px 28px;max-width:1200px;margin:auto}
 @media(max-width:850px){main{grid-template-columns:1fr}}
 .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin-bottom:18px}
 h2{margin:0 0 12px;font-size:15px} label{display:block;margin:8px 0 3px;color:var(--mute);font-size:13px}
 input,select,button{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:7px;font:inherit}
 button{background:var(--accent);color:#fff;border:0;cursor:pointer;margin-top:10px} button:hover{filter:brightness(1.1)}
 button.ghost{background:#eef2f6;color:var(--ink)} button.del{width:auto;margin:0;padding:3px 9px;background:#f3d5d9;color:#a3283b}
 table{width:100%;border-collapse:collapse} th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line)}
 th{color:var(--mute);font-size:12px;text-transform:uppercase} td.num,th.num{text-align:right}
 tr.out{background:#fff0f0} .bar{height:10px;border-radius:5px;background:#e6ebf0;overflow:hidden;margin:6px 0}
 .bar>i{display:block;height:100%;background:var(--accent)} .over>i{background:#d1495b}
 .row{display:grid;grid-template-columns:110px 1fr 80px;align-items:center;gap:8px;margin:6px 0}
 .total{font-size:26px;font-weight:700} .mute{color:var(--mute);font-size:13px}
 #msg{color:#a3283b;font-size:13px;min-height:18px;margin-top:6px} pre{white-space:pre-wrap;font:inherit;margin:8px 0 0}
</style></head><body>
<header><h1>Smart Expense Tracker</h1><span class="pill" id="mode"></span></header>
<main>
 <aside>
  <div class="card"><h2>Add expense</h2>
   <label>Amount</label><input id="amount" type="number" step="0.01" min="0">
   <label>Description</label><input id="desc" placeholder="e.g. Uber to airport">
   <label>Category <a href="#" id="suggest" style="float:right;font-size:12px">AI suggest</a></label><select id="cat"></select>
   <label>Date</label><input id="date" type="date">
   <button id="add">Add expense</button><div id="msg"></div></div>
  <div class="card"><h2>Monthly budget</h2><div id="bstat" class="mute"></div>
   <div class="bar" id="bbar"><i style="width:0"></i></div>
   <input id="budget" type="number" step="1" min="1" placeholder="Set budget"><button class="ghost" id="setb">Save budget</button></div>
 </aside>
 <section>
  <div class="card"><div class="mute">Total spent</div><div class="total" id="total"></div></div>
  <div class="card"><h2>AI insights</h2><button class="ghost" id="ins" style="width:auto;margin:0">Analyse my spending</button><pre id="insout"></pre></div>
  <div class="card"><h2>By category</h2><div id="chart"></div></div>
  <div class="card"><h2>Expenses <input id="q" placeholder="Search..." style="width:200px;float:right;margin-top:-6px"></h2>
   <table><thead><tr><th>Date</th><th>Category</th><th>Description</th><th class="num">Amount</th><th></th></tr></thead>
   <tbody id="rows"></tbody></table></div>
 </section>
</main>
<script>
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); // stop HTML injection
const money = n => Number(n).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2});
let S = null;
async function api(url, method='GET', body){
  const r = await fetch(url,{method,headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
  const j = await r.json(); if(!r.ok) throw new Error(j.error||'Request failed'); return j;
}
async function load(){
  S = await api('/api/state');
  $('mode').textContent = S.ai_mode==='claude' ? 'AI: Claude' : 'AI: built-in rules (no API key)';
  if(!$('cat').options.length) $('cat').innerHTML = S.categories.map(c=>`<option>${esc(c)}</option>`).join('');
  $('total').textContent = money(S.total);
  const max = Math.max(1,...Object.values(S.by_category));
  $('chart').innerHTML = Object.entries(S.by_category).map(([c,v])=>
    `<div class="row"><span>${esc(c)}</span><div class="bar"><i style="width:${v/max*100}%"></i></div><span style="text-align:right">${money(v)}</span></div>`).join('') || '<span class="mute">No data yet</span>';
  if(S.budget==null){ $('bstat').textContent='No budget set'; $('bbar').firstChild.style.width='0'; }
  else { const pct=Math.min(100,S.spent/S.budget*100);
    $('bstat').textContent = `${S.month}: ${money(S.spent)} / ${money(S.budget)} - ` + (S.remaining<0?`over by ${money(-S.remaining)}`:`${money(S.remaining)} left`);
    $('bbar').className = 'bar'+(S.remaining<0?' over':''); $('bbar').firstChild.style.width=pct+'%'; }
  draw();
}
function draw(){
  const q = $('q').value.toLowerCase();
  $('rows').innerHTML = S.expenses.filter(e=>e.description.toLowerCase().includes(q)).map(e=>
    `<tr class="${e.outlier?'out':''}"><td>${esc(e.date)}</td><td>${esc(e.category)}</td><td>${esc(e.description)}</td>
     <td class="num">${money(e.amount)}</td><td><button class="del" onclick="del(${e.id})">Delete</button></td></tr>`).join('');
}
async function del(id){ if(confirm('Delete expense #'+id+'?')){ await api('/api/expenses/'+id,'DELETE'); load(); } }
$('add').onclick = async () => {
  try { await api('/api/expenses','POST',{amount:$('amount').value,category:$('cat').value,description:$('desc').value,date:$('date').value});
    $('msg').textContent=''; $('amount').value=''; $('desc').value=''; await load();
    if(S.remaining!=null && S.remaining<0) alert('Over budget by '+money(-S.remaining)); }
  catch(e){ $('msg').textContent = e.message; }
};
$('suggest').onclick = async e => { e.preventDefault(); const r = await api('/api/suggest','POST',{description:$('desc').value}); $('cat').value=r.category; $('msg').textContent='Suggested by '+r.source; $('msg').style.color='#6b7785'; };
$('setb').onclick = async () => { try{ await api('/api/budget','POST',{budget:$('budget').value}); $('budget').value=''; load(); }catch(e){ alert(e.message);} };
$('ins').onclick = async () => { $('insout').textContent='Thinking...'; const r = await api('/api/insights'); $('insout').textContent = r.text + '\\n\\n(source: '+r.source+')'; };
$('q').oninput = draw;
$('date').value = new Date().toISOString().slice(0,10);
load();
</script></body></html>"""


@app.get("/")
def index():
    return PAGE  # serve the single page


if __name__ == "__main__":
    app.run(debug=False)  # http://127.0.0.1:5000 (local only)
