# Copyright (c) 2026, Het Thakkar and contributors
# For license information, please see license.txt


import frappe
from frappe.model.document import Document
from frappe.utils import flt


class StockIssue(Document):

    def validate(self):
        self.validate_quantity()
        self.validate_item()
        self.validate_warehouse()

    def validate_quantity(self):
        if flt(self.qty) <= 0:
            frappe.throw("Issue quantity must be greater than zero.")

    def validate_item(self):
        item = frappe.db.get_value(
            "Item",
            self.item,
            ["disabled"],
            as_dict=True
        )

        if not item:
            frappe.throw("Selected Item does not exist.")

        if item.disabled:
            frappe.throw("This Item is disabled.")

    def validate_warehouse(self):
        warehouse = frappe.db.get_value(
            "Warehouse",
            self.warehouse,
            ["is_active"],
            as_dict=True
        )

        if not warehouse:
            frappe.throw("Selected Warehouse does not exist.")

        if not warehouse.is_active:
            frappe.throw("Selected Warehouse is inactive.")

    def before_submit(self):
        available_qty = self.get_available_stock()

        if flt(self.qty) > available_qty:
            frappe.throw(
                f"Insufficient stock! Available: {available_qty}, "
                f"Requested: {self.qty}"
            )

    def get_available_stock(self):
        result = frappe.db.sql("""
            SELECT COALESCE(SUM(actual_qty), 0)
            FROM `tabStock Ledger Entry`
            WHERE item = %s
            AND warehouse = %s
        """, (self.item, self.warehouse))

        return flt(result[0][0])

    def before_submit(self):
        frappe.throw(
        "Stock Issue is deprecated. "
        "Please use Stock Transaction instead.")

    def on_submit(self):
        self.create_ledger_entry(-flt(self.qty))

    def on_cancel(self):
        self.create_ledger_entry(flt(self.qty))

    def create_ledger_entry(self, actual_qty):

        ledger = frappe.get_doc({
            "doctype": "Stock Ledger Entry",
            "posting_date": self.posting_date,
            "item": self.item,
            "warehouse": self.warehouse,
            "actual_qty": actual_qty,
            "voucher_type": "Stock Issue",
            "voucher_no": self.name,
            "remarks": (
                f"Stock issue {self.name}"
                if actual_qty < 0
                else f"Cancellation of stock issue {self.name}"
            )
        })

        ledger.insert(ignore_permissions=True)


