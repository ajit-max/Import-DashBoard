# import streamlit as st
# import pandas as pd
# import numpy as np
# import os
# from datetime import datetime, timedelta

# # --- Page Configuration ---
# st.set_page_config(
#     page_title="Ultimate Import Dashboard",
#     page_icon="🚀",
#     layout="wide"
# )

# # --- Data Loading and Cleaning Function ---
# @st.cache_data
# def load_data(file_path):
#     """Loads, renames, and cleans data from the specified Excel file."""
#     if not os.path.exists(file_path):
#         st.error(f"Error: The file '{file_path}' was not found.")
#         return None
    
#     try:
#         df = pd.read_excel(file_path, header=1)
#         df.columns = df.columns.str.strip()

#         # Automatically rename columns based on known mappings
#         column_mapping = {
#             'Container Laying @': 'STATUS',
#             'BL Received Date': 'OBL Received Date',
#             'DO Validity Date': 'DO VALIDITY'
#         }
#         df.rename(columns=column_mapping, inplace=True)
        
#         # --- Feature Engineering for Reports ---
#         if 'ETA POD' in df.columns:
#             df['ETA POD'] = pd.to_datetime(df['ETA POD'], errors='coerce')
        
#         # Create 'DO Status' from 'DO Released Date'
#         if 'DO Released Date' in df.columns:
#             df['DO Status'] = np.where(pd.notna(df['DO Released Date']), 'Released', 'Pending')
#         else:
#             df['DO Status'] = 'Unknown'

#         # Create 'OBL Status' from 'OBL Received Date'
#         if 'OBL Received Date' in df.columns:
#             df['OBL Status'] = np.where(pd.notna(df['OBL Received Date']), 'Received', 'Not received')
#         else:
#             df['OBL Status'] = 'Unknown'

#         # Standardize 'BL Status' (maps to 'OBL type' in pivots)
#         if 'BL Type' in df.columns:
#             df['BL Status'] = df['BL Type'].fillna('Unknown')
#         else:
#             df['BL Status'] = 'Unknown'

#         # --- Data Type Conversion ---
#         filter_cols = [
#             'Carrier', 'Shipper', 'Port Of Loading', 'DO Status', 'BL Status', 'OBL Status',
#             'Customer Company', 'Container Type', 'Commodity', 'Vessel', 'STATUS',
#             'OCC Status', 'ICD Stock'
#         ]
#         for col in filter_cols:
#             if col in df.columns:
#                 df[col] = df[col].astype(str).replace(['nan', 'NaT'], 'Not Available')

#         if 'MBL / MAWB #' in df.columns:
#             df['MBL / MAWB #'] = df['MBL / MAWB #'].astype(str)
        
#         if 'Container Count' in df.columns:
#             df['Container Count'] = pd.to_numeric(df['Container Count'], errors='coerce').fillna(0)
#         else:
#             df['Container Count'] = 1
        
#         if 'Destination Carrier Free Days' in df.columns and 'ETA POD' in df.columns:
#             today = pd.Timestamp(datetime.now().date())
#             df['Free Days Remaining'] = df['Destination Carrier Free Days'] - (today - df['ETA POD'].dt.normalize()).dt.days
#         else:
#             df['Free Days Remaining'] = np.nan
        
#         return df.dropna(subset=['ETA POD'])
#     except Exception as e:
#         st.error(f"An error occurred while reading the file: {e}")
#         return None

# # --- Report Generation Functions ---

# def show_detention_report(df, days_filter):
#     if 'Free Days Remaining' in df.columns:
#         detention_df = df[df['Free Days Remaining'] == days_filter].copy()
#         if not detention_df.empty:
#             cols_to_show = ['Carrier', 'MBL / MAWB #', 'Container Count', 'ETA POD', 'Free Days Remaining']
#             st.dataframe(detention_df[cols_to_show], use_container_width=True, hide_index=True)
#         else:
#             st.info("No shipments match the specified number of free days remaining.")
#     else:
#         st.warning("Column 'Free Days Remaining' not available for detention report.")

# def show_obl_received_report(df):
#     required_columns = ['Carrier', 'BL Status', 'MBL / MAWB #', 'STATUS', 'Container Count']
#     if all(col in df.columns for col in required_columns):
#         filtered_df = df[df['OBL Status'] == 'Received']
#         if not filtered_df.empty:
#             pivot_table = pd.pivot_table(filtered_df, values='Container Count', index=['Carrier', 'BL Status', 'MBL / MAWB #'],
#                                          columns=['STATUS'], aggfunc='sum', fill_value=0, margins=True, margins_name='Grand Total')
#             st.dataframe(pivot_table.style.format("{:.0f}"), use_container_width=True)
#         else:
#             st.info("No data with OBL Status 'Received' for the selected filters.")
#     else:
#         st.warning(f"Missing one or more required columns for this report: {required_columns}")

# def show_obl_not_received_report(df):
#     if 'OBL Status' in df.columns and 'STATUS' in df.columns:
#         filtered_df = df[df['OBL Status'] == 'Not received']
#         if not filtered_df.empty:
#             pivot = pd.pivot_table(filtered_df, values='Container Count', index='Carrier', columns='STATUS',
#                                    aggfunc='sum', fill_value=0, margins=True, margins_name='Grand Total')
#             st.dataframe(pivot.style.format("{:.0f}"), use_container_width=True)
#         else:
#             st.info("No data with OBL Status 'Not received' for the selected filters.")
#     else:
#         st.warning("Missing 'OBL Status' or 'STATUS' columns for this report.")

# def show_do_released_report(df):
#     required_cols = ['Carrier', 'Commodity', 'MBL / MAWB #', 'DO VALIDITY', 'Container Count']
#     if all(col in df.columns for col in required_cols):
#         released_df = df[df['DO Status'] == 'Released'].copy()
#         if not released_df.empty:
#             display_df = released_df[required_cols].set_index(['Carrier', 'Commodity', 'MBL / MAWB #']).sort_index()
#             st.dataframe(display_df, use_container_width=True)
#         else:
#             st.info("No shipments with DO Status 'Released' for the selected filters.")
#     else:
#         st.warning(f"Missing one or more required columns for this report: {required_cols}")

# def show_top_shipping_lines_report(df):
#     if 'Carrier' in df.columns and 'MBL / MAWB #' in df.columns:
#         summary_df = df.groupby('Carrier').agg(
#             BL_Count=('MBL / MAWB #', 'nunique'),
#             Container_Count=('Container Count', 'sum')
#         ).sort_values(by='Container_Count', ascending=False).reset_index()
#         summary_df.columns = ['Shipping Line', 'Sum of BL count', 'Count of Container No']
#         st.dataframe(summary_df, use_container_width=True, hide_index=True)
#     else:
#         st.warning("Missing 'Carrier' or 'MBL / MAWB #' columns for this report.")

# def show_icd_stock_report(df):
#     required_cols = ['OCC Status', 'Commodity', 'Carrier', 'Container Count']
#     if all(col in df.columns for col in required_cols) and 'ICD Stock' in df.columns:
#         filtered_df = df[df['ICD Stock'] == 'In Stock']
#         if not filtered_df.empty:
#             summary = filtered_df.groupby(['OCC Status', 'Commodity', 'Carrier'])['Container Count'].sum().reset_index()
#             st.dataframe(summary, use_container_width=True, hide_index=True)
#         else:
#             st.info("No 'In Stock' data found at ICD for the selected filters.")
#     else:
#         st.warning(f"Missing one or more required columns for this report: {required_cols + ['ICD Stock']}")

# # --- Main Application ---
# st.title("🚀 Ultimate Import Dashboard")

# file_name = 'Import Master (6).xlsx'
# df = load_data(file_name)

# if df is None:
#     st.stop()

# # --- Sidebar Filters ---
# st.sidebar.title("Dashboard Filters")

# # Date Filter
# st.sidebar.header("Filter by ETA Date")
# date_filter_option = st.sidebar.selectbox("Date Range", ["All Time", "Today", "Next 7 Days", "This Month", "Custom Range"], label_visibility="collapsed")
# start_date, end_date = None, None
# today = datetime.now().date()
# if date_filter_option == "Today": start_date = end_date = today
# elif date_filter_option == "Next 7 Days": start_date, end_date = today, today + timedelta(days=7)
# elif date_filter_option == "This Month":
#     start_date = today.replace(day=1)
#     next_month = start_date.replace(day=28) + timedelta(days=4)
#     end_date = next_month - timedelta(days=next_month.day)
# elif date_filter_option == "Custom Range":
#     min_date, max_date = df['ETA POD'].min().date(), df['ETA POD'].max().date()
#     start_date = st.sidebar.date_input("Start Date", min_date, min_value=min_date, max_value=max_date)
#     end_date = st.sidebar.date_input("End Date", max_date, min_value=min_date, max_value=max_date)

# # Other Filters
# st.sidebar.header("General Filters")
# carriers = st.sidebar.multiselect("Shipping Line (Carrier):", options=sorted(df['Carrier'].unique()))
# customers = st.sidebar.multiselect("Customer Company:", options=sorted(df['Customer Company'].unique()))
# do_status_filter = st.sidebar.multiselect("DO Status:", options=sorted(df['DO Status'].unique()))
# obl_status_filter = st.sidebar.multiselect("OBL Status:", options=sorted(df['OBL Status'].unique()))

# # Detention Filter Control
# st.sidebar.header("Detention Filter")
# free_days_remaining_filter = st.sidebar.number_input(
#     "Show shipments with Days Free Remaining:", min_value=-100, value=6, step=1
# )

# # --- Filtering Logic ---
# query_parts = []
# if start_date and end_date:
#     query_parts.append("(@start_date <= `ETA POD`.dt.date <= @end_date)")
    
# filtered_df = df.copy()
# if query_parts:
#     filtered_df = df.query(" and ".join(query_parts), local_dict={'start_date': start_date, 'end_date': end_date}, engine='python')

# if carriers: filtered_df = filtered_df[filtered_df['Carrier'].isin(carriers)]
# if customers: filtered_df = filtered_df[filtered_df['Customer Company'].isin(customers)]
# if do_status_filter: filtered_df = filtered_df[filtered_df['DO Status'].isin(do_status_filter)]
# if obl_status_filter: filtered_df = filtered_df[filtered_df['OBL Status'].isin(obl_status_filter)]

# # --- Display Area ---
# st.header("Dashboard at a Glance")
# col1, col2, col3, col4 = st.columns(4)
# col1.metric("Total Shipments (BLs)", f"{filtered_df['MBL / MAWB #'].nunique():,}")
# col2.metric("Total Containers", f"{int(filtered_df['Container Count'].sum()):,}")
# col3.metric("DO Released", f"{filtered_df[filtered_df['DO Status'] == 'Released'].shape[0]:,}")
# col4.metric("OBL Not Received", f"{filtered_df[filtered_df['OBL Status'] == 'Not received'].shape[0]:,}")
# st.divider()

# # --- Display All Reports Sequentially ---
# st.subheader(f"🚨 Detention Report ({free_days_remaining_filter} Days Remaining)")
# show_detention_report(filtered_df, free_days_remaining_filter)
# st.divider()

# st.subheader("✅ OBL Received Summary")
# show_obl_received_report(filtered_df)
# st.divider()

# st.subheader("⏳ OBL Not Received Summary")
# show_obl_not_received_report(filtered_df)
# st.divider()

# st.subheader("🚚 DO Released Details")
# show_do_released_report(filtered_df)
# st.divider()

# st.subheader("📊 Top Shipping Lines Summary")
# show_top_shipping_lines_report(filtered_df)
# st.divider()

# st.subheader("📦 ICD Commodity Stock")
# show_icd_stock_report(filtered_df)
# st.divider()

# # Show raw data option
# if st.checkbox("Show Filtered Raw Data"):
#     st.subheader("Filtered Raw Data")
#     st.dataframe(filtered_df)





import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

# --- Page Configuration ---
st.set_page_config(
    page_title="Ultimate Import Dashboard",
    page_icon="🚀",
    layout="wide"
)

# --- Data Loading and Cleaning Function ---
@st.cache_data
def load_data(file_path):
    """Loads, renames, and cleans data from the specified Excel file."""
    if file_path is None:
        st.error("No file uploaded.")
        return None
    
    
    try:
        df = pd.read_excel(file_path, header=1)
        df.columns = df.columns.str.strip()

        # --- Column Mapping (normalize Excel headers to internal names) ---
        column_mapping = {
            'Actual Supplier': 'Shipper',
            'Importer Name': 'Customer Company',
            'BL NO': 'MBL / MAWB #',
            'Container No': 'Container #',
            'Cont size': 'Container Size',
            'Cont count': 'Container Count',
            'BL Count': 'BL Count',
            'Shipping line': 'Carrier',
            'Cycle': 'Cycle',
            'STATUS': 'Container Laying @',
            'Commodity': 'Commodity',
            'ETA': 'ETA POD',
            'Arrived DT/Time': 'ICD Arrival Date IMPORT',
            'DET LAST DATE': 'Detention End Date',
            'Vessel Name': 'Vessel',
            'Train Date': 'Train Date',
            'OBL status': 'BL Received Date',
            'OBL type': 'BL Type',
            'DO status': 'DO Released Date',
            'OBL Remarks': 'OBL Remarks',
            'Payment status': 'Payment Status',
            'Payment details': 'Payment Details',
            'OCC Status': 'OCC Status',
            'EMPTY CLOSURE': 'Empty Closure',
            'DO VALIDITY': 'DO Validity',
            'COURIER DETAILS': 'Courier Details',
            'POL': 'Port Of Loading',
            'FREE DAYS': 'Destination Carrier Free Days',
            'Detention Start': 'Detention Start Date',
            'Haulage': 'Haulage',
            'DO Month': 'DO Month'
        }
        df.rename(columns=column_mapping, inplace=True)
        
        # --- Feature Engineering for Reports ---
        if 'ETA POD' in df.columns:
            df['ETA POD'] = pd.to_datetime(df['ETA POD'], errors='coerce')
        
        # Create 'DO Status' from 'DO Released Date'
        if 'DO Released Date' in df.columns:
            df['DO Status'] = np.where(pd.notna(df['DO Released Date']), 'Released', 'Pending')
        else:
            df['DO Status'] = 'Unknown'

        # Create 'OBL Status' from 'BL Received Date'
        if 'BL Received Date' in df.columns:
            df['OBL Status'] = np.where(pd.notna(df['BL Received Date']), 'Received', 'Not received')
        else:
            df['OBL Status'] = 'Unknown'

        # Standardize 'BL Status' (maps to 'OBL type' in pivots)
        if 'BL Type' in df.columns:
            df['BL Status'] = df['BL Type'].fillna('Unknown')
        else:
            df['BL Status'] = 'Unknown'

        # --- Data Type Conversion ---
        filter_cols = [
            'Carrier', 'Shipper', 'Port Of Loading', 'DO Status', 'BL Status', 'OBL Status',
            'Customer Company', 'Container Size', 'Commodity', 'Vessel', 'Container Laying @',
            'OCC Status', 'ICD Stock'
        ]
        for col in filter_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).replace(['nan', 'NaT'], 'Not Available')

        if 'MBL / MAWB #' in df.columns:
            df['MBL / MAWB #'] = df['MBL / MAWB #'].astype(str)
        
        if 'Container Count' in df.columns:
            df['Container Count'] = pd.to_numeric(df['Container Count'], errors='coerce').fillna(0)
        else:
            df['Container Count'] = 1
        
        if 'Destination Carrier Free Days' in df.columns and 'ETA POD' in df.columns:
            today = pd.Timestamp(datetime.now().date())
            df['Free Days Remaining'] = df['Destination Carrier Free Days'] - (today - df['ETA POD'].dt.normalize()).dt.days
        else:
            df['Free Days Remaining'] = np.nan
        
        if 'Job Number' in df.columns:
            before = len(df)
            df = df.drop_duplicates(subset=['Job Number'])
            after = len(df)
            st.info(f"Removed {before - after} duplicate rows using unique Job Number.")

        # --- Ensure required columns exist for reports ---
        required_columns_defaults = {
            'Carrier': 'Not Available',
            'Commodity': 'Not Available',
            'MBL / MAWB #': 'Not Available',
            'DO Validity': pd.NaT,
            'Container Count': 1,
            'OCC Status': 'Not Available',
            'ICD Stock': 'Not Available'
        }
        for col, default in required_columns_defaults.items():
            if col not in df.columns:
                df[col] = default
        
        return df.dropna(subset=['ETA POD'])
        
    
    
    except Exception as e:
        st.error(f"An error occurred while reading the file: {e}")
        return None

# --- Report Generation Functions ---
def show_detention_report(df, days_filter):
    if 'Free Days Remaining' in df.columns:
        detention_df = df[df['Free Days Remaining'] == days_filter].copy()
        if not detention_df.empty:
            cols_to_show = ['Carrier', 'MBL / MAWB #', 'Container Count', 'ETA POD', 'Free Days Remaining']
            st.dataframe(detention_df[cols_to_show], use_container_width=True, hide_index=True)
        else:
            st.info("No shipments match the specified number of free days remaining.")
    else:
        st.warning("Column 'Free Days Remaining' not available for detention report.")

def show_obl_received_report(df):
    required_columns = ['Carrier', 'BL Status', 'MBL / MAWB #', 'Container Laying @', 'Container Count']
    if all(col in df.columns for col in required_columns):
        filtered_df = df[df['OBL Status'] == 'Received']
        if not filtered_df.empty:
            pivot_table = pd.pivot_table(filtered_df, values='Container Count',
                                         index=['Carrier', 'BL Status', 'MBL / MAWB #'],
                                         columns=['Container Laying @'], aggfunc='sum',
                                         fill_value=0, margins=True, margins_name='Grand Total')
            st.dataframe(pivot_table.style.format("{:.0f}"), use_container_width=True)
        else:
            st.info("No data with OBL Status 'Received' for the selected filters.")
    else:
        st.warning(f"Missing one or more required columns for this report: {required_columns}")

def show_obl_not_received_report(df):
    if 'OBL Status' in df.columns and 'Container Laying @' in df.columns:
        filtered_df = df[df['OBL Status'] == 'Not received']
        if not filtered_df.empty:
            pivot = pd.pivot_table(filtered_df, values='Container Count', index='Carrier',
                                   columns='Container Laying @',
                                   aggfunc='sum', fill_value=0, margins=True, margins_name='Grand Total')
            st.dataframe(pivot.style.format("{:.0f}"), use_container_width=True)
        else:
            st.info("No data with OBL Status 'Not received' for the selected filters.")
    else:
        st.warning("Missing 'OBL Status' or 'Container Laying @' columns for this report.")

def show_do_released_report(df):
    required_cols = ['Carrier', 'Commodity', 'MBL / MAWB #', 'DO Validity', 'Container Count']
    if all(col in df.columns for col in required_cols):
        released_df = df[df['DO Status'] == 'Released'].copy()
        if not released_df.empty:
            display_df = released_df[required_cols].set_index(['Carrier', 'Commodity', 'MBL / MAWB #']).sort_index()
            st.dataframe(display_df, use_container_width=True)
        else:
            st.info("No shipments with DO Status 'Released' for the selected filters.")
    else:
        st.warning(f"Missing one or more required columns for this report: {required_cols}")

def show_top_shipping_lines_report(df):
    if 'Carrier' in df.columns and 'MBL / MAWB #' in df.columns:
        summary_df = df.groupby('Carrier').agg(
            BL_Count=('MBL / MAWB #', 'nunique'),
            Container_Count=('Container Count', 'sum')
        ).sort_values(by='Container_Count', ascending=False).reset_index()
        summary_df.columns = ['Shipping Line', 'Sum of BL count', 'Count of Container No']
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
    else:
        st.warning("Missing 'Carrier' or 'MBL / MAWB #' columns for this report.")

def show_icd_stock_report(df):
    required_cols = ['OCC Status', 'Commodity', 'Carrier', 'Container Count']
    if all(col in df.columns for col in required_cols) and 'ICD Stock' in df.columns:
        filtered_df = df[df['ICD Stock'] == 'In Stock']
        if not filtered_df.empty:
            summary = filtered_df.groupby(['OCC Status', 'Commodity', 'Carrier'])['Container Count'].sum().reset_index()
            st.dataframe(summary, use_container_width=True, hide_index=True)
        else:
            st.info("No 'In Stock' data found at ICD for the selected filters.")
    else:
        st.warning(f"Missing one or more required columns for this report: {required_cols + ['ICD Stock']}")

# --- Main Application ---
st.title("🚀 Ultimate Import Dashboard")

uploaded_file = st.file_uploader("Upload your input file", type=["xlsx"])
if uploaded_file is not None:
    df = load_data(uploaded_file)
else:
    st.warning("Please upload an Excel file to continue.")
    st.stop()

if df is None:
    st.stop()

# --- Sidebar Filters ---
st.sidebar.title("Dashboard Filters")

# Date Filter
st.sidebar.header("Filter by ETA Date")
date_filter_option = st.sidebar.selectbox("Date Range", ["All Time", "Today", "Next 7 Days", "This Month", "Custom Range"], label_visibility="collapsed")
start_date, end_date = None, None
today = datetime.now().date()
if date_filter_option == "Today": start_date = end_date = today
elif date_filter_option == "Next 7 Days": start_date, end_date = today, today + timedelta(days=7)
elif date_filter_option == "This Month":
    start_date = today.replace(day=1)
    next_month = start_date.replace(day=28) + timedelta(days=4)
    end_date = next_month - timedelta(days=next_month.day)
elif date_filter_option == "Custom Range":
    min_date, max_date = df['ETA POD'].min().date(), df['ETA POD'].max().date()
    start_date = st.sidebar.date_input("Start Date", min_date, min_value=min_date, max_value=max_date)
    end_date = st.sidebar.date_input("End Date", max_date, min_value=min_date, max_value=max_date)

# Other Filters
st.sidebar.header("General Filters")
carriers = st.sidebar.multiselect("Shipping Line (Carrier):", options=sorted(df['Carrier'].unique()))
customers = st.sidebar.multiselect("Customer Company:", options=sorted(df['Customer Company'].unique()))
do_status_filter = st.sidebar.multiselect("DO Status:", options=sorted(df['DO Status'].unique()))
obl_status_filter = st.sidebar.multiselect("OBL Status:", options=sorted(df['OBL Status'].unique()))

# Detention Filter Control
st.sidebar.header("Detention Filter")
free_days_remaining_filter = st.sidebar.number_input(
    "Show shipments with Days Free Remaining:", min_value=-100, value=6, step=1
)

# --- Filtering Logic ---
query_parts = []
if start_date and end_date:
    query_parts.append("(@start_date <= `ETA POD`.dt.date <= @end_date)")
    
filtered_df = df.copy()
if query_parts:
    filtered_df = df.query(" and ".join(query_parts), local_dict={'start_date': start_date, 'end_date': end_date}, engine='python')

if carriers: filtered_df = filtered_df[filtered_df['Carrier'].isin(carriers)]
if customers: filtered_df = filtered_df[filtered_df['Customer Company'].isin(customers)]
if do_status_filter: filtered_df = filtered_df[filtered_df['DO Status'].isin(do_status_filter)]
if obl_status_filter: filtered_df = filtered_df[filtered_df['OBL Status'].isin(obl_status_filter)]

# --- Display Area ---
st.header("Dashboard at a Glance")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Shipments (BLs)", f"{filtered_df['MBL / MAWB #'].nunique():,}")
col2.metric("Total Containers", f"{int(filtered_df['Container Count'].sum()):,}")
col3.metric("DO Released", f"{filtered_df[filtered_df['DO Status'] == 'Released'].shape[0]:,}")
col4.metric("OBL Not Received", f"{filtered_df[filtered_df['OBL Status'] == 'Not received'].shape[0]:,}")
st.divider()

# --- Display All Reports Sequentially ---


st.subheader("✅ OBL Received Summary")
show_obl_received_report(filtered_df)
st.divider()

st.subheader("⏳ OBL Not Received Summary")
show_obl_not_received_report(filtered_df)
st.divider()

st.subheader("🚚 DO Released Details")
show_do_released_report(filtered_df)
st.divider()

st.subheader("📊 Top Shipping Lines Summary")
show_top_shipping_lines_report(filtered_df)
st.divider()

st.subheader("📦 ICD Commodity Stock")
show_icd_stock_report(filtered_df)
st.divider()

st.subheader(f"🚨 Detention Report ({free_days_remaining_filter} Days Remaining)")
show_detention_report(filtered_df, free_days_remaining_filter)
st.divider()

# Show raw data option
if st.checkbox("Show Filtered Raw Data"):
    st.subheader("Filtered Raw Data")
    st.dataframe(filtered_df)
