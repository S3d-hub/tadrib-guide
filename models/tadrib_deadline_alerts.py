from odoo import api, fields, models, _


class TadribApplicationDeadlineAlerts(models.Model):
    _inherit = "tadrib.training.application"

    deadline_days = fields.Integer(
        string="الأيام المتبقية للتقديم",
        compute="_compute_deadline_alerts",
    )

    pending_days = fields.Integer(
        string="مدة انتظار الطلب",
        compute="_compute_deadline_alerts",
    )

    deadline_state = fields.Selection(
        [
            ("normal", "متاح"),
            ("soon", "ينتهي قريبًا"),
            ("expired", "انتهى الموعد"),
            ("unknown", "غير محدد"),
        ],
        string="حالة الموعد",
        compute="_compute_deadline_alerts",
    )

    followup_message = fields.Char(
        string="تنبيه المتابعة",
        compute="_compute_deadline_alerts",
    )

    @api.depends()
    def _compute_deadline_alerts(self):
        today = fields.Date.context_today(self)

        for application in self:
            application.deadline_days = 0
            application.pending_days = 0
            application.deadline_state = "unknown"
            application.followup_message = _("لا يوجد موعد تقديم محدد")

            company = application.company_id
            deadline = False

            if company:
                for field_name in [
                    "application_deadline",
                    "deadline",
                    "closing_date",
                ]:
                    if field_name in company._fields and company[field_name]:
                        deadline = company[field_name]
                        break

            if deadline:
                remaining = (deadline - today).days
                application.deadline_days = remaining

                if remaining < 0:
                    application.deadline_state = "expired"
                    application.followup_message = _("انتهى موعد التقديم")
                elif remaining <= 3:
                    application.deadline_state = "soon"
                    application.followup_message = _(
                        "موعد التقديم ينتهي خلال %s أيام"
                    ) % remaining
                else:
                    application.deadline_state = "normal"
                    application.followup_message = _(
                        "التقديم متاح ويتبقى %s يومًا"
                    ) % remaining

            if application.create_date:
                application.pending_days = (
                    fields.Datetime.now().date()
                    - application.create_date.date()
                ).days

            if (
                "state" in application._fields
                and application.state in ["submitted", "under_review", "review"]
                and application.pending_days >= 7
            ):
                application.followup_message = _(
                    "الطلب بانتظار المراجعة منذ %s يومًا"
                ) % application.pending_days


class TadribTrainingPeriodDeadlineAlerts(models.Model):
    _inherit = "tadrib.training.period"

    days_remaining = fields.Integer(
        string="الأيام المتبقية",
        compute="_compute_period_alerts",
    )

    period_alert_state = fields.Selection(
        [
            ("normal", "مستقر"),
            ("soon", "ينتهي قريبًا"),
            ("late", "منتهي"),
            ("reports", "تقارير ناقصة"),
            ("unknown", "غير محدد"),
        ],
        string="حالة المتابعة",
        compute="_compute_period_alerts",
    )

    period_alert_message = fields.Char(
        string="تنبيه فترة التدريب",
        compute="_compute_period_alerts",
    )

    @api.depends()
    def _compute_period_alerts(self):
        today = fields.Date.context_today(self)

        for period in self:
            period.days_remaining = 0
            period.period_alert_state = "unknown"
            period.period_alert_message = _("لا يوجد تاريخ نهاية محدد")

            missing_reports = (
                period.missing_report_count
                if "missing_report_count" in period._fields
                else 0
            )

            if missing_reports > 0:
                period.period_alert_state = "reports"
                period.period_alert_message = _(
                    "يوجد %s تقرير أسبوعي ناقص"
                ) % missing_reports

            if "end_date" not in period._fields or not period.end_date:
                continue

            remaining = (period.end_date - today).days
            period.days_remaining = remaining

            if remaining < 0:
                period.period_alert_state = "late"
                period.period_alert_message = _("انتهت فترة التدريب")
            elif remaining <= 7:
                period.period_alert_state = "soon"
                period.period_alert_message = _(
                    "فترة التدريب تنتهي خلال %s أيام"
                ) % remaining
            elif missing_reports <= 0:
                period.period_alert_state = "normal"
                period.period_alert_message = _(
                    "فترة التدريب مستمرة ويتبقى %s يومًا"
                ) % remaining
