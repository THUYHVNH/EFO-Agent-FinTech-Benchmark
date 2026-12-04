# EFO-Agent-FinTech-Benchmark

Replication package for the study: **"Beyond Generative AI: Architecting an Enterprise Financial Ontology to Enable Context-Aware and Auditable AI Agents in Corporate Finance"**.

## Repository Structure

```text
EFO-Agent-FinTech-Benchmark/
├── README.md                          # Environment setup & experiment replication guide
├── 1_dataset_VN_SME_FinBench/
│   ├── generate_synthetic_data.py     # Python script generating ~57,400 records & 4 semantic traps
│   ├── sample_ERP_CRM_MISA.db         # Pre-generated SQLite database (15 relational tables)
│   ├── OPS_Logistics_Excel.xlsx       # Standalone operational spreadsheet with hidden surcharges
│   └── contracts_unstructured/        # 50 Master Service Agreements (MSA-2026-001 to 050)
├── 2_ontology_schema/
│   ├── efo_core_ontology.jsonld       # FIBO-aligned JSON-LD ontology schema (Listing 1)
│   └── governance_shacl_shapes.ttl    # SHACL validation & RBAC/HITL governance rules
├── 3_cypher_queries/
│   └── root_cause_diagnostics.cypher  # Neo4j Cypher queries for root-cause diagnostics (Listing 2)
└── 4_benchmark_evaluation/
    ├── benchmark_100_tasks.json       # 100 unique executive benchmark tasks across 4 Tiers + Ground Truth
    ├── evaluate_baselines.py          # Evaluation harness reproducing Table 1 across Baseline 1, Baseline 2 & EFO-Agent
    └── table1_reproduction_results.csv# Exported quantitative summary matching Table 1
```

## Quickstart & Replication Instructions

### 1. Prerequisites
- Python 3.10+ (`pandas`, `numpy`, `scipy`, `openpyxl`, `rdflib`, `pyshacl`, `neo4j`)
- Neo4j Community/Enterprise 5.x (for Labeled Property Graph instantiation)

### 2. Regenerate the Synthetic Dataset (`VN-SME-FinBench`)
```bash
cd 1_dataset_VN_SME_FinBench
python generate_synthetic_data.py
```

### 3. Run Benchmark Verification & Table 1 Reproduction
```bash
cd ../4_benchmark_evaluation
python evaluate_baselines.py --db ../1_dataset_VN_SME_FinBench/sample_ERP_CRM_MISA.db --tasks benchmark_100_tasks.json
```
