from odoo import models, fields, api


class TadribStudent(models.Model):
    _name = "tadrib.student"
    _description = "Student"

    name = fields.Char(string="اسم الطالب", required=True)
    student_number = fields.Char(string="الرقم الجامعي", required=True)
    university_id = fields.Many2one("tadrib.university", string="الجامعة")
    college = fields.Char(string="الكلية")
    major = fields.Char(string="التخصص")
    gpa = fields.Float(string="المعدل التراكمي")
    email = fields.Char(string="البريد الإلكتروني")
    phone = fields.Char(string="رقم الجوال")
    city = fields.Char(string="المدينة")
    skills = fields.Text(string="المهارات")

    cv_attachment = fields.Binary(string="السيرة الذاتية")
    cv_filename = fields.Char(string="اسم ملف السيرة الذاتية")
    portfolio_link = fields.Char(string="رابط LinkedIn / معرض الأعمال")

    training_status = fields.Selection(
        selection=[
            ('looking', 'يبحث عن جهة تدريب'),
            ('applied', 'تقدّم بطلب'),
            ('accepted', 'تم القبول'),
            ('in_training', 'قيد التدريب'),
            ('interrupted', 'منقطع'),
            ('completed', 'مكتمل'),
        ],
        default='looking', string="حالة التدريب",
    )

    application_ids = fields.One2many("tadrib.training.application", "student_id", string="طلبات التدريب")
    training_period_ids = fields.One2many("tadrib.training.period", "student_id", string="فترات التدريب")
    review_ids = fields.One2many("tadrib.company.review", "student_id", string="التقييمات")

    application_count = fields.Integer(compute="_compute_counts", string="عدد الطلبات")
    training_period_count = fields.Integer(compute="_compute_counts", string="عدد فترات التدريب")

    @api.depends("application_ids", "training_period_ids")
    def _compute_counts(self):
        for rec in self:
            rec.application_count = len(rec.application_ids)
            rec.training_period_count = len(rec.training_period_ids)

    _check_gpa = models.Constraint(
        'CHECK(gpa >= 0 AND gpa <= 5)',
        'يجب أن يكون المعدل التراكمي بين 0 و 5',
    )

    _check_unique_student_number = models.Constraint(
        'UNIQUE(student_number)',
        'الرقم الجامعي مستخدم من قبل طالب آخر',
    )
