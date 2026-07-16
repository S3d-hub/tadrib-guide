from odoo import models, fields, api


class TadribStudent(models.Model):
    _name = "tadrib.student"
    _description = "Training Student"

    name = fields.Char(string="اسم الطالب", required=True)
    student_number = fields.Char(string="الرقم الجامعي")

    university_id = fields.Many2one(
        "tadrib.university",
        string="الجامعة"
    )

    college = fields.Char(string="الكلية")
    major = fields.Char(string="التخصص")
    gpa = fields.Float(string="المعدل")
    city = fields.Char(string="المدينة")

    email = fields.Char(string="البريد الإلكتروني")
    phone = fields.Char(string="رقم الجوال")

    skills = fields.Text(string="المهارات")
    portfolio_link = fields.Char(string="رابط LinkedIn / Portfolio")

    cv_attachment = fields.Binary(string="السيرة الذاتية CV")
    cv_filename = fields.Char(string="اسم ملف السيرة الذاتية")

    training_status = fields.Selection([
        ("searching", "يبحث عن تدريب"),
        ("applied", "قدم على تدريب"),
        ("accepted", "مقبول"),
        ("training", "في التدريب"),
        ("completed", "مكتمل"),
        ("interrupted", "منقطع"),
    ], string="حالة التدريب", default="searching")

    application_ids = fields.One2many(
        "tadrib.training.application",
        "student_id",
        string="طلبات التدريب"
    )

    training_period_ids = fields.One2many(
        "tadrib.training.period",
        "student_id",
        string="فترات التدريب"
    )

    review_ids = fields.One2many(
        "tadrib.company.review",
        "student_id",
        string="مراجعات الطالب"
    )

    application_count = fields.Integer(
        string="عدد طلبات التدريب",
        compute="_compute_counts"
    )

    training_period_count = fields.Integer(
        string="عدد فترات التدريب",
        compute="_compute_counts"
    )

    @api.depends("application_ids", "training_period_ids")
    def _compute_counts(self):
        for rec in self:
            rec.application_count = len(rec.application_ids)
            rec.training_period_count = len(rec.training_period_ids)
