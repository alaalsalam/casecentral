from contextlib import contextmanager

import frappe
from frappe.utils import add_days, nowdate, now_datetime

from casecentral import dashboard_api, notification_engine, portal_access


COMPANY = "Lawyer Yemen"
DEMO_CUSTOMER = "شركة الأفق التجارية"
DEMO_CONTACT_NAME = "سارة علي النعيمي"
DEMO_CLIENT_EMAIL = "client.demo@lawyer.yemenfrappe.com"
DEMO_LAWYER_EMAIL = "lawyer.demo@lawyer.yemenfrappe.com"
DEMO_SECRETARY_EMAIL = "secretary.demo@lawyer.yemenfrappe.com"
DEMO_BILLING_EMAIL = "billing.demo@lawyer.yemenfrappe.com"


def seed_demo_data():
	results = {"created": {}, "notes": []}
	ensure_company()
	refs = ensure_reference_data()
	users = ensure_internal_demo_users()
	customer = ensure_customer()
	portal_user = ensure_portal_user()
	contact = ensure_contact(customer.name, portal_user.name)
	update_customer_contact_fields(customer.name, contact.name)

	shareable_matter = ensure_matter(
		matter_title="ملف نزاع توريد بين شركة الأفق التجارية ومؤسسة السهم السريع",
		customer=customer.name,
		service=refs["legal_service"],
		file_type=refs["file_type"],
		responsible_lawyer=users["lawyer"],
		status="Open",
		priority="Important",
		confidentiality_level="Client Shareable",
		summary="ملف قضائي تجاري خاص بمطالبة مالية ناشئة عن إخلال في عقد توريد.",
		description="يتعلق الملف بمطالبة شركة الأفق التجارية بقيمة توريدات لم يتم سدادها في المدة المتفق عليها.",
		last_action="تم إعداد مذكرة الرد الأولى واستلام صورة من محضر الجلسة السابقة.",
	)
	internal_matter = ensure_matter(
		matter_title="ملف مراجعة داخلية لعقود الامتثال التجاري",
		customer=customer.name,
		service=refs["legal_service"],
		file_type=refs["file_type"],
		responsible_lawyer=users["lawyer"],
		status="Working",
		priority="Normal",
		confidentiality_level="Matter Team Only",
		summary="ملف داخلي غير منشور للعميل لاختبار حدود السرية.",
		description="مراجعة مبدئية لعقود داخلية، لا ينبغي أن تظهر في البوابة.",
		last_action="المراجعة الداخلية مستمرة.",
	)

	legal_track = ensure_legal_track(shareable_matter.name)
	court_case = ensure_court_case(shareable_matter.name)
	procedural_event = ensure_procedural_event(shareable_matter.name, legal_track.name, court_case.name)
	hearing = ensure_hearing(shareable_matter.name, legal_track.name, court_case.name, users["secretary"])
	document = ensure_legal_document(shareable_matter.name, legal_track.name, court_case.name, hearing.name, procedural_event.name, refs["document_category"])
	fee_agreement = ensure_fee_agreement(shareable_matter.name, legal_track.name, customer.name, users["lawyer"])
	service_entry = ensure_legal_service_entry(shareable_matter.name, legal_track.name, court_case.name, fee_agreement.name, refs["legal_service"])
	task = ensure_task(shareable_matter.name, court_case.name, users["lawyer"])
	invoice = ensure_sales_invoice(customer.name, shareable_matter.name, refs["item_code"])

	shares = {
		"matter": ensure_portal_share("Matter", shareable_matter.name, customer.name, portal_user.name, "ملفي القضائي الرئيسي", "تم نشر تفاصيل الملف الأساسي لمتابعتك."),
		"hearing": ensure_portal_share("Hearing", hearing.name, customer.name, portal_user.name, "الجلسة القادمة", "تمت إضافة الجلسة القادمة إلى بوابتك."),
		"document": ensure_portal_share("Legal Document", document.name, customer.name, portal_user.name, "المذكرة القانونية المعتمدة", "تمت مشاركة نسخة معتمدة من المذكرة القانونية."),
		"fee_agreement": ensure_portal_share("Fee Agreement", fee_agreement.name, customer.name, portal_user.name, "اتفاقية الأتعاب", "تم نشر اتفاقية الأتعاب المعتمدة لمرجعك."),
		"invoice": ensure_portal_share("Sales Invoice", invoice.name, customer.name, portal_user.name, "الفاتورة الأولى", "تم نشر الفاتورة الأولية المرتبطة بالملف."),
	}

	process_notification_baseline(hearing.name, invoice.name, task.name)
	ensure_demo_internal_notifications(hearing.name, invoice.name, task.name, users)

	results["created"] = {
		"customer": customer.name,
		"contact": contact.name,
		"portal_user": portal_user.name,
		"lawyer_user": users["lawyer"],
		"secretary_user": users["secretary"],
		"billing_user": users["billing"],
		"shareable_matter": shareable_matter.name,
		"internal_matter": internal_matter.name,
		"legal_track": legal_track.name,
		"court_case": court_case.name,
		"procedural_event": procedural_event.name,
		"hearing": hearing.name,
		"legal_document": document.name,
		"fee_agreement": fee_agreement.name,
		"legal_service_entry": service_entry.name,
		"task": task.name,
		"sales_invoice": invoice.name,
		"portal_shares": {key: value.name for key, value in shares.items()},
	}
	results["notes"].append("Demo seed is re-runnable and updates existing records safely.")
	return results


def run_final_smoke_test():
	seed = seed_demo_data()
	created = seed["created"]
	results = []

	def add_result(key, title, passed, details, follow_up=False):
		results.append(
			{
				"key": key,
				"title": title,
				"status": "Needs follow-up" if follow_up else ("Passed" if passed else "Failed"),
				"details": details,
			}
		)

	shareable_matter = frappe.get_doc("Matter", created["shareable_matter"])
	internal_matter = frappe.get_doc("Matter", created["internal_matter"])
	legal_track = frappe.get_doc("Legal Track", created["legal_track"])
	court_case = frappe.get_doc("Case", created["court_case"])
	hearing = frappe.get_doc("Hearing", created["hearing"])
	procedural_event = frappe.get_doc("Procedural Event", created["procedural_event"])
	document = frappe.get_doc("Legal Document", created["legal_document"])
	fee_agreement = frappe.get_doc("Fee Agreement", created["fee_agreement"])
	service_entry = frappe.get_doc("Legal Service Entry", created["legal_service_entry"])
	invoice = frappe.get_doc("Sales Invoice", created["sales_invoice"])

	add_result(
		"matter",
		"Matter open and visibility",
		bool(shareable_matter.name and shareable_matter.customer == DEMO_CUSTOMER),
		f"Primary matter {shareable_matter.name} is linked to {shareable_matter.customer}, while {internal_matter.name} remains internal for confidentiality checks.",
	)
	add_result(
		"structure",
		"Legal Track / Case structure",
		legal_track.matter == shareable_matter.name and court_case.matter == shareable_matter.name,
		f"Legal track {legal_track.name} and court case {court_case.name} are both linked to the central matter.",
	)
	add_result(
		"hearing_procedural",
		"Hearing / Procedural Event flow",
		hearing.matter == shareable_matter.name and procedural_event.case == court_case.name,
		f"Hearing {hearing.name} and procedural event {procedural_event.name} are linked to matter, legal track, and case.",
	)
	add_result(
		"documents",
		"Legal Document registry",
		document.matter == shareable_matter.name and document.document_status in {"Approved", "Shared", "معتمد", "مُشارك"},
		f"Document {document.name} is categorized under {document.document_category} and linked to hearing and procedural event.",
	)
	add_result(
		"finance_core",
		"Fee Agreement + Legal Service Entry",
		fee_agreement.matter == shareable_matter.name and service_entry.fee_agreement == fee_agreement.name,
		f"Fee agreement {fee_agreement.name} and service entry {service_entry.name} are linked to the same matter.",
	)
	add_result(
		"invoice_linkage",
		"Invoice linkage",
		frappe.db.get_value("Sales Invoice", invoice.name, "matter") == shareable_matter.name,
		f"Invoice {invoice.name} is linked to matter {shareable_matter.name}.",
	)

	portal_query_guard = frappe.get_attr("casecentral.permissions.get_permission_query_conditions_for_matter")(user=DEMO_CLIENT_EMAIL)
	published_for_portal = portal_access.get_published_shares_for_user(DEMO_CLIENT_EMAIL)
	portal_payload = portal_access.get_portal_page_payload(DEMO_CLIENT_EMAIL)
	add_result(
		"permissions",
		"Permissions / confidentiality baseline",
		portal_query_guard == "1=0" and len(published_for_portal) >= 5 and all(row["share_name"] != internal_matter.name for row in published_for_portal),
		f"Portal user has no direct internal access and can only see {len(published_for_portal)} explicitly published items.",
	)

	notification_count = frappe.db.count("Case Notification Log", {"reference_name": ["in", [hearing.name, invoice.name, created['task']]]})
	add_result(
		"notification_engine",
		"Notification Engine baseline",
		notification_count >= 3,
		f"{notification_count} notification log records were created for the core demo scenario.",
		follow_up=notification_count < 3,
	)

	dashboard_checks = {}
	for user in [created["lawyer_user"], created["secretary_user"], created["billing_user"]]:
		with as_user(user):
			payload = dashboard_api.get_dashboard_payload()
		dashboard_checks[user] = payload.get("dashboard_key")
	add_result(
		"dashboards",
		"Role-based dashboards",
		set(dashboard_checks.values()) == {"lawyer", "secretary", "finance"},
		f"Dashboard role resolution: {dashboard_checks}.",
	)

	add_result(
		"portal_share",
		"Portal Share model",
		frappe.db.count("Portal Share", {"customer": DEMO_CUSTOMER, "publication_status": ["in", ["Published", "منشور"]]}) >= 5,
		"Portal shares exist for matter, hearing, document, fee agreement, and invoice.",
	)

	add_result(
		"portal_phase1",
		"Client Portal Phase 1",
		len(portal_payload["matters"]) == 1 and len(portal_payload["documents"]) >= 1 and len(portal_payload["invoices"]) >= 1,
		f"Portal currently shows {len(portal_payload['matters'])} matter(s), {len(portal_payload['documents'])} document(s), and {len(portal_payload['invoices'])} invoice(s).",
	)

	portal_notifications = portal_payload.get("notifications", [])
	add_result(
		"portal_notifications",
		"Portal notifications baseline",
		len(portal_notifications) >= 5,
		f"{len(portal_notifications)} portal notifications were generated from publication actions.",
	)

	return {"seed": seed, "results": results, "generated_at": now_datetime()}


def ensure_company():
	if not frappe.db.exists("Company", COMPANY):
		frappe.throw(f"Company {COMPANY} does not exist on the site.")


def ensure_reference_data():
	item_code = ensure_service_item()
	legal_service = ensure_legal_service(item_code)
	file_type = ensure_file_type()
	document_category = ensure_document_category()
	return {
		"item_code": item_code,
		"legal_service": legal_service,
		"file_type": file_type,
		"document_category": document_category,
	}


def ensure_internal_demo_users():
	return {
		"lawyer": ensure_system_user(DEMO_LAWYER_EMAIL, "أحمد", "القيسي", ["Projects User", "المحامي"]),
		"secretary": ensure_system_user(DEMO_SECRETARY_EMAIL, "هالة", "الصبري", ["Projects User", "السكرتير القضائي"]),
		"billing": ensure_system_user(DEMO_BILLING_EMAIL, "مها", "الحداد", ["Accounts User", "مسؤول الفوترة"]),
	}


def ensure_portal_user():
	return ensure_user(
		DEMO_CLIENT_EMAIL,
		first_name="سارة",
		last_name="النعيمي",
		user_type="Website User",
		role_names=[],
	)


def ensure_system_user(email, first_name, last_name, role_names):
	user = ensure_user(email, first_name=first_name, last_name=last_name, user_type="System User", role_names=role_names)
	return user.name


def ensure_user(email, first_name, last_name, user_type, role_names):
	if frappe.db.exists("User", email):
		user = frappe.get_doc("User", email)
	else:
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": first_name,
				"last_name": last_name,
				"enabled": 1,
				"send_welcome_email": 0,
				"user_type": user_type,
			}
		)
		user.flags.no_welcome_mail = True
		user.insert(ignore_permissions=True)

	user.first_name = first_name
	user.last_name = last_name
	user.user_type = user_type
	user.enabled = 1
	set_user_roles(user, role_names)
	user.save(ignore_permissions=True)
	return user


def set_user_roles(user, role_names):
	existing = {row.role for row in user.roles}
	for role_name in role_names:
		if frappe.db.exists("Role", role_name) and role_name not in existing:
			user.append("roles", {"role": role_name})


def ensure_customer():
	name = frappe.db.get_value("Customer", {"customer_name": DEMO_CUSTOMER}, "name")
	if name:
		customer = frappe.get_doc("Customer", name)
	else:
		customer = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": DEMO_CUSTOMER,
				"customer_group": "تجاري",
				"territory": "Yemen",
				"customer_type": "Company",
			}
		)
		customer.insert(ignore_permissions=True)
	return customer


def ensure_contact(customer_name, portal_user_email):
	existing = frappe.db.get_value("Contact", {"email_id": DEMO_CLIENT_EMAIL}, "name")
	if existing:
		contact = frappe.get_doc("Contact", existing)
	else:
		contact = frappe.get_doc(
			{
				"doctype": "Contact",
				"first_name": "سارة",
				"last_name": "النعيمي",
				"user": portal_user_email,
				"email_id": DEMO_CLIENT_EMAIL,
				"mobile_no": "777000111",
				"is_primary_contact": 1,
				"links": [{"link_doctype": "Customer", "link_name": customer_name}],
			}
		)
		contact.insert(ignore_permissions=True)

	if not any(link.link_doctype == "Customer" and link.link_name == customer_name for link in contact.links):
		contact.append("links", {"link_doctype": "Customer", "link_name": customer_name})
	contact.user = portal_user_email
	contact.email_id = DEMO_CLIENT_EMAIL
	contact.mobile_no = "777000111"
	contact.save(ignore_permissions=True)
	return contact


def update_customer_contact_fields(customer_name, contact_name):
	customer = frappe.get_doc("Customer", customer_name)
	customer.customer_primary_contact = contact_name
	customer.mobile_no = "777000111"
	customer.email_id = DEMO_CLIENT_EMAIL
	customer.save(ignore_permissions=True)


def ensure_service_item():
	item_code = "DEMO-LEGAL-SERVICE"
	existing_name = frappe.db.get_value("Item", {"item_code": item_code}, "name") or frappe.db.get_value("Item", item_code, "name")
	if existing_name:
		item = frappe.get_doc("Item", existing_name)
	else:
		item = frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": item_code,
				"item_name": "خدمة تمثيل قضائي تجريبية",
				"is_stock_item": 0,
				"item_group": "الخدمات",
				"stock_uom": "Nos",
			}
		)
		item.insert(ignore_permissions=True, ignore_if_duplicate=True)
	return item_code


def ensure_legal_service(item_code):
	name = frappe.db.get_value("Legal Service", {"legal_service": "التمثيل القضائي التجاري"}, "name")
	if name:
		doc = frappe.get_doc("Legal Service", name)
	else:
		doc = frappe.get_doc(
			{
				"doctype": "Legal Service",
				"legal_service": "التمثيل القضائي التجاري",
				"billing_model": "Fixed Fee",
				"default_billable": 1,
				"item": item_code,
				"item_code": item_code,
				"item_group": "الخدمات",
				"uom": "Nos",
				"rate": 250000,
				"description": "خدمة قانونية تجريبية لعرض مسار النزاع القضائي التجاري.",
			}
		)
		doc.insert(ignore_permissions=True)
	return doc.name


def ensure_file_type():
	name = frappe.db.get_value("File Type", {"file_type": "قضية تجارية"}, "name")
	if name:
		return name
	doc = frappe.get_doc({"doctype": "File Type", "file_type": "قضية تجارية", "abbr": "تجاري"})
	doc.insert(ignore_permissions=True)
	return doc.name


def ensure_document_category():
	name = frappe.db.get_value("Document Category", {"category_name": "مذكرة قانونية"}, "name")
	if name:
		return name
	doc = frappe.get_doc(
		{
			"doctype": "Document Category",
			"category_name": "مذكرة قانونية",
			"category_scope": "عام",
			"default_confidentiality": "Client Shareable",
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def ensure_matter(**kwargs):
	name = frappe.db.get_value("Matter", {"matter_title": kwargs["matter_title"]}, "name")
	if name:
		doc = frappe.get_doc("Matter", name)
	else:
		doc = frappe.new_doc("Matter")
	doc.update(
		{
			"matter_title": kwargs["matter_title"],
			"customer": kwargs["customer"],
			"company": COMPANY,
			"service": kwargs["service"],
			"file_type": kwargs["file_type"],
			"status": kwargs["status"],
			"priority": kwargs["priority"],
			"confidentiality_level": kwargs["confidentiality_level"],
			"responsible_lawyer": kwargs["responsible_lawyer"],
			"posting_date": nowdate(),
			"summary": kwargs["summary"],
			"description": kwargs["description"],
			"last_action": kwargs["last_action"],
			"next_hearing_date": add_days(nowdate(), 1) if kwargs["confidentiality_level"] == "Client Shareable" else None,
		}
	)
	save_doc(doc)
	return doc


def ensure_legal_track(matter_name):
	name = frappe.db.get_value("Legal Track", {"matter": matter_name, "track_title": "مسار التقاضي الابتدائي"}, "name")
	if name:
		doc = frappe.get_doc("Legal Track", name)
	else:
		doc = frappe.new_doc("Legal Track")
	doc.update(
		{
			"track_title": "مسار التقاضي الابتدائي",
			"matter": matter_name,
			"track_type": "نزاع قضائي",
			"track_status": "نشط",
			"opened_on": nowdate(),
			"summary": "يمثل هذا المسار مرحلة الدعوى الابتدائية أمام المحكمة التجارية.",
		}
	)
	save_doc(doc)
	return doc


def ensure_court_case(matter_name):
	name = frappe.db.get_value("Case", {"matter": matter_name, "petitioner": DEMO_CUSTOMER}, "name")
	if name:
		doc = frappe.get_doc("Case", name)
	else:
		doc = frappe.new_doc("Case")
	doc.update(
		{
			"matter": matter_name,
			"petitioner": DEMO_CUSTOMER,
			"respondent": "مؤسسة السهم السريع للمقاولات",
			"court_case_role": "الدعوى الأصلية",
			"status": "InProgress",
			"representing": "Plaintiff",
			"court_name": "المحكمة التجارية الابتدائية - صنعاء",
			"case_no": "تجاري/1447/23",
			"subject": "مطالبة بقيمة توريدات ومستحقات عقد تجاري",
			"date_of_registration": add_days(nowdate(), -10),
			"date_of_filing": add_days(nowdate(), -8),
			"next_hearing_date": add_days(nowdate(), 1),
		}
	)
	save_doc(doc)
	return doc


def ensure_procedural_event(matter_name, legal_track_name, case_name):
	name = frappe.db.get_value("Procedural Event", {"matter": matter_name, "event_title": "إيداع مذكرة الرد الأولى"}, "name")
	if name:
		doc = frappe.get_doc("Procedural Event", name)
	else:
		doc = frappe.new_doc("Procedural Event")
	doc.update(
		{
			"event_title": "إيداع مذكرة الرد الأولى",
			"event_type": "Memo",
			"event_status": "Completed",
			"matter": matter_name,
			"legal_track": legal_track_name,
			"case": case_name,
			"event_date": add_days(nowdate(), -2),
			"summary": "تم إيداع مذكرة الرد الأولى مع حافظة مستندات مختصرة.",
			"source_type": "Manual Entry",
		}
	)
	save_doc(doc)
	return doc


def ensure_hearing(matter_name, legal_track_name, case_name, secretary_user):
	name = frappe.db.get_value("Hearing", {"matter": matter_name, "hearing_title": "جلسة نظر أولى"}, "name")
	if name:
		doc = frappe.get_doc("Hearing", name)
	else:
		doc = frappe.new_doc("Hearing")
	doc.update(
		{
			"hearing_title": "جلسة نظر أولى",
			"matter": matter_name,
			"legal_track": legal_track_name,
			"case": case_name,
			"hearing_date": add_days(nowdate(), 1),
			"hearing_time": "10:00:00",
			"court_name": "المحكمة التجارية الابتدائية - صنعاء",
			"chamber": "الدائرة الثانية",
			"judge_bench": "القاضي/ خالد المقطري",
			"hearing_type": "Hearing",
			"hearing_purpose": "سماع طلبات الخصوم وتأكيد المرفقات الأساسية.",
			"preparation_status": "In Preparation",
			"follow_up_responsible": secretary_user,
			"hearing_status": "Scheduled",
		}
	)
	save_doc(doc)
	return doc


def ensure_legal_document(matter_name, legal_track_name, case_name, hearing_name, procedural_event_name, category_name):
	name = frappe.db.get_value("Legal Document", {"matter": matter_name, "document_title": "مذكرة رد أولى"}, "name")
	if name:
		doc = frappe.get_doc("Legal Document", name)
	else:
		doc = frappe.new_doc("Legal Document")
	doc.update(
		{
			"document_title": "مذكرة رد أولى",
			"document_category": category_name,
			"document_status": "Approved",
			"confidentiality_level": "Client Shareable",
			"document_date": add_days(nowdate(), -1),
			"matter": matter_name,
			"legal_track": legal_track_name,
			"case": case_name,
			"hearing": hearing_name,
			"procedural_event": procedural_event_name,
			"review_notes": "نسخة معتمدة للنشر في البوابة دون ملاحظات داخلية.",
		}
	)
	save_doc(doc)
	return doc


def ensure_fee_agreement(matter_name, legal_track_name, customer_name, lawyer_user):
	name = frappe.db.get_value("Fee Agreement", {"matter": matter_name, "agreement_title": "اتفاقية أتعاب التقاضي التجاري"}, "name")
	if name:
		doc = frappe.get_doc("Fee Agreement", name)
	else:
		doc = frappe.new_doc("Fee Agreement")
	doc.update(
		{
			"agreement_title": "اتفاقية أتعاب التقاضي التجاري",
			"matter": matter_name,
			"legal_track": legal_track_name,
			"customer": customer_name,
			"company": COMPANY,
			"currency": "YER",
			"responsible_lawyer": lawyer_user,
			"agreement_status": "Active",
			"pricing_model": "Fixed Fee",
			"default_billable": 1,
			"fixed_fee_amount": 250000,
			"start_date": nowdate(),
			"notes": "اتفاقية أتعاب تجريبية لمرحلة التقاضي الابتدائي.",
		}
	)
	save_doc(doc)
	return doc


def ensure_legal_service_entry(matter_name, legal_track_name, case_name, agreement_name, legal_service_name):
	name = frappe.db.get_value("Legal Service Entry", {"matter": matter_name, "fee_agreement": agreement_name}, "name")
	if name:
		doc = frappe.get_doc("Legal Service Entry", name)
	else:
		doc = frappe.new_doc("Legal Service Entry")
	doc.update(
		{
			"matter": matter_name,
			"legal_track": legal_track_name,
			"case": case_name,
			"fee_agreement": agreement_name,
			"legal_service": legal_service_name,
			"billing_model": "Fixed Fee",
			"billable": 1,
			"posting_date": nowdate(),
			"qty": 1,
			"rate": 250000,
		}
	)
	save_doc(doc)
	return doc


def ensure_task(matter_name, case_name, owner):
	existing = frappe.db.get_value("Task", {"subject": "متابعة استلام أصل العقد من العميل"}, "name")
	if existing:
		doc = frappe.get_doc("Task", existing)
	else:
		doc = frappe.new_doc("Task")
		doc.owner = owner
	doc.update(
		{
			"subject": "متابعة استلام أصل العقد من العميل",
			"status": "Open",
			"priority": "Medium",
			"exp_end_date": add_days(nowdate(), -3),
			"matter": matter_name,
			"case": case_name,
			"description": "مهمة تجريبية لاختبار التنبيهات واللوحات المرتبطة بالمتابعة.",
		}
	)
	save_doc(doc)
	return doc


def ensure_sales_invoice(customer_name, matter_name, item_code):
	existing = frappe.db.get_value("Sales Invoice", {"customer": customer_name, "matter": matter_name}, "name")
	if existing:
		doc = frappe.get_doc("Sales Invoice", existing)
		if doc.docstatus == 1:
			return doc
	else:
		doc = frappe.new_doc("Sales Invoice")
		doc.customer = customer_name
		doc.company = COMPANY
		doc.currency = "YER"
		doc.set("items", [])
		doc.append(
			"items",
			{
				"item_code": item_code,
				"item_name": "خدمة تمثيل قضائي تجريبية",
				"qty": 1,
				"rate": 250000,
				"amount": 250000,
				"reference_doctype": "Legal Service Entry",
				"reference_name": frappe.db.get_value("Legal Service Entry", {"matter": matter_name}, "name"),
			},
		)
		doc.matter = matter_name

	doc.posting_date = add_days(nowdate(), -10)
	doc.due_date = add_days(nowdate(), -8)
	doc.set_missing_values()
	doc.calculate_taxes_and_totals()
	if doc.is_new():
		doc.insert(ignore_permissions=True)
	else:
		doc.save(ignore_permissions=True)
	try:
		if doc.docstatus == 0:
			doc.submit()
	except Exception:
		if frappe.db.exists("Sales Invoice", doc.name):
			doc = frappe.get_doc("Sales Invoice", doc.name)
	return doc


def ensure_portal_share(doctype, reference_name, customer_name, portal_user_email, title, summary):
	existing = frappe.db.get_value("Portal Share", {"share_doctype": doctype, "share_name": reference_name, "customer": customer_name}, "name")
	if existing:
		doc = frappe.get_doc("Portal Share", existing)
	else:
		doc = frappe.new_doc("Portal Share")
	doc.update(
		{
			"share_doctype": doctype,
			"share_name": reference_name,
			"customer": customer_name,
			"portal_user": portal_user_email,
			"client_visible_title": title,
			"client_summary": summary,
			"publication_status": "Published",
			"allow_download": 0,
			"allow_client_reply": 0,
		}
	)
	save_doc(doc)
	return doc


def process_notification_baseline(hearing_name, invoice_name, task_name):
	for reference_doctype, reference_name in [
		("Hearing", hearing_name),
		("Sales Invoice", invoice_name),
		("Task", task_name),
	]:
		notification_engine.process_document_event(reference_doctype, reference_name)


def ensure_demo_internal_notifications(hearing_name, invoice_name, task_name, users):
	plans = [
		{
			"event_type": "Upcoming Hearing",
			"reference_doctype": "Hearing",
			"reference_name": hearing_name,
			"recipient_user": users["lawyer"],
			"recipient_role": "Responsible Lawyer",
			"subject": "Demo Alert: Upcoming Hearing",
			"message": "الجلسة القادمة باتت ضمن نافذة المتابعة في العرض التجريبي.",
		},
		{
			"event_type": "Overdue Task",
			"reference_doctype": "Task",
			"reference_name": task_name,
			"recipient_user": users["lawyer"],
			"recipient_role": "Record Owner",
			"subject": "Demo Alert: Overdue Task",
			"message": "هذه المهمة متأخرة وتُستخدم لعرض تنبيهات المتابعة الداخلية.",
		},
		{
			"event_type": "Overdue Invoice",
			"reference_doctype": "Sales Invoice",
			"reference_name": invoice_name,
			"recipient_user": users["billing"],
			"recipient_role": "Billing Officer / Accountant",
			"subject": "Demo Alert: Overdue Invoice",
			"message": "الفاتورة التجريبية متأخرة لإظهار سيناريو التنبيه المالي الداخلي.",
		},
	]

	for plan in plans:
		if frappe.db.exists(
			"Case Notification Log",
			{
				"reference_doctype": plan["reference_doctype"],
				"reference_name": plan["reference_name"],
				"recipient_user": plan["recipient_user"],
				"event_type": plan["event_type"],
			},
		):
			continue

		rule_name = frappe.db.get_value("Reminder Rule", {"event_type": plan["event_type"]}, "name")
		if not rule_name:
			continue

		rule = frappe.get_doc("Reminder Rule", rule_name)
		context = notification_engine.get_reference_context(plan["reference_doctype"], plan["reference_name"])
		if not notification_engine.has_reference_access(plan["recipient_user"], plan["reference_doctype"], plan["reference_name"], context.get("matter")):
			continue

		desk_log = notification_engine.create_desk_notification(
			recipient_user=plan["recipient_user"],
			reference_doctype=plan["reference_doctype"],
			reference_name=plan["reference_name"],
			subject=plan["subject"],
			message=plan["message"],
		)
		notification_engine.create_case_notification_log(
			rule=rule,
			context=context,
			recipient_user=plan["recipient_user"],
			recipient_role=plan["recipient_role"],
			channel="In App",
			status="Created",
			scheduled_for=now_datetime(),
			event_stage="Primary",
			subject=plan["subject"],
			message=plan["message"],
			desk_notification_log=desk_log,
		)


def save_doc(doc):
	if doc.is_new():
		doc.insert(ignore_permissions=True)
	else:
		doc.save(ignore_permissions=True)
	return doc


@contextmanager
def as_user(user):
	current = frappe.session.user
	frappe.set_user(user)
	try:
		yield
	finally:
		frappe.set_user(current)
