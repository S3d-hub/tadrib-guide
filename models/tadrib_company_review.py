from odoo import models, fields


class TadribCompanyReview(models.Model):
    _name = "tadrib.company.review"
    _description = "Company Review"

    company_id = fields.Many2one("tadrib.company", string="الشركة", required=True, ondelete="cascade")
    student_id = fields.Many2one("tadrib.student", string="الطالب")
    rating = fields.Selection(
        selection=[
            ('1', '1 - ضعيف'),
            ('2', '2 - مقبول'),
            ('3', '3 - جيد'),
            ('4', '4 - جيد جدًا'),
            ('5', '5 - ممتاز'),
        ],
        string="التقييم", required=True,
    )
    review_text = fields.Text(string="التعليق / وش قدمت الشركة")
    review_date = fields.Date(string="تاريخ التقييم", default=fields.Date.context_today)
