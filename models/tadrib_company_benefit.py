from odoo import models, fields


class TadribCompanyBenefit(models.Model):
    _name = "tadrib.company.benefit"
    _description = "Company Training Benefit"

    company_id = fields.Many2one("tadrib.company", string="الشركة", required=True, ondelete="cascade")

    monthly_reward = fields.Boolean(string="مكافأة شهرية")
    certificate = fields.Boolean(string="شهادة تدريب")
    remote_work = fields.Boolean(string="إمكانية العمل عن بعد")
    flexible_hours = fields.Boolean(string="ساعات عمل مرنة")
    real_projects = fields.Boolean(string="مشاريع حقيقية")
    mentorship = fields.Boolean(string="إشراف ومتابعة (Mentorship)")
    job_opportunity = fields.Selection(
        selection=[('no', 'لا'), ('possible', 'محتمل'), ('yes', 'نعم')],
        string="فرصة توظيف بعد التدريب", default='no',
    )
    transportation = fields.Boolean(string="توفير مواصلات")
    housing = fields.Boolean(string="توفير سكن")
    other_benefits = fields.Text(string="مزايا أخرى")
