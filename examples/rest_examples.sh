#!/usr/bin/env bash
set -euo pipefail

# 1. Search across DCED, BEAM Exchange, MSD4E, and Social Enterprise guides
curl -s "https://msd.linn.services/v1/search?q=cost+share&type=all&limit=5"

# 2. Calculate rural dealer economics and farmer payback
curl -s -X POST "https://msd.linn.services/v1/calculate/deal" \
  -H "Content-Type: application/json" \
  -d '{
    "deal_name": "Rural Solar Pump Network",
    "retail_price": 120,
    "wholesale_price": 95,
    "monthly_volume_units": 30,
    "dealer_fixed_cost_monthly": 250,
    "cash_cycle_days": 10,
    "monthly_inflation_rate_pct": 3.5,
    "farmer_equipment_cost": 120,
    "farmer_seasonal_revenue_gain": 160,
    "donor_subsidy_grant": 35000,
    "partner_equity_match": 45000
  }'

# 3. Calculate DCED Net Additional Income (NAI) and 240-day FTE jobs
curl -s -X POST "https://msd.linn.services/v1/calculate/dced" \
  -H "Content-Type: application/json" \
  -d '{
    "intervention_name": "Input Dealer Expansion",
    "beneficiaries_reached": 2500,
    "gross_additional_income_per_beneficiary": 180,
    "deadweight_pct": 15,
    "displacement_pct": 10,
    "substitution_pct": 5,
    "crowding_in_multiplier": 1.25,
    "direct_partner_jobs_created": 8,
    "additional_labor_days_per_beneficiary": 12,
    "program_intervention_cost": 65000
  }'

# 4. Audit draft proposal text against MSD rules
curl -s -X POST "https://msd.linn.services/v1/lint" \
  -H "Content-Type: application/json" \
  -d '{"text": "We partner with local agro-dealers committing 40% matching funds."}'
