from odoo import models


class TadribMainHubAboutFeatures(models.Model):
    _inherit = "tadrib.main.hub"

    def action_open_about(self):
        action = self.env.ref(
            "tadrib_guide.action_tadrib_about",
            raise_if_not_found=False,
        )

        if not action:
            return False

        return action.read()[0]
