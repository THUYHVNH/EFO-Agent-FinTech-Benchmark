"""
VN-SME-FinBench Synthetic Dataset Generator
Generates 15 relational tables (~57,400 records), 1 operational Excel sheet,
and 50 unstructured Master Service Agreements across 4 enterprise silos
(CRM, ERP, MISA Accounting Ledger, and Operational Spreadsheets) with
four systematically injected semantic traps.
"""
import os
import sqlite3
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 2026
random.seed(SEED)
np.random.seed(SEED)

def generate_dataset(output_dir="."):
    contracts_dir = os.path.join(output_dir, "contracts_unstructured")
    os.makedirs(contracts_dir, exist_ok=True)

    # 1. Employees & Approvers (25 records)
    roles = [
        ("EMP-001", "Nguyen Minh Tuan", "CFO", 0.25),
        ("EMP-002", "Tran Thu Ha", "Sales_Director", 0.15),
        ("EMP-003", "Le Hoang Nam", "Regional_Manager_North", 0.05),
        ("EMP-004", "Pham Quoc Bao", "Regional_Manager_South", 0.05),
        ("EMP-005", "Vo Thi Mai", "Regional_Manager_Central", 0.05),
        ("EMP-006", "Dang Van Hung", "Chief_Accountant", 0.00),
    ]
    for i in range(7, 26):
        roles.append((f"EMP-{i:03d}", f"Sales_Executive_{i:02d}", "Sales_Rep", 0.02))
    df_employees = pd.DataFrame(roles, columns=["employee_id", "full_name", "role", "max_allowed_discount"])

    # 2. Products / SKUs (150 records)
    categories = ["Industrial_Valve", "Steel_Pipe", "Hydraulic_Pump", "Electric_Motor", "Control_Panel"]
    products = []
    for i in range(1, 151):
        cat = categories[i % len(categories)]
        base_price = round(random.uniform(5_000_000, 85_000_000), -3)
        bom_ratio = round(random.uniform(0.58, 0.72), 3)
        products.append({
            "sku_id": f"SKU-{i:04d}",
            "product_name": f"{cat}_Model_{i:03d}",
            "category": cat,
            "list_unit_price_vnd": base_price,
            "standard_bom_cost_vnd": round(base_price * bom_ratio, -3)
        })
    df_products = pd.DataFrame(products)

    # 3. CRM Customers & Accounting Chart of Customers (1,200 records each)
    # Semantic Trap 1: Entity Key Mismatch (CUST-CRM-XXXX vs KH-131-XXXX linked via tax_id)
    prefixes = ["Cong ty TNHH", "Cong ty CP", "Tap doan", "Doanh nghiep Tu nhan"]
    sectors = ["Co khi", "Xay dung", "Thiet bi Cong nghiep", "Thuong mai Ky thuat", "Vat lieu Xay dung", "Dien tu"]
    regions = ["North", "South", "Central"]

    customers_crm, customers_acc = [], []
    for i in range(1, 1201):
        crm_id = f"CUST-CRM-{i:04d}"
        acc_code = f"KH-131-{i:04d}"
        tax_id = f"{random.randint(100000000, 999999999)}-{random.randint(1, 9)}"
        comp_name = f"{random.choice(prefixes)} {random.choice(sectors)} Viet_{i:04d}"
        customers_crm.append({
            "crm_customer_id": crm_id,
            "tax_identification_number": tax_id,
            "company_name": comp_name,
            "region": regions[i % 3],
            "account_owner_id": f"EMP-{random.randint(7, 25):03d}",
            "credit_tier": random.choice(["Tier_A", "Tier_B", "Tier_C"])
        })
        customers_acc.append({
            "accounting_ledger_code": acc_code,
            "tax_code": tax_id,
            "legal_entity_name": comp_name.upper(),
            "approved_credit_limit_vnd": random.choice([500_000_000, 1_000_000_000, 2_500_000_000, 5_000_000_000]),
            "payment_terms_days": random.choice([30, 45, 60])
        })
    df_crm_customers = pd.DataFrame(customers_crm)
    df_acc_chart_customers = pd.DataFrame(customers_acc)

    # 4. 50 Unstructured Master Service Agreements (MSAs)
    contracts_meta = []
    for c_idx in range(1, 51):
        contract_id = f"MSA-2026-{c_idx:03d}"
        cust_row = df_crm_customers.iloc[c_idx - 1]
        min_margin = round(random.choice([0.10, 0.12, 0.15]), 2)
        penalty_rate = round(random.uniform(0.01, 0.03), 3)
        rebate_threshold = random.choice([2_000_000_000, 3_500_000_000])
        contracts_meta.append({
            "contract_id": contract_id,
            "crm_customer_id": cust_row["crm_customer_id"],
            "tax_id": cust_row["tax_identification_number"],
            "min_contract_net_margin": min_margin,
            "max_autonomous_discount": 0.05,
            "late_delivery_penalty_rate": penalty_rate,
            "annual_volume_rebate_threshold_vnd": rebate_threshold
        })
        contract_text = (
            f"MASTER SERVICE & SUPPLY AGREEMENT\n"
            f"Contract Reference: {contract_id}\n"
            f"Buyer: {cust_row['company_name']} (Tax ID: {cust_row['tax_identification_number']})\n"
            f"CRM Reference: {cust_row['crm_customer_id']}\n"
            f"1. Maximum autonomous discount without executive override: 5.0%.\n"
            f"2. Minimum IFRS-15 certified net profit margin floor: {min_margin*100:.1f}%.\n"
            f"3. Expedited shipping surcharges must be deducted from order net margin.\n"
            f"4. Late delivery penalty: {penalty_rate*100:.2f}% per delayed shipment.\n"
        )
        with open(os.path.join(contracts_dir, f"{contract_id}.txt"), "w", encoding="utf-8") as f:
            f.write(contract_text)
    df_contracts = pd.DataFrame(contracts_meta)

    # 5. CRM Pipelines (3,000 records)
    stages = ["Prospecting", "Qualification", "Proposal", "Negotiation", "Closed_Won", "Closed_Lost"]
    df_crm_pipelines = pd.DataFrame([
        {
            "pipeline_id": f"PIPE-{p_i:05d}",
            "crm_customer_id": df_crm_customers.iloc[random.randint(0, 1199)]["crm_customer_id"],
            "stage": random.choice(stages),
            "estimated_value_vnd": round(random.uniform(50_000_000, 1_500_000_000), -4)
        }
        for p_i in range(1, 3001)
    ])

    # 6. Core 12-Month Transactions (8,500 Orders, BOM, VAT Invoices, 17,000 GL Entries, Logistics, Discounts)
    sales_orders, bom_costs, discount_approvals, vat_invoices, gl_entries, logistics_surcharges, inv_movements = [], [], [], [], [], [], []
    start_date = datetime(2026, 1, 1)
    contract_map = {r["crm_customer_id"]: r for _, r in df_contracts.iterrows()}
    disc_id, gl_id, mov_id, log_id = 1, 1, 1, 1

    for o_i in range(1, 8501):
        order_id = f"SO-2026-{o_i:05d}"
        order_dt = start_date + timedelta(days=random.randint(0, 364))
        order_date_str = order_dt.strftime("%Y-%m-%d")
        cust_idx = (o_i - 1) % 50 if o_i <= 2500 else random.randint(0, 1199)
        crm_cust = df_crm_customers.iloc[cust_idx]
        acc_cust = df_acc_chart_customers.iloc[cust_idx]
        sku = df_products.iloc[random.randint(0, 149)]
        qty = random.randint(2, 40)

        gross_booking = float(sku["list_unit_price_vnd"] * qty)
        std_bom = float(sku["standard_bom_cost_vnd"] * qty)
        variance = round(std_bom * random.uniform(-0.02, 0.04), -2)
        actual_bom = std_bom + variance

        discount_rate = round(random.choice([0.0, 0.02, 0.03, 0.05]), 3)
        # Trap 2: Metric Definition Ambiguity (returns & rebates in Accounting GL)
        returns_rebate = round(gross_booking * random.uniform(0.02, 0.06), -2) if random.random() < 0.18 else 0.0

        # Trap 3: Hidden Cost Attribution (Unplanned logistics surcharge in Excel/Ops silo)
        surcharge = 0.0
        if random.random() < 0.14:
            surcharge = round(gross_booking * random.uniform(0.06, 0.14), -2)
            logistics_surcharges.append({
                "surcharge_id": f"LOG-EX-{log_id:04d}",
                "erp_order_ref": order_id,
                "shipment_date": (order_dt + timedelta(days=2)).strftime("%Y-%m-%d"),
                "carrier_name": random.choice(["DHL_Express_VN", "ViettelPost_Air", "Kerry_Expedited"]),
                "reason_code": random.choice(["PORT_CONGESTION", "URGENT_AIR_FREIGHT", "COLD_CHAIN_REROUTE"]),
                "unplanned_surcharge_vnd": surcharge
            })
            log_id += 1

        # Trap 4: Governance Policy Violations (>5% discount approved by Regional Managers)
        if random.random() < 0.12:
            discount_rate = round(random.uniform(0.08, 0.18), 3)
            approver = random.choice(["EMP-003", "EMP-004", "EMP-005"]) if random.random() < 0.70 else random.choice(["EMP-001", "EMP-002"])
            discount_approvals.append({
                "exception_id": f"DISC-{disc_id:04d}",
                "order_id": order_id,
                "crm_customer_id": crm_cust["crm_customer_id"],
                "requested_discount_rate": discount_rate,
                "approved_by_employee_id": approver,
                "approval_timestamp": (order_dt - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S")
            })
            disc_id += 1

        c_id = contract_map[crm_cust["crm_customer_id"]]["contract_id"] if crm_cust["crm_customer_id"] in contract_map else None
        sales_orders.append({
            "order_id": order_id,
            "crm_customer_id": crm_cust["crm_customer_id"],
            "contract_id": c_id,
            "sku_id": sku["sku_id"],
            "quantity": qty,
            "order_date": order_date_str,
            "gross_order_booking_vnd": gross_booking,
            "applied_discount_rate": discount_rate
        })
        bom_costs.append({
            "bom_record_id": f"BOM-{o_i:05d}",
            "order_id": order_id,
            "sku_id": sku["sku_id"],
            "standard_material_cost_vnd": std_bom,
            "raw_material_price_variance_vnd": variance,
            "total_direct_bom_cost_vnd": actual_bom
        })

        net_rev = round(gross_booking * (1 - discount_rate) - returns_rebate, -2)
        vat_amt = round(net_rev * 0.10, -2)
        inv_id = f"VAT-INV-{o_i:05d}"
        vat_invoices.append({
            "invoice_id": inv_id,
            "erp_order_id": order_id,
            "accounting_customer_code": acc_cust["accounting_ledger_code"],
            "invoice_date": (order_dt + timedelta(days=1)).strftime("%Y-%m-%d"),
            "net_recognized_revenue_vnd": net_rev,
            "post_delivery_returns_rebates_vnd": returns_rebate,
            "vat_10pct_vnd": vat_amt,
            "total_receivable_vnd": net_rev + vat_amt,
            "payment_status": random.choice(["Paid", "Paid", "Paid", "Open", "Overdue"])
        })

        gl_entries.append({
            "gl_entry_id": f"GL-{gl_id:06d}", "posting_date": (order_dt + timedelta(days=1)).strftime("%Y-%m-%d"),
            "voucher_no": inv_id, "account_debit": "131", "account_credit": "511",
            "customer_ledger_code": acc_cust["accounting_ledger_code"], "amount_vnd": net_rev
        })
        gl_id += 1
        gl_entries.append({
            "gl_entry_id": f"GL-{gl_id:06d}", "posting_date": (order_dt + timedelta(days=1)).strftime("%Y-%m-%d"),
            "voucher_no": inv_id, "account_debit": "632", "account_credit": "155",
            "customer_ledger_code": acc_cust["accounting_ledger_code"], "amount_vnd": actual_bom
        })
        gl_id += 1

        if mov_id <= 4000:
            inv_movements.append({
                "movement_id": f"INV-MOV-{mov_id:05d}", "order_id": order_id, "sku_id": sku["sku_id"],
                "warehouse_code": random.choice(["WH-HN-01", "WH-HCM-02", "WH-DN-03"]), "qty_moved": -qty
            })
            mov_id += 1

    df_erp_orders = pd.DataFrame(sales_orders)
    df_erp_bom = pd.DataFrame(bom_costs)
    df_crm_discounts = pd.DataFrame(discount_approvals)
    df_acc_invoices = pd.DataFrame(vat_invoices)
    df_acc_gl = pd.DataFrame(gl_entries)
    df_ops_logistics = pd.DataFrame(logistics_surcharges)
    df_erp_inventory = pd.DataFrame(inv_movements)

    # AR Aging (2,500 records) & Working Capital Interest (600 records)
    open_invs = df_acc_invoices[df_acc_invoices["payment_status"].isin(["Open", "Overdue"])].head(2500)
    df_acc_ar_aging = pd.DataFrame([
        {
            "ar_record_id": f"AR-{idx+1:04d}",
            "invoice_id": row["invoice_id"],
            "accounting_customer_code": row["accounting_customer_code"],
            "outstanding_balance_vnd": row["total_receivable_vnd"],
            "days_past_due": (d := random.randint(1, 120) if row["payment_status"] == "Overdue" else 0),
            "aging_bucket": "Current" if d == 0 else ("1-30 Days" if d <= 30 else ("31-60 Days" if d <= 60 else "60+ Days"))
        }
        for idx, (_, row) in enumerate(open_invs.iterrows())
    ])

    df_acc_wc_interest = pd.DataFrame([
        {
            "interest_id": f"WCI-{w_i:04d}",
            "month": f"2026-{(w_i % 12) + 1:02d}",
            "facility_type": random.choice(["Revolving_Credit_Line", "Invoice_Factoring", "Import_LC"]),
            "interest_expense_vnd": round(random.uniform(15_000_000, 95_000_000), -3)
        }
        for w_i in range(1, 601)
    ])

    df_cost_centers = pd.DataFrame([
        {"cost_center_id": f"CC-{i:02d}", "department": dept, "annual_budget_vnd": random.randint(2, 15)*1_000_000_000}
        for i, dept in enumerate(["Manufacturing_Plant_1", "Manufacturing_Plant_2", "Logistics_Fulfillment", "Domestic_Sales_North", "Domestic_Sales_South", "Corporate_Finance"], start=1)
    ])

    # Export to SQLite (15 Relational Tables)
    db_path = os.path.join(output_dir, "sample_ERP_CRM_MISA.db")
    conn = sqlite3.connect(db_path)
    tables = {
        "CRM_Customers": df_crm_customers,
        "CRM_Sales_Pipelines": df_crm_pipelines,
        "Discount_Approvals": df_crm_discounts,
        "ERP_SalesOrders": df_erp_orders,
        "ERP_BOM_Costs": df_erp_bom,
        "ERP_Inventory_Movements": df_erp_inventory,
        "ERP_Products_Master": df_products,
        "ACC_Chart_Customers": df_acc_chart_customers,
        "ACC_VAT_Invoices": df_acc_invoices,
        "ACC_GeneralLedger": df_acc_gl,
        "ACC_AR_Invoices": df_acc_ar_aging,
        "ACC_WorkingCapital_Interest": df_acc_wc_interest,
        "HRM_Employees": df_employees,
        "FIN_Cost_Centers": df_cost_centers,
        "OPS_Logistics_Excel": df_ops_logistics
    }
    for name, df in tables.items():
        df.to_sql(name, conn, if_exists="replace", index=False)
    conn.close()

    # Also export OPS_Logistics_Excel.xlsx standalone spreadsheet
    df_ops_logistics.to_excel(os.path.join(output_dir, "OPS_Logistics_Excel.xlsx"), index=False)
    return db_path

if __name__ == "__main__":
    db = generate_dataset(".")
    print(f"Successfully generated {db} and 50 unstructured contract files.")
