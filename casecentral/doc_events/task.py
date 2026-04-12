import frappe
from casecentral.notification_engine import process_document_event

def update_task_matter(self, method):
    if self.matter:
        frappe.get_cached_doc("Matter", self.matter).update_matter_status()

    process_document_event("Task", self.name, event_types=["Overdue Task"])

def after_insert(self, method):
    from frappe.desk.form import assign_to

    if self.get("assign_to"):
        assign_to.add(
            {
                "assign_to": self.assign_to,
                "doctype": self.doctype,
                "name": self.name,
            }
        )

    process_document_event("Task", self.name, event_types=["Overdue Task"])
