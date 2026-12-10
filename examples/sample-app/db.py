INVOICES = {1: {"owner": 10, "total": 500}, 2: {"owner": 20, "total": 900}}
def get_invoice(i): return INVOICES.get(i)
def delete_invoice(i): return INVOICES.pop(i, None)
