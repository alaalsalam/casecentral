frappe.ui.form.on("Legal Document", {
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

		frm.set_query("hearing", () => {
			if (!frm.doc.case) {
				return;
			}

			return {
				filters: { case: frm.doc.case },
			};
		});

		frm.set_query("procedural_event", () => {
			if (!frm.doc.case) {
				return;
			}

			return {
				filters: { case: frm.doc.case },
			};
		});
	},
});
