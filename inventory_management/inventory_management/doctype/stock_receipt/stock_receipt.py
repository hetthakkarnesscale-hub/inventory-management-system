# Copyright (c) 2026, Het Thakkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class StockReceipt(Document):

	def validate(self):
		self.validate_quantity()
		self.validate_item()
		self.validate_warehouse()

	def validate_quantity(self):
		if flt(self.qty)<=0:
			frappe.throw("Receipt quantity must be greater than zero.")

	def validate_item(self):
		item = frappe.db.get_value("Item",self.item,["disabled"],as_dict=True)

		if not item:
			frappe.throw("Selected Item does not exist.")

		if item.disabled:
			frappe.throw("This item is disabled.")

	def validate_warehouse(self):
		warehouse = frappe.db.get_value("Warehouse",self.warehouse,["is_active"],as_dict=True)

		if not warehouse:
			frappe.throw("Selected Warehouse does not exist.")

		if not warehouse.is_active:
			frappe.throw("Selected Warehouse is inactive.")
	
	def before_submit(self):
		frappe.throw("Stock Receipt is deprecated. "
			"Please use Stock Transaction instead.")
			
	def on_submit(self):
		self.create_ledger_entry(flt(self.qty))

	def on_cancel(self):
		self.create_ledger_entry(-flt(self.qty))

	def create_ledger_entry(self,actual_qty):
		ledger = frappe.get_doc({"doctype":"Stock Ledger Entry",
					"posting_date":self.posting_date,
					"item":self.item,
					"warehouse":self.warehouse,
					"actual_qty":actual_qty,
					"voucher_type":"Stock Receipt",
					"voucher_no":self.name,
					"remarks":(f"Stock receipt{self.name}"
						if actual_qty > 0
						else f"Cancellation of stock receipt{self.name}")
					})

		ledger.insert(ignore_permissions=True)
