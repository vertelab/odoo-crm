# odoo-crm — gren 19.0

> **Portad från 20.0, 2026-12-14.** Grenen var tidigare tom (manifest och vyer
> utan källkod). Nu är den fylld från 20.0-baslinjen och grindarna är gröna.
>
> Portade: **15 moduler**, samma uppsättning som 20.0.

## Baseline

| | |
|---|---|
| Källa | `20.0` |
| Moduler | **15** |
| Grenar i repot | `12.0`, `13.0`, `14.0`, `16.0`, `17-wip_bolagsfakta`, `17.0`, `18.0`, `20.0`, `iammiracle/crm_linkedin`, `master`, `master10` |

## Moduler

- `crm_ai`
- `crm_allabolag`
- `crm_bolagsfakta`
- `crm_builtwith`
- `crm_campaign_addons`
- `crm_campaign_phase`
- `crm_campaign_phase_default_variant`
- `crm_campaign_product`
- `crm_campaign_supplier`
- `crm_enrich_base`
- `crm_enrich_crawlai`
- `crm_enrich_phonemail`
- `crm_fetchmail`
- `crm_lead_created_on`
- `crm_monitor`

## Blockerare

Inga beroenden saknas i Odoo 19-kärnan. Fem moduler kräver dock moduler från
**andra repon** som inte är porterade till 19.0 än — CI rapporterar dem som
miljöfel (ENV), inte som trasiga moduler:

| Modul | Saknar |
|---|---|
| `crm_ai`, `crm_enrich_crawlai` | `web_pwa_customize` (i `odoo-web`; `web_pwa_push` beror på den) |
| `crm_allabolag` | pip-paketet `allabolag` (i `partner_allabolag`) |
| `crm_builtwith` | pip-paketet `builtwith` (i `partner_builtwith`) |
| `crm_campaign_phase`, `crm_campaign_phase_default_variant` | `website_crm_campaign` |

De övriga **tio modulerna installerar** i Odoo 19.0.

**De fem 18.0-only-modulerna är medvetet inte portade:** `crm_campaign_vrtl`,
`crm_gdpr`, `crm_sni`, `crm_website_campaign`, `linkedin_contacts`.

## Nästa steg

Portering sker på `*-pfile`-maskin med versionsagnostisk kod
(`.p.py` / `.p.xml`). Se `/skill:odoo-pfiles`.
