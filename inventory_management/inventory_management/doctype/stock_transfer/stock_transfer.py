# Copyright (c) 2026, Het Thakkar and contributors
# For license information, please see license.txt


import frappe
from frappe.model.document import Document
from frappe.utils import flt


class StockTransfer(Document):

    def validate(self):
        self.validate_quantity()
        self.validate_item()
        self.validate_warehouses()

    def validate_quantity(self):
        if flt(self.qty) <= 0:
            frappe.throw("Transfer quantity must be greater than zero.")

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

    def validate_warehouses(self):
        if self.source_warehouse == self.destination_warehouse:
            frappe.throw(
                "Source and destination warehouses cannot be the same."
            )

        for warehouse_name in [
            self.source_warehouse,
            self.destination_warehouse
        ]:
            warehouse = frappe.db.get_value(
                "Warehouse",
                warehouse_name,
                ["is_active"],
                as_dict=True
            )

            if not warehouse:
                frappe.throw(
                    f"Warehouse {warehouse_name} does not exist."
                )

            if not warehouse.is_active:
                frappe.throw(
                    f"Warehouse {warehouse_name} is inactive."
                )

    def before_submit(self):
        available_qty = self.get_available_stock(
            self.source_warehouse
        )

        if flt(self.qty) > available_qty:
            frappe.throw(
                f"Insufficient stock in source warehouse! "
                f"Available: {available_qty}, Requested: {self.qty}"
            )

    def get_available_stock(self, warehouse):
        result = frappe.db.sql("""
            SELECT COALESCE(SUM(actual_qty), 0)
            FROM `tabStock Ledger Entry`
            WHERE item = %s
            AND warehouse = %s
        """, (self.item, warehouse))

        return flt(result[0][0])

    def before_submit(self):
        frappe.throw(
        "Stock Transfer is deprecated. "
        "Please use Stock Transaction instead.")

    def on_submit(self):
        self.create_ledger_entry(
            self.source_warehouse,
            -flt(self.qty),
            "Stock transferred out"
        )

        self.create_ledger_entry(
            self.destination_warehouse,
            flt(self.qty),
            "Stock transferred in"
        )

    def on_cancel(self):
        self.create_ledger_entry(
            self.source_warehouse,
            flt(self.qty),
            "Cancellation of stock transfer - source reversal"
        )

        self.create_ledger_entry(
            self.destination_warehouse,
            -flt(self.qty),
            "Cancellation of stock transfer - destination reversal"
        )

    def create_ledger_entry(self, warehouse, actual_qty, remarks):
        ledger = frappe.get_doc({
            "doctype": "Stock Ledger Entry",
            "posting_date": self.posting_date,
            "item": self.item,
            "warehouse": warehouse,
            "actual_qty": actual_qty,
            "voucher_type": "Stock Transfer",
            "voucher_no": self.name,
            "remarks": remarks
        })

        ledger.insert(ignore_permissions=True)

