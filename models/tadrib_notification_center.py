from datetime import timedelta

from odoo import api, fields, models


class TadribDashboardNotificationCenter(models.Model):
    _inherit = "tadrib.dashboard"

    pending_application_count = fields.Integer(
        compute="_compute_notification_counts",
        compute_sudo=True,
    )

    searching_student_count = fields.Integer(
        compute="_compute_notification_counts",
        compute_sudo=True,
    )

    interrupted_student_count = fields.Integer(
        compute="_compute_notification_counts",
        compute_sudo=True,
    )

    missing_report_count = fields.Integer(
        compute="_compute_notification_counts",
        compute_sudo=True,
    )

    ending_period_count = fields.Integer(
        compute="_compute_notification_counts",
        compute_sudo=True,
    )

    def _selection_domain(self, model, field_name, candidates):
        field = model._fields.get(field_name)

        if not field:
            return []

        selection = field.selection

        if callable(selection):
            selection = selection(model)

        keys = [item[0] for item in (selection or [])]

        for candidate in candidates:
            if candidate in keys:
                return [(field_name, "=", candidate)]

        return []

    @api.depends()
    def _compute_notification_counts(self):
        Student = self.env["tadrib.student"].sudo()
        Application = self.env["tadrib.training.application"].sudo()
        Period = self.env["tadrib.training.period"].sudo()

        pending_domain = self._selection_domain(
            Application,
            "state",
            ["under_review", "review", "submitted"],
        )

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

        ending_period_domain = []

        if "end_date" in Period._fields:
            today = fields.Date.context_today(self)

            ending_period_domain = [
                ("end_date", ">=", today),
                ("end_date", "<=", today + timedelta(days=7)),
            ]

            active_domain = self._selection_domain(
                Period,
                "state",
                ["active", "training"],
            )

            ending_period_domain += active_domain

        missing_reports = 0

        if "missing_report_count" in Period._fields:
            missing_reports = sum(
                Period.search([]).mapped("missing_report_count")
            )

        values = {
            "pending_application_count": (
                Application.search_count(pending_domain)
                if pending_domain else 0
            ),
            "searching_student_count": (
                Student.search_count(searching_domain)
                if searching_domain else 0
            ),
            "interrupted_student_count": (
                Student.search_count(interrupted_domain)
                if interrupted_domain else 0
            ),
            "missing_report_count": missing_reports,
            "ending_period_count": (
                Period.search_count(ending_period_domain)
                if ending_period_domain else 0
            ),
        }

        for record in self:
            for field_name, value in values.items():
                record[field_name] = value

    def _open_model(self, model_name, domain=None):
        return {
            "type": "ir.actions.act_window",
            "res_model": model_name,
            "view_mode": "list,form",
            "target": "current",
            "domain": domain or [],
        }

    def action_open_pending_applications(self):
        model = self.env["tadrib.training.application"]

        domain = self._selection_domain(
            model,
            "state",
            ["under_review", "review", "submitted"],
        )

        return self._open_model(
            "tadrib.training.application",
            domain,
        )

    def action_open_searching_students(self):
        model = self.env["tadrib.student"]

        domain = self._selection_domain(
            model,
            "training_status",
            ["searching", "looking", "draft"],
        )

        return self._open_model(
            "tadrib.student",
            domain,
        )

    def action_open_interrupted_students(self):
        model = self.env["tadrib.student"]

        domain = self._selection_domain(
            model,
            "training_status",
            ["interrupted", "stopped"],
        )

        return self._open_model(
            "tadrib.student",
            domain,
        )

    def action_open_ending_periods(self):
        model = self.env["tadrib.training.period"]
        domain = []

        if "end_date" in model._fields:
            today = fields.Date.context_today(self)

            domain = [
                ("end_date", ">=", today),
                ("end_date", "<=", today + timedelta(days=7)),
            ]

            domain += self._selection_domain(
                model,
                "state",
                ["active", "training"],
            )

        return self._open_model(
            "tadrib.training.period",
            domain,
        )

    def action_open_missing_reports(self):
        return self._open_model(
            "tadrib.training.period",
            [("missing_report_count", ">", 0)],
        )
