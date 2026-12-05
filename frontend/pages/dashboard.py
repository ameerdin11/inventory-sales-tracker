from decimal import Decimal

import pandas as pd
import streamlit as st

from services.api_client import APIError
from services.dashboard_service import get_dashboard


def show_dashboard(token: str):
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] {
            background: #f4f6fa;
        }
        [data-testid="stMainBlockContainer"] {
            max-width: 1420px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .st-key-dashboard-view {
            max-width: 1320px;
            margin: 0 auto;
        }
        .dashboard-header {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            gap: 20px;
            margin: 0 0 24px;
        }
        .dashboard-eyebrow {
            margin: 0 0 6px;
            color: #3976d5;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.14em;
        }
        .dashboard-header h1 {
            margin: 0;
            color: #172033;
            font-size: clamp(1.8rem, 3vw, 2.25rem);
            font-weight: 700;
        }
        .dashboard-subtitle {
            margin: 5px 0 0;
            color: #778398;
            font-size: 0.94rem;
        }
        .dashboard-badge {
            padding: 8px 12px;
            border: 1px solid #dce5f2;
            border-radius: 999px;
            background: #fff;
            color: #52647e;
            font-size: 0.78rem;
            font-weight: 600;
            white-space: nowrap;
        }
        .st-key-dashboard-metrics [data-testid="stMetric"] {
            min-height: 112px;
            padding: 16px;
            border: 1px solid #e4e9f1;
            border-top: 3px solid #3279e8;
            border-radius: 12px;
            background: #fff;
            box-shadow: 0 5px 16px rgba(27, 45, 75, 0.05);
        }
        .st-key-dashboard-metrics [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {
            border-top-color: #1c9a83;
        }
        .st-key-dashboard-metrics [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {
            border-top-color: #7b61d1;
        }
        .st-key-dashboard-metrics [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {
            border-top-color: #e19a35;
        }
        .st-key-dashboard-metrics [data-testid="stMetricLabel"] {
            color: #64748b;
            font-size: 0.8rem;
            font-weight: 500;
            white-space: normal;
        }
        .st-key-dashboard-metrics [data-testid="stMetricValue"] {
            color: #172033;
            font-size: 1.4rem;
            font-weight: 700;
            white-space: nowrap;
        }
        .st-key-dashboard-chart-card,
        .st-key-dashboard-products-card {
            margin-top: 22px;
            padding: 20px 22px 14px;
            border: 1px solid #e4e9f1;
            border-radius: 14px;
            background: #fff;
            box-shadow: 0 5px 18px rgba(27, 45, 75, 0.05);
        }
        .dashboard-section-title {
            margin: 0 0 3px;
            color: #172033;
            font-size: 1.15rem;
            font-weight: 650;
        }
        .dashboard-section-caption {
            margin: 0 0 14px;
            color: #8590a2;
            font-size: 0.82rem;
        }
        .dashboard-chart-legend {
            display: flex;
            align-items: center;
            gap: 18px;
            margin: 0 0 4px;
            color: #64748b;
            font-size: 0.76rem;
        }
        .dashboard-chart-legend-item {
            display: inline-flex;
            align-items: center;
            gap: 7px;
        }
        .dashboard-legend-revenue {
            width: 9px;
            height: 9px;
            border-radius: 2px;
            background: #4f81bd;
        }
        .dashboard-legend-trend {
            width: 16px;
            border-top: 2px dotted #3279e8;
        }
        .dashboard-chart-year {
            margin-left: auto;
            color: #8792a3;
            font-weight: 600;
        }
        .st-key-dashboard-products-card [data-testid="stDataFrame"] {
            border: 1px solid #edf0f5;
            border-radius: 9px;
            overflow: hidden;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.2rem 1rem 2rem;
            }
            .dashboard-header {
                align-items: flex-start;
                flex-direction: column;
                gap: 10px;
            }
            .dashboard-chart-legend {
                flex-wrap: wrap;
                gap: 10px 14px;
            }
            .st-key-dashboard-chart-card,
            .st-key-dashboard-products-card {
                padding: 16px 14px 10px;
            }
        }
        @media (max-width: 1100px) {
            .st-key-dashboard-metrics [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
                gap: 12px;
            }
            .st-key-dashboard-metrics [data-testid="stColumn"] {
                flex: 1 1 calc(50% - 12px) !important;
                min-width: calc(50% - 12px) !important;
            }
        }
        @media (max-width: 560px) {
            .st-key-dashboard-metrics [data-testid="stColumn"] {
                flex-basis: 100% !important;
                min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    try:
        data = get_dashboard(token)
    except APIError as error:
        st.error(error.detail)
        return

    summary = data["summary"]
    with st.container(key="dashboard-view"):
        st.markdown(
            """
            <div class="dashboard-header">
              <div>
                <p class="dashboard-eyebrow">INVENTORY OVERVIEW</p>
                <h1>Dashboard</h1>
                <p class="dashboard-subtitle">A clear view of your shop's performance.</p>
              </div>
              <span class="dashboard-badge">Business overview</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="dashboard-metrics"):
            cols = st.columns(4, gap="medium")
            cols[0].metric("Revenue", f"${Decimal(str(summary['total_revenue'])):,.2f}")
            cols[1].metric("Profit", f"${Decimal(str(summary['total_profit'])):,.2f}")
            cols[2].metric("Sales", summary["number_of_sales"])
            cols[3].metric("Low-stock products", summary["low_stock_products"])

        with st.container(key="dashboard-chart-card"):
            st.markdown(
                """
                <p class="dashboard-section-title">Monthly sales</p>
                <p class="dashboard-section-caption">Revenue with a 3-month moving average</p>
                """,
                unsafe_allow_html=True,
            )
            daily_sales = data["sales_over_time"]
            if daily_sales:
                chart = pd.DataFrame(daily_sales)
                chart["date"] = pd.to_datetime(chart["date"])
                chart["revenue"] = pd.to_numeric(chart["revenue"])
                chart_year = chart["date"].max().year
                month_names = [
                    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
                ]
                yearly_sales = chart[chart["date"].dt.year == chart_year]
                monthly_revenue = yearly_sales.groupby(
                    yearly_sales["date"].dt.month
                )["revenue"].sum()
                monthly_chart = pd.DataFrame(
                    {
                        "month": month_names,
                        "revenue": [
                            float(monthly_revenue.get(month, 0))
                            for month in range(1, 13)
                        ],
                    }
                )
                monthly_chart["trend"] = monthly_chart["revenue"].rolling(
                    window=3,
                    min_periods=1,
                ).mean()
                st.markdown(
                    f"""
                    <div class="dashboard-chart-legend">
                      <span class="dashboard-chart-legend-item">
                        <i class="dashboard-legend-revenue"></i>Revenue
                      </span>
                      <span class="dashboard-chart-legend-item">
                        <i class="dashboard-legend-trend"></i>3-month average
                      </span>
                      <span class="dashboard-chart-year">{chart_year}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                chart_spec = {
                    "layer": [
                        {
                            "mark": {
                                "type": "bar",
                                "color": "#4f81bd",
                                "cornerRadiusTopLeft": 3,
                                "cornerRadiusTopRight": 3,
                            },
                            "encoding": {
                                "x": {
                                    "field": "month",
                                    "type": "ordinal",
                                    "sort": month_names,
                                    "axis": {
                                        "title": None,
                                        "labelAngle": 0,
                                    },
                                },
                                "y": {
                                    "field": "revenue",
                                    "type": "quantitative",
                                    "scale": {"zero": True},
                                    "axis": {
                                        "title": None,
                                        "format": "$,.0f",
                                    },
                                },
                                "tooltip": [
                                    {
                                        "field": "month",
                                        "type": "ordinal",
                                        "title": "Month",
                                    },
                                    {
                                        "field": "revenue",
                                        "type": "quantitative",
                                        "title": "Revenue",
                                        "format": "$,.2f",
                                    },
                                ],
                            },
                        },
                        {
                            "mark": {
                                "type": "line",
                                "color": "#3279e8",
                                "strokeDash": [2, 4],
                                "strokeWidth": 2,
                                "point": {
                                    "filled": True,
                                    "size": 28,
                                },
                            },
                            "encoding": {
                                "x": {
                                    "field": "month",
                                    "type": "ordinal",
                                    "sort": month_names,
                                },
                                "y": {
                                    "field": "trend",
                                    "type": "quantitative",
                                },
                                "tooltip": [
                                    {
                                        "field": "month",
                                        "type": "ordinal",
                                        "title": "Month",
                                    },
                                    {
                                        "field": "trend",
                                        "type": "quantitative",
                                        "title": "3-month average",
                                        "format": "$,.2f",
                                    },
                                ],
                            },
                        },
                    ],
                    "height": 300,
                    "config": {
                        "view": {"stroke": None},
                        "axis": {
                            "domain": False,
                            "gridColor": "#e8edf4",
                            "labelColor": "#64748b",
                            "tickColor": "transparent",
                        },
                    },
                }
                st.vega_lite_chart(
                    monthly_chart,
                    chart_spec,
                    height=300,
                    width="stretch",
                )
            else:
                st.info("Sales data will appear here after your first sale.")

        with st.container(key="dashboard-products-card"):
            st.markdown(
                """
                <p class="dashboard-section-title">Top-selling products</p>
                <p class="dashboard-section-caption">Your best performers by units sold.</p>
                """,
                unsafe_allow_html=True,
            )
            top_products = data["top_selling_products"]
            if top_products:
                products_frame = pd.DataFrame(top_products)
                products_frame["revenue"] = pd.to_numeric(products_frame["revenue"])
                st.dataframe(
                    products_frame,
                    width="stretch",
                    hide_index=True,
                    column_order=["name", "sku", "quantity_sold", "revenue"],
                    column_config={
                        "product_id": None,
                        "name": st.column_config.TextColumn("Product"),
                        "sku": st.column_config.TextColumn("SKU"),
                        "quantity_sold": st.column_config.NumberColumn(
                            "Units sold",
                            format="%d",
                        ),
                        "revenue": st.column_config.NumberColumn(
                            "Revenue",
                            format="$%.2f",
                        ),
                    },
                )
            else:
                st.info("No sales have been recorded yet.")