from odoo import models, fields, api
from odoo.exceptions import UserError


class TadribTrainingPeriod(models.Model):
    _name = "tadrib.training.period"
    _description = "Training Period"

    student_id = fields.Many2one("tadrib.student", string="الطالب", required=True)
    company_id = fields.Many2one("tadrib.company", string="جهة التدريب", required=True)
    application_id = fields.Many2one("tadrib.training.application", string="الطلب المرتبط")

    start_date = fields.Date(string="تاريخ البداية", required=True)
    end_date = fields.Date(string="تاريخ النهاية")
    duration_days = fields.Integer(string="المدة (بالأيام)", compute="_compute_duration", store=True)

    state = fields.Selection(
        selection=[
            ('ongoing', 'جارٍ'),
            ('completed', 'مكتمل'),
            ('interrupted', 'منقطع'),
        ],
        default='ongoing', string="الحالة",
    )

    interruption_reason = fields.Text(string="سبب الانقطاع")

    weekly_report_ids = fields.One2many("tadrib.weekly.report", "training_period_id", string="التقارير الأسبوعية")
    alternative_company_ids = fields.One2many(
        "tadrib.alternative.company", "training_period_id", string="الجهات البديلة المقترحة"
    )

    report_count = fields.Integer(string="عدد التقارير", compute="_compute_report_count")

    @api.depends("start_date", "end_date")
    def _compute_duration(self):
        for rec in self:
            if rec.start_date and rec.end_date:
                rec.duration_days = (rec.end_date - rec.start_date).days
            else:
                rec.duration_days = 0

    @api.depends("weekly_report_ids")
    def _compute_report_count(self):
        for rec in self:
            rec.report_count = len(rec.weekly_report_ids)

    def action_mark_completed(self):
        for rec in self:
            rec.state = 'completed'
            rec.student_id.training_status = 'completed'

    def action_mark_interrupted(self):
        for rec in self:
            if not rec.interruption_reason:
                raise UserError("يرجى تحديد سبب الانقطاع قبل تعليق فترة التدريب")
            rec.state = 'interrupted'
            rec.student_id.training_status = 'interrupted'

    def action_find_alternative(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'اقتراح جهة تدريب بديلة',
            'res_model': 'tadrib.alternative.company',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_training_period_id': self.id,
            },
        }

    def action_print_summary(self):
        self.ensure_one()
        return self.env.ref('tadrib_guide.action_report_training_summary').report_action(self)

    _check_dates = models.Constraint(
        'CHECK(end_date IS NULL OR end_date >= start_date)',
        'يجب أن يكون تاريخ النهاية بعد تاريخ البداية',
    )
