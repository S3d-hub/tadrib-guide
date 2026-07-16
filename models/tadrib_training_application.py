from odoo import models, fields, api


class TadribTrainingApplication(models.Model):
    _name = "tadrib.training.application"
    _description = "Training Application"

    student_id = fields.Many2one("tadrib.student", string="الطالب", required=True)
    company_id = fields.Many2one("tadrib.company", string="جهة التدريب", required=True)
    university_id = fields.Many2one(related="student_id.university_id", string="الجامعة", store=True)
    application_date = fields.Date(string="تاريخ التقديم", default=fields.Date.context_today)

    state = fields.Selection(
        selection=[
            ('submitted', 'مقدَّم'),
            ('under_review', 'قيد المراجعة'),
            ('accepted', 'مقبول'),
            ('rejected', 'مرفوض'),
        ],
        default='submitted', string="حالة الطلب",
    )
    notes = fields.Text(string="ملاحظات")

    def action_under_review(self):
        for rec in self:
            rec.state = 'under_review'

    def action_accept(self):
        for rec in self:
            rec.state = 'accepted'
            rec.student_id.training_status = 'accepted'

    def action_reject(self):
        for rec in self:
            rec.state = 'rejected'
