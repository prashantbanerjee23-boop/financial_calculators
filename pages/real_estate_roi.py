import dash
from dash import html, dcc, callback, Input, Output, State, ALL
import dash_bootstrap_components as dbc
from datetime import date
import pyxirr
import pandas as pd


# The path should match the href used in other parts of the app (like home.py).
dash.register_page(__name__, path='/real-estate-roi', name="Real Estate ROI")

# --- Data Definitions for Input Rows ---
# Defines the labels, IDs, and whether an item is a cost (outflow)
INPUT_ROWS_DEF = [
    {'id': 'cost-acquisition', 'label': 'Cost of Acquisition', 'is_cost': True},
    {'id': 'cost-registration', 'label': 'Registration Costs', 'is_cost': True},
    {'id': 'cost-interiors', 'label': 'Interiors Cost', 'is_cost': True},
    {'id': 'cost-maintenance', 'label': 'Maintenance Cost', 'is_cost': True},
    {'id': 'value-current', 'label': 'Current Value of Property', 'is_cost': False},
]

# --- Helper function to create a single input row ---
def create_input_row(item_id, label):
    """Creates a UI row with Description, Amount, and Date."""
    return dbc.Row(
        [
            dbc.Col(dbc.Label(label, html_for=f"amount-{item_id}"), md=4, className="d-flex align-items-center"),
            dbc.Col(
                dbc.Input(
                    id={'type': 'roi-amount', 'index': item_id},
                    type="number",
                    placeholder="Enter amount in ₹",
                    min=0,
                    step=1000,
                ),
                md=4,
            ),
            dbc.Col(
                dcc.DatePickerSingle(
                    id={'type': 'roi-date', 'index': item_id},
                    min_date_allowed=date(1990, 1, 1),
                    max_date_allowed=date.today(),
                    initial_visible_month=date.today(),
                    date=date.today(),
                    display_format='DD/MM/YYYY',
                    className="w-100"
                ),
                md=4,
            ),
        ],
        className="mb-3",
        align="center",
    )

# --- Helper function to create a result metric card ---
def create_metric_card(title, value, color):
    """Creates a Bootstrap card to display a result metric."""
    return dbc.Card(
        dbc.CardBody([
            html.H6(title, className="card-title"),
            html.H4(value, className="card-text"),
        ]),
        color=color,
        inverse=True,
        className="text-center h-100"
    )

# --- Page Layout ---
layout = html.Div([
    dbc.Container([
        html.H1("Real Estate ROI Calculator"),
        html.P("Enter the costs and current value of your property to calculate returns."),
        html.Hr(),

        dbc.Card(
            dbc.CardBody([
                # Header Row
                dbc.Row([
                    dbc.Col(html.H5("Description"), md=4),
                    dbc.Col(html.H5("Amount (₹)"), md=4),
                    dbc.Col(html.H5("Date"), md=4),
                ], className="mb-3"),
                html.Hr(),
                # Dynamically generated input rows
                *[create_input_row(item['id'], item['label']) for item in INPUT_ROWS_DEF],
            ]),
            className="mb-4"
        ),

        dbc.Button(
            "Calculate ROI",
            id="calculate-roi-button",
            color="primary",
            n_clicks=0,
            className="w-100 mb-4"
        ),

        # Container for results
        html.Div(id="roi-results-container")

    ], className="py-4")
])

# --- Main Calculation Callback ---
@callback(
    Output('roi-results-container', 'children'),
    Input('calculate-roi-button', 'n_clicks'),
    State({'type': 'roi-amount', 'index': ALL}, 'value'),
    State({'type': 'roi-date', 'index': ALL}, 'date'),
    prevent_initial_call=True
)
def calculate_roi(n_clicks, amounts, dates):
    if any(a is None for a in amounts) or any(d is None for d in dates):
        return dbc.Alert("Please fill in all amount and date fields.", color="warning", className="mt-3")

    total_investment = 0
    current_value = 0
    cash_flows = []
    flow_dates = []

    for i, item_def in enumerate(INPUT_ROWS_DEF):
        amount = float(amounts[i])
        dt = dates[i]

        if item_def['is_cost']:
            total_investment += amount
            cash_flows.append(-amount)
        else:  # It's the current value
            current_value = amount
            cash_flows.append(amount)

        flow_dates.append(dt)

    # --- Calculations ---
    actual_returns = current_value - total_investment

    try:
        # pyxirr requires at least one positive and one negative flow
        if not (any(cf > 0 for cf in cash_flows) and any(cf < 0 for cf in cash_flows)):
             raise ValueError("Both investment (outflow) and value (inflow) are required for XIRR.")
        
        pd_dates = pd.to_datetime(flow_dates)
        xirr_value = pyxirr.xirr(pd_dates, cash_flows)
        xirr_display = f"{xirr_value:.2%}"
    except Exception:
        xirr_display = "N/A" # Display N/A if XIRR can't be calculated

    # --- Format values for display ---
    investment_display = f"₹{total_investment:,.2f}"
    current_value_display = f"₹{current_value:,.2f}"
    returns_display = f"₹{actual_returns:,.2f}"

    # --- Create Results UI ---
    results_ui = dbc.Row([
        dbc.Col(create_metric_card("Total Investment", investment_display, "secondary"), md=3),
        dbc.Col(create_metric_card("Current Value", current_value_display, "info"), md=3),
        dbc.Col(create_metric_card("Actual Returns", returns_display, "success"), md=3),
        dbc.Col(create_metric_card("XIRR (Annualized)", xirr_display, "primary"), md=3),
    ], className="g-3") # Use gutters for spacing between cards

    return results_ui
