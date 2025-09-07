import dash
from dash import dcc, html, Input, Output, State, dash_table, callback, callback_context, no_update
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import pandas as pd
import copy

from calculator import (
    LIQUID_ASSETS_DEFAULTS, ILLIQUID_ASSETS_DEFAULTS, SAVINGS_SCHEMES_DEFAULTS, LIABILITIES_DEFAULTS,
    ALL_LIQUID_ASSETS, ALL_ILLIQUID_ASSETS, ALL_SAVINGS_SCHEMES, ALL_LIABILITIES,
    calculate_net_worth_projection, format_inr
)

# Register the page with the Dash app
dash.register_page(__name__, path='/net-worth-calculator', name="Net Worth Calculator", title="Net Worth Projection")

# --- Style for smaller circular buttons ---
small_button_style = {
    "height": "1.5rem",
    "width": "1.5rem",
    "padding": "0",
    "fontSize": "0.75rem",
    "lineHeight": "1.25",
}

# --- Helper function to create UI for a single item ---
def make_item_ui(item, item_type):
    item_key = item['key']

    # The input field and its remove button are in a row for vertical alignment
    input_and_button_row = dbc.Row(
        [
            dbc.Col(dbc.Input(id={'type': f'{item_type}-value', 'index': item_key}, type="number", value=item['value'], step=1000, size="sm")),
            dbc.Col(
                dbc.Button("−", id={'type': 'remove-item', 'index': item_key}, color="danger", outline=True, className="rounded-circle", style=small_button_style),
                width="auto",
                className="d-flex align-items-center ps-2" # Add padding to the left of the button
            ),
        ],
        align="center",
        className="g-2" # Use gutters for spacing
    )

    # The slider and its label are now in the same row.
    slider_label_text = "Growth Rate" if item_type == 'asset' else "Interest Rate"
    slider_row = dbc.Row([
        dbc.Col(
            dbc.Label(slider_label_text, style={'fontSize': '0.7rem', 'color': 'dimgray'}),
            width="auto",
            className="d-flex align-items-center pe-2" # Center label and add padding to its right
        ),
        dbc.Col(
            dcc.Slider(
                id={'type': f'{item_type}-rate', 'index': item_key},
                min=0.0, max=36.0, step=0.1, value=min(item['rate'], 36.0),
                tooltip={"placement": "bottom", "always_visible": True},
                marks=None,
                className=f"slider-{item_type}"
            ),
        ),
        # This invisible spacer column ensures the main column shrinks to match the width of the input box above.
        dbc.Col(
            html.Div(style={'width': small_button_style['width']}), # Invisible div with same width as button
            width="auto",
            className="ps-2"
        )
    ], className="mt-1 g-2", align="center")

    # The full component stacks the main label, the input/button row, and the slider section
    return html.Div([
        dbc.Label(f"{item['label']} (₹)"),
        input_and_button_row,
        slider_row,
    ], className="mb-2", key=item['key'])

# --- Initial State for dcc.Store ---
initial_store_data = {
    # Use dict.fromkeys to create an ordered set, ensuring no duplicate keys from the source data.
    'active_liquid_assets': list(LIQUID_ASSETS_DEFAULTS.keys()),
    'active_illiquid_assets': list(ILLIQUID_ASSETS_DEFAULTS.keys()),
    'active_savings_schemes': list(SAVINGS_SCHEMES_DEFAULTS.keys()),
    'active_liabilities': list(LIABILITIES_DEFAULTS.keys()),
}

# Create a combined map of just assets for dropdowns and labels.
ALL_ASSETS_FROM_MAP = {
    **ALL_LIQUID_ASSETS,
    **ALL_ILLIQUID_ASSETS,
    **ALL_SAVINGS_SCHEMES
}

# Create a single, definitive map of all items for rendering.
# This ensures there is one source of truth for item properties.
# Note: This assumes keys are unique across all categories (which they should be).
ALL_ITEMS_MAP = {
    **ALL_ASSETS_FROM_MAP,
    **ALL_LIABILITIES,
}

# --- App Layout ---
layout = dbc.Container(fluid=True, children=[
    dcc.Store(id='items-store', data=initial_store_data),
    html.H1("Net Worth Projection Calculator"),
    html.P("Welcome! This tool projects your net worth. Enter your financial details below."),

    dbc.Accordion([
        dbc.AccordionItem(
            title="💰 Section 1: Current Assets & Liabilities",
            children=[
                dbc.Row([
                    dbc.Col([
                        dbc.Row([
                            dbc.Col(dbc.Card(dbc.CardBody([
                                html.H4("Liquid Assets"),
                                html.Div(id='liquid-assets-container'),
                                html.Div([
                                    html.Hr(),
                                    dbc.Row([
                                        dbc.Col(dcc.Dropdown(id='add-liquid_assets-dropdown', placeholder="Add another liquid asset..."), className="pe-2"),
                                        dbc.Col(dbc.Button("+", id='add-liquid_assets-button', n_clicks=0, color="success", outline=True, className="rounded-circle", style=small_button_style), width="auto", className="d-flex justify-content-center align-items-center")
                                    ], align="center", className="g-2")
                                ])
                            ])), md=4),
                            dbc.Col(dbc.Card(dbc.CardBody([
                                html.H4("Illiquid Assets"),
                                html.Div(id='illiquid-assets-container'),
                                html.Div([
                                    html.Hr(),
                                    dbc.Row([
                                        dbc.Col(dcc.Dropdown(id='add-illiquid_assets-dropdown', placeholder="Add another illiquid asset..."), className="pe-2"),
                                        dbc.Col(dbc.Button("+", id='add-illiquid_assets-button', n_clicks=0, color="success", outline=True, className="rounded-circle", style=small_button_style), width="auto", className="d-flex justify-content-center align-items-center")
                                    ], align="center", className="g-2")
                                ])
                            ])), md=4),
                            dbc.Col(dbc.Card(dbc.CardBody([
                                html.H4("Savings Schemes"),
                                html.Div(id='savings-schemes-container'),
                                html.Div([
                                    html.Hr(),
                                    dbc.Row([
                                        dbc.Col(dcc.Dropdown(id='add-savings_schemes-dropdown', placeholder="Add another savings scheme..."), className="pe-2"),
                                        dbc.Col(dbc.Button("+", id='add-savings_schemes-button', n_clicks=0, color="success", outline=True, className="rounded-circle", style=small_button_style), width="auto", className="d-flex justify-content-center align-items-center")
                                    ], align="center", className="g-2")
                                ])
                            ])), md=4),
                        ])
                    ], md=9),
                    dbc.Col(dbc.Card(dbc.CardBody([
                        html.H4("Current Liabilities"),
                        html.Div(id='liabilities-container'),
                        html.Div([
                            html.Hr(),
                            dbc.Row([
                                dbc.Col(dcc.Dropdown(id='add-liabilities-dropdown', placeholder="Add another liability..."), className="pe-2"),
                                dbc.Col(dbc.Button("+", id='add-liabilities-button', n_clicks=0, color="success", outline=True, className="rounded-circle", style=small_button_style), width="auto", className="d-flex justify-content-center align-items-center")
                            ], align="center", className="g-2")
                        ])
                            ]), className="category-card-liability h-100"), md=3),
                ], className="mb-4"),
                dbc.Row([
                    dbc.Col(html.Div(id='total-assets-metric'), md=6),
                    dbc.Col(html.Div(id='total-liabilities-metric'), md=6),
                ], className="mb-3"),
                dbc.Row([
                    dbc.Col(html.Div(id='current-net-worth-metric'), md=12),
                ], className="mb-3"),
            ]
        ),
        dbc.AccordionItem(
            title="📈 Section 2: Savings, Contributions & Debt",
            children=[
                dbc.Row([
                    dbc.Col(dbc.Card(dbc.CardBody([
                        html.H4("Savings & Contributions"),
                        dbc.Label("Monthly Savings from Salary (after tax) (₹)"),
                        dbc.Input(id='monthly-savings-salary', type='number', value=30000, step=1000, size="sm"),
                        dbc.Label("Monthly Savings from Other Sources (after tax) (₹)", className="mt-2"),
                        dbc.Input(id='monthly-savings-other', type='number', value=25000, step=1000, size="sm"),
                        html.H6("Specific Monthly Contributions", className="mt-3"),
                        html.Div(id='specific-contributions-container'),
                        html.Hr(),
                        dbc.Label("Projected Annual Increase in Savings (%)"),
                        dcc.Slider(id='savings-increase-rate', min=0.0, max=20.0, value=3.0, step=0.5,
                                   tooltip={"placement": "bottom", "always_visible": True},
                                   marks=None,
                                   className="slider-asset") # type: ignore
                    ])), className="category-card-savings h-100", md=6),
                    dbc.Col(dbc.Card(dbc.CardBody([
                        html.H4("Monthly Debt Repayments (EMIs)"),
                        html.Div(id='repayments-container')
                    ])), className="category-card-liability h-100", md=6),
                ]),
                html.Hr(),
                dbc.Row([
                    dbc.Col(html.Div(id='total-contributions-metric'), md=6),
                    dbc.Col(html.Div(id='total-repayments-metric'), md=6),
                ])
            ]
        ),
        dbc.AccordionItem(
            title="📊 Section 3: Growth & Timeline Projections",
            children=[
                html.H4("Timeline & Allocation"),
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Years to Project"),
                        dcc.Slider(id='years-to-project', min=1, max=50, value=20, step=1,
                                   tooltip={"placement": "bottom", "always_visible": True}, marks=None, className="slider-asset")
                    ], md=6),
                    dbc.Col([
                        dbc.Label("Allocate Monthly Savings (from Salary/Other) to:"),
                        dcc.Dropdown(id='contribution-target-asset',
                                     options=[{'label': item['label'], 'value': item['key']} for item in ALL_ASSETS_FROM_MAP.values()],
                                     value='investments')
                    ], md=6),
                ])
            ]
        )
    ], always_open=True, active_item=["item-0", "item-1", "item-2"]),

    html.Div(dbc.Button("🚀 Calculate Net Worth Projection", id='calculate-button', n_clicks=0, size="md", className="w-100 mt-4"), className="d-grid"),

    html.Div(id='results-container', className="mt-4")
])

# --- Callback to manage adding/removing items ---
@callback(
    Output('items-store', 'data'),
    Input('add-liquid_assets-button', 'n_clicks'),
    Input('add-illiquid_assets-button', 'n_clicks'),
    Input('add-savings_schemes-button', 'n_clicks'),
    Input('add-liabilities-button', 'n_clicks'),
    Input({'type': 'remove-item', 'index': dash.ALL}, 'n_clicks'),
    State('add-liquid_assets-dropdown', 'value'),
    State('add-illiquid_assets-dropdown', 'value'),
    State('add-savings_schemes-dropdown', 'value'),
    State('add-liabilities-dropdown', 'value'),
    State('items-store', 'data'),
    prevent_initial_call=True
)
def update_items_in_store(
    add_liquid_clicks, add_illiquid_clicks, add_savings_clicks, add_liability_clicks,
    remove_clicks,
    new_liquid_key, new_illiquid_key, new_savings_key, new_liability_key,
    data
):
    triggered_id = callback_context.triggered_id
    if not triggered_id:
        return no_update

    # Make a deep copy of the data to ensure we don't mutate the original state.
    new_data = copy.deepcopy(data)

    # Handle removing an item
    if isinstance(triggered_id, dict) and triggered_id.get('type') == 'remove-item':
        item_key_to_remove = triggered_id['index']
        for category_key, items_list in new_data.items():
            if item_key_to_remove in items_list:
                items_list.remove(item_key_to_remove)
                break

    elif triggered_id == 'add-liquid_assets-button' and new_liquid_key:
        if new_liquid_key not in new_data['active_liquid_assets']:
            new_data['active_liquid_assets'].append(new_liquid_key)
    elif triggered_id == 'add-illiquid_assets-button' and new_illiquid_key:
        if new_illiquid_key not in new_data['active_illiquid_assets']:
            new_data['active_illiquid_assets'].append(new_illiquid_key)
    elif triggered_id == 'add-savings_schemes-button' and new_savings_key:
        if new_savings_key not in new_data['active_savings_schemes']:
            new_data['active_savings_schemes'].append(new_savings_key)
    elif triggered_id == 'add-liabilities-button' and new_liability_key:
        if new_liability_key not in new_data['active_liabilities']:
            new_data['active_liabilities'].append(new_liability_key)

    return new_data

# --- Callback to render all dynamic UI components based on the store ---
@callback(
    Output('liquid-assets-container', 'children'),
    Output('illiquid-assets-container', 'children'),
    Output('savings-schemes-container', 'children'),
    Output('liabilities-container', 'children'),
    Output('specific-contributions-container', 'children'),
    Output('repayments-container', 'children'),
    Input('items-store', 'data')
)
def render_dynamic_ui(data):
    # --- Render Asset/Liability Inputs ---
    def render_category(active_keys, item_type):
        return [make_item_ui(ALL_ITEMS_MAP[key], item_type) for key in active_keys]

    liquid_assets_ui = render_category(data['active_liquid_assets'], 'asset')
    illiquid_assets_ui = render_category(data['active_illiquid_assets'], 'asset')
    savings_schemes_ui = render_category(data['active_savings_schemes'], 'asset')
    liabilities_ui = render_category(data['active_liabilities'], 'liability')

    # --- Render Contribution/Repayment Inputs ---
    visible_savings_keys = data['active_savings_schemes']
    visible_savings_schemes = [ALL_ITEMS_MAP[key] for key in visible_savings_keys]
    
    specific_contributions_ui = [
        html.Div([
            dbc.Label(f"To {scheme['label']} (₹)"),
            dbc.Input(id={'type': 'contrib-value', 'index': scheme['key']}, type='number', value=0, step=100, size="sm")
        ], className="mb-2", key=f"contrib-{scheme['key']}") for scheme in visible_savings_schemes
    ]

    visible_liability_keys = data['active_liabilities']
    visible_liabilities = [ALL_ITEMS_MAP[key] for key in visible_liability_keys]

    repayments_ui = [
        html.Div([
            dbc.Label(f"{item['label']} Payment (₹)"),
            dbc.Input(id={'type': 'repay-value', 'index': item['key']}, type='number', value=0, step=500, size="sm")
        ], className="mb-2", key=f"repay-{item['key']}") for item in visible_liabilities
    ]

    return liquid_assets_ui, illiquid_assets_ui, savings_schemes_ui, liabilities_ui, specific_contributions_ui, repayments_ui

# --- Callback to update the "Add" dropdowns based on available options ---
@callback(
    Output('add-liquid_assets-dropdown', 'options'),
    Output('add-liquid_assets-dropdown', 'disabled'),
    Output('add-illiquid_assets-dropdown', 'options'),
    Output('add-illiquid_assets-dropdown', 'disabled'),
    Output('add-savings_schemes-dropdown', 'options'),
    Output('add-savings_schemes-dropdown', 'disabled'),
    Output('add-liabilities-dropdown', 'options'),
    Output('add-liabilities-dropdown', 'disabled'),
    Input('items-store', 'data')
)
def update_add_dropdowns(data):
    if data is None:
        return [no_update] * 8

    def get_dropdown_props(options_dict, active_keys):
        # Create dropdown options from all possible items in the category,
        # excluding the ones that are already active.
        unselected_options = {k: v for k, v in options_dict.items() if k not in active_keys}
        dropdown_options = [{'label': v['label'], 'value': k} for k, v in unselected_options.items()]
        is_disabled = not unselected_options
        return dropdown_options, is_disabled

    liquid_opts, liquid_disabled = get_dropdown_props(ALL_LIQUID_ASSETS, data['active_liquid_assets'])
    illiquid_opts, illiquid_disabled = get_dropdown_props(ALL_ILLIQUID_ASSETS, data['active_illiquid_assets'])
    savings_opts, savings_disabled = get_dropdown_props(ALL_SAVINGS_SCHEMES, data['active_savings_schemes'])
    liability_opts, liability_disabled = get_dropdown_props(ALL_LIABILITIES, data['active_liabilities'])

    return (
        liquid_opts, liquid_disabled,
        illiquid_opts, illiquid_disabled,
        savings_opts, savings_disabled,
        liability_opts, liability_disabled
    )

# --- Callback for metrics and totals ---
@callback(
    Output('total-assets-metric', 'children'),
    Output('total-liabilities-metric', 'children'),
    Output('current-net-worth-metric', 'children'),
    Output('total-contributions-metric', 'children'),
    Output('total-repayments-metric', 'children'),
    # Asset values
    Input({'type': 'asset-value', 'index': dash.ALL}, 'value'),
    # Liability values
    Input({'type': 'liability-value', 'index': dash.ALL}, 'value'),
    # Contribution values
    Input('monthly-savings-salary', 'value'),
    Input('monthly-savings-other', 'value'),
    Input({'type': 'contrib-value', 'index': dash.ALL}, 'value'),
    # Repayment values
    Input({'type': 'repay-value', 'index': dash.ALL}, 'value'),
)
def update_metrics(asset_values, liability_values, salary_savings, other_savings, specific_contribs, repayments):
    total_assets = sum(v for v in asset_values if v is not None)
    total_liabilities = sum(v for v in liability_values if v is not None)
    current_net_worth = total_assets - total_liabilities

    monthly_savings_from_income = (salary_savings or 0) + (other_savings or 0)
    total_monthly_contribution = monthly_savings_from_income + sum(v for v in specific_contribs if v is not None)
    total_monthly_repayment = sum(v for v in repayments if v is not None)

    net_worth_card = dbc.Card(
        dbc.CardBody(dbc.Row([dbc.Col("Current Net Worth", width="auto", className="fw-bold"), dbc.Col(format_inr(current_net_worth), className="text-end fw-bold")])),
        className="metric-card-networth",
        color="primary",
        outline=True
    )

    return (
        dbc.Card(
            dbc.CardBody(dbc.Row([dbc.Col("Total Assets", width="auto", className="fw-bold metric-text-asset"), dbc.Col(format_inr(total_assets), className="text-end fw-bold metric-text-asset")])),
            className="metric-card-asset",
            color="success",
            outline=True
        ),
        dbc.Card(
            dbc.CardBody(dbc.Row([dbc.Col("Total Liabilities", width="auto", className="fw-bold metric-text-liability"), dbc.Col(format_inr(total_liabilities), className="text-end fw-bold metric-text-liability")])),
            className="metric-card-liability",
            color="danger",
            outline=True
        ),
        net_worth_card,
        dbc.Card(
            dbc.CardBody(dbc.Row([dbc.Col("Total Net Monthly Contribution", width="auto", className="fw-bold metric-text-asset"), dbc.Col(format_inr(total_monthly_contribution), className="text-end fw-bold metric-text-asset")])),
            className="metric-card-asset",
            color="success",
            outline=True
        ),
        dbc.Card(
            dbc.CardBody(dbc.Row([dbc.Col("Total Monthly Debt Repayment", width="auto", className="fw-bold metric-text-liability"), dbc.Col(format_inr(total_monthly_repayment), className="text-end fw-bold metric-text-liability")])),
            className="metric-card-liability",
            color="danger",
            outline=True
        ),
    )

# --- Main Calculation Callback ---
@callback(
    Output('results-container', 'children'),
    Input('calculate-button', 'n_clicks'),
    # State of all dynamic inputs
    State({'type': 'asset-value', 'index': dash.ALL}, 'id'),
    State({'type': 'asset-value', 'index': dash.ALL}, 'value'),
    State({'type': 'asset-rate', 'index': dash.ALL}, 'value'),
    State({'type': 'liability-value', 'index': dash.ALL}, 'id'),
    State({'type': 'liability-value', 'index': dash.ALL}, 'value'),
    State({'type': 'liability-rate', 'index': dash.ALL}, 'value'),
    State({'type': 'contrib-value', 'index': dash.ALL}, 'id'),
    State({'type': 'contrib-value', 'index': dash.ALL}, 'value'),
    State({'type': 'repay-value', 'index': dash.ALL}, 'id'),
    State({'type': 'repay-value', 'index': dash.ALL}, 'value'),
    # State of all static inputs
    State('monthly-savings-salary', 'value'),
    State('monthly-savings-other', 'value'),
    State('savings-increase-rate', 'value'),
    State('years-to-project', 'value'),
    State('contribution-target-asset', 'value'),
    prevent_initial_call=True
)
def run_calculation(
    n_clicks,
    asset_ids, asset_values, asset_rates,
    liability_ids, liability_values, liability_rates,
    contrib_ids, contrib_values,
    repay_ids, repay_values,
    salary_savings, other_savings,
    savings_increase_rate, years_to_project, contribution_target_asset
):
    if n_clicks == 0:
        return no_update

    # --- Reconstruct data structures for the calculator function ---
    assets_data = {
        asset_ids[i]['index']: {'value': asset_values[i] or 0, 'growth': (asset_rates[i] or 0) / 100.0}
        for i in range(len(asset_ids))
    }
    liabilities_data = {
        liability_ids[i]['index']: {'value': liability_values[i] or 0, 'growth': (liability_rates[i] or 0) / 100.0}
        for i in range(len(liability_ids))
    }
    contribution_data = {
        "amount": (salary_savings or 0) + (other_savings or 0),
        "target_asset": contribution_target_asset
    }
    specific_monthly_contributions = {
        contrib_ids[i]['index']: contrib_values[i] or 0
        for i in range(len(contrib_ids))
    }
    monthly_repayments = {
        repay_ids[i]['index']: repay_values[i] or 0
        for i in range(len(repay_ids))
    }

    # --- Run Calculation ---
    projection_df, final_assets, final_liabilities = calculate_net_worth_projection(
        assets=assets_data,
        liabilities=liabilities_data,
        monthly_contribution=contribution_data,
        specific_monthly_contributions=specific_monthly_contributions,
        monthly_repayments=monthly_repayments,
        years=years_to_project,
        savings_increase_rate=(savings_increase_rate or 0) / 100.0
    )

    # --- Create Graph ---
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=projection_df["Year"], y=projection_df["Assets"], name="Assets", line=dict(color='green')))
    fig.add_trace(go.Scatter(x=projection_df["Year"], y=projection_df["Liabilities"], name="Liabilities", line=dict(color='red')))
    fig.add_trace(go.Scatter(x=projection_df["Year"], y=projection_df["Net Worth"], name="Net Worth", line=dict(color='purple', width=4)))
    fig.update_layout(title_text="Net Worth Projection", yaxis_title="Amount (₹)")

    # --- Create Final Breakdown DataFrames ---
    asset_labels = {k: v['label'] for k, v in ALL_ASSETS_FROM_MAP.items()} # This is already a map of items
    final_asset_data = {
        "Asset": [asset_labels.get(k, k.replace('_', ' ').title()) for k, v in final_assets.items() if v > 0],
        "Final Value": [v for v in final_assets.values() if v > 0]
    }
    asset_df = pd.DataFrame(final_asset_data).sort_values(by="Final Value", ascending=False).reset_index(drop=True)

    liability_labels = {k: v['label'] for k, v in ALL_LIABILITIES.items()}
    final_liability_data = {
        "Liability": [liability_labels.get(k, k.replace('_', ' ').title()) for k, v in final_liabilities.items() if v > 0],
        "Final Balance": [v for v in final_liabilities.values() if v > 0]
    }
    liability_df = pd.DataFrame(final_liability_data).sort_values(by="Final Balance", ascending=False).reset_index(drop=True)

    # --- Format DataFrames for Display ---
    formatted_projection_df = projection_df.copy()
    for col in ["Assets", "Liabilities", "Net Worth"]:
        formatted_projection_df[col] = formatted_projection_df[col].apply(format_inr)

    asset_df["Final Value"] = asset_df["Final Value"].apply(format_inr)
    liability_df["Final Balance"] = liability_df["Final Balance"].apply(format_inr)

    # --- Return Results UI ---
    return html.Div([
        html.H3("Net Worth Projection"),
        dcc.Graph(figure=fig),
        html.H3("Projected Values (End of Period)", className="mt-4"),
        dash_table.DataTable(
            data=formatted_projection_df.to_dict('records'),
            columns=[{'name': i, 'id': i} for i in formatted_projection_df.columns],
            style_table={'overflowX': 'auto'}
        ),
        html.H3("Final Asset & Liability Breakdown", className="mt-4"),
        dbc.Row([
            dbc.Col([
                html.H4("Assets"),
                dash_table.DataTable(
                    data=asset_df.to_dict('records'),
                    columns=[{'name': i, 'id': i} for i in asset_df.columns],
                    style_table={'overflowX': 'auto'}
                )
            ], md=6),
            dbc.Col([
                html.H4("Liabilities"),
                dash_table.DataTable(
                    data=liability_df.to_dict('records'),
                    columns=[{'name': i, 'id': i} for i in liability_df.columns],
                    style_table={'overflowX': 'auto'}
                )
            ], md=6),
        ])
    ])