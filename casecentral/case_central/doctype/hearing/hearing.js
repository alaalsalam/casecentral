frappe.ui.form.on("Hearing", {
	refresh(frm) {
		frm.set_query("legal_track", () => {
			if (!frm.doc.matter) {
				return;
			}

			return {
				filters: { matter: frm.doc.matter },
			};
		});

		frm.set_query("case", () => {
			if (!frm.doc.matter) {
				return;
			}

			return {
				filters: { matter: frm.doc.matter },
			};
		});
	},

	case(frm) {
		if (!frm.doc.case) {
			return;
		}

		frappe.db.get_value("Case", frm.doc.case, ["matter", "legal_track"]).then(({ message }) => {
			if (!message) {
				return;
			}

			if (message.matter && !frm.doc.matter) {
				frm.set_value("matter", message.matter);
			}
			if (message.legal_track && !frm.doc.legal_track) {
				frm.set_value("legal_track", message.legal_track);
			}
		});
	},

	hearing_type(frm) {
		set_hearing_title(frm);
	},

	matter(frm) {
		set_hearing_title(frm);
	},
});

function set_hearing_title(frm) {
	if (frm.doc.hearing_title || !frm.doc.matter) {
		return;
	}

	frappe.db.get_value("Matter", frm.doc.matter, "matter_title").then(({ message }) => {
		if (!message || !message.matter_title) {
			return;
		}

		const hearingType = frm.doc.hearing_type || __("Review");
		frm.set_value("hearing_title", `${hearingType} - ${message.matter_title}`);
	});
}
