import os, io
from flask import Flask, request, redirect, render_template_string, session, send_from_directory, jsonify
import qrcode

app = Flask(__name__)
app.secret_key = 'arun123secret'
os.makedirs('uploads', exist_ok=True)
orders = []
c = [1]

MY_UPI_ID = "arunxerox@okaxis"
MY_SITE_URL = "https://arunxerox.onrender.com"

HOME = """<div style="max-width:500px;margin:20px auto;font-family:Arial;background:white;padding:20px;border-radius:12px;">
<h1 style="text-align:center;">Arun Xerox</h1>
<p style="text-align:center;">Print from phone - Collect from shop</p>
<form action="/checkout" method="POST" enctype="multipart/form-data">
<label>Print Type</label>
<select name="ptype" style="width:100%;padding:12px;margin:5px;"><option>Black & White</option><option>Colour</option></select>
<label>Side</label>
<select name="side" style="width:100%;padding:12px;margin:5px;"><option>Single Side</option><option>Double Side</option></select>
<label>Pages</label>
<input type="number" name="pages" value="1" style="width:100%;padding:12px;margin:5px;">
<label>Copies</label>
<input type="number" name="copies" value="1" style="width:100%;padding:12px;margin:5px;">
<label>Select File / Photo</label>
<input type="file" name="file" required style="width:100%;padding:10px;margin:5px;">
<button style="width:100%;padding:15px;background:black;color:white;font-size:18px;border:none;border-radius:8px;">Send to Shop</button>
</form>
<p style="text-align:center;"><a href="/admin">Owner Login</a> | <a href="/qr">Get Shop QR</a></p>
</div>"""

SUCCESS = """<div style="max-width:500px;margin:20px auto;font-family:Arial;background:white;padding:20px;border-radius:12px;text-align:center;">
<h2>✅ Order Sent!</h2><p>Order #{{oid}}</p><p>{{ptype}} | {{pages}} Pages x {{copies}} Copies</p>
<p>Shop owner will accept your order.<br>Please collect from shop.</p>
<a href="/">Send Another Order</a></div>"""

ADMIN = """<h1 style="text-align:center;font-family:Arial;">Admin 🔔 <span id="newcount" style="background:red;color:white;padding:5px 10px;border-radius:20px;font-size:16px;">0 NEW</span></h1>
<div id="notif" style="display:none;max-width:700px;margin:auto;background:#ff0000;color:white;padding:15px;border-radius:10px;text-align:center;font-weight:bold;font-size:20px;">🔔 NEW ORDER RECEIVED! CHECK NOW!</div>
<p style="text-align:center;"><a href="/">Home</a> | <a href="/qr">QR</a> | <a href="/logout">Logout</a> | <button onclick="location.reload()">Refresh</button></p>
<script>let lastCount=0;function checkNew(){fetch('/admin/new_count').then(r=>r.json()).then(d=>{document.getElementById('newcount').innerText=d.count+' NEW';if(d.count>0){document.getElementById('notif').style.display='block';if(d.count>lastCount){alert('NEW ORDER! Order #'+d.latest_id);let a=new Audio('https://actions.google.com/sounds/v1/alarms/beep_short.ogg');a.play().catch(e=>{});}lastCount=d.count;}else{document.getElementById('notif').style.display='none';lastCount=d.count;}});}setInterval(checkNew,5000);checkNew();</script>
{% for o in orders %}
<div style="max-width:700px;margin:10px auto;background:white;padding:15px;border-radius:10px;font-family:Arial;">
<b>Order #{{o['id']}} - {{o['status']}}</b><br>{{o['ptype']}} | {{o['side']}} | {{o['pages']}} Pages x {{o['copies']}} Copies<br><br>
<a href="/print/{{o['file']}}" target="_blank" style="background:blue;color:white;padding:12px 20px;text-decoration:none;border-radius:8px;font-size:18px;">🖨️ PRINTOUT</a><br><br>
{% if o['status']=='Pending' %}
<a href="/admin/accept/{{o['id']}}" style="background:green;color:white;padding:10px 15px;text-decoration:none;border-radius:8px;">✅ ACCEPT</a>
<a href="/admin/reject/{{o['id']}}" style="background:red;color:white;padding:10px 15px;text-decoration:none;border-radius:8px;">❌ REJECT</a>
{% endif %}
<a href="/admin/delete/{{o['id']}}" onclick="return confirm('Remove this order?')" style="background:#333;color:white;padding:10px 15px;text-decoration:none;border-radius:8px;">🗑️ REMOVE</a>
</div>
{% endfor %}
"""

@app.route("/")
def home():
    return HOME

@app.route("/checkout", methods=["POST"])
def checkout():
    f = request.files.get('file')
    fname = ""
    if f and f.filename:
        fname = f"{c[0]}_{f.filename}"
        f.save(os.path.join('uploads', fname))
    oid = c[0]; c[0]+=1
    orders.insert(0, {'id': oid,'ptype': request.form.get('ptype','Black & White'),'side': request.form.get('side','Single Side'),'pages': request.form.get('pages','1'),'copies': request.form.get('copies','1'),'file': fname,'status': 'Pending'})
    return render_template_string(SUCCESS, oid=oid, ptype=request.form.get('ptype'), pages=request.form.get('pages'), copies=request.form.get('copies'))

@app.route("/uploads/<name>")
def up(name):
    return send_from_directory('uploads', name)

@app.route("/print/<name>")
def print_file(name):
    lower = name.lower()
    if lower.endswith('.pdf'):
        viewer = f'<embed src="/uploads/{name}" type="application/pdf" width="100%" height="800px">'
    else:
        viewer = f'<img src="/uploads/{name}" style="max-width:100%;">'
    return f"""<div style="text-align:center;font-family:Arial;"><h2>🖨️ Printout - {name}</h2><button onclick="window.print()" style="padding:15px 30px;background:black;color:white;font-size:20px;border:none;border-radius:8px;">🖨️ CLICK TO PRINT</button><br><br>{viewer}<script>window.onload=function(){{setTimeout(function(){{window.print()}},500);}}</script></div>"""

@app.route("/qr")
def qr():
    img = qrcode.make(MY_SITE_URL)
    buf = io.BytesIO(); img.save(buf, format='PNG'); buf.seek(0)
    from flask import send_file
    return send_file(buf, mimetype='image/png')

@app.route("/admin")
def admin():
    if not session.get('admin'):
        return """<div style="max-width:400px;margin:50px auto;font-family:Arial;text-align:center;"><h2>Owner Login</h2><form method="POST" action="/admin/login"><input type="password" name="pwd" placeholder="Password" style="padding:12px;width:100%;"><br><br><button style="padding:12px;width:100%;background:black;color:white;">Login</button></form></div>"""
    return render_template_string(ADMIN, orders=orders)

@app.route("/admin/login", methods=["POST"])
def admin_login():
    if request.form.get('pwd') == '1234':
        session['admin']=True
    return redirect('/admin')

@app.route("/logout")
def logout():
    session.clear(); return redirect('/admin')

@app.route("/admin/new_count")
def new_count():
    cnt = len([o for o in orders if o['status']=='Pending'])
    latest = orders[0]['id'] if orders else 0
    return jsonify({'count': cnt, 'latest_id': latest})

@app.route("/admin/accept/<int:oid>")
def accept(oid):
    for o in orders:
        if o['id']==oid: o['status']='Accepted'
    return redirect('/admin')

@app.route("/admin/reject/<int:oid>")
def reject(oid):
    for o in orders:
        if o['id']==oid: o['status']='Rejected'
    return redirect('/admin')

@app.route("/admin/delete/<int:oid>")
def delete_order(oid):
    global orders
    orders = [o for o in orders if o['id']!=oid]
    return redirect('/admin')

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)))
