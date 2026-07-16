from odoo import models


class TadribStudentFinalActions(models.Model):
    _inherit = "tadrib.student"

    def action_print_student_profile(self):
        return self.env.ref("tadrib_guide.action_report_tadrib_student_profile").report_action(self)
