from odoo import models, fields, api


class TadribUniversity(models.Model):
    _name = "tadrib.university"
    _description = "University Training Policy"

    name = fields.Char(string="اسم الجامعة", required=True)
    college = fields.Char(string="الكلية")
    department = fields.Char(string="القسم")

    coordinator_name = fields.Char(string="منسق التدريب")
    coordinator_email = fields.Char(string="بريد منسق التدريب")

    min_gpa = fields.Float(string="الحد الأدنى للمعدل")
    required_hours = fields.Integer(string="عدد ساعات التدريب المطلوبة")
    required_reports_count = fields.Integer(string="عدد التقارير المطلوبة")
    required_documents = fields.Text(string="المستندات المطلوبة")
    training_policy_notes = fields.Text(string="ملاحظات سياسة التدريب")

    student_ids = fields.One2many(
        "tadrib.student",
        "university_id",
        string="الطلاب المرتبطين"
    )

    student_count = fields.Integer(
        string="عدد الطلاب",
        compute="_compute_student_count"
    )

    @api.depends("student_ids")
    def _compute_student_count(self):
        for rec in self:
            rec.student_count = len(rec.student_ids)
