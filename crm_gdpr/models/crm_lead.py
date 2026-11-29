# -*- coding: utf-8 -*-
"""Lead side: the processing activity, and the Article 14 obligation."""

import logging
from datetime import timedelta

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)

# Article 14(3): information must be given within a reasonable period, and at
# the latest within one month of obtaining the data.
ARTICLE14_DEADLINE_DAYS = 30


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    gdpr_inventory_id = fields.Many2one(
        comodel_name='gdpr.inventory',
        string='GDPR Inventory',
        index=True,
        tracking=True,
        ondelete='set null',
        help="The processing activity under which this lead's personal data is "
             "processed. A lead without one is reported to the GDPR officer; it "
             "never blocks the seller.",
    )
    gdpr_uncovered = fields.Boolean(
        string='No Covering Inventory',
        compute='_compute_gdpr_uncovered',
        store=True,
        index=True,
        help="The lead holds personal data but no inventory covers it.",
    )

    # Article 14 — the obligation that distinguishes a lead from a customer.
    art14_informed = fields.Boolean(
        string='Data Subject Informed (Art. 14)',
        tracking=True,
        help="The person has been told that we hold her data, and why. "
             "Required within one month when the data did not come from her.",
    )
    art14_informed_date = fields.Date(
        string='Informed On', tracking=True,
        help="When the information was given. Article 14(3) allows one month "
             "from obtaining the data.",
    )
    art14_deadline = fields.Date(
        string='Art. 14 Deadline',
        compute='_compute_art14_deadline', store=True, index=True,
        help="One month from the lead's creation, when the data did not come "
             "from the person herself.",
    )
    art14_overdue = fields.Boolean(
        string='Art. 14 Overdue',
        compute='_compute_art14_overdue', store=True, index=True,
    )

    @api.depends('gdpr_inventory_id', 'partner_id', 'email_from', 'phone')
    def _compute_gdpr_uncovered(self):
        for lead in self:
            lead.gdpr_uncovered = bool(
                not lead.gdpr_inventory_id
                and (lead.partner_id or lead.email_from or lead.phone)
            )

    @api.depends('create_date', 'partner_id')
    def _compute_art14_deadline(self):
        for lead in self:
            if not lead.create_date:
                lead.art14_deadline = False
                continue
            lead.art14_deadline = (
                lead.create_date.date() + timedelta(days=ARTICLE14_DEADLINE_DAYS))

    @api.depends('art14_informed', 'art14_deadline')
    def _compute_art14_overdue(self):
        today = fields.Date.context_today(self)
        for lead in self:
            lead.art14_overdue = bool(
                not lead.art14_informed
                and lead.art14_deadline
                and lead.art14_deadline < today
            )

    def action_mark_informed(self):
        """Record that the person was informed, today."""
        self.write({
            'art14_informed': True,
            'art14_informed_date': fields.Date.context_today(self),
        })
        return True

    def action_view_gdpr_inventory(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'gdpr.inventory',
            'res_id': self.gdpr_inventory_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
