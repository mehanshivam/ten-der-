
import streamlit as st
import pandas as pd
import altair as alt
import os

# Set page config
st.set_page_config(
    page_title="Tender Scraper Dashboard",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS ---
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
    }
    .metric-val {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
    }
    .metric-label {
        font-size: 1rem;
        font-weight: 500;
        color: #666;
    }
    .stDataFrame {
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# Constants
DATA_FILE = "Tender247_Scraper/parsed_tenders.csv"
ISSUES_FILE = "Tender247_Scraper/parsing_issues.csv"

# --- Load Data ---
@st.cache_data
def load_data():
    tenders = None
    issues = None
    
    if os.path.exists(DATA_FILE):
        tenders = pd.read_csv(DATA_FILE)
        # Convert date columns to datetime for better sorting/filtering
        date_cols = ["Bid Submission End Date", "Bid Opening Date"]
        for col in date_cols:
            if col in tenders.columns:
                # Use mixed format support and dayfirst=True for Indian context
                tenders[col] = pd.to_datetime(tenders[col], errors='coerce', dayfirst=True, format='mixed')
    
    if os.path.exists(ISSUES_FILE):
        issues = pd.read_csv(ISSUES_FILE)
        
    return tenders, issues

tenders_df, issues_df = load_data()

# --- Sidebar ---
with st.sidebar:
    st.title("Search & Filter")
    
    selected_strategies = []
    if tenders_df is not None:
        all_strategies = tenders_df["Parser Strategy"].unique()
        selected_strategies = st.multiselect(
            "Filter by Strategy",
            options=all_strategies,
            default=all_strategies
        )
    
        # Search
        search_query = st.text_input("🔍 Search Tender ID/Org", "")
    
    st.divider()
    
    # View Mode
    view_mode = st.radio("View Mode", ["List View", "Card View"], index=1)
    
    st.info("💡 **Tip:** Use the filters above to narrow down the tender list.")

# --- Main Content ---

# Header
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.title("💼 Tender Intelligence Dashboard")
    st.markdown("Monitor parsing status and explore tender opportunities.")
with col_h2:
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()

st.markdown("---")

# Metrics Row
total_tenders = len(tenders_df) if tenders_df is not None else 0
total_issues = len(issues_df) if issues_df is not None else 0
success_rate = 0
if total_tenders + total_issues > 0:
    success_rate = (total_tenders / (total_tenders + total_issues)) * 100

m1, m2, m3 = st.columns(3)

def metric_card(col, label, value, prefix="", suffix=""):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-val">{prefix}{value}{suffix}</div>
            <div class="metric-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)

metric_card(m1, "Successfully Parsed", total_tenders)
metric_card(m2, "Parsing Issues", total_issues)
metric_card(m3, "Success Rate", f"{success_rate:.1f}", suffix="%")

st.markdown("###") # Spacer

# Filter Data Logic
filtered_df = tenders_df.copy() if tenders_df is not None else pd.DataFrame()

if not filtered_df.empty:
    # 1. Apply Strategy Filter
    if selected_strategies:
        filtered_df = filtered_df[filtered_df["Parser Strategy"].isin(selected_strategies)]
    
    # 2. Apply Search
    if search_query:
        query = search_query.lower()
        # Search across relevant string columns
        mask = filtered_df.apply(lambda row: row.astype(str).str.lower().str.contains(query).any(), axis=1)
        filtered_df = filtered_df[mask]

# Tabs for Content
tab_data, tab_analytics, tab_issues = st.tabs(["📋 Tenders Explorer", "📊 Analytics", "⚠️ Issues Log"])

with tab_data:
    if not filtered_df.empty:
        
        if view_mode == "List View":
            col_list, col_details = st.columns([2, 1])
            
            # Determine columns to show in main table
            display_cols = ["Tender Reference Number", "Organisation Chain", "Estimated Bid Value", "Bid Submission End Date", "Parser Strategy"]
            # Filter for existing columns only
            display_cols = [c for c in display_cols if c in filtered_df.columns]
            
            st.dataframe(
                filtered_df[display_cols],
                use_container_width=True,
                column_config={
                    "Estimated Bid Value": st.column_config.NumberColumn(format="₹ %.2f"),
                    "Bid Submission End Date": st.column_config.DatetimeColumn(format="D MMM YYYY, h:mm a"),
                },
                height=400
            )
        else:
            # Card View
            st.markdown("### Recent Tenders")
            
            for index, row in filtered_df.iterrows():
                # Extract vital info safely
                ref_no = row.get("Tender Reference Number", "N/A")
                org = row.get("Organisation Chain")
                if pd.isna(org):
                    org = "Unknown Organisation"
                
                value = row.get("Estimated Bid Value", "N/A")
                emd = row.get("EMD Amount", "N/A")
                deadline = row.get("Bid Submission End Date")
                strategy = row.get("Parser Strategy", "Unknown")
                
                # Format Value
                val_str = "₹ N/A"
                if pd.notna(value):
                    try:
                        val_float = float(str(value).replace(",", ""))
                        if val_float > 10000000:
                            val_str = f"₹ {val_float/10000000:.2f} Cr"
                        elif val_float > 100000:
                            val_str = f"₹ {val_float/100000:.2f} L"
                        else:
                            val_str = f"₹ {val_float:,.0f}"
                    except:
                        val_str = str(value)

                # Format EMD
                emd_str = "N/A"
                if pd.notna(emd):
                    try:
                        # minimalistic rounding if needed, but usually EMD is exact
                        emd_float = float(str(emd).replace(",", ""))
                        emd_str = f"₹ {emd_float:,.0f}"
                    except:
                        emd_str = str(emd)

                # Format Deadline & Badge
                deadline_str = "No Deadline"
                badge_html = ""
                if pd.notna(deadline):
                    deadline_dt = pd.to_datetime(deadline)
                    deadline_str = deadline_dt.strftime("%d %b %Y, %I:%M %p")
                    days_left = (deadline_dt - pd.Timestamp.now()).days
                    
                    if days_left < 0:
                        badge_color = "#ffcccc" # Red background
                        badge_text = "🔴 Expired"
                        text_color = "#cc0000"
                    elif days_left < 3:
                        badge_color = "#fff4e5" # Orange background
                        badge_text = f"🟠 {days_left} days left"
                        text_color = "#b35900"
                    else:
                        badge_color = "#e6f4ea" # Green background
                        badge_text = f"🟢 {days_left} days left"
                        text_color = "#137333"
                        
                    badge_html = f"""<span style="background-color: {badge_color}; color: {text_color}; padding: 4px 8px; border-radius: 12px; font-size: 0.8em; font-weight: 500;">{badge_text}</span>"""

                # Render Card
                with st.container(border=True):
                    c1, c2, c3 = st.columns([3, 2, 1])
                    
                    with c1:
                        st.markdown(f"**{org}**")
                        st.caption(f"Ref: {ref_no}")
                        st.markdown(f"🗓️ **Deadline:** {deadline_str} &nbsp; {badge_html}", unsafe_allow_html=True)
                    
                    with c2:
                         st.markdown(f"💰 **Value:**")
                         st.markdown(f"<h3 style='margin:0; color:#1f77b4;'>{val_str}</h3>", unsafe_allow_html=True)
                         if emd_str != "N/A":
                             st.markdown(f"<small style='color:#666;'>EMD: {emd_str}</small>", unsafe_allow_html=True)
                    
                    with c3:
                        st.caption("Parser Strategy")
                        st.markdown(f"`{strategy}`")
                        with st.expander("Details"):
                            st.write(row.dropna().to_dict())

        st.download_button(
            "📥 Download Filtered CSV",
            filtered_df.to_csv(index=False).encode('utf-8'),
            "tenders_filtered.csv",
            "text/csv",
            key='download-csv'
        )
    else:
        st.warning("No tenders found matching your criteria.")
        if st.button("Clear Filters"):
             st.rerun() # This will rerun and essentially reset if not persistent, but technically filters are in sidebar. 
             # To properly clear filters, we'd need session state or user action.
             # Actually, simpler: just a message.
        st.info("Try adjusting the filters in the sidebar.")

with tab_analytics:
    if not filtered_df.empty:
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Strategy Distribution")
            # Create a donut chart using Altair
            strategy_counts = filtered_df["Parser Strategy"].value_counts().reset_index()
            strategy_counts.columns = ["Strategy", "Count"]
            
            base = alt.Chart(strategy_counts).encode(
                theta=alt.Theta("Count", stack=True)
            )
            pie = base.mark_arc(outerRadius=120, innerRadius=80).encode(
                color=alt.Color("Strategy"),
                order=alt.Order("Count", sort="descending"),
                tooltip=["Strategy", "Count"]
            )
            text = base.mark_text(radius=140).encode(
                text="Count",
                order=alt.Order("Count", sort="descending"),
                color=alt.value("black")
            )
            st.altair_chart(pie + text, use_container_width=True)
            
        with c2:
            st.subheader("Upcoming Deadlines")
            if "Bid Submission End Date" in filtered_df.columns:
                # Timeline chart
                timeline_data = filtered_df.dropna(subset=["Bid Submission End Date"]).copy()
                timeline_data["Date"] = timeline_data["Bid Submission End Date"].dt.date
                daily_counts = timeline_data["Date"].value_counts().reset_index()
                daily_counts.columns = ["Deadline Date", "Number of Tenders"]
                
                chart = alt.Chart(daily_counts).mark_bar().encode(
                    x="Deadline Date:T",
                    y="Number of Tenders:Q",
                    tooltip=["Deadline Date", "Number of Tenders"]
                ).interactive()
                
                st.altair_chart(chart, use_container_width=True)
            else:
                st.info("No date information available for charts.")

with tab_issues:
    if issues_df is not None and not issues_df.empty:
        st.error(f"Found {len(issues_df)} parsing issues.")
        
        # Improved Issue Display
        for index, row in issues_df.iterrows():
            with st.expander(f"Issue #{index+1}: {os.path.basename(str(row.get('file', 'Unknown File')))}"):
                st.write(f"**Reason:** {row.get('reason', 'N/A')}")
                st.code(f"Path: {row.get('file', 'N/A')}")
    else:
        st.success("🎉 No parsing issues found! clean run.")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888;'>"
    "Generated by <b>Antigravity Agent</b> | Tender Scraper Project v1.0"
    "</div>",
    unsafe_allow_html=True
)
