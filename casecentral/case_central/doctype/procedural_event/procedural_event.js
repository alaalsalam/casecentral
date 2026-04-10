frappe.ui.form.on("Procedural Event", {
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
});
