import frappe


DESK_ROLES = [
	"الشريك الإداري",
	"الشريك المهني",
	"مدير المكتب",
	"المحامي",
	"المحامي المتدرب",
	"السكرتير القضائي",
	"سكرتير الاستقبال",
	"مسؤول الفوترة",
	"المحاسب",
	"مدير الجودة",
	"المسؤول التقني",
	"Full Firm Access",
	"Team Scoped Access",
	"Matter Scoped Access",
	"Finance Scoped Access",
]

PORTAL_ROLES = [
	"العميل Portal User",
	"Portal Limited Access",
]


def execute():
	for role_name in DESK_ROLES:
		ensure_role(role_name, desk_access=1)

	for role_name in PORTAL_ROLES:
		ensure_role(role_name, desk_access=0)


def ensure_role(role_name, desk_access):
	if frappe.db.exists("Role", role_name):
		if frappe.db.get_value("Role", role_name, "desk_access") != desk_access:
			frappe.db.set_value("Role", role_name, "desk_access", desk_access, update_modified=False)
		return

	role_doc = frappe.get_doc(
		{
			"doctype": "Role",
			"role_name": role_name,
			"desk_access": desk_access,
		}
	)
	role_doc.insert(ignore_permissions=True)
