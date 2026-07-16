from odoo import api, fields, models


class TadribDashboard(models.Model):
    _name = "tadrib.dashboard"
    _description = "Cooperative Training Dashboard"
    _rec_name = "name"

    name = fields.Char(
        string="Dashboard",
        default="Training Dashboard",
        required=True,
    )

    student_count = fields.Integer(
        string="Students",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    company_count = fields.Integer(
        string="Training Companies",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    university_count = fields.Integer(
        string="Universities",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    application_count = fields.Integer(
        string="Applications",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    accepted_application_count = fields.Integer(
        string="Accepted Applications",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    rejected_application_count = fields.Integer(
        string="Rejected Applications",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    review_application_count = fields.Integer(
        string="Under Review",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    active_period_count = fields.Integer(
        string="Active Training Periods",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    completed_period_count = fields.Integer(
        string="Completed Training Periods",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    report_count = fields.Integer(
        string="Weekly Reports",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    searching_student_count = fields.Integer(
        string="Searching Students",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    interrupted_student_count = fields.Integer(
        string="Interrupted Students",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    missing_report_count = fields.Integer(
        string="Missing Reports",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    acceptance_rate = fields.Float(
        string="Acceptance Rate",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
        digits=(5, 1),
    )

    completion_rate = fields.Float(
        string="Training Completion Rate",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
        digits=(5, 1),
    )

    city_count = fields.Integer(
        string="Covered Cities",
        compute="_compute_dashboard_statistics",
        compute_sudo=True,
    )

    def _selection_domain(self, model, field_name, candidates):
        field = model._fields.get(field_name)

        if not field:
            return []

        selection = field.selection

        if callable(selection):
            selection = selection(model)

        keys = {item[0] for item in (selection or [])}

        for candidate in candidates:
            if candidate in keys:
                return [(field_name, "=", candidate)]

        return []

    @api.depends()
    def _compute_dashboard_statistics(self):
        Student = self.env["tadrib.student"].sudo()
        Company = self.env["tadrib.company"].sudo()
        University = self.env["tadrib.university"].sudo()
        Application = self.env["tadrib.training.application"].sudo()
        Period = self.env["tadrib.training.period"].sudo()
        Report = self.env["tadrib.weekly.report"].sudo()

        student_count = Student.search_count([])
        company_count = Company.search_count([])
        university_count = University.search_count([])
        application_count = Application.search_count([])
        report_count = Report.search_count([])

        accepted_domain = self._selection_domain(
            Application,
            "state",
            ["accepted", "approved"],
        )

        rejected_domain = self._selection_domain(
            Application,
            "state",
            ["rejected", "declined"],
        )

        review_domain = self._selection_domain(
            Application,
            "state",
            ["under_review", "review"],
        )

        active_period_domain = self._selection_domain(
            Period,
            "state",
            ["active", "training"],
        )

        completed_period_domain = self._selection_domain(
            Period,
            "state",
            ["completed", "done"],
        )

        searching_student_domain = self._selection_domain(
            Student,
            "training_status",
            ["searching", "looking", "draft"],
        )

        interrupted_student_domain = self._selection_domain(
            Student,
            "training_status",
            ["interrupted", "stopped"],
        )

        accepted_count = (
            Application.search_count(accepted_domain)
            if accepted_domain
            else 0
        )

        rejected_count = (
            Application.search_count(rejected_domain)
            if rejected_domain
            else 0
        )

        review_count = (
            Application.search_count(review_domain)
            if review_domain
            else 0
        )

        active_period_count = (
            Period.search_count(active_period_domain)
            if active_period_domain
            else 0
        )

        completed_period_count = (
            Period.search_count(completed_period_domain)
            if completed_period_domain
            else 0
        )

        searching_student_count = (
            Student.search_count(searching_student_domain)
            if searching_student_domain
            else 0
        )

        interrupted_student_count = (
            Student.search_count(interrupted_student_domain)
            if interrupted_student_domain
            else 0
        )

        missing_report_count = 0

        if "missing_report_count" in Period._fields:
            missing_report_count = sum(
                Period.search([]).mapped("missing_report_count")
            )

        cities = set()

        if "city" in Company._fields:
            cities.update(
                city
                for city in Company.search([]).mapped("city")
                if city
            )

        if "city" in Student._fields:
            cities.update(
                city
                for city in Student.search([]).mapped("city")
                if city
            )

        acceptance_rate = (
            min(max(accepted_count / application_count, 0.0), 1.0)
            if application_count
            else 0.0
        )

        total_periods = active_period_count + completed_period_count

        completion_rate = (
            min(max(completed_period_count / total_periods, 0.0), 1.0)
            if total_periods
            else 0.0
        )

        for record in self:
            record.student_count = student_count
            record.company_count = company_count
            record.university_count = university_count
            record.application_count = application_count

            record.accepted_application_count = accepted_count
            record.rejected_application_count = rejected_count
            record.review_application_count = review_count

            record.active_period_count = active_period_count
            record.completed_period_count = completed_period_count

            record.report_count = report_count
            record.searching_student_count = searching_student_count
            record.interrupted_student_count = interrupted_student_count
            record.missing_report_count = missing_report_count

            record.acceptance_rate = acceptance_rate
            record.completion_rate = completion_rate
            record.city_count = len(cities)

    def _open_model(self, model_name, domain=None):
        return {
            "type": "ir.actions.act_window",
            "name": self.env[model_name]._description,
            "res_model": model_name,
            "view_mode": "list,form",
            "target": "current",
            "domain": domain or [],
        }

    def action_open_students(self):
        return self._open_model("tadrib.student")

    def action_open_companies(self):
        return self._open_model("tadrib.company")

    def action_open_universities(self):
        return self._open_model("tadrib.university")

    def action_open_applications(self):
        return self._open_model("tadrib.training.application")

    def action_open_periods(self):
        return self._open_model("tadrib.training.period")

    def action_open_reports(self):
        return self._open_model("tadrib.weekly.report")

    def action_open_accepted_applications(self):
        model = self.env["tadrib.training.application"]
        domain = self._selection_domain(
            model,
            "state",
            ["accepted", "approved"],
        )
        return self._open_model(
            "tadrib.training.application",
            domain,
        )

    def action_open_review_applications(self):
        model = self.env["tadrib.training.application"]
        domain = self._selection_domain(
            model,
            "state",
            ["under_review", "review"],
        )
        return self._open_model(
            "tadrib.training.application",
            domain,
        )

    def action_open_interrupted_students(self):
        model = self.env["tadrib.student"]
        domain = self._selection_domain(
            model,
            "training_status",
            ["interrupted", "stopped"],
        )
        return self._open_model("tadrib.student", domain)

    def action_open_searching_students(self):
        model = self.env["tadrib.student"]
        domain = self._selection_domain(
            model,
            "training_status",
            ["searching", "looking", "draft"],
        )
        return self._open_model("tadrib.student", domain)
