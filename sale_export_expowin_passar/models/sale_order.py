# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from lxml import etree

from odoo import fields, models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def generate_expowin_passar(self):
        """Post the ExpoWin Passar XML file of the order in the chatter."""
        self.ensure_one()
        xml_file = self._create_expowin_passar_xml_file()
        attachment = self.env["ir.attachment"].create(
            {
                "name": "export_expowin_passar.xml",
                "raw": xml_file,
                "mimetype": "application/xml",
                "res_model": self._name,
                "res_id": self.id,
            }
        )
        self.message_post(
            body=self.env._(
                "ExpoWin Passar export created: %(filename)s",
                filename=attachment.name,
            ),
            attachment_ids=attachment.ids,
        )

    def _create_expowin_passar_xml_file(self):
        """Return the ExpoWin Passar import file of the order as bytes."""
        self.ensure_one()
        if self.state not in ("sale", "done"):
            raise UserError(self.env._("Only confirmed sales orders can be exported."))

        root = etree.Element(
            "erpDocuments",
            nsmap={
                "xsi": "http://www.w3.org/2001/XMLSchema-instance",
                "schemaLocation": "http://www.expowin.ch/fscms/res//ExpoWin/XML_Importschnittstellenbeschreibung_v2.0.xsd",
                None: "http://www.expowin.ch/fscms/res//ExpoWin",
            },
            schemaVersion="2.0",
        )
        document = etree.SubElement(root, "erpDocument")
        document.append(self._prepare_expowin_order_header())
        document.append(self._prepare_expowin_order_items())
        document.append(self._prepare_expowin_order_packages())
        return etree.tostring(
            root,
            xml_declaration=True,
            encoding="UTF-8",
            standalone=False,
            pretty_print=True,
        )

    def _prepare_expowin_order_header(self):
        """Return the ``orderHeader`` node of the order."""
        self.ensure_one()
        order_header = etree.Element("orderHeader")
        self._append_expowin_element(order_header, "clientNumber", self.company_id.partner_id.ref)
        self._append_expowin_element(order_header, "invoiceNumber", self.name)
        self._append_expowin_element(order_header, "invoiceDate", fields.Date.to_string(self.date_order.date()))
        self._append_expowin_element(order_header, "orderNumber", self.name)
        order_header.append(self._prepare_expowin_address("invoiceReceiver", self.partner_invoice_id))
        order_header.append(self._prepare_expowin_address("goodsReceiver", self.partner_shipping_id))
        order_header.append(self._prepare_expowin_address("correspondence", self.partner_id))
        self._append_expowin_element(
            order_header, "deliveryDestination", self.partner_shipping_id.country_id.code
        )
        if self.incoterm.code:
            incoterm = etree.SubElement(order_header, "incoterm")
            self._append_expowin_element(incoterm, "code", self.incoterm.code)
        self._append_expowin_element(order_header, "language", self._prepare_expowin_language_code())
        foreign_currency = etree.SubElement(order_header, "foreignCurrency")
        self._append_expowin_element(foreign_currency, "code", self.currency_id.name)
        self._append_expowin_element(
            foreign_currency, "exchangeRate", round(self.currency_rate or 0.0, 6)
        )
        etree.SubElement(order_header, "edecMessage")
        return order_header

    def _prepare_expowin_address(self, tag, partner):
        """Return an address node of the order header for the given partner."""
        address = etree.Element(tag)
        self._append_expowin_element(address, "addressNumber", partner.ref)
        self._append_expowin_element(address, "name1", partner.name)
        self._append_expowin_element(address, "street1", partner.street)
        self._append_expowin_element(address, "street2", partner.street2)
        self._append_expowin_element(address, "postalCode", partner.zip)
        self._append_expowin_element(address, "city", partner.city)
        self._append_expowin_element(address, "country", partner.country_id.code)
        return address

    def _prepare_expowin_language_code(self):
        """Return the two letter language code of the company contact."""
        self.ensure_one()
        lang = self.company_id.partner_id.lang or ""
        return lang.split("_")[0].upper()

    def _prepare_expowin_order_items(self):
        """Return the ``orderItems`` node with one item per sale line."""
        self.ensure_one()
        order_items = etree.Element("orderItems")
        for line in self.order_line.filtered(lambda sale_line: not sale_line.display_type):
            product = line.product_id
            single_net_mass = product.weight
            item = etree.SubElement(order_items, "orderItem")
            self._append_expowin_element(item, "id", "10")
            self._append_expowin_element(item, "number", product.default_code)
            self._append_expowin_element(item, "description1", product.description_sale or line.name)
            self._append_expowin_element(item, "origin", product.country_of_origin.code)
            self._append_expowin_element(item, "quantity", line.product_uom_qty)
            self._append_expowin_element(item, "measure", line.product_uom_id.name.upper())
            self._append_expowin_element(item, "quantityUnit", "1")
            self._append_expowin_element(item, "singleNetMass", single_net_mass)
            self._append_expowin_element(item, "netMass", line.product_uom_qty * single_net_mass)
            self._append_expowin_element(item, "singleValueForeignCurr", line.price_unit)
            self._append_expowin_element(item, "valueForeignCurr", line.price_subtotal)
            self._append_expowin_element(item, "tariffNumber", product.hs_code)
            edec_message = etree.SubElement(item, "edecMessage")
            self._append_expowin_element(edec_message, "customsClearanceType", "1")
            self._append_expowin_element(edec_message, "commercialGood", "1")
        return order_items

    def _prepare_expowin_order_packages(self):
        """Return the ``orderPackages`` node with the total gross mass."""
        self.ensure_one()
        order_packages = etree.Element("orderPackages")
        order_package = etree.SubElement(order_packages, "orderPackage")
        self._append_expowin_element(order_package, "grossMass", self.shipping_weight)
        return order_packages

    def _append_expowin_element(self, parent, tag, value):
        """Append ``tag`` to ``parent`` with ``value``, unless the value is empty.
        """
        if value is None or value is False or value == "":
            return
        etree.SubElement(parent, tag).text = value if isinstance(value, str) else str(value)
