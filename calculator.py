import pandas as pd

# --- Formatting Helper ---
def format_inr(value):
    """Formats a number as Indian Rupees (₹)."""
    if not isinstance(value, (int, float)):
        return value
    return f"₹{value:,.2f}"

# --- Data Definitions ---
# Each item dictionary must contain: key, label, value (default), and rate (default).

ALL_LIQUID_ASSETS = {
    'cash': {'key': 'cash', 'label': 'Cash in Hand', 'value': 50000, 'rate': 0.0},
    'savings_account': {'key': 'savings_account', 'label': 'Savings Account', 'value': 200000, 'rate': 3.5},
    'fixed_deposit': {'key': 'fixed_deposit', 'label': 'Fixed Deposits', 'value': 100000, 'rate': 6.5},
    'investments': {'key': 'investments', 'label': 'Stocks/Mutual Funds', 'value': 150000, 'rate': 12.0},
}

ALL_ILLIQUID_ASSETS = {
    'real_estate': {'key': 'real_estate', 'label': 'Real Estate', 'value': 5000000, 'rate': 6.0},
    'gold': {'key': 'gold', 'label': 'Gold', 'value': 100000, 'rate': 5.0},
    'vehicle': {'key': 'vehicle', 'label': 'Vehicle', 'value': 800000, 'rate': -10.0}, # Represents depreciation
}

ALL_SAVINGS_SCHEMES = {
    'ppf': {'key': 'ppf', 'label': 'Public Provident Fund (PPF)', 'value': 300000, 'rate': 7.1},
    'epf': {'key': 'epf', 'label': 'Employee Provident Fund (EPF)', 'value': 500000, 'rate': 8.1},
    'nps': {'key': 'nps', 'label': 'National Pension System (NPS)', 'value': 200000, 'rate': 10.0},
}

ALL_LIABILITIES = {
    'home_loan': {'key': 'home_loan', 'label': 'Home Loan', 'value': 4000000, 'rate': 8.5},
    'car_loan': {'key': 'car_loan', 'label': 'Car Loan', 'value': 500000, 'rate': 9.5},
    'personal_loan': {'key': 'personal_loan', 'label': 'Personal Loan', 'value': 100000, 'rate': 14.0},
    'credit_card_debt': {'key': 'credit_card_debt', 'label': 'Credit Card Debt', 'value': 50000, 'rate': 36.0},
}

# Default items to show on page load
LIQUID_ASSETS_DEFAULTS = {'cash': ALL_LIQUID_ASSETS['cash'], 'savings_account': ALL_LIQUID_ASSETS['savings_account']}
ILLIQUID_ASSETS_DEFAULTS = {'real_estate': ALL_ILLIQUID_ASSETS['real_estate']}
SAVINGS_SCHEMES_DEFAULTS = {'epf': ALL_SAVINGS_SCHEMES['epf']}
LIABILITIES_DEFAULTS = {'home_loan': ALL_LIABILITIES['home_loan']}

# Options for dropdowns (for future use if needed)
LIQUID_ASSETS_OPTIONS = [{'label': v['label'], 'value': k} for k, v in ALL_LIQUID_ASSETS.items()]
ILLIQUID_ASSETS_OPTIONS = [{'label': v['label'], 'value': k} for k, v in ALL_ILLIQUID_ASSETS.items()]
SAVINGS_SCHEMES_OPTIONS = [{'label': v['label'], 'value': k} for k, v in ALL_SAVINGS_SCHEMES.items()]
LIABILITIES_OPTIONS = [{'label': v['label'], 'value': k} for k, v in ALL_LIABILITIES.items()]


# --- Calculation Engine ---
def calculate_net_worth_projection(
    assets, liabilities, monthly_contribution, specific_monthly_contributions,
    monthly_repayments, years, savings_increase_rate
):
    """Projects net worth over a given number of years."""
    current_assets = {k: v['value'] for k, v in assets.items()}
    current_liabilities = {k: v['value'] for k, v in liabilities.items()}
    
    asset_monthly_rates = {k: (1 + v['growth'])**(1/12) - 1 for k, v in assets.items()}
    liability_monthly_rates = {k: (1 + v['growth'])**(1/12) - 1 for k, v in liabilities.items()}
    
    current_monthly_savings = monthly_contribution['amount']
    contribution_target = monthly_contribution['target_asset']
    
    projection_data = []
    
    # Record initial state (Year 0)
    total_assets = sum(current_assets.values())
    total_liabilities = sum(current_liabilities.values())
    projection_data.append({'Year': 0, 'Assets': total_assets, 'Liabilities': total_liabilities, 'Net Worth': total_assets - total_liabilities})

    for year in range(1, years + 1):
        for _ in range(12):
            # 1. Apply growth/interest to all items
            for key in current_assets:
                current_assets[key] *= (1 + asset_monthly_rates.get(key, 0))
            for key in current_liabilities:
                current_liabilities[key] *= (1 + liability_monthly_rates.get(key, 0))
            
            # 2. Add contributions
            if contribution_target in current_assets:
                current_assets[contribution_target] += current_monthly_savings
            for key, amount in specific_monthly_contributions.items():
                if key in current_assets:
                    current_assets[key] += amount
            
            # 3. Subtract repayments from liabilities
            for key, amount in monthly_repayments.items():
                if key in current_liabilities:
                    current_liabilities[key] = max(0, current_liabilities[key] - amount)

        # 4. Increase monthly savings annually
        current_monthly_savings *= (1 + savings_increase_rate)
        
        # Record data at the end of the year
        total_assets = sum(current_assets.values())
        total_liabilities = sum(current_liabilities.values())
        projection_data.append({'Year': year, 'Assets': total_assets, 'Liabilities': total_liabilities, 'Net Worth': total_assets - total_liabilities})

    projection_df = pd.DataFrame(projection_data)
    
    return projection_df, current_assets, current_liabilities