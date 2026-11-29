# -*- coding: utf-8 -*-
{
    'name': 'CRM: GDPR Bridge',
    'version': '18.0.1.0.0',
    'summary': 'Link leads to the processing activity that covers them, and '
               'trace Article 14 information.',
    'category': 'Sales/CRM',
    'description': """
CRM: GDPR Bridge
================

A lead is not a customer. The person did not choose to become a data subject —
her details arrived from a form, a list, or a partner who sold them. Article 14
is stricter than Article 13 for exactly that reason: when the data did not come
from the person, she must be told within one month.

Three links, and one obligation:

- **Lead → inventory.** Which processing activity covers this lead.
- **Lead source → recipient category.** Article 30.1(d) asks for *categories*
  of recipients, not named ones, so a lead supplier becomes a category.
- **Legitimate interest.** Where Article 6.1(f) is the basis, the balancing
  test is recorded on the inventory.
- **Article 14.** Whether the person was informed, and when.

Nothing here blocks a seller. A lead without a covering inventory is reported
to the GDPR officer, not enforced on the person doing the work — a system that
stops the work gets worked around.
""",
    'author': 'Vertel Sverige AB',
    'website': 'https://vertel.se/apps/odoo-crm/crm_gdpr',
    'license': 'AGPL-3',
    'depends': [
        'crm',
        'gdpr_inventory',
    ],
    'data': [
        'views/crm_lead_views.xml',
        'views/gdpr_inventory_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
