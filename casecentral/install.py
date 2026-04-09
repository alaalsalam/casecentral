import frappe


def after_install():
    if frappe.db.exists("Item Group", "Books"):
        return

    root_item_group = get_root_item_group()
    if not root_item_group:
        frappe.throw("Could not determine root Item Group for CaseCentral installation")

    item_group = frappe.new_doc("Item Group")
    item_group.item_group_name = "Books"
    item_group.parent_item_group = root_item_group
    item_group.insert()
    frappe.db.commit()


def get_root_item_group():
    if frappe.db.exists("Item Group", "All Item Groups"):
        return "All Item Groups"

    root_item_group = frappe.db.get_value(
        "Item Group",
        {"parent_item_group": ["in", ["", None]], "is_group": 1},
        "name",
    )
    if root_item_group:
        return root_item_group

    roots = frappe.get_all("Item Group", fields=["name"], order_by="lft asc", limit=1)
    return roots[0].name if roots else None
