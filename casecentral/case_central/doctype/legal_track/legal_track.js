frappe.ui.form.on("Legal Track", {
	refresh(frm) {
		frm.set_query("parent_legal_track", () => {
			const filters = {};
			if (frm.doc.matter) {
				filters.matter = frm.doc.matter;
			}

			return { filters };
		});
	},

	matter(frm) {
		set_track_title(frm);
	},

	track_type(frm) {
		set_track_title(frm);
	},
});

function set_track_title(frm) {
	if (!frm.doc.matter || frm.doc.track_title) {
		return;
	}

	frappe.db.get_value("Matter", frm.doc.matter, "matter_title").then(({ message }) => {
		if (!message || !message.matter_title) {
			return;
		}

		const track_type = frm.doc.track_type || "Litigation";
		frm.set_value("track_title", `${track_type} - ${message.matter_title}`);
	});
}
