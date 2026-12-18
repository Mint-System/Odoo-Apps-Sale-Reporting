# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

"""Standalone test script for the ExpoWin Passar export.

The functions of ``models/sale_order.py`` are copied one by one, so a single
method can be pasted over its function here. The first parameter is the sale
order object instead of ``self``. The Odoo API the model uses is replaced by its
plain equivalent: ``ensure_one`` is dropped, ``self.env._`` is a plain string
and ``fields.Date.to_string`` becomes ``date().isoformat()``.

The order, its partners, lines and products are plain ``SimpleNamespace``
objects built by ``make_sale_order()``.

Run with::

    python tests/test_expowin_passar.py
"""

import datetime
from pathlib import Path
from types import SimpleNamespace

from lxml import etree

EXPOWIN_PASSAR_NAMESPACE = "http://www.expowin.ch/fscms/res//ExpoWin"
EXPOWIN_PASSAR_DESCRIPTION_LINES = 5
EXPOWIN_PASSAR_DESCRIPTION_LENGTH = 35
SCHEMA_PATH = Path(__file__).resolve().parent.parent / "data" / "XMLImportSchema_V2.0.xsd"


##############################
##### content of models ######
##############################


def _create_expowin_passar_xml(self):
    """
    Return the ExpoWin Passar root node of the order.
    """
    if self.state not in ("sale", "done"):
        raise ValueError("Only confirmed sales orders can be exported.")

    root = etree.Element(
        _expowin_tag("erpDocuments"),
        nsmap={
            "xsi": "http://www.w3.org/2001/XMLSchema-instance",
            "schemaLocation": f"{EXPOWIN_PASSAR_NAMESPACE}/XML_Importschnittstellenbeschreibung_v2.0.xsd",
            None: EXPOWIN_PASSAR_NAMESPACE,
        },
        schemaVersion="2.0",
    )
    document = etree.SubElement(root, _expowin_tag("erpDocument"))
    document.append(_prepare_expowin_order_header(self))
    document.append(_prepare_expowin_order_items(self))
    document.append(_prepare_expowin_order_packages(self))
    return root


def _expowin_tag(tag):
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
    element = etree.SubElement(parent, _expowin_tag(tag))
    element.text = value if isinstance(value, str) else str(value)


def _validate_expowin_passar_xml(self, root):
    """
    Validate the given XML root with the ExpoWin Passar XSD schema.

    :return: The list with every validation error, or an empty list when the
        XML is valid.
    """
    if not SCHEMA_PATH.exists():
        return ["The validation schema could not be found."]

    schema = etree.XMLSchema(etree.parse(str(SCHEMA_PATH)))
    if schema.validate(root):
        return []
    # ``schema.error_log`` holds every error, while the exception raised by
    # ``assertValid`` only carries the first one in its message.
    return [error.message for error in schema.error_log]


def _prepare_expowin_order_header(self):
    """
    Return the ``orderHeader`` node of the order.
    """
    order_header = etree.Element(_expowin_tag("orderHeader"))
    _append_expowin_element(self, order_header, "clientNumber", self.company_id.partner_id.ref)
    _append_expowin_element(self, order_header, "invoiceNumber", self.name)
    _append_expowin_element(self, order_header, "invoiceDate", self.date_order.date().isoformat())
    _append_expowin_element(self, order_header, "orderNumber", self.name)
    order_header.append(_prepare_expowin_address(self, "invoiceReceiver", self.partner_invoice_id))
    order_header.append(_prepare_expowin_address(self, "goodsReceiver", self.partner_shipping_id))
    order_header.append(_prepare_expowin_address(self, "correspondence", self.partner_id))
    _append_expowin_element(self, order_header, "deliveryDestination", self.partner_shipping_id.country_id.code)
    if self.incoterm.code:
        incoterm = etree.SubElement(order_header, _expowin_tag("incoterm"))
        _append_expowin_element(self, incoterm, "code", self.incoterm.code)
    _append_expowin_element(self, order_header, "language", _prepare_expowin_language_code(self))
    foreign_currency = etree.SubElement(order_header, _expowin_tag("foreignCurrency"))
    _append_expowin_element(self, foreign_currency, "code", self.currency_id.name)
    _append_expowin_element(self, foreign_currency, "exchangeRate", round(self.currency_rate or 0.0, 6))
    etree.SubElement(order_header, _expowin_tag("edecMessage"))
    return order_header


def _prepare_expowin_address(self, tag, partner):
    """
    Return an address node of the order header for the given partner.
    """
    address = etree.Element(_expowin_tag(tag))
    _append_expowin_element(self, address, "addressNumber", partner.ref)
    _append_expowin_element(self, address, "name1", partner.name)
    _append_expowin_element(self, address, "street1", partner.street)
    _append_expowin_element(self, address, "street2", partner.street2)
    _append_expowin_element(self, address, "postalCode", partner.zip)
    _append_expowin_element(self, address, "city", partner.city)
    _append_expowin_element(self, address, "country", partner.country_id.code)
    return address


def _prepare_expowin_language_code(self):
    """
    Return the two letter language code of the company contact.
    """
    lang = self.company_id.partner_id.lang or ""
    return lang.split("_")[0].upper()


def _prepare_expowin_order_items(self):
    """
    Return the ``orderItems`` node with one item per sale line.
    """
    order_items = etree.Element(_expowin_tag("orderItems"))
    for line in self.order_line.filtered(lambda sale_line: not sale_line.display_type):
        product = line.product_id
        single_net_mass = product.weight
        item = etree.SubElement(order_items, _expowin_tag("orderItem"))
        _append_expowin_element(self, item, "id", "10")
        _append_expowin_element(self, item, "number", product.default_code)
        for index, description in enumerate(_prepare_expowin_descriptions(product.display_name), start=1):
            _append_expowin_element(self, item, f"description{index}", description)
        _append_expowin_element(self, item, "origin", product.country_of_origin.code)
        _append_expowin_element(self, item, "quantity", line.product_uom_qty)
        _append_expowin_element(self, item, "measure", _prepare_expowin_measure(line.product_uom_id))
        _append_expowin_element(self, item, "quantityUnit", "1")
        _append_expowin_element(self, item, "singleNetMass", single_net_mass)
        _append_expowin_element(self, item, "netMass", line.product_uom_qty * single_net_mass)
        _append_expowin_element(self, item, "singleValueForeignCurr", line.price_unit)
        _append_expowin_element(self, item, "valueForeignCurr", line.price_subtotal)
        _append_expowin_element(self, item, "tariffNumber", _prepare_expowin_tariff_number(product.hs_code))
        edec_message = etree.SubElement(item, _expowin_tag("edecMessage"))
        _append_expowin_element(self, edec_message, "customsClearanceType", "1")
        _append_expowin_element(self, edec_message, "commercialGood", "1")
    return order_items


def _prepare_expowin_descriptions(description):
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


def _prepare_expowin_tariff_number(hs_code):
    """
    Return the HS code without points, as the schema expects an integer.

    ``1324.12.34`` becomes ``13241234``.
    """
    return (hs_code or "").replace(".", "")


def _prepare_expowin_measure(uom):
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
    order_packages = etree.Element(_expowin_tag("orderPackages"))
    order_package = etree.SubElement(order_packages, _expowin_tag("orderPackage"))
    _append_expowin_element(self, order_package, "grossMass", self.shipping_weight)
    return order_packages


#################
##### Tests #####
#################

Q = f"{{{EXPOWIN_PASSAR_NAMESPACE}}}"


def make_record(**values):
    """
    Return a record stand-in, a country code becomes a ``country_id`` record.
    """
    for name, value in values.items():
        if name.endswith("_id") and isinstance(value, str):
            values[name] = SimpleNamespace(code=value)
    # Every sale line carries a `display_type`, `False` for a regular line.
    return SimpleNamespace(display_type=False, **values)


class RecordSet(list):
    """
    Stand-in for a recordset, supporting the ``filtered`` method.
    """

    def filtered(self, predicate):
        return RecordSet(line for line in self if predicate(line))


def make_partner(ref, name, street, zip_code, city, country):
    return make_record(
        ref=ref,
        name=name,
        street=street,
        street2="",
        zip=zip_code,
        city=city,
        country_id=country,
    )


def make_sale_order(**overrides):
    """
    Return a sale order with a valid ExpoWin Passar payload.

    Pass ``company_id``, ``incoterm``, ``state`` or ``order_line`` to build a
    payload that breaks the schema.
    """
    values = {
        "state": "sale",
        "name": "S00001",
        "date_order": datetime.datetime(2026, 2, 17, 9, 30, tzinfo=datetime.UTC),
        "currency_id": make_record(name="EUR"),
        "currency_rate": 0.9512345678,
        "incoterm": make_record(code="DAP"),
        "shipping_weight": 12.5,
        "company_id": make_record(
            partner_id=make_record(
                ref="001", name="Mint System GmbH", street="Neuhofstrasse 5a", zip="6340", city="Baar", lang="de_CH"
            ),
        ),
        "partner_invoice_id": make_partner("1001", "Mint System GmbH", "Neuhofstrasse 5a", "6340", "Baar", "CH"),
        "partner_shipping_id": make_partner("1002", "Kunde AG", "Hauptstrasse 1", "8000", "Zürich", "CH"),
        "partner_id": make_partner("1003", "Einkauf AG", "Hauptstrasse 1", "8000", "Zürich", "CH"),
        "order_line": RecordSet(
            [
                make_record(
                    name="Passar Lizenz",
                    product_uom_id=make_record(name="Einheit(en)"),
                    product_uom_qty=2.0,
                    price_unit=250.0,
                    price_subtotal=500.0,
                    product_id=make_record(
                        default_code="PAS-001",
                        display_name="Passar Lizenz",
                        country_of_origin=make_record(code="CH"),
                        weight=0.5,
                        hs_code="8523.49.10",
                    ),
                ),
                make_record(
                    name="Support",
                    product_uom_id=make_record(name="Stunde"),
                    product_uom_qty=1.5,
                    price_unit=120.0,
                    price_subtotal=180.0,
                    product_id=make_record(
                        default_code="SUP-001",
                        display_name="Support",
                        country_of_origin=make_record(code="CH"),
                        weight=0.0,
                        hs_code="",
                    ),
                ),
            ]
        ),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def text_of(root, xpath):
    """
    Return the text of the single node found with ``xpath``.
    """
    nodes = root.xpath(xpath, namespaces={"e": EXPOWIN_PASSAR_NAMESPACE})
    return nodes[0].text if nodes else None


def report(label, cases):
    """
    Print every case of ``label`` and whether all of them match.
    """
    passed = all(outcome == expected for _, outcome, expected in cases)
    print(f"{passed} - {label}")
    for description, outcome, expected in cases:
        if outcome != expected:
            print(f"    failed: {description}: expected {expected!r}, got {outcome!r}")


def test_valid_order():
    print("\nTesting a valid sale order")
    order = make_sale_order()
    root = _create_expowin_passar_xml(order)
    item = "(//e:orderItem)[1]"

    report(
        "valid order",
        [
            ("root tag is erpDocuments", root.tag, f"{Q}erpDocuments"),
            ("schemaVersion attribute", root.get("schemaVersion"), "2.0"),
            ("header clientNumber", text_of(root, "//e:orderHeader/e:clientNumber"), "001"),
            ("header invoiceNumber", text_of(root, "//e:orderHeader/e:invoiceNumber"), "S00001"),
            ("header invoiceDate", text_of(root, "//e:orderHeader/e:invoiceDate"), "2026-02-17"),
            ("header deliveryDestination", text_of(root, "//e:orderHeader/e:deliveryDestination"), "CH"),
            ("header incoterm code", text_of(root, "//e:orderHeader/e:incoterm/e:code"), "DAP"),
            ("header language", text_of(root, "//e:orderHeader/e:language"), "DE"),
            ("header foreign currency", text_of(root, "//e:orderHeader/e:foreignCurrency/e:code"), "EUR"),
            (
                "header exchange rate rounded",
                text_of(root, "//e:orderHeader/e:foreignCurrency/e:exchangeRate"),
                "0.951235",
            ),
            (
                "invoiceReceiver name1",
                text_of(root, "//e:orderHeader/e:invoiceReceiver/e:name1"),
                "Mint System GmbH",
            ),
            ("correspondence city", text_of(root, "//e:orderHeader/e:correspondence/e:city"), "Zürich"),
            ("two order items", len(root.xpath("//e:orderItem", namespaces={"e": EXPOWIN_PASSAR_NAMESPACE})), 2),
            ("item number", text_of(root, f"{item}/e:number"), "PAS-001"),
            ("item description1", text_of(root, f"{item}/e:description1"), "Passar Lizenz"),
            (
                "short description has no second line",
                root.xpath(f"{item}/e:description2", namespaces={"e": EXPOWIN_PASSAR_NAMESPACE}),
                [],
            ),
            ("item measure cut to ten chars", text_of(root, f"{item}/e:measure"), "EINHEIT"),
            ("item origin", text_of(root, f"{item}/e:origin"), "CH"),
            ("item netMass", text_of(root, f"{item}/e:netMass"), "1.0"),
            ("item tariffNumber", text_of(root, f"{item}/e:tariffNumber"), "85234910"),
            ("item edecMessage", text_of(root, f"{item}/e:edecMessage/e:commercialGood"), "1"),
            (
                "item without tariffNumber omits the node",
                root.xpath("(//e:orderItem)[2]/e:tariffNumber", namespaces={"e": EXPOWIN_PASSAR_NAMESPACE}),
                [],
            ),
            ("package grossMass", text_of(root, "//e:orderPackage/e:grossMass"), "12.5"),
            ("xml is valid", _validate_expowin_passar_xml(order, root), []),
        ],
    )
    print(etree.tostring(root, pretty_print=True, encoding="unicode"))


def test_invalid_orders():
    print("\nTesting invalid sale orders")

    long_hs_code_line = RecordSet(
        [
            make_record(
                name="Lizenz",
                product_uom_id=make_record(name="Stunde"),
                product_uom_qty=1.0,
                price_unit=10.0,
                price_subtotal=10.0,
                product_id=make_record(
                    default_code="PAS-001",
                    display_name="Lizenz",
                    country_of_origin=make_record(code="CH"),
                    weight=1.0,
                    hs_code="852349101",
                ),
            )
        ]
    )

    cases = [
        (
            "client number longer than three characters",
            make_sale_order(
                company_id=make_record(
                    partner_id=make_record(ref="0001", name="Mint System GmbH", lang="de_CH"),
                )
            ),
        ),
        (
            "delivery destination with a lower case country code",
            make_sale_order(
                partner_shipping_id=make_partner("1002", "Kunde AG", "Hauptstrasse 1", "8000", "Zürich", "ch")
            ),
        ),
        ("incoterm with a two letter code", make_sale_order(incoterm=make_record(code="DA"))),
        ("hs code with more than eight digits", make_sale_order(order_line=long_hs_code_line)),
    ]

    report(
        "invalid orders",
        [
            (label, _validate_expowin_passar_xml(order, _create_expowin_passar_xml(order)) != [], True)
            for label, order in cases
        ],
    )
    assert_all_errors_are_reported()


def assert_all_errors_are_reported():
    """A single order with several schema errors returns every error."""
    print("\nTesting that every validation error is reported")
    order = make_sale_order(
        company_id=make_record(
            partner_id=make_record(ref="0001", name="Mint System GmbH", lang="xx_XX"),
        ),
        partner_shipping_id=make_partner("1002", "Kunde AG", "Hauptstrasse 1", "8000", "Zürich", "ch"),
        incoterm=make_record(code="DA"),
    )
    errors = _validate_expowin_passar_xml(order, _create_expowin_passar_xml(order))
    report(
        "every validation error",
        [
            ("more than one error is returned", len(errors) > 1, True),
            ("errors are strings", all(isinstance(error, str) for error in errors), True),
        ],
    )
    for error in errors:
        print(f"  - {error}")


def test_unconfirmed_order():
    print("\nTesting an unconfirmed sale order")
    order = make_sale_order(state="draft")
    try:
        _create_expowin_passar_xml(order)
    except ValueError as error:
        print(f"{True} - draft order is rejected: {error}")
        return
    print(f"{False} - draft order was exported, expected a UserError")


def test_descriptions():
    print("\nTesting the description lines")
    reports = [
        ("empty description gives no line", _prepare_expowin_descriptions(""), []),
        ("short description gives one line", _prepare_expowin_descriptions("Passar Lizenz"), ["Passar Lizenz"]),
        (
            "35 characters still fit one line",
            _prepare_expowin_descriptions("A" * 35),
            ["A" * 35],
        ),
        (
            "36 characters need two lines",
            _prepare_expowin_descriptions("A" * 36),
            ["A" * 35, "A"],
        ),
        (
            "five lines are filled",
            _prepare_expowin_descriptions("A" * 175),
            ["A" * 35] * 5,
        ),
        (
            "description longer than 175 characters is cut",
            _prepare_expowin_descriptions("A" * 200),
            ["A" * 35] * 5,
        ),
        (
            "trailing spaces do not create an empty line",
            _prepare_expowin_descriptions("A" * 35 + "   "),
            ["A" * 35],
        ),
    ]
    report("description lines", [(label, outcome, expected) for label, outcome, expected in reports])

    order = make_sale_order(
        order_line=RecordSet(
            [
                make_record(
                    name="Lizenz",
                    product_uom_id=make_record(name="Stunde"),
                    product_uom_qty=1.0,
                    price_unit=10.0,
                    price_subtotal=10.0,
                    product_id=make_record(
                        default_code="PAS-001",
                        display_name="Passar Lizenz mit einem sehr langen Produktnamen",
                        country_of_origin=make_record(code="CH"),
                        weight=1.0,
                        hs_code="85234910",
                    ),
                )
            ]
        )
    )
    root = _create_expowin_passar_xml(order)
    item = "(//e:orderItem)[1]"
    descriptions = [
        text_of(root, f"{item}/e:description{index}") for index in range(1, EXPOWIN_PASSAR_DESCRIPTION_LINES + 1)
    ]
    report(
        "description in the xml",
        [
            (
                "description is split over two lines",
                descriptions,
                ["Passar Lizenz mit einem sehr langen", "Produktnamen", None, None, None],
            ),
            (
                "every description fits the schema",
                all(
                    len(description) <= EXPOWIN_PASSAR_DESCRIPTION_LENGTH for description in descriptions if description
                ),
                True,
            ),
            ("long description is valid", _validate_expowin_passar_xml(order, root), []),
        ],
    )


def test_tariff_number():
    print("\nTesting the tariff number")
    cases = [
        ("1324.12.34", "13241234"),
        ("8523.49.10", "85234910"),
        ("85234910", "85234910"),
        ("", ""),
        (None, ""),
    ]
    report(
        "tariff number without points",
        [(hs_code, _prepare_expowin_tariff_number(hs_code), expected) for hs_code, expected in cases],
    )


def test_measure():
    print("\nTesting the measure of the units")
    cases = [
        ("Einheit(en)", "EINHEIT"),
        ("Stunde", "STUNDE"),
        ("Kilogramm", "KILOGRAMM"),
        ("Arbeitstage", "ARBEITSTAG"),
    ]
    report(
        "measure of the units",
        [(name, _prepare_expowin_measure(SimpleNamespace(name=name)), expected) for name, expected in cases],
    )


if __name__ == "__main__":
    test_valid_order()
    test_invalid_orders()
    test_unconfirmed_order()
    test_descriptions()
    test_tariff_number()
    test_measure()
