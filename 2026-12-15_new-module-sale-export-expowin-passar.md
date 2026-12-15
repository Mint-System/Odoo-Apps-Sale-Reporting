---
commit_ref: 1224fb04456da9f2f6106df7ec0175b0448b90d4
title: "New module Sale Export ExpoWin Passar"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a278c7-5fe6-73ab-afeb-7b10c3cc31e4
action: implement
state: completed
date_completed: 2026-12-15
harness: Pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 428955
output_tokens: 81454
---

# New module Sale Export ExpoWin Passar

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

I want you to create a new module with the following specifications. The module `sale_export_expowin_passar` has been initialized in `addons/sale_reporting`.

Also include extremely concise test instructions. Look into other modules within the addons folder for comparison.

### Specification
Name: sale_export_expowin_passar\
Depends: sale, stock, delivery\
Version: 20.0\
Summary: Create ExpoWin Passar importable xml file.\
Repo: addons/sale_reporting

- Add a helper function to `sale.order`, which creates the xml file. Public method `generate_expowin_passar` and private `_create_expowin_passar_xml_file`
- Add a function that posts the created xml file as an attachment in the chatter. Filename: `export_expowin_passar.xml`
- Add a button in header of sale order form that calls the function `generate_expowin_passar`. Button-String: `ExpoWin Export`

For the xml file generation use the python package `lxml.etree` (analog `website_blog_rss_feed`).
Create a mapping of the available fields in the sale order and the fields needed in the XML file, using the example xml files, schema file and pdf description in `Odoo Vanora AG Shared/Input/ExpoWin`.

The Field mapping is limited to the fields present in the example XML files and only fields that map to `sale.order`, `sale.order.line` or `sale.order.line:product_id` are included. Others are mentioned below. The ones that are not mentioned here can be ignored.

## Fieldmapping

| Feld in XML                     | Feld in Odoo                                 | Beschreibung                                                                                 |
| ------------------------------- | -------------------------------------------- | -------------------------------------------------------------------------------------------- |
| invoiceReceiver/Addressnumber   | sale_order.partner_invoice_id.ref            | Rechnungsadresse                                                                             |
| invoiceReceiver/name1           | sale_order.partner_invoice_id.name           |                                                                                              |
| invoiceReceiver/street1         | sale_order.partner_invoice_id.street         |                                                                                              |
| invoiceReceiver/street2         | sale_order.partner_invoice_id.street2        |                                                                                              |
| invoiceReceiver/postalCode      | sale_order.partner_invoice_id.zip            |                                                                                              |
| invoiceReceiver/City            | sale_order.partner_invoice_id.city           |                                                                                              |
| invoiceReceiver/Country         | sale_order.partner_invoice_id.country        |                                                                                              |
| goodsReceiver/Addressnumber     | sale_order.partner_shipping_id.ref           | Lieferadresse                                                                                |
| goodsReceiver/name1             | sale_order.partner_shipping_id.name          |                                                                                              |
| goodsReceiver/street1           | sale_order.partner_shipping_id.street        |                                                                                              |
| goodsReceiver/street2           | sale_order.partner_shipping_id.street2       |                                                                                              |
| goodsReceiver/postalCode        | sale_order.partner_shipping_id.zip           |                                                                                              |
| goodsReceiver/City              | sale_order.partner_shipping_id.city          |                                                                                              |
| goodsReceiver/Country           | sale_order.partner_shipping_id.country       |                                                                                              |
| correspondence/Addressnumber    | sale_order.partner_id.ref                    | Hauptadresse                                                                                 |
| correspondence/name1            | sale_order.partner_id.name                   |                                                                                              |
| correspondence/street1          | sale_order.partner_id.street                 |                                                                                              |
| correspondence/street2          | sale_order.partner_id.street2                |                                                                                              |
| correspondence/postalCode       | sale_order.partner_id.zip                    |                                                                                              |
| correspondence/City             | sale_order.partner_id.city                   |                                                                                              |
| correspondence/Country          | sale_order.partner_id.country                |                                                                                              |
| clientNumber                    | sale_order.company_id.partner_id.ref         | Clientnummer. Immer '001' in Beispiele                                                       |
| invoiceNumber                   | sale_order.name                              | Rechnungsnummer = Ordernummer                                                                |
| invoiceDate                     | sale_order.date_order                        | Rechnungsdatum = Orderdatum                                                                  |
| orderNumber                     | sale_order.name                              | Ordernummer                                                                                  |
| deliveryDestination             | sale_order.partner_shipping_id.country       | Zielland                                                                                     |
| incoterm/code                   | sale_order.incoterm                          | Incoterm                                                                                     |
| language                        | sale_order.company_id.partner_id.lang        | Sprache. Für Vanora ist das verlinkte Feld "de_CH" statt "DE".                               |
| edecMessage                     | ""                                           | Das ist eine Kategorie, die leer ist in den Beispielen. Das ist wahrscheinlich erforderlich. |
| foreignCurrency/code            | sale_order.currency_id                       | Währung Code. Wird in Preisliste gesetzt                                                     |
| foreignCurrency/exchangeRate    | sale_order.currency_rate                     | Währung Rate. Wird in Preisliste gesetzt                                                     |
| Item/id                         | "10"                                         | Immer "10" in Beispiele                                                                      |
| Item/number                     | sale_order_line.product_id.default_code      | Produkt nummer                                                                               |
| Item/description1               | sale_order_line.product_id.description_sale  | Productbeschreibung                                                                          |
| Item/origin                     | sale_order_line.product_id.country_of_origin | Herkunftland                                                                                 |
| Item/quantity                   | sale_order_line.product_uom_qty              | Menge                                                                                        |
| Item/measure                    | sale_order_line.product_uom_id               | UOM                                                                                          |
| Item/quantityUnit               | "1"                                          | Unklar was damit gemeint ist, keine Angaben in Dokumentation.                                |
| Item/singleNetMass              | sale_order_line.product_id.weight            | Einzelgewicht                                                                                |
| Item/singleValueForeignCurr     | sale_order_line.price_unit                   | Einzelpreis                                                                                  |
| Item/valueForeignCurr           | sale_order_line.price_total                  | Total von Verkaufszeile                                                                      |
| Item/tariffNumber               | sale_order_line.product_id.hs_code           | Tariff                                                                                       |
| Item/e-dec/customsClearanceType | "1"                                          | Sendungstyp<br>Standardsendung ist "1" - andere (z.B. Reparatur) hat ein anderes Nummer.     |
| Item/e-dec/commercialGood       | "1"                                          | Boolean für Kommerzielle Sendung.<br>Immer "1" in Beispiele.                                 |
| Package/grossMass               | sale_order.shipping_weight                   | Gesamtes Gewicht                                                                             |

| **Nicht zugewiesenes Feld** | **Grund**                                                                                                           |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Adresse/name2               | Kein zweites Name Feld in Odoo. Das könnte Betriebsname sein.                                                       |
| Item/netMass                | Masse pro Verkaufszeile. Dieses ist nicht in Odoo gespeichert. Das muss berechnet werden (quantity * singleNetMass) |
| Item/description2           | Description1 kann mehere Zeile enthalten. Das könnte noch ein Feld sein wo andere Informationen gespeichert werden. |
| Item/edec/vocQuantity       | Anteil 'Volatile Organic Compounds'. Das ist ein Spezialfeld und muss hinzugefügt werden.                           |
| Package/id                  | Nicht in Odoo vorhanden.                                                                                            |
| Package/description         | Beschreibung. In Beispiele entweder "Container" oder "Paket".                                                       |
| Package/quantity            | Menge von Paketen. Nicht in Odoo vorhanden.                                                                         |
| Package/type                | Pakettyp "CN", "PC" oder "CT" ("Container", "Paket" and "Karton"). Nicht in Odoo vorhanden.                         |



## Worklog

Implemented `sale_export_expowin_passar` in `addons/sale_reporting`.

- `generate_expowin_passar` creates the XML and posts it in the chatter as `export_expowin_passar.xml`.
- `_create_expowin_passar_xml_file` builds the file with `lxml.etree` (namespace `http://www.expowin.ch/fscms/res//ExpoWin`, schema version `2.0`, UTF-8) and refuses unconfirmed orders.
- Helper methods per node: order header, addresses, language, items, origin, measure and packages.
- The chatter button `ExpoWin Export` is added to the sale order form header, visible for confirmed and done orders.
- `tests/TEST_INSTRUCTIONS.rst` holds the manual test steps.

Remarks on the mapping:

- `language` is derived from the company contact language, `de_CH` becomes `DE`.
- `measure` is the line UoM name, upper cased. A missing translation falls back to the name held in the UoM cache.
- `netMass` is computed as `quantity * product.weight`.
- `origin` uses `product.country_of_origin.code`; `delivery` is a dependency, so `stock_delivery` provides the field.
- `orderPackages` is independent from the delivery. It always holds one `orderPackage` with `grossMass` from `sale_order.shipping_weight` and nothing else.
- Elements with an empty value are left out, as in the examples. A `0` or `0.0` is a real value and is kept. The `edecMessage` containers are always written, empty where they have no content. `incoterm` and `foreignCurrency` are only written with a code, because the schema requires that child.
- The generated file was validated against `XMLImportSchema_V2.0.xsd` with and without packages.
- `schemaVersion` is `2.0` and the schema location points to the v2.0 file, as stated by the XSD. The example files still carry `1.6` because they are older exports; the XSD pattern accepts both, so validating against it does not reveal the difference.
- The file is UTF-8 without BOM, like the ISO 20022 export of `account_iso20022` and the Odoo standard.

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.

## Changelog

- New module `sale_export_expowin_passar` with the `ExpoWin Export` button on confirmed sale orders.
- Generates `export_expowin_passar.xml` and posts it in the chatter.
- Uses schema version `2.0` and UTF-8, matching the schema in the input folder and the Odoo standard.
- Empty values are left out; `0` is kept. `edecMessage` is always written.
- `orderPackages` carries only `grossMass` from `sale_order.shipping_weight`.
