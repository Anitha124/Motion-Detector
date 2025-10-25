from motion_detector import df
from bokeh.plotting import figure, show, output_file
from bokeh.models import HoverTool, ColumnDataSource

# Convert datetime to string for tooltips
df["Start_string"] = df["Start"].dt.strftime("%Y-%m-%d %H:%M:%S")
df["End_string"] = df["End"].dt.strftime("%Y-%m-%d %H:%M:%S")

cds = ColumnDataSource(df)

# Create figure
p = figure(x_axis_type='datetime', height=200, width=700, title="Motion Graph")
p.yaxis.minor_tick_line_color = None
p.yaxis.ticker = [0, 1]   # Fix: manually set y-axis ticks

# Add hover tool
hover = HoverTool(tooltips=[("Start", "@Start_string"), ("End", "@End_string")])
p.add_tools(hover)

# Add motion bars
p.quad(left="Start", right="End", bottom=0, top=1, color="green", source=cds)

# Output HTML file
output_file("Graph1.html")
show(p)