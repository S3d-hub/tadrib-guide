from odoo import api, fields, models


class TadribMainHub(models.Model):
    _name = "tadrib.main.hub"
    _description = "Cooperative Training Main Hub"
    _rec_name = "name"

    name = fields.Char(
        string="Name",
        default="Cooperative Training",
        required=True,
    )

    student_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )
    university_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )
    company_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )
    application_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )
    period_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )
    report_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )
    alternative_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )
    review_count = fields.Integer(
        compute="_compute_counts",
        compute_sudo=True,
    )

    def _state_domain(self, model, candidates):
        field = model._fields.get("state")

        if not field:
            return []

        selection = field.selection

        if callable(selection):
            selection = selection(model)

        keys = {item[0] for item in (selection or [])}

        for candidate in candidates:
            if candidate in keys:
                return [("state", "=", candidate)]

        return []

    @api.depends()
    def _compute_counts(self):
        Student = self.env["tadrib.student"].sudo()
        University = self.env["tadrib.university"].sudo()
        Company = self.env["tadrib.company"].sudo()
        Application = self.env["tadrib.training.application"].sudo()
        Period = self.env["tadrib.training.period"].sudo()
        Report = self.env["tadrib.weekly.report"].sudo()
        Alternative = self.env["tadrib.alternative.company"].sudo()

        review_domain = self._state_domain(
            Application,
            ["under_review", "review"],
        )

        values = {
            "student_count": Student.search_count([]),
            "university_count": University.search_count([]),
            "company_count": Company.search_count([]),
            "application_count": Application.search_count([]),
            "period_count": Period.search_count([]),
            "report_count": Report.search_count([]),
            "alternative_count": Alternative.search_count([]),
            "review_count": (
                Application.search_count(review_domain)
                if review_domain
                else 0
            ),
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

    def action_open_applications(self):
        return self._open("tadrib.training.application")

    def action_open_periods(self):
        return self._open("tadrib.training.period")

    def action_open_reports(self):
        return self._open("tadrib.weekly.report")

    def action_open_alternatives(self):
        return self._open("tadrib.alternative.company")

    def action_open_review_applications(self):
        Application = self.env["tadrib.training.application"]
        domain = self._state_domain(
            Application,
            ["under_review", "review"],
        )
        return self._open(
            "tadrib.training.application",
            domain,
        )

    def action_open_dashboard(self):
        action = self.env.ref(
            "tadrib_guide.action_tadrib_dashboard",
            raise_if_not_found=False,
        )

        return action.read()[0] if action else False
