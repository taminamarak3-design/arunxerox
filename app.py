@app.route('/admin/print_order/<oid>')
def print_order(oid):
    for o in orders:
        if str(o['id'])==str(oid):
            fname = o['filename'].lower()
            # If PDF -> show PDF, If Image -> show Image
            if fname.endswith('.pdf'):
                file_view = f'<embed src="/uploads/{o["filename"]}" type="application/pdf" style="width:100%; height:90vh;">'
            else:
                file_view = f'<img src="/uploads/{o["filename"]}" style="width:100%; max-height:90vh; object-fit:contain;">'
            return f"""<html><head><title>Print Order {o['id']}</title>
            <style>
            body{{font-family:Arial; margin:0;}}
            .info{{text-align:center; background:#fef3c7; padding:12px;}}
            .btns{{text-align:center; padding:10px;}}
            @media print {{
                .info, .btns, .no-print {{ display:none !important; }}
                body {{ margin:0; }}
            }}
            </style>
            <script>window.onload=function(){{setTimeout(function(){{window.print();}},1000);}}</script>
            </head><body>
            <div class="info">
            <h2 style="margin:5px;">🖨️ Print Order #{o['id']} - PRINT ONLY: {o['page_range']}</h2>
            <p style="margin:5px;">Total Pages: {o['pages']} | Print: {o['bill_pages']} pages x {o['copies']} Copies | {o['ptype']} | {o['side']} | {o['payment']} | Rs.{o['total']}</p>
            <p style="margin:5px; color:red; font-weight:bold;">⚠️ In Print Dialog, set Pages: {o['page_range']} - Do NOT print full file if customer asked only few pages!</p>
            </div>
            <div class="btns">
            <button onclick="window.print()" style="padding:12px 25px; background:black; color:white; font-size:16px; border-radius:8px;">🖨️ PRINT NOW - Customer File</button>
            <a href="/admin" style="margin-left:10px;">Back to Admin</a>
            </div>
            {file_view}
            </body></html>"""
    return "Not found"
