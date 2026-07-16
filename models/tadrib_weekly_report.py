from odoo import models, fields


class TadribWeeklyReport(models.Model):
    _name = "tadrib.weekly.report"
    _description = "Weekly Report"

    training_period_id = fields.Many2one(
        "tadrib.training.period", string="فترة التدريب", required=True, ondelete="cascade"
    )
    student_id = fields.Many2one(related="training_period_id.student_id", string="الطالب", store=True)
    company_id = fields.Many2one(related="training_period_id.company_id", string="جهة التدريب", store=True)

    week_number = fields.Integer(string="رقم الأسبوع", required=True)
    report_date = fields.Date(string="تاريخ التقرير", default=fields.Date.context_today)
    content = fields.Text(string="محتوى التقرير")

    attachment = fields.Binary(string="ملف التقرير")
    attachment_filename = fields.Char(string="اسم الملف")

    state = fields.Selection(
        selection=[('draft', 'مسودة'), ('submitted', 'مُرسل'), ('reviewed', 'تمت المراجعة')],
        default='draft', string="الحالة",
    )

    def action_submit(self):
        for rec in self:
            rec.state = 'submitted'

    def action_mark_reviewed(self):
        for rec in self:
            rec.state = 'reviewed'

    _check_week_number = models.Constraint(
        'CHECK(week_number > 0)',
        'رقم الأسبوع يجب أن يكون أكبر من صفر',
    )

    _check_unique_week = models.Constraint(
        'UNIQUE(training_period_id, week_number)',
        'يوجد تقرير مسجل مسبقًا لهذا الأسبوع في نفس فترة التدريب',
    )
