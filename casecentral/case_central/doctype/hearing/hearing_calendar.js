frappe.views.calendar["Hearing"] = {
	field_map: {
		start: "start",
		end: "end",
		id: "name",
		title: "title",
		status: "status",
	},
	gantt: false,
	get_events_method: "casecentral.case_central.doctype.hearing.hearing.get_events",
};
