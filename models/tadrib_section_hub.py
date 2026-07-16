from odoo import api, fields, models


class TadribSectionHub(models.Model):
    _name = "tadrib.section.hub"
    _description = "Tadrib Navigation Hub"
    _rec_name = "name"

    name = fields.Char(required=True)

    section = fields.Selection(
        [
            ("people", "Students and Organizations"),
            ("training", "Training Management"),
            ("followup", "Follow-up and Reports"),
        ],
        required=True,
    )

    student_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    university_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    company_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    searching_student_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    application_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    review_application_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    accepted_application_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    period_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    active_period_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    alternative_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    report_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    interrupted_student_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    missing_report_count = fields.Integer(
        compute="_compute_statistics",
        compute_sudo=True,
    )

    def _selection_domain(self, model, field_name, values):
        field = model._fields.get(field_name)

        if not field:
            return []

        selection = field.selection

        if callable(selection):
            selection = selection(model)

        keys = {item[0] for item in (selection or [])}

        for value in values:
            if value in keys:
                return [(field_name, "=", value)]

        return []

    @api.depends()
    def _compute_statistics(self):
        Student = self.env["tadrib.student"].sudo()
        University = self.env["tadrib.university"].sudo()
        Company = self.env["tadrib.company"].sudo()
        Application = self.env["tadrib.training.application"].sudo()
        Period = self.env["tadrib.training.period"].sudo()
        Report = self.env["tadrib.weekly.report"].sudo()
        Alternative = self.env["tadrib.alternative.company"].sudo()

        searching_domain = self._selection_domain(
            Student,
            "training_status",
            ["searching", "looking", "draft"],
        )

        interrupted_domain = self._selection_domain(
            Student,
            "training_status",
            ["interrupted", "stopped"],
        )

        review_domain = self._selection_domain(
            Application,
            "state",
            ["under_review", "review"],
        )

        accepted_domain = self._selection_domain(
            Application,
            "state",
            ["accepted", "approved"],
        )

        active_period_domain = self._selection_domain(
            Period,
            "state",
            ["active", "training"],
        )

        missing_reports = 0

        if "missing_report_count" in Period._fields:
            missing_reports = sum(
                Period.search([]).mapped("missing_report_count")
            )

        values = {
            "student_count": Student.search_count([]),
            "university_count": University.search_count([]),
            "company_count": Company.search_count([]),
            "searching_student_count": (
                Student.search_count(searching_domain)
                if searching_domain else 0
            ),
            "application_count": Application.search_count([]),
            "review_application_count": (
                Application.search_count(review_domain)
                if review_domain else 0
            ),
            "accepted_application_count": (
                Application.search_count(accepted_domain)
                if accepted_domain else 0
            ),
            "period_count": Period.search_count([]),
            "active_period_count": (
                Period.search_count(active_period_domain)
                if active_period_domain else 0
            ),
            "alternative_count": Alternative.search_count([]),
            "report_count": Report.search_count([]),
            "interrupted_student_count": (
                Student.search_count(interrupted_domain)
                if interrupted_domain else 0
            ),
            "missing_report_count": missing_reports,
        }

        for record in self:
            for field_name, value in values.items():
                record[field_name] = value

    def _open(self, model_name, domain=None):
        return {
            "type": "ir.actions.act_window",
            "name": self.env[model_name]._description,
            "res_model": model_name,
            "view_mode": "list,form",
            "target": "current",
            "domain": domain or [],
        }

    def action_open_students(self):
        return self._open("tadrib.student")

    def action_open_universities(self):
        return self._open("tadrib.university")

    def action_open_companies(self):
        return self._open("tadrib.company")

    def action_open_searching_students(self):
        model = self.env["tadrib.student"]
        domain = self._selection_domain(
            model,
            "training_status",
            ["searching", "looking", "draft"],
        )
        return self._open("tadrib.student", domain)

    def action_open_applications(self):
        return self._open("tadrib.training.application")

    def action_open_review_applications(self):
        model = self.env["tadrib.training.application"]
        domain = self._selection_domain(
            model,
            "state",
            ["under_review", "review"],
        )
        return self._open("tadrib.training.application", domain)

    def action_open_accepted_applications(self):
        model = self.env["tadrib.training.application"]
        domain = self._selection_domain(
            model,
            "state",
            ["accepted", "approved"],
        )
        return self._open("tadrib.training.application", domain)

    def action_open_periods(self):
        return self._open("tadrib.training.period")

    def action_open_active_periods(self):
        model = self.env["tadrib.training.period"]
        domain = self._selection_domain(
            model,
            "state",
            ["active", "training"],
        )
        return self._open("tadrib.training.period", domain)

    def action_open_alternatives(self):
        return self._open("tadrib.alternative.company")

    def action_open_reports(self):
        return self._open("tadrib.weekly.report")

    def action_open_interrupted_students(self):
        model = self.env["tadrib.student"]
        domain = self._selection_domain(
            model,
            "training_status",
            ["interrupted", "stopped"],
        )
        return self._open("tadrib.student", domain)

    def action_open_dashboard(self):
        action = self.env.ref(
            "tadrib_guide.action_tadrib_dashboard",
            raise_if_not_found=False,
        )

        return action.read()[0] if action else False
