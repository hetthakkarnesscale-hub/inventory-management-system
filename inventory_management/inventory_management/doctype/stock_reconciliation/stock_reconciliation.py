# Copyright (c) 2026, Het Thakkar and contributors
# For license information, please see license.txt


import frappe
from frappe import _
from frappe.model.document import Document


class StockReconciliation(Document):

    def validate(self):
        self.validate_item()
        self.validate_warehouse()
        self.calculate_difference()

    def validate_item(self):
        disabled = frappe.db.get_value(
            "Item", self.item, "disabled"
        )

        if disabled is None:
            frappe.throw(_("Item does not exist."))

        if disabled:
            frappe.throw(_("Inactive Items cannot be reconciled."))

    def validate_warehouse(self):
        is_active = frappe.db.get_value(
            "Warehouse", self.warehouse, "is_active"
        )

        if is_active is None:
            frappe.throw(_("Warehouse does not exist."))

        if not is_active:
            frappe.throw(_("Inactive Warehouses cannot be reconciled."))

    def get_system_quantity(self):
        result = frappe.db.sql(
            """
            SELECT COALESCE(SUM(actual_qty), 0)
            FROM `tabStock Ledger Entry`
            WHERE item = %s AND warehouse = %s
            """,
            (self.item, self.warehouse)
        )

        return result[0][0]

    def calculate_difference(self):
        if self.physical_qty is None or self.physical_qty < 0:
            frappe.throw(_("Physical Quantity cannot be negative."))

        self.system_qty = self.get_system_quantity()
        self.difference_qty = self.physical_qty - self.system_qty

    def create_ledger_entry(self, quantity):
        ledger = frappe.get_doc({
            "doctype": "Stock Ledger Entry",
            "posting_date": self.posting_date,
            "item": self.item,
            "warehouse": self.warehouse,
            "actual_qty": quantity,
            "voucher_type": "Stock Reconciliation",
            "voucher_no": self.name,
            "remarks": self.remarks
        })

        ledger.insert(ignore_permissions=True)

    def on_submit(self):
        if self.difference_qty != 0:
            self.create_ledger_entry(self.difference_qty)

    def on_cancel(self):
        if self.difference_qty != 0:
            self.create_ledger_entry(-self.difference_qty)
