import frappe

@frappe.whitelist()
def get_legal_services_to_invoice(matter, company):
    items_to_invoice = []
    if matter:
        # Build a list of billable legal services
        items_to_invoice += get_uninvoced_legal_services(matter, company)
        
        return items_to_invoice

def get_uninvoced_legal_services(matter, company):
    matter = frappe.get_doc('Matter', matter)
    services_to_invoice = []
    lse_list = frappe.db.sql("""
        SELECT
            lse.name,
            lse.legal_service,
            lse.qty,
            lse.rate,
            lse.description,
            lse.billing_model,
            ls.item as item,
            ls.item_code as item_code
        FROM `tabLegal Service Entry` lse
        LEFT JOIN `tabLegal Service` ls ON ls.name = lse.legal_service
        WHERE lse.matter=%s and lse.invoiced = 0 and ifnull(lse.billable, 1) = 1
    """,(matter.name), as_dict=True)

    for lse in lse_list:
        rate = lse.rate
        for lsr in matter.legal_service_rates:
            if not rate and lse.legal_service == lsr.legal_service:
                rate = lsr.rate

        services_to_invoice.append({
            'reference_type': 'Legal Service Entry',
            'reference_name': lse.name,
            'service': lse.legal_service,
            'item': lse.item or lse.item_code or lse.legal_service,
            'qty': lse.qty,
            'rate': rate,
            'description': lse.description,
            'billing_model': lse.billing_model
        })
    
    return services_to_invoice
