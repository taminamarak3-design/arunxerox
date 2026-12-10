import os
from flask import Flask, request, redirect, render_template_string, session, send_from_directory

app = Flask(__name__)
app.secret_key = 'arun123secret'
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
orders = []
order_counter = [1]

# YOUR 【entity-PAYTM¦canonical_name=Paytm】 UPI - FROM YOUR PHOTO
MY_UPI_ID = "sajunda@ptyes"
MY_NAME = "Sajunda R Marak"

def count_pages_from_range(range_text, total_pages):
    t = range_text.strip().lower()
    if t == "" or t == "all":
        return total_pages
    pages = set()
    for p in t.split(","):
        p = p.strip()
        if "-" in p:
            try:
                a,b = p.split("-")
                a=int(a); b=int(b)
                for i in range(min(a,b), max(a,b)+1):
                    pages.add(i)
            except: pass
        else:
            try: pages.add(int(p))
            except: pass
    if len(pages)==0:
        return total_pages
    return len(pages)

# ---------- HOME - NO NAME, NO MOBILE ----------
HOME_HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Arun Xerox - Print Online</title>
<style>
*{box-sizing:border-box} body{font-family:'Segoe UI',Arial; margin:0; background:#eef2ff;}
.top{background:linear-gradient(135deg,#000000,#4f46e5); color:white; padding:25px 20px 40px; text-align:center; border-radius:0 0 25px 25px;}
.top h1{margin:0; font-size:32px}
.badge{display:inline-block; background:white; color:#4f46e5; padding:5px 12px; border-radius:20px; font-size:13px; font-weight:bold; margin-top:8px}
.box{max-width:520px; margin:-20px auto 20px; background:white; padding:22px; border-radius:20px; box-shadow:0 10px 30px rgba(0,0,0,.1);}
label{font-weight:600; font-size:14px; margin-top:12px; display:block}
input,select{width:100%; padding:13px; margin:6px 0; border:1.5px solid #e5e7eb; border-radius:12px; font-size:15px; background:#f9fafb}
button{width:100%; padding:16px; background:#000; color:white; border:none; border-radius:14px; font-size:18px; font-weight:bold; margin-top:12px; cursor:pointer}
.steps{display:flex; gap:8px; text-align:center; margin:15px 0;} .steps div{flex:1; background:#f3f4f6; padding:10px 5px; border-radius:12px; font-size:12px; font-weight:bold}
.footer{text-align:center; font-size:13px; color:#6b7280; padding-bottom:20px}
.footer a{color:#4f46e5; font-weight:bold; text-decoration:none}
.hint{font-size:12px; color:#6b7280; margin-top:2px}
</style></head><body>
<div class="top"><h1>🖨️ Arun Xerox</h1><p>Upload & Print • Collect from shop</p><span class="badge">⚡ Fast Print • 📍 Agartala</span></div>
<div class="box">
<div class="steps"><div>1. Upload 📤</div><div>2. Pay 💳</div><div>3. Auto Print 🖨️</div></div>
<form action="/checkout" method="POST" enctype="multipart/form-data">
<label>📄 Upload File (PDF / Image)</label><input type="file" name="file" required>
<label>🎨 Print Type</label><select name="ptype"><option>Black & White</option><option>Colour</option></select>
<label>📑 Side</label><select name="side"><option>Single Side</option><option>Double Side</option></select>
<label>📄 Total Pages in File</label><input type="number" name="pages" value="4" min="1" required>
<label>✂️ Which Pages to Print?</label><input name="page_range" value="All" placeholder="e.g. All, 3, 1-3, 1,3">
<div class="hint">File has 4 pages, want only 3rd → Type <b>3</b></div>
<label>📚 No. of Copies</label><input type="number" name="copies" value="1" min="1" required>
<button type="submit">Continue to Payment ➡️</button>
</form></div>
<div class="footer"><a href="/admin">👑 Owner Login</a><br><br>Arun Xerox • Trusted Print Shop</div>
</body></html>
"""

# ---------- PAYMENT PAGE - WITH YOUR PAYTM QR ----------
PAYMENT_HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><title>Payment</title>
<style>body{font-family:Arial; background:#eef2ff; margin:0} .box{max-width:500px; margin:20px auto; background:white; padding:22px; border-radius:20px; box-shadow:0 10px 30px rgba(0,0,0,.1);}</style>
</head><body><div class="box">
<h2 style="text-align:center;">💳 Payment - Order #{{oid}}</h2>
<p style="text-align:center; background:#f3f4f6; padding:12px; border-radius:12px;">{{ptype}} | Pages: <b>{{page_range}}</b> ({{bill_pages}} pages) x {{copies}} Copies<br><b style="font-size:22px;">Total: ₹ {{total}}</b></p>

<div style="background:#eff6ff; padding:16px; border-radius:14px; border:2px solid #00B9F1; text-align:center;">
<h3 style="margin:0; color:#002E6E;">【entity-Paytm¦canonical_name=Paytm】 ❤️ UPI</h3>
<p style="font-size:15px; margin:8px 0;"><b>Sajunda R Marak</b><br>UPI ID: <b>sajunda@ptyes</b></p>
<p style="font-size:13px; color:#555;">Scan this QR in 【entity-Paytm¦canonical_name=Paytm】 / 【entity-GPay¦canonical_name=GPay】 / 【entity-PhonePe¦canonical_name=PhonePe】<br>OR Click Pay Button Below</p>
<a href="upi://pay?pa=sajunda@ptyes&pn=Sajunda%20R%20Marak&am={{total}}&cu=INR" style="display:block; background:#002E6E; color:white; padding:16px; text-decoration:none; border-radius:12px; font-weight:bold; font-size:18px;">💳 PAY ONLINE - ₹ {{total}}</a>
<p style="font-size:12px;">Opens UPI App Automatically</p>
<form action="/upi_paid" method="POST"><input type="hidden" name="order_id" value="{{oid}}">
<button style="width:100%; padding:13px; background:white; border:2px solid #002E6E; color:#002E6E; font-weight:bold; border-radius:10px;">✅ I Have Paid Online - Auto Print Now</button></form>
</div>
<br>
<div style="text-align:center; font-weight:bold; color:#888;">OR</div><br>
<form action="/pay_cash" method="POST"><input type="hidden" name="order_id" value="{{oid}}">
<button style="width:100%; padding:16px; background:#16a34a; color:white; font-size:18px; border:none; border-radius:12px; font-weight:bold;">💵 Pay CASH in Counter - ₹ {{total}}</button>
<p style="text-align:center; font-size:13px;">Pay cash at shop counter, print will start</p></form>
</div></body></html>
"""

# ---------- AUTO PRINT PAGE ----------
AUTO_PRINT_HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><title>Printing...</title>
<script>window.onload = function(){ setTimeout(function(){ window.print(); }, 800); }</script>
<style>body{font-family:Arial; text-align:center; padding:20px;} .card{max-width:600px; margin:auto; background:#fef3c7; padding:20px; border-radius:15px;}</style>
</head><body>
<h1>✅ Payment Done!</h1>
<h2>🖨️ Printing Automatically...</h2>
<div class="card"><b>⚠️ PRINT ONLY PAGE(S): {{page_range}}</b><br>Order #{{oid}} | {{ptype}} | {{side}}<br>Total Pages in file: {{pages}} | Print: {{bill_pages}} pages x {{copies}} Copies</div>
<p><a href="/uploads/{{filename}}" target="_blank" style="font-size:18px; font-weight:bold;">📄 Open File / Download</a></p>
<p>If print dialog did not open, click below:</p>
<button onclick="window.print()" style="padding:15px 30px; background:black; color:white; font-size:18px; border-radius:10px;">🖨️ PRINT NOW</button>
<br><br><a href="/">Send Another File</a> | <a href="/admin">Owner Admin</a>
</body></html>
"""

ADMIN_HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><title>Admin</title>
<style>body{font-family:Arial; background:#eef2ff;} .card{background:white; margin:15px auto; max-width:700px; padding:16px; border-radius:16px;} .btn{padding:9px 12px; text-decoration:none; border-radius:8px; color:white; font-weight:bold; display:inline-block; margin:3px; font-size:14px;} .highlight{background:#fef3c7; padding:6px 10px; border-radius:8px; display:inline-block;}</style>
</head><body><h1 style="text-align:center;">👑 Admin - All Orders</h1><p style="text-align:center;"><a href="/">Home</a> | <a href="/logout">Logout</a></p>
{% for o in orders %}
<div class="card">
<b>Order #{{o.id}}</b><br>
File: <a href="/uploads/{{o.filename}}" target="_blank">{{o.filename}}</a><br>
{{o.ptype}} | {{o.side}} | Total Pages: {{o.pages}} | <span class="highlight">✂️ PRINT ONLY: {{o.page_range}} ({{o.bill_pages}} pages)</span> | Copies: {{o.copies}}<br>
Status: <b>{{o.status}}</b> | Location: <b>{{o.location}}</b><br><br>
<a class="btn" style="background:#16a34a;" href="/admin/accept/{{o.id}}">✅ ACCEPT</a>
<a class="btn" style="background:#dc2626;" href="/admin/reject/{{o.id}}">❌ REJECT</a><br>
<a class="btn" style="background:#000;" href="/admin/print_order/{{o.id}}" target="_blank">🖨️ PRINT OUT</a>
<a class="btn" style="background:#f97316;" href="/admin/send_other/{{o.id}}">➡️ SEND TO OTHER SIDE</a>
</div>
{% endfor %}
</body></html>
"""

@app.route('/')
def home(): return render_template_string(HOME_HTML)

@app.route('/checkout', methods=['POST'])
def checkout():
    ptype=request.form.get('ptype'); side=request.form.get('side')
    pages=int(request.form.get('pages',1)); copies=int(request.form.get('copies',1)); page_range=request.form.get('page_range','All') or 'All'
    f=request.files.get('file'); filename="no_file"
    if f:
        filename=f"{order_counter[0]}_{f.filename}"; f.save(os.path.join(UPLOAD_FOLDER, filename))
    bill_pages = count_pages_from_range(page_range, pages)
    rate=2 if ptype=="Black & White" else 5; total=bill_pages*copies*rate
    oid=order_counter[0]; order_counter[0]+=1
    orders.append({'id':oid,'name':'-','phone':'-','ptype':ptype,'side':side,'pages':pages,'copies':copies,'page_range':page_range,'bill_pages':bill_pages,'filename':filename,'total':total,'payment':'Pending','status':'⏳ Waiting for Payment','location':'Main Shop'})
    return render_template_string(PAYMENT_HTML, oid=oid, ptype=ptype, page_range=page_range, bill_pages=bill_pages, copies=copies, total=total)

@app.route('/upi_paid', methods=['POST'])
def upi_paid():
    oid=request.form.get('order_id')
    for o in orders:
        if str(o['id'])==str(oid):
            o['payment']='Online - Paid'; o['status']='✅ Online Paid - Auto Printing'
            return render_template_string(AUTO_PRINT_HTML, oid=o['id'], page_range=o['page_range'], ptype=o['ptype'], side=o['side'], pages=o['pages'], bill_pages=o['bill_pages'], copies=o['copies'], filename=o['filename'])
    return redirect('/')

@app.route('/pay_cash', methods=['POST'])
def pay_cash():
    oid=request.form.get('order_id')
    for o in orders:
        if str(o['id'])==str(oid):
            o['payment']='CASH - Counter'; o['status']='💵 Cash - Auto Printing'
            return render_template_string(AUTO_PRINT_HTML, oid=o['id'], page_range=o['page_range'], ptype=o['ptype'], side=o['side'], pages=o['pages'], bill_pages=o['bill_pages'], copies=o['copies'], filename=o['filename'])
    return redirect('/')

@app.route('/uploads/<filename>')
def uploaded(filename): return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/admin', methods=['GET','POST'])
def admin():
    if request.method=='POST':
        if request.form.get('user')=='admin' and request.form.get('pwd')=='arun123':
            session['admin']=True; return redirect('/admin')
        return "<h2 style='text-align:center;'>Wrong ID <a href='/admin'>Try Again</a></h2>"
    if not session.get('admin'):
        return """<div style="max-width:400px; margin:50px auto; font-family:Arial; text-align:center;"><h2>👑 Owner Login</h2>
        <form method="POST"><input name="user" placeholder="Login ID" style="width:100%; padding:12px; margin:5px;"><br>
        <input name="pwd" type="password" placeholder="Password" style="width:100%; padding:12px; margin:5px;"><br>
        <button style="width:100%; padding:12px; background:black; color:white;">Login</button></form><p>ID: admin | Password: arun123</p></div>"""
    return render_template_string(ADMIN_HTML, orders=reversed(orders))

@app.route('/logout')
def logout(): session.pop('admin',None); return redirect('/')

@app.route('/admin/accept/<oid>')
def accept(oid):
    for o in orders:
        if str(o['id'])==str(oid): o['status']='✅ ACCEPTED - Printing'
    return redirect('/admin')

@app.route('/admin/reject/<oid>')
def reject(oid):
    for o in orders:
        if str(o['id'])==str(oid): o['status']='❌ REJECTED - Cancelled'
    return redirect('/admin')

@app.route('/admin/send_other/<oid>')
def send_other(oid):
    for o in orders:
        if str(o['id'])==str(oid): o['status']='➡️ SENT TO OTHER SIDE'; o['location']='Other Side'
    return redirect('/admin')

@app.route('/admin/print_order/<oid>')
def print_order(oid):
    for o in orders:
        if str(o['id'])==str(oid):
            return f"""<html><head><script>window.onload=function(){{setTimeout(function(){{window.print();}},800);}}</script></head><body>
            <h1 style='text-align:center;'>🖨️ Print Order #{o['id']}</h1>
            <p style='text-align:center; background:#fef3c7; padding:15px; border-radius:10px; max-width:600px; margin:auto;'><b>⚠️ PRINT ONLY PAGE(S): {o['page_range']}</b><br>Do NOT print full file! Total Pages: {o['pages']} | Print: {o['bill_pages']} pages x {o['copies']} Copies<br>{o['ptype']} | {o['side']}</p>
            <p style='text-align:center;'><a href='/uploads/{o['filename']}' target='_blank'>Open File / Download</a></p>
            <div style='text-align:center;'><button onclick='window.print()' style='padding:15px 30px; background:black; color:white; font-size:18px;'>🖨️ PRINT NOW</button><br><br><a href='/admin'>Back to Admin</a></div></body></html>"""
    return "Not found"

if __name__=='__main__':
    port=int(os.environ.get('PORT',5000)); app.run(host='0.0.0.0', port=port)
