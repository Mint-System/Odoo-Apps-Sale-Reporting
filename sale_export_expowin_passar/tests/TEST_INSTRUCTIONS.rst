- Create a sale order with any product and confirm.
- Click "ExpoWin Export" in the header
- The chatter shows the attachment "export_expowin_passar.xml"

- Set the reference in the contact of the odoo company to "001".
- Create a product with weight, HS code, short description, reference and country of origin.
- Create a pricelist with a foreign currency (first activate a second currency).
- Create another sale order with an address, an incoterm, the pricelist in a foreign currency and the created product.
- Confirm the sale order.
- Click "ExpoWin Export" in the header
- Confirm that the added fields are part of the XML file.

- Set the reference in the contact of the odoo company to more than 3 characters.
- Click "ExpoWin Export" in the header
- The chatter shows the error of the validation and the attachment "error.xml".
