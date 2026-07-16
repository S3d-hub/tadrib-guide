from odoo import models, fields, api


class TadribTrainingPeriod(models.Model):
    _name = "tadrib.training.period"
    _description = "Training Period"

    student_id = fields.Many2one("tadrib.student", string="الطالب")
    company_id = fields.Many2one("tadrib.company", string="جهة التدريب")
    application_id = fields.Many2one("tadrib.training.application", string="طلب التدريب")

    start_date = fields.Date(string="تاريخ البداية")
    end_date = fields.Date(string="تاريخ النهاية")

    duration_days = fields.Integer(
        string="مدة التدريب بالأيام",
        compute="_compute_duration_days",
        store=True
    )

    state = fields.Selection([
        ("draft", "مسودة"),
        ("active", "نشط"),
        ("completed", "مكتمل"),
        ("interrupted", "منقطع"),
    ], string="الحالة", default="draft")

    interruption_reason = fields.Text(string="سبب الانقطاع")

    weekly_report_ids = fields.One2many(
        "tadrib.weekly.report",
        "training_period_id",
        string="التقارير الأسبوعية"
    )

    alternative_company_ids = fields.One2many(
        "tadrib.alternative.company",
        "training_period_id",
        string="الجهات البديلة"
    )

    report_count = fields.Integer(
        string="عدد التقارير",
        compute="_compute_report_count",
        store=True
    )

    @api.depends("start_date", "end_date")
    def _compute_duration_days(self):
        for rec in self:
            if rec.start_date and rec.end_date:
                rec.duration_days = (rec.end_date - rec.start_date).days + 1
            else:
                rec.duration_days = 0

    @api.depends("weekly_report_ids")
    def _compute_report_count(self):
        for rec in self:
            rec.report_count = len(rec.weekly_report_ids)

    def _safe_set_student_status(self, status):
        for rec in self:
            if rec.student_id and "training_status" in rec.student_id._fields:
                valid = dict(rec.student_id._fields["training_status"].selection)
                if status in valid:
                    rec.student_id.training_status = status

    def action_mark_completed(self):
        for rec in self:
            rec.state = "completed"
        self._safe_set_student_status("completed")
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "تم إنهاء التدريب",
                "message": "تم تحديث حالة فترة التدريب إلى مكتمل.",
                "type": "success",
                "sticky": False,
            },
        }

    def action_mark_interrupted(self):
        for rec in self:
            rec.state = "interrupted"
        self._safe_set_student_status("interrupted")
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "تم تسجيل الانقطاع",
                "message": "تم تحديث حالة فترة التدريب إلى منقطع. يمكنك كتابة سبب الانقطاع.",
                "type": "warning",
                "sticky": False,
            },
        }

    def action_find_alternative(self):
        Alternative = self.env["tadrib.alternative.company"]
        Company = self.env["tadrib.company"]

        for rec in self:
            domain = []
            if rec.company_id:
                domain.append(("id", "!=", rec.company_id.id))
            if rec.company_id and rec.company_id.city:
                domain.append(("city", "=", rec.company_id.city))

            new_company = Company.search(domain, limit=1)

            if not new_company:
                new_company = Company.search([("id", "!=", rec.company_id.id)] if rec.company_id else [], limit=1)

            if new_company:
                exists = Alternative.search([
                    ("training_period_id", "=", rec.id),
                    ("new_company_id", "=", new_company.id),
                ], limit=1)

                if not exists:
                    Alternative.create({
                        "student_id": rec.student_id.id if rec.student_id else False,
                        "training_period_id": rec.id,
                        "new_company_id": new_company.id,
                        "date_switched": fields.Date.today(),
                        "reason": "اقتراح تلقائي كجهة بديلة مناسبة.",
                    })

        return {
            "type": "ir.actions.act_window",
            "name": "الجهات البديلة المقترحة",
            "res_model": "tadrib.alternative.company",
            "view_mode": "list,form",
            "domain": [("training_period_id", "in", self.ids)],
            "target": "current",
        }

    def action_print_summary(self):
        message = "ملخص التدريب: الطالب، الجهة، تاريخ البداية، تاريخ النهاية، المدة، وعدد التقارير جاهزة داخل السجل."
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "ملخص التدريب",
                "message": message,
                "type": "info",
                "sticky": False,
            },
        }
