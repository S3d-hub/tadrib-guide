from datetime import timedelta

from odoo import _, fields, models
from odoo.exceptions import UserError


class TadribStudentFinalFeatures(models.Model):
    _inherit = "tadrib.student"

    linkedin_url = fields.Char(
        string="LinkedIn",
        help="Public LinkedIn profile URL.",
    )

    github_url = fields.Char(
        string="GitHub",
        help="Public GitHub profile URL for computing students.",
    )

    def _selection_key(self, field_name, preferred):
        field = self._fields.get(field_name)

        if not field:
            return False

        selection = field.selection

        if callable(selection):
            selection = selection(self)

        keys = [item[0] for item in (selection or [])]

        for value in preferred:
            if value in keys:
                return value

        return keys[0] if keys else False

    def action_suggest_companies(self):
        self.ensure_one()

        Company = self.env["tadrib.company"]
        domain = []

        if "active" in Company._fields:
            domain.append(("active", "=", True))

        if "minimum_gpa" in Company._fields and "gpa" in self._fields:
            domain += [
                "|",
                ("minimum_gpa", "=", False),
                ("minimum_gpa", "<=", self.gpa or 0.0),
            ]

        companies = Company.search(domain)

        # Ranking is applied through the context and default ordering.
        return {
            "type": "ir.actions.act_window",
            "name": _("Suggested Training Companies"),
            "res_model": "tadrib.company",
            "view_mode": "kanban,list,form",
            "domain": [("id", "in", companies.ids)],
            "target": "current",
            "context": {
                "tadrib_student_id": self.id,
            },
        }


class TadribCompanyFinalFeatures(models.Model):
    _inherit = "tadrib.company"

    application_url = fields.Char(
        string="Application Link",
        help="Official training application page.",
    )

    linkedin_url = fields.Char(
        string="LinkedIn",
        help="Official LinkedIn company page.",
    )

    minimum_gpa = fields.Float(
        string="Minimum GPA",
        digits=(3, 2),
        default=2.50,
    )


class TadribTrainingApplicationFinalFeatures(models.Model):
    _inherit = "tadrib.training.application"

    def _application_state_key(self, preferred):
        field = self._fields.get("state")

        if not field:
            return False

        selection = field.selection

        if callable(selection):
            selection = selection(self)

        keys = [item[0] for item in (selection or [])]

        for value in preferred:
            if value in keys:
                return value

        return False

    def action_submit(self):
        submitted_state = self._application_state_key(
            ["submitted", "applied"]
        )

        if not submitted_state:
            raise UserError(
                _("The application model has no submitted state.")
            )

        for record in self:
            values = {"state": submitted_state}

            if (
                "application_date" in record._fields
                and not record.application_date
            ):
                values["application_date"] = fields.Date.context_today(
                    record
                )

            record.write(values)

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Application Submitted"),
                "message": _("The training application was submitted."),
                "type": "success",
                "sticky": False,
            },
        }

    def action_create_training_period(self):
        self.ensure_one()

        accepted_state = self._application_state_key(
            ["accepted", "approved"]
        )

        if accepted_state and self.state != accepted_state:
            raise UserError(
                _("The application must be accepted first.")
            )

        if not self.student_id or not self.company_id:
            raise UserError(
                _("Student and training company are required.")
            )

        Period = self.env["tadrib.training.period"]

        existing_domain = []

        if "student_id" in Period._fields:
            existing_domain.append(
                ("student_id", "=", self.student_id.id)
            )

        if "company_id" in Period._fields:
            existing_domain.append(
                ("company_id", "=", self.company_id.id)
            )

        existing = (
            Period.search(existing_domain, limit=1)
            if existing_domain
            else Period.browse()
        )

        if existing:
            return {
                "type": "ir.actions.act_window",
                "name": _("Training Period"),
                "res_model": "tadrib.training.period",
                "view_mode": "form",
                "res_id": existing.id,
                "target": "current",
            }

        start_date = fields.Date.context_today(self)
        values = {}

        if "student_id" in Period._fields:
            values["student_id"] = self.student_id.id

        if "company_id" in Period._fields:
            values["company_id"] = self.company_id.id

        if "application_id" in Period._fields:
            values["application_id"] = self.id

        if "start_date" in Period._fields:
            values["start_date"] = start_date

        if "end_date" in Period._fields:
            values["end_date"] = start_date + timedelta(weeks=10)

        if "state" in Period._fields:
            field = Period._fields["state"]
            selection = field.selection

            if callable(selection):
                selection = selection(Period)

            keys = [item[0] for item in (selection or [])]

            for candidate in ["active", "training", "draft"]:
                if candidate in keys:
                    values["state"] = candidate
                    break

        period = Period.create(values)

        Student = self.env["tadrib.student"]

        if "training_status" in Student._fields:
            field = Student._fields["training_status"]
            selection = field.selection

            if callable(selection):
                selection = selection(Student)

            keys = [item[0] for item in (selection or [])]

            for candidate in ["training", "in_training", "active"]:
                if candidate in keys:
                    self.student_id.write({
                        "training_status": candidate,
                    })
                    break

        return {
            "type": "ir.actions.act_window",
            "name": _("Training Period"),
            "res_model": "tadrib.training.period",
            "view_mode": "form",
            "res_id": period.id,
            "target": "current",
        }


class TadribTrainingPeriodFinalFeatures(models.Model):
    _inherit = "tadrib.training.period"

    def action_generate_missing_reports(self):
        Report = self.env["tadrib.weekly.report"]
        created_count = 0

        for period in self:
            total_weeks = 10

            if period.start_date and period.end_date:
                duration_days = (
                    period.end_date - period.start_date
                ).days
                total_weeks = max(
                    1,
                    min(52, (duration_days + 6) // 7),
                )

            for week_number in range(1, total_weeks + 1):
                domain = []

                if "training_period_id" in Report._fields:
                    domain.append(
                        ("training_period_id", "=", period.id)
                    )
                elif "period_id" in Report._fields:
                    domain.append(
                        ("period_id", "=", period.id)
                    )

                if "week_number" in Report._fields:
                    domain.append(
                        ("week_number", "=", week_number)
                    )

                if domain and Report.search_count(domain):
                    continue

                values = {}

                if "training_period_id" in Report._fields:
                    values["training_period_id"] = period.id
                elif "period_id" in Report._fields:
                    values["period_id"] = period.id

                if (
                    "student_id" in Report._fields
                    and period.student_id
                ):
                    values["student_id"] = period.student_id.id

                if (
                    "company_id" in Report._fields
                    and period.company_id
                ):
                    values["company_id"] = period.company_id.id

                if "week_number" in Report._fields:
                    values["week_number"] = week_number

                if "title" in Report._fields:
                    values["title"] = _(
                        "Weekly Report %s"
                    ) % week_number

                if "description" in Report._fields:
                    values["description"] = _(
                        "Record the completed tasks, learned skills, "
                        "and challenges for this week."
                    )

                if "state" in Report._fields:
                    field = Report._fields["state"]
                    selection = field.selection

                    if callable(selection):
                        selection = selection(Report)

                    keys = [item[0] for item in (selection or [])]

                    for candidate in ["draft", "new"]:
                        if candidate in keys:
                            values["state"] = candidate
                            break

                Report.create(values)
                created_count += 1

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Weekly Reports"),
                "message": _(
                    "%s missing weekly reports were created."
                ) % created_count,
                "type": "success",
                "sticky": False,
            },
        }
