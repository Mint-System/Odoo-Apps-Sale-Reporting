# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from pathlib import Path

from lxml import etree
from markupsafe import Markup

from odoo import fields, models
from odoo.exceptions import UserError
from odoo.tools.misc import file_path

EXPOWIN_PASSAR_NAMESPACE = "http://www.expowin.ch/fscms/res//ExpoWin"
EXPOWIN_PASSAR_DESCRIPTION_LINES = 5
EXPOWIN_PASSAR_DESCRIPTION_LENGTH = 35


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def generate_expowin_passar(self):
        """
        Attach/replace the ExpoWin Passar XML file on the order and notify the chatter.
        """
        self.ensure_one()
        root = self._create_expowin_passar_xml()
        errors = self._validate_expowin_passar_xml(root)

        self.env["ir.attachment"].search(
            [
                ("res_model", "=", self._name),
                ("res_id", "=", self.id),
                ("name", "=", "export_expowin_passar.xml"),
            ]
        ).sudo().unlink()

        self.env["ir.attachment"].create(
            {
                "name": "export_expowin_passar.xml",
                "raw": etree.tostring(
                    root,
                    xml_declaration=True,
                    encoding="UTF-8",
                    standalone=False,
                    pretty_print=True,
                ),
                "mimetype": "application/xml",
                "res_model": self._name,
                "res_id": self.id,
            }
        )

        body = self.env._("ExpoWin Export XML created")
        if errors:
            body += self.env._(
                "%(br)sThe generated XML file failed to pass the validation.%(br)s%(errors)s",
                br=Markup("<br/>"),
                errors=Markup("<br/>").join(Markup.escape(error) for error in errors),
            )
        self.message_post(body=body)

    def _create_expowin_passar_xml(self):
        """
        Return the ExpoWin Passar root node of the order.
        """
        self.ensure_one()
        if self.state not in ("sale", "done"):
            raise UserError(self.env._("Only confirmed sales orders can be exported."))

        root = etree.Element(
            self._expowin_tag("erpDocuments"),
            nsmap={
                "xsi": "http://www.w3.org/2001/XMLSchema-instance",
                "schemaLocation": f"{EXPOWIN_PASSAR_NAMESPACE}/XML_Importschnittstellenbeschreibung_v2.0.xsd",
                None: EXPOWIN_PASSAR_NAMESPACE,
            },
            schemaVersion="2.0",
        )
        document = etree.SubElement(root, self._expowin_tag("erpDocument"))
        document.append(self._prepare_expowin_order_header())
        document.append(self._prepare_expowin_order_items())
        document.append(self._prepare_expowin_order_packages())
        return root

    def _expowin_tag(self, tag):
        """
        Return ``tag`` as qualified name in the ExpoWin Passar namespace.
        """
        return etree.QName(EXPOWIN_PASSAR_NAMESPACE, tag)

    def _append_expowin_element(self, parent, tag, value):
        """
        Append ``tag`` to ``parent`` with ``value``, unless the value is empty.
        """
        if value is None or value is False or value == "":
            return
        element = etree.SubElement(parent, self._expowin_tag(tag))
        element.text = value if isinstance(value, str) else str(value)

    def _validate_expowin_passar_xml(self, root):
        """
        Validate the given XML root with the ExpoWin Passar XSD schema.

        :return: The list with every validation error, or an empty list when
            the XML is valid.
        """
        self.ensure_one()
        schema_file_path = file_path("sale_export_expowin_passar/data/XMLImportSchema_V2.0.xsd", check_exists=False)
        if not Path(schema_file_path).exists():
            return [self.env._("The validation schema could not be found.")]

        schema = etree.XMLSchema(etree.parse(schema_file_path))
        if schema.validate(root):
            return []
        return [error.message for error in schema.error_log]

    def _prepare_expowin_order_header(self):
        """
        Return the ``orderHeader`` node of the order.
        """
        self.ensure_one()
        order_header = etree.Element(self._expowin_tag("orderHeader"))
        self._append_expowin_element(order_header, "clientNumber", self.company_id.partner_id.ref)
        self._append_expowin_element(order_header, "invoiceNumber", self.name)
        self._append_expowin_element(order_header, "invoiceDate", fields.Date.to_string(self.date_order.date()))
        self._append_expowin_element(order_header, "orderNumber", self.name)
        order_header.append(self._prepare_expowin_address("invoiceReceiver", self.partner_invoice_id))
        order_header.append(self._prepare_expowin_address("goodsReceiver", self.partner_shipping_id))
        order_header.append(self._prepare_expowin_address("correspondence", self.partner_id))
        self._append_expowin_element(order_header, "deliveryDestination", self.partner_shipping_id.country_id.code)
        if self.incoterm.code:
            incoterm = etree.SubElement(order_header, self._expowin_tag("incoterm"))
            self._append_expowin_element(incoterm, "code", self.incoterm.code)
        self._append_expowin_element(order_header, "language", self._prepare_expowin_language_code())
        foreign_currency = etree.SubElement(order_header, self._expowin_tag("foreignCurrency"))
        self._append_expowin_element(foreign_currency, "code", self.currency_id.name)
        self._append_expowin_element(foreign_currency, "exchangeRate", round(self.currency_rate or 0.0, 6))
        etree.SubElement(order_header, self._expowin_tag("edecMessage"))
        return order_header

    def _prepare_expowin_address(self, tag, partner):
        """
        Return an address node of the order header for the given partner.
        """
        address = etree.Element(self._expowin_tag(tag))
        self._append_expowin_element(address, "addressNumber", partner.ref)
        self._append_expowin_element(address, "name1", partner.name)
        self._append_expowin_element(address, "street1", partner.street)
        self._append_expowin_element(address, "street2", partner.street2)
        self._append_expowin_element(address, "postalCode", partner.zip)
        self._append_expowin_element(address, "city", partner.city)
        self._append_expowin_element(address, "country", partner.country_id.code)
        return address

    def _prepare_expowin_language_code(self):
        """
        Return the two letter language code of the company contact.
        """
        self.ensure_one()
        lang = self.company_id.partner_id.lang or ""
        return lang.split("_")[0].upper()

    def _prepare_expowin_order_items(self):
        """
        Return the ``orderItems`` node with one item per sale line.
        """
        self.ensure_one()
        order_items = etree.Element(self._expowin_tag("orderItems"))
        for line in self.order_line.filtered(lambda sale_line: not sale_line.display_type):
            product = line.product_id
            single_net_mass = product.weight
            item = etree.SubElement(order_items, self._expowin_tag("orderItem"))
            self._append_expowin_element(item, "id", "10")
            self._append_expowin_element(item, "number", product.default_code)
            for index, description in enumerate(self._prepare_expowin_descriptions(product.display_name), start=1):
                self._append_expowin_element(item, f"description{index}", description)
            self._append_expowin_element(item, "origin", product.country_of_origin.code)
            self._append_expowin_element(item, "quantity", line.product_uom_qty)
            self._append_expowin_element(item, "measure", self._prepare_expowin_measure(line.product_uom_id))
            self._append_expowin_element(item, "quantityUnit", "1")
            self._append_expowin_element(item, "singleNetMass", single_net_mass)
            self._append_expowin_element(item, "netMass", line.product_uom_qty * single_net_mass)
            self._append_expowin_element(item, "singleValueForeignCurr", line.price_unit)
            self._append_expowin_element(item, "valueForeignCurr", line.price_subtotal)
            self._append_expowin_element(item, "tariffNumber", self._prepare_expowin_tariff_number(product.hs_code))
            edec_message = etree.SubElement(item, self._expowin_tag("edecMessage"))
            self._append_expowin_element(edec_message, "customsClearanceType", "1")
            self._append_expowin_element(edec_message, "commercialGood", "1")
        return order_items

    def _prepare_expowin_descriptions(self, description):
        """
        Split ``description`` over the five description nodes of the schema.

        Every node holds at most 35 characters. Only the nodes that carry text
        are returned and a longer description is cut to 5 x 35 characters.
        """
        description = (description or "").strip()
        lines = [
            description[start : start + EXPOWIN_PASSAR_DESCRIPTION_LENGTH].strip()
            for start in range(0, len(description), EXPOWIN_PASSAR_DESCRIPTION_LENGTH)
        ]
        del lines[EXPOWIN_PASSAR_DESCRIPTION_LINES:]
        while lines and not lines[-1]:
            lines.pop()
        return lines

    def _prepare_expowin_tariff_number(self, hs_code):
        """
        Return the HS code without points, as the schema expects an integer.

        ``1324.12.34`` becomes ``13241234``.
        """
        return (hs_code or "").replace(".", "")

    def _prepare_expowin_measure(self, uom):
        """
        Return the upper cased unit name, cut to the ten characters of the schema.

        ``Einheit(en)`` is shortened to ``Einheit``, so the cut does not leave
        an open parenthesis behind.
        """
        measure = uom.name.upper().replace("EINHEIT(EN)", "EINHEIT")
        return measure[:10]

    def _prepare_expowin_order_packages(self):
        """
        Return the ``orderPackages`` node with the total gross mass.
        """
        self.ensure_one()
        order_packages = etree.Element(self._expowin_tag("orderPackages"))
        order_package = etree.SubElement(order_packages, self._expowin_tag("orderPackage"))
        self._append_expowin_element(order_package, "grossMass", self.shipping_weight)
        return order_packages
