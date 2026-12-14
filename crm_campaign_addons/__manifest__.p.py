# Copyright (C) 2025 Vertel Sverige AB (<https://vertel.se>).
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    'name': 'CRM Campaign',
    'version': '1.0.0',
    'category': 'Marketing/Campaigns',
    'summary': 'Campaign management for CRM with objects, calendar, and Gantt.',
    'description': '''
CRM Campaign
============

    Campaign management for CRM with objects, calendar, and Gantt.

    Features:

        - UI Integration: Extends 1 view(s) in the Odoo interface.
    ''',
    'author': 'Vertel Sverige AB',
    'website': 'https://vertel.se/apps/odoo-crm/crm_campaign_addons',
    'license': 'AGPL-3',
    'depends': ['crm', 'web_gantt_ce'],
    'data': [
        # #if VERSION >= "20.0"
        'security/ir.access.csv',
        # #else
        'security/ir.model.access.csv',
        # #endif
        'views/crm_campaign_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
