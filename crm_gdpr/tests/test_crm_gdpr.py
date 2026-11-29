# -*- coding: utf-8 -*-
"""crm_gdpr — lead ↔ inventory, Article 14, and legitimate interest."""

from datetime import timedelta

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install')
class CrmGdprCase(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.category = cls.env['gdpr.category'].create({'name': 'Marketing'})
        cls.contract = cls.env.ref('gdpr_inventory.lawfullness_contract')
        cls.inventory = cls._create_inventory('Inbound leads')

    @classmethod
    def _create_inventory(cls, name, lawsection=None, assessment=None):
        values = {
            'name': name,
            'category': cls.category.id,
            'user_id': cls.env.user.id,
            'lawsection_id': (lawsection or cls.contract).id,
            'purpose_limitation': 'Follow up on inbound enquiries.',
            'company_id': cls.env.company.id,
        }
        if assessment is not None:
            values['legitimate_interest_assessment'] = assessment
        return cls.env['gdpr.inventory'].create(values)

    def _lead(self, **vals):
        values = {
            'name': 'Förfrågan från webben',
            'email_from': 'lead@example.com',
        }
        values.update(vals)
        return self.env['crm.lead'].create(values)


class TestLink(CrmGdprCase):

    def test_lead_can_be_linked(self):
        lead = self._lead(gdpr_inventory_id=self.inventory.id)
        self.assertEqual(lead.gdpr_inventory_id, self.inventory)

    def test_inventory_shows_its_leads(self):
        lead = self._lead(gdpr_inventory_id=self.inventory.id)
        self.assertIn(lead, self.inventory.lead_ids)
        self.inventory.invalidate_recordset(['lead_count'])
        self.assertEqual(self.inventory.lead_count, 1)

    def test_uncovered_lead_is_reported(self):
        lead = self._lead()
        self.assertTrue(lead.gdpr_uncovered)

    def test_covered_lead_is_not_reported(self):
        lead = self._lead(gdpr_inventory_id=self.inventory.id)
        self.assertFalse(lead.gdpr_uncovered)

    def test_lead_without_personal_data_is_not_reported(self):
        lead = self.env['crm.lead'].create({'name': 'Tom'})
        self.assertFalse(lead.gdpr_uncovered)

    def test_uncovered_lead_does_not_block_the_seller(self):
        """Design D1: the gap goes to the officer, never to the seller."""
        lead = self._lead()
        lead.write({'stage_id': self.env['crm.stage'].search([], limit=1).id})
        self.assertTrue(lead.exists())


class TestArticle14(CrmGdprCase):

    def test_deadline_is_one_month_after_creation(self):
        lead = self._lead()
        expected = lead.create_date.date() + timedelta(days=30)
        self.assertEqual(lead.art14_deadline, expected)

    def test_informed_lead_is_not_overdue(self):
        lead = self._lead()
        lead.action_mark_informed()
        self.assertTrue(lead.art14_informed)
        self.assertTrue(lead.art14_informed_date)
        self.assertFalse(lead.art14_overdue)

    def _age_lead(self, lead, days):
        """create_date is readonly in the ORM; age the row directly.

        A raw UPDATE does not fire the compute, so the stored fields are
        recomputed explicitly — that is what a nightly cron would do.
        """
        self.env.cr.execute(
            "UPDATE crm_lead SET create_date = %s WHERE id = %s",
            (fields.Datetime.now() - timedelta(days=days), lead.id))
        lead.invalidate_recordset(['create_date'])
        lead._compute_art14_deadline()
        lead._compute_art14_overdue()

    def test_overdue_when_the_deadline_has_passed(self):
        lead = self._lead()
        self._age_lead(lead, 45)
        self.assertTrue(lead.art14_overdue)

    def test_not_overdue_before_the_deadline(self):
        lead = self._lead()
        self.assertFalse(lead.art14_overdue)

    def test_inventory_counts_overdue_leads(self):
        lead = self._lead(gdpr_inventory_id=self.inventory.id)
        self._age_lead(lead, 45)
        self.inventory.invalidate_recordset(['overdue_lead_count'])
        self.assertEqual(self.inventory.overdue_lead_count, 1)


class TestLegitimateInterest(CrmGdprCase):

    def test_assessment_is_required_for_legitimate_interest(self):
        basis = self.env['gdpr.lawsection'].create({
            'name': 'Legitimate interest',
            'consent': False,
        })
        with self.assertRaises(UserError):
            self._create_inventory('Cold outreach', lawsection=basis)

    def test_assessment_satisfies_the_requirement(self):
        basis = self.env['gdpr.lawsection'].create({
            'name': 'Legitimate interest',
            'consent': False,
        })
        inventory = self._create_inventory(
            'Cold outreach', lawsection=basis,
            assessment='<p>Our interest: direct marketing. Her rights: opt-out '
                       'is one click. Ours prevails because the data is a '
                       'business address.</p>')
        self.assertTrue(inventory.legitimate_interest_assessment)

    def test_other_bases_need_no_assessment(self):
        inventory = self._create_inventory('Contract basis')
        self.assertFalse(inventory.legitimate_interest_assessment)


class TestBridgeScope(CrmGdprCase):

    def test_bridge_creates_no_inventory(self):
        before = self.env['gdpr.inventory'].search_count([])
        self._lead()
        self.assertEqual(self.env['gdpr.inventory'].search_count([]), before)

    def test_recipient_category_available_for_lead_sources(self):
        """Design D3: a lead supplier is a recipient CATEGORY, not a partner."""
        category = self.env['gdpr.recipient_category'].create({
            'name': 'Lead suppliers'})
        self.inventory.recipient_category_ids = [(6, 0, category.ids)]
        self.assertIn(category, self.inventory.recipient_category_ids)
