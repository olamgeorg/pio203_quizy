# patch.py - adds student-friendly explanations to pio203_quizy
# Run: python3 patch.py
# Safe to run once. It backs up to index.html.bak

import os

path = "index.html"
html = open(path, encoding="utf-8").read()

if "richExp(q" in html:
    print("Already patched. No change.")
    raise SystemExit

# Backup
open("index.html.bak", "w", encoding="utf-8").write(html)

# 1. Add richExp() helper before: let S=
helper = r"""
function richExp(q,ch){
  let correctOpt = q.type=='F' ? q.ans : q.opts[q.ans];
  let pickedOpt = q.type=='F' ? ch : q.opts[ch];
  let ok = isCorrect(q,ch);
  let wrongList = '';
  if(q.type!='F'){
    wrongList = q.opts.map((o,i)=>{
      if(i==q.ans) return '';
      return `<div>❌ <b>${'ABCD'[i]}. ${o}</b> — not correct here. The notes define the answer as <b>${correctOpt}</b>, not this option.</div>`;
    }).join('');
  } else {
    wrongList = `<div>❌ Your answer <b>${ch||'—'}</b> does not match the note answer <b>${q.ans}</b>.</div>`;
  }
  return `<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:12px;margin-top:10px">
  <b style="font-size:18px">${ok?'✅ CORRECT':'❌ INCORRECT'}</b>
  <p><b>1. In simple words:</b> ${q.exp}</p>
  <p><b>2. Why the correct answer is right:</b> Because from the lecturer notes, the correct choice is <b>${correctOpt}</b>. ${q.exp} If you see this question in the exam, look for that exact wording.</p>
  ${ok?'':`<p><b>3. Why your pick was wrong:</b> You picked <b>${pickedOpt}</b>. That is a real term / option in the list, but the notes do <b>not</b> define it as the answer to <i>this</i> question.</p>`}
  <p><b>3. Why the other options are wrong:</b></p>${wrongList}
  <p><b>4. How to remember for exam:</b> Remember the key phrase — <b>${q.exp}</b> — then match it to <b>${correctOpt}</b>. Topic: ${q.topic} | Source: ${q.source} ${q.ref}</p>
  <p><i>Based strictly on lecturer notes. No outside facts added.</i></p>
  </div>`;
}
"""
html = html.replace("let S=", helper + "\nlet S=", 1)

# 2. Replace the old short explanation block in Practice Mode
old = """${showInstant&&an?`<div class='card' style='background:#f0fdf4'><b>${ok?'CORRECT':'INCORRECT'}</b><p>${ok?'Why correct: ':'Why your answer is wrong and why the correct option is right: '}${esc(q.exp)}</p>${q.type=='F'?`<p>Correct answer: <b>${esc(q.ans)}</b></p>`:''}<p><i>Based strictly on lecturer notes.</i></p><button onclick='next()'>Next Question</button></div>`:''}"""

new = """${showInstant&&an?`${richExp(q,ch)}<button onclick='next()'>Next Question</button>`:''}"""

if old in html:
    html = html.replace(old, new)
    print("Patched Practice Mode explanation.")
else:
    print("WARNING: old explanation block not found - check index.html version")
    print("Helper was still added, but display may still be old.")

# 3. Also make Review explanations richer
old2 = "<p><b>Explanation:</b> ${esc(q.exp)}</p>"
new2 = "<p><b>Explanation:</b> ${esc(q.exp)}</p><p><b>Student note:</b> Correct = <b>${q.type=='F'?esc(q.ans):esc(q.opts[q.ans])}</b>. Learn the phrase above, then match it to that option in the exam.</p>"
if old2 in html:
    html = html.replace(old2, new2)
    print("Patched Review explanation.")

open(path, "w", encoding="utf-8").write(html)
print("Done. Backup saved as index.html.bak")
print("Now run: python3 server.py")
