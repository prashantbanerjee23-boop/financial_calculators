import dash
from dash import Dash, html
import dash_bootstrap_components as dbc

# This is the main application file.
# 1. Instantiates the Dash app.
# 2. Sets `use_pages=True` to automatically discover and register pages from the `pages` folder.
# 3. Defines the main layout of the app, including a navigation bar and the page container.

app = Dash(__name__, use_pages=True, external_stylesheets=[dbc.themes.SANDSTONE], suppress_callback_exceptions=True)

# --- Google AdSense Integration ---
# To integrate Google Ads, you need to add the AdSense script to the <head> of your app's HTML.
# You can do this by customizing the app's index_string. The `{{%...%}}` tags are
# placeholders that Dash will fill in automatically.
#
# IMPORTANT: Replace 'ca-pub-XXXXXXXXXXXXXXXX' with your actual Google AdSense Publisher ID.
app.index_string = f'''
<!DOCTYPE html>
<html>
    <head>
        {{%metas%}}
        <title>{{%title%}}</title>
        {{%favicon%}}
        {{%css%}}
        <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX" crossorigin="anonymous"></script>
    </head>
    <body>
        {{%app_entry%}}
        <footer>{{%config%}}{{%scripts%}}{{%renderer%}}</footer>
    </body>
</html>
'''

# The navbar is a good place to put links to your pages.
# Dash automatically populates dash.page_registry with the registered pages.
navbar = dbc.NavbarSimple(
    children=[
        dbc.NavItem(dbc.NavLink("Home", href="/", active="exact")),
    ],
    brand="Financial Calculators",
    brand_href="/",
    color="primary",
    dark=True,
    className="mb-4"
)

app.layout = html.Div([
    navbar,
    dash.page_container
])

# This is the entry point for running the app.
# To start the app, run `python app.py` in your terminal.
if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
