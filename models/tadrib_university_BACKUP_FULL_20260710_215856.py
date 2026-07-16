from odoo import models, fields, api


class TadribUniversity(models.Model):
    _name = "tadrib.university"
    _description = "University"

    name = fields.Char(string="اسم الجامعة", required=True)
    college = fields.Char(string="الكلية")
    department = fields.Char(string="القسم")
    coordinator_name = fields.Char(string="منسق التدريب")
    coordinator_email = fields.Char(string="بريد المنسق")

    min_gpa = fields.Float(string="الحد الأدنى للمعدل")
    required_hours = fields.Integer(string="ساعات التدريب المطلوبة")
    required_reports_count = fields.Integer(string="عدد التقارير المطلوبة")
    required_documents = fields.Text(string="المستندات المطلوبة")
    training_policy_notes = fields.Text(string="ملاحظات سياسة التدريب")

    student_ids = fields.One2many("tadrib.student", "university_id", string="الطلاب")
    student_count = fields.Integer(compute="_compute_student_count", string="عدد الطلاب")

    @api.depends("student_ids")
    def _compute_student_count(self):
        for rec in self:
            rec.student_count = len(rec.student_ids)

    _check_min_gpa = models.Constraint(
        "CHECK(min_gpa >= 0 AND min_gpa <= 5)",
        "يجب أن يكون الحد الأدنى للمعدل بين 0 و 5",
    )

    _check_unique_university = models.Constraint(
        "UNIQUE(name, department)",
        "هذه الجامعة والقسم مسجلة من قبل",
    )
