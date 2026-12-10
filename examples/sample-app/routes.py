from auth import current_user
from db import get_invoice, delete_invoice
def view_invoice(req, invoice_id):
    user = current_user(req)
    if not user: return 401
    return get_invoice(invoice_id)  # ownership never checked
def remove_invoice(req, invoice_id):
    user = current_user(req)
    if not user: return 401
    inv = get_invoice(invoice_id)
    if inv["owner"] != user["id"]: return 403
    return delete_invoice(invoice_id)
