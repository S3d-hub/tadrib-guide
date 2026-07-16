from odoo import models, fields


class TadribCompanyRequirement(models.Model):
    _name = "tadrib.company.requirement"
    _description = "Company Training Requirement"

    company_id = fields.Many2one("tadrib.company", string="الشركة", required=True, ondelete="cascade")
    required_major = fields.Char(string="التخصص المطلوب")
    minimum_gpa = fields.Float(string="الحد الأدنى للمعدل")
    required_skills = fields.Text(string="المهارات المطلوبة")

    requires_cv = fields.Boolean(string="يتطلب سيرة ذاتية")
    requires_interview = fields.Boolean(string="يتطلب مقابلة شخصية")

    requires_english = fields.Selection(
        selection=[('not_required', 'غير مطلوب'), ('preferred', 'مفضل'), ('required', 'مطلوب')],
        string="يتطلب اللغة الإنجليزية", default='not_required',
    )
    requires_github = fields.Selection(
        selection=[('not_required', 'غير مطلوب'), ('preferred', 'مفضل'), ('required', 'مطلوب')],
        string="يتطلب LinkedIn", default='not_required',
    )

    required_documents = fields.Text(string="المستندات المطلوبة")
    notes = fields.Text(string="ملاحظات")
