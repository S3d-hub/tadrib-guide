from odoo import models, fields, api


class TadribCompany(models.Model):
    _name = "tadrib.company"
    _description = "Training Company"

    name = fields.Char(string="اسم الشركة", required=True)
    sector = fields.Char(string="القطاع")
    city = fields.Char(string="المدينة")
    address = fields.Char(string="العنوان")
    website = fields.Char(string="الموقع الإلكتروني")
    map_link = fields.Char(string="رابط الموقع على الخريطة")
    contact_email = fields.Char(string="البريد الإلكتروني للتواصل")
    contact_phone = fields.Char(string="رقم الهاتف للتواصل")

    training_type = fields.Selection(
        selection=[('onsite', 'حضوري'), ('remote', 'عن بعد'), ('hybrid', 'مدمج')],
        string="نوع التدريب", default='onsite',
    )

    available_seats = fields.Integer(string="المقاعد المتاحة")
    accepted_majors = fields.Text(string="التخصصات المقبولة")
    description = fields.Text(string="نبذة عن الشركة")

    requirement_ids = fields.One2many("tadrib.company.requirement", "company_id", string="متطلبات جهة التدريب")
    benefit_ids = fields.One2many("tadrib.company.benefit", "company_id", string="مزايا جهة التدريب")
    review_ids = fields.One2many("tadrib.company.review", "company_id", string="التقييمات")
    application_ids = fields.One2many("tadrib.training.application", "company_id", string="طلبات التدريب")
    training_period_ids = fields.One2many("tadrib.training.period", "company_id", string="فترات التدريب")

    average_rating = fields.Float(string="متوسط التقييم", compute="_compute_average_rating", store=True)
    review_count = fields.Integer(string="عدد التقييمات", compute="_compute_average_rating", store=True)

    @api.depends("review_ids.rating")
    def _compute_average_rating(self):
        for rec in self:
            reviews = rec.review_ids
            rec.review_count = len(reviews)
            if reviews:
                rec.average_rating = sum(int(r.rating) for r in reviews) / len(reviews)
            else:
                rec.average_rating = 0.0

    _check_available_seats = models.Constraint(
        'CHECK(available_seats >= 0)',
        'لا يمكن أن يكون عدد المقاعد المتاحة سالبًا',
    )
