from odoo import api, fields, models, _


class TadribApplicationEligibility(models.Model):
    _inherit = "tadrib.training.application"

    eligibility_score = fields.Integer(
        string="نسبة التوافق",
        compute="_compute_eligibility",
    )

    eligibility_state = fields.Selection(
        [
            ("eligible", "مناسب"),
            ("review", "يحتاج مراجعة"),
            ("not_eligible", "غير مناسب"),
        ],
        string="نتيجة التقييم",
        compute="_compute_eligibility",
    )

    eligibility_notes = fields.Text(
        string="تفاصيل التقييم",
        compute="_compute_eligibility",
    )

    @api.depends("student_id", "company_id")
    def _compute_eligibility(self):
        for application in self:
            student = application.student_id
            company = application.company_id

            if not student or not company:
                application.eligibility_score = 0
                application.eligibility_state = "not_eligible"
                application.eligibility_notes = _(
                    "يجب اختيار الطالب وجهة التدريب أولًا"
                )
                continue

            checks = []

            if "minimum_gpa" in company._fields:
                minimum_gpa = company.minimum_gpa or 0
                student_gpa = (
                    student.gpa
                    if "gpa" in student._fields
                    else 0
                )

                if not minimum_gpa or student_gpa >= minimum_gpa:
                    checks.append((True, _("المعدل مستوفى")))
                else:
                    checks.append((
                        False,
                        _("المعدل أقل من الحد المطلوب"),
                    ))

            if "available_seats" in company._fields:
                if company.available_seats > 0:
                    checks.append((True, _("توجد مقاعد متاحة")))
                else:
                    checks.append((False, _("لا توجد مقاعد متاحة")))

            if "city" in company._fields and "city" in student._fields:
                if not student.city or not company.city:
                    checks.append((True, _("المدينة غير مقيّدة")))
                elif student.city == company.city:
                    checks.append((True, _("المدينة متوافقة")))
                else:
                    checks.append((False, _("المدينة مختلفة")))

            if "linkedin_url" in student._fields:
                if student.linkedin_url:
                    checks.append((True, _("حساب LinkedIn موجود")))
                else:
                    checks.append((False, _("حساب LinkedIn غير مضاف")))

            if "github_url" in student._fields:
                major = (student.major or "").lower()
                computing_terms = [
                    "computer",
                    "software",
                    "information",
                    "حاسب",
                    "برمجيات",
                    "تقنية",
                ]

                is_computing = any(
                    term in major
                    for term in computing_terms
                )

                if not is_computing or student.github_url:
                    checks.append((True, _("متطلب GitHub مستوفى")))
                else:
                    checks.append((False, _("رابط GitHub غير مضاف")))

            if not checks:
                application.eligibility_score = 100
                application.eligibility_state = "eligible"
                application.eligibility_notes = _("لا توجد قيود إضافية")
                continue

            passed = sum(1 for result, label in checks if result)
            score = round((passed / len(checks)) * 100)

            application.eligibility_score = min(score, 100)
            application.eligibility_notes = "\n".join(
                ("%s %s" % ("✓" if result else "✗", label))
                for result, label in checks
            )

            if score >= 80:
                application.eligibility_state = "eligible"
            elif score >= 50:
                application.eligibility_state = "review"
            else:
                application.eligibility_state = "not_eligible"
