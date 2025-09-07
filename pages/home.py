import dash
from dash import html
import dash_bootstrap_components as dbc

dash.register_page(__name__, path='/', name="Home", title="Investment Calculators")

layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            dbc.Card(dbc.CardBody([
                html.H4("Advertisements"),
                html.P("Advertisements help support this site."),
                # --- Google Ad Unit ---
                # This Iframe safely embeds the Google AdSense ad unit code.
                # IMPORTANT: Replace 'ca-pub-XXXXXXXXXXXXXXXX' with your Publisher ID
                # and 'YYYYYYYYYY' with your specific Ad Unit ID from AdSense.
                html.Iframe(
                    srcDoc='''
                        <style>body {{ margin: 0; }}</style>
                        <!-- Ad Unit Code -->
                        <ins class="adsbygoogle"
                             style="display:block"
                             data-ad-client="ca-pub-7455016608472638"
                             data-ad-slot="5537634537"
                             data-ad-format="auto"
                             data-full-width-responsive="true"></ins>
                        <script>
                             (adsbygoogle = window.adsbygoogle || []).push({{}});
                        </script>
                    ''',
                    # Style the Iframe itself to fit the container
                    style={'width': '100%', 'height': '400px', 'border': 'none'}
                ),
            ]), className="h-100")
        ], md=3),
        dbc.Col([
            dbc.Card(dbc.CardBody([
                html.H4("Calculators"),
                html.P("Choose a calculator from the list below to get started."),
                html.Hr(),
                dbc.Button("💰 Net Worth Projection", href="/net-worth-calculator", color="primary", className="mb-2 w-100"),
                dbc.Button("🏠 Real Estate ROI", href="/real-estate-roi", color="secondary", className="mb-2 w-100"),
                html.Hr(),
                html.P("More calculators coming soon (NPS, PPF, SIP)...")
            ]), className="h-100")
        ], md=9)
    ])
], fluid=True, className="py-4")
