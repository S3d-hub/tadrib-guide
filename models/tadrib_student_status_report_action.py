from odoo import models


class TadribStudentStatusReportAction(models.Model):
    _inherit = "tadrib.student"

    def action_print_student_status_report(self):
        return self.env.ref("tadrib_guide.action_report_tadrib_student_status").report_action(self)
