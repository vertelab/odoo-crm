# -*- coding: utf-8 -*-
"""Inventory side: the leads it covers, legitimate interest, and the source."""

import logging

from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

LEGITIMATE_INTEREST = 'legitimate interest'


class GdprInventory(models.Model):
    _inherit = 'gdpr.inventory'

    lead_ids = fields.One2many(
        comodel_name='crm.lead',
        inverse_name='gdpr_inventory_id',
        string='Leads',
        help='Leads whose personal data this processing activity covers.',
    )
    lead_count = fields.Integer(string='Lead Count', compute='_compute_lead_count')
    overdue_lead_count = fields.Integer(
        string='Leads Overdue for Art. 14', compute='_compute_lead_count')

    # Article 6.1(f): the balancing test. It belongs to the processing, not to
    # the individual lead — the same test covers every lead under this basis.
    legitimate_interest_assessment = fields.Html(
        string='Legitimate Interest Assessment (Art. 6(1)(f))',
        translate=True,
        help="The balancing test: our interest, the data subject's rights, and "
             "why ours prevails. Required when the legal basis is legitimate "
             "interest.",
    )

    def _compute_lead_count(self):
        for inventory in self:
            leads = self.env['crm.lead'].search([
                ('gdpr_inventory_id', '=', inventory.id)])
            inventory.lead_count = len(leads)
            inventory.overdue_lead_count = len(leads.filtered('art14_overdue'))

    @api.constrains('lawsection_id', 'legitimate_interest_assessment')
    def _check_legitimate_interest(self):
        """A legitimate-interest basis without a recorded test is not a basis.

        Article 6(1)(f) requires the balancing exercise to be demonstrable. An
        inventory that claims the basis and records nothing cannot answer the
        only question a supervisory authority will ask.
        """
        for inventory in self:
            # `name` is translatable and arrives from the cache in the active
            # language. Read it through sudo() and flush first, so the check
            # sees the value the database holds rather than an empty cache entry
            # on a record created in the same transaction.
            self.env.flush_all()
            lawsection = inventory.lawsection_id.sudo()
            basis = ' '.join(filter(None, [
                lawsection.name or '',
                lawsection.with_context(lang='en_US').name or '',
            ])).lower()
            if LEGITIMATE_INTEREST not in basis:
                continue
            if not (inventory.legitimate_interest_assessment or '').strip():
                raise UserError(_(
                    "The legal basis of '%(inventory)s' is legitimate interest, "
                    "but no balancing test is recorded. Article 6(1)(f) requires "
                    "it to be demonstrable.",
                    inventory=inventory.name,
                ))

    @api.model_create_multi
    def create(self, vals_list):
        """Check the legitimate-interest basis on creation too.

        A constraint on (lawsection_id, legitimate_interest_assessment) does
        not see the pair when both arrive in the same create(): the field has
        not been read back yet. The rule is the same either way, so it runs
        here as well — a basis recorded without its balancing test is not a
        basis.
        """
        inventories = super().create(vals_list)
        inventories._check_legitimate_interest()
        return inventories

    def action_view_leads(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Leads'),
            'res_model': 'crm.lead',
            'view_mode': 'list,form',
            'domain': [('gdpr_inventory_id', '=', self.id)],
            'context': {'default_gdpr_inventory_id': self.id},
        }

    def action_view_uncovered_leads(self):
        """The leads this inventory could cover but does not (design D1).

        The bridge never links a lead on its own. The officer gets the list and
        makes the link deliberately.
        """
        return {
            'type': 'ir.actions.act_window',
            'name': _('Leads Without a Covering Inventory'),
            'res_model': 'crm.lead',
            'view_mode': 'list,form',
            'domain': [('gdpr_uncovered', '=', True)],
        }

    def action_view_overdue_leads(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Leads Overdue for Article 14 Information'),
            'res_model': 'crm.lead',
            'view_mode': 'list,form',
            'domain': [
                ('gdpr_inventory_id', '=', self.id),
                ('art14_overdue', '=', True),
            ],
        }
