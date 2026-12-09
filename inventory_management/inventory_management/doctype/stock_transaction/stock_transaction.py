import frappe
from frappe import _
from frappe.model.document import Document


class StockTransaction(Document):

    def validate(self):
        self.validate_quantity()
        self.validate_item()
        self.validate_transaction()

    def validate_quantity(self):
        if not self.qty or self.qty <= 0:
            frappe.throw(_("Quantity must be greater than zero."))

    def validate_item(self):
        item = frappe.db.get_value(
            "Item",
            self.item,
            ["disabled"],
            as_dict=True
        )

        if not item:
            frappe.throw(_("Selected Item does not exist."))

        if item.disabled:
            frappe.throw(_("Inactive Items cannot be used in transactions."))

    def validate_warehouse(self, warehouse):
        if not warehouse:
            frappe.throw(_("Please select the required Warehouse."))

        is_active = frappe.db.get_value(
            "Warehouse",
            warehouse,
            "is_active"
        )

        if is_active is None:
            frappe.throw(_("Warehouse does not exist."))

        if not is_active:
            frappe.throw(_("Inactive Warehouses cannot be used."))

    def validate_transaction(self):
        if self.transaction_type == "Receipt":
            self.validate_warehouse(self.destination_warehouse)

        elif self.transaction_type == "Issue":
            self.validate_warehouse(self.source_warehouse)

        elif self.transaction_type == "Transfer":
            self.validate_warehouse(self.source_warehouse)
            self.validate_warehouse(self.destination_warehouse)

            if self.source_warehouse == self.destination_warehouse:
                frappe.throw(
                    _("Source and Destination Warehouses must be different.")
                )

        else:
            frappe.throw(_("Invalid Transaction Type."))

    def get_available_stock(self, warehouse):
        result = frappe.db.sql(
            """
            SELECT COALESCE(SUM(actual_qty), 0)
            FROM `tabStock Ledger Entry`
            WHERE item = %s AND warehouse = %s
            """,
            (self.item, warehouse)
        )

        return result[0][0]

    def before_submit(self):
        if self.transaction_type == "Issue":
            available = self.get_available_stock(self.source_warehouse)

            if self.qty > available:
                frappe.throw(
                    _("Insufficient stock. Available quantity: {0}").format(
                        available
                    )
                )

        elif self.transaction_type == "Transfer":
            available = self.get_available_stock(self.source_warehouse)

            if self.qty > available:
                frappe.throw(
                    _("Insufficient stock in Source Warehouse. Available: {0}").format(
                        available
                    )
                )

    def create_ledger_entry(self, warehouse, quantity):
        ledger = frappe.get_doc({
            "doctype": "Stock Ledger Entry",
            "posting_date": self.posting_date,
            "item": self.item,
            "warehouse": warehouse,
            "actual_qty": quantity,
            "voucher_type": "Stock Transaction",
            "voucher_no": self.name,
            "remarks": self.remarks
        })

        ledger.insert(ignore_permissions=True)

    def on_submit(self):

        if self.transaction_type == "Receipt":
            self.create_ledger_entry(
                self.destination_warehouse,
                self.qty
            )

        elif self.transaction_type == "Issue":
            self.create_ledger_entry(
                self.source_warehouse,
                -self.qty
            )

        elif self.transaction_type == "Transfer":
            self.create_ledger_entry(
                self.source_warehouse,
                -self.qty
            )

            self.create_ledger_entry(
                self.destination_warehouse,
                self.qty
            )

    def on_cancel(self):

        if self.transaction_type == "Receipt":
            self.create_ledger_entry(
                self.destination_warehouse,
                -self.qty
            )

        elif self.transaction_type == "Issue":
            self.create_ledger_entry(
                self.source_warehouse,
                self.qty
            )

        elif self.transaction_type == "Transfer":
            self.create_ledger_entry(
                self.source_warehouse,
                self.qty
            )

            self.create_ledger_entry(
                self.destination_warehouse,
                -self.qty
            )
