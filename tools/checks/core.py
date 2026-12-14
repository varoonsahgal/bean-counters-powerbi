"""
Core measures shared by every day (the DAX is in lab-3-1; Day 2/4/5 quote these too).

DAX (canonical names, home table _Measures):
  Gross Sales  = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
  Discounts    = SUM ( Sales[DiscountAmount] )
  Net Sales    = [Gross Sales] - [Discounts]
  Units Sold   = SUM ( Sales[Quantity] )
  Orders       = DISTINCTCOUNT ( Sales[OrderID] )
  Avg Ticket   = DIVIDE ( [Net Sales], [Orders] )
  COGS         = SUMX ( Sales, Sales[Quantity] * RELATED ( Products[UnitCost] ) )
  Gross Profit = [Net Sales] - [COGS]
  Gross Margin % = DIVIDE ( [Gross Profit], [Net Sales] )
"""
from .common import one

BASE = """sum(gross) as gross, sum(DiscountAmount) as disc, sum(net) as net, sum(Quantity) as units,
          count(distinct OrderID) as orders, sum(cogs) as cogs"""


def _totals(con, where="true"):
    r = con.execute(f"select {BASE} from s where {where}").fetchone()
    gross, disc, net, units, orders, cogs = [float(x or 0) for x in r]
    return dict(gross=gross, disc=disc, net=net, units=units, orders=orders, cogs=cogs,
                gp=net - cogs, gm=(net - cogs) / net if net else None, ticket=net / orders if orders else None)


def answers(con):
    a = {}
    t = _totals(con)
    a["core_gross"] = (t["gross"], "money")
    a["core_discounts"] = (t["disc"], "money")
    a["core_net"] = (t["net"], "money")
    a["core_net_m"] = (t["net"], "moneyk")
    a["core_units"] = (t["units"], "int")
    a["core_orders"] = (t["orders"], "int")
    a["core_avg_ticket"] = (t["ticket"], "money2")
    a["core_cogs"] = (t["cogs"], "money")
    a["core_gp"] = (t["gp"], "money")
    a["core_gm"] = (t["gm"], "pct1")
    for fy in ("FY2024", "FY2025", "FY2026"):
        f = _totals(con, f"FY = '{fy}'")
        k = fy[-2:]
        a[f"core_net_fy{k}"] = (f["net"], "money")
        a[f"core_orders_fy{k}"] = (f["orders"], "int")
        a[f"core_gm_fy{k}"] = (f["gm"], "pct1")
        a[f"core_ticket_fy{k}"] = (f["ticket"], "money2")
    fy25 = a["core_net_fy25"][0]
    fy26 = a["core_net_fy26"][0]
    a["core_yoy_fy26"] = ((fy26 - fy25) / fy25, "spct1")
    a["home_yoy"] = a["core_yoy_fy26"]
    for y in (2024, 2025, 2026):
        a[f"core_net_{y}"] = (_totals(con, f"Year = {y}")["net"], "money")
    return a


def tests(con):
    t = []
    t.append(("Gross - Discounts == Net (no rounding drift)",
              abs(float(one(con, "select sum(gross) - sum(DiscountAmount) - sum(net) from s"))) < 0.005, ""))
    t.append(("Every sales line joins to the Date table (no lines lost in the view)",
              one(con, "select count(*) from s") == one(con, "select count(*) from sales"), ""))
    t.append(("FY24 + FY25 + FY26 == all-time Net Sales",
              abs(float(one(con, "select sum(net) from s where FY in ('FY2024','FY2025','FY2026')")) -
                  float(one(con, "select sum(net) from s"))) < 0.01, ""))
    return t
