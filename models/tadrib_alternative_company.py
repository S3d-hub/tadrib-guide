from odoo import models, fields


class TadribAlternativeCompany(models.Model):
    _name = "tadrib.alternative.company"
    _description = "Alternative Training Company"

    training_period_id = fields.Many2one(
        "tadrib.training.period", string="فترة التدريب الأصلية", required=True, ondelete="cascade"
    )
    student_id = fields.Many2one(related="training_period_id.student_id", string="الطالب", store=True)
    new_company_id = fields.Many2one("tadrib.company", string="الجهة البديلة المقترحة", required=True)
    reason = fields.Text(string="سبب البحث عن جهة بديلة")
    date_switched = fields.Date(string="تاريخ التحويل", default=fields.Date.context_today)

    new_period_id = fields.Many2one("tadrib.training.period", string="فترة التدريب الجديدة", readonly=True)

    def action_create_new_period(self):
        self.ensure_one()
        new_period = self.env['tadrib.training.period'].create({
            'student_id': self.student_id.id,
            'company_id': self.new_company_id.id,
            'start_date': fields.Date.context_today(self),
            'state': 'ongoing',
        })
        self.new_period_id = new_period.id
        self.student_id.training_status = 'in_training'
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'tadrib.training.period',
            'view_mode': 'form',
            'res_id': new_period.id,
        }
