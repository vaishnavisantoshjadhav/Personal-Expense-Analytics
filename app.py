import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# Page configuration
st.set_page_config(
    page_title="Personal Expense Analytics",
    page_icon="💰",
    layout="wide"
)

# Professional Dashboard Styling
st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F0F4F8;
}

/* Main headings */
h1 {
    color: #17365D !important;
    text-align: center;
}

h2, h3 {
    color: #1F4E79 !important;
}

/* Expense summary and metric cards */
[data-testid="stMetric"] {
    background-color: #DCE6F1 !important;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #A6BBD4;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #17365D !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #D9EAF7;
}

/* Input boxes */
.stTextInput input,
.stNumberInput input {
    background-color: white !important;
    color: #17365D !important;
}

/* Dropdown and date fields */
.stSelectbox div[data-baseweb="select"] {
    background-color: white;
    color: #17365D;
}

.stDateInput input {
    background-color: white !important;
    color: #17365D !important;
}

/* Buttons */
.stButton button {
    background-color: #24527A;
    color: white;
    border-radius: 8px;
    border: none;
}

/* Data table */
[data-testid="stDataFrame"] {
    background-color: white;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# Dashboard title
st.title("💰 Personal Expense Analytics Dashboard")
st.write("Track and analyze your daily expenses.")

FILE = "expenses.csv"


# Load saved expenses
if os.path.exists(FILE):
    df = pd.read_csv(FILE)
else:
    df = pd.DataFrame(
        columns=["Date", "Category", "Amount", "Description"]
    )


# Convert data types
if not df.empty:
    df["Date"] = pd.to_datetime(
        df["Date"],
        format="mixed"
    )

    df["Amount"] = pd.to_numeric(df["Amount"])


# Sidebar - Add Expense
st.sidebar.header("Add New Expense")

date = st.sidebar.date_input("Expense Date")

category = st.sidebar.selectbox(
    "Category",
    ["Food", "Travel", "Shopping", "Bills", "Education", "Other"]
)

amount = st.sidebar.number_input(
    "Amount (₹)",
    min_value=0.0,
    step=10.0
)

description = st.sidebar.text_input("Description")


# Save new expense
if st.sidebar.button("Add Expense"):

    if amount > 0:

        new_expense = pd.DataFrame([{
            "Date": str(date),
            "Category": category,
            "Amount": amount,
            "Description": description
        }])

        df = pd.concat(
            [df, new_expense],
            ignore_index=True
        )

        df.to_csv(FILE, index=False)

        st.sidebar.success("Expense saved successfully!")

        st.rerun()

    else:
        st.sidebar.warning(
            "Enter an amount greater than zero."
        )


# Expense Summary
st.subheader("Expense Summary")

total = df["Amount"].sum()

if not df.empty:

    average = df["Amount"].mean()
    highest = df["Amount"].max()
    transactions = len(df)

else:

    average = 0
    highest = 0
    transactions = 0


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Expenses", f"₹{total:,.2f}")
col2.metric("Average Expense", f"₹{average:,.2f}")
col3.metric("Highest Expense", f"₹{highest:,.2f}")
col4.metric("Total Transactions", transactions)


# Filters
st.subheader("Filter Expenses")

if not df.empty:

    col1, col2 = st.columns(2)

    with col1:

        filter_category = st.selectbox(
            "Select Category",
            ["All"] + sorted(
                df["Category"].unique().tolist()
            )
        )

    with col2:

        min_date = df["Date"].min().date()
        max_date = df["Date"].max().date()

        date_range = st.date_input(
            "Select Date Range",
            value=(min_date, max_date)
        )


    filtered_df = df.copy()


    # Category filter
    if filter_category != "All":

        filtered_df = filtered_df[
            filtered_df["Category"] == filter_category
        ]


    # Date filter
    if isinstance(date_range, (tuple, list)):

        if len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date = end_date = date_range[0]

    else:
        start_date = end_date = date_range


    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date) &
        (filtered_df["Date"].dt.date <= end_date)
    ]


    # Filtered summary
    st.metric(
        "Filtered Total Expenses",
        f"₹{filtered_df['Amount'].sum():,.2f}"
    )


    # Display records
    st.subheader("All Expense Records")

    st.dataframe(
        filtered_df,
        width="stretch"
    )


    # Highest Expense Details
    if not filtered_df.empty:

        st.subheader("⭐ Highest Expense Details")

        highest_expense = filtered_df.loc[
            filtered_df["Amount"].idxmax()
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Highest Amount",
            f"₹{highest_expense['Amount']:,.2f}"
        )

        col2.write("**Category**")
        col2.write(highest_expense["Category"])

        col3.write("**Description**")
        col3.write(highest_expense["Description"])


        # Category-wise Analysis
        st.subheader("Category-wise Expenses")

        category_data = filtered_df.groupby(
            "Category"
        )["Amount"].sum()


        # Bar Chart
        fig, ax = plt.subplots()

        category_data.plot(
            kind="bar",
            ax=ax
        )

        ax.set_ylabel("Amount (₹)")
        ax.set_xlabel("Category")
        ax.set_title("Category-wise Spending")

        st.pyplot(fig)


        # Pie Chart
        st.subheader("Category-wise Expense Distribution")

        fig2, ax2 = plt.subplots()

        category_data.plot(
            kind="pie",
            autopct="%1.1f%%",
            ax=ax2,
            startangle=90
        )

        ax2.set_ylabel("")

        st.pyplot(fig2)


        # Monthly Analysis
        st.subheader("Monthly Expense Analysis")

        monthly_data = (
            filtered_df
            .groupby(
                filtered_df["Date"].dt.to_period("M")
            )["Amount"]
            .sum()
        )

        monthly_data.index = monthly_data.index.astype(str)

        st.bar_chart(monthly_data)


        # Daily Expense Analysis
        st.subheader("Daily Expense Analysis")

        daily_data = (
            filtered_df
            .groupby(
                filtered_df["Date"].dt.date
            )["Amount"]
            .sum()
        )

        fig3, ax3 = plt.subplots()

        ax3.plot(
            daily_data.index,
            daily_data.values,
            marker="o",
            linestyle="-"
        )

        ax3.set_xlabel("Date")
        ax3.set_ylabel("Amount (₹)")
        ax3.set_title("Daily Spending Trend")

        plt.xticks(rotation=45)

        st.pyplot(fig3)


        # Download Report
        csv = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Expense Report",
            data=csv,
            file_name="expenses.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No expenses found for the selected filters."
        )

else:

    st.info(
        "Add your first expense to see the analytics."
    )
# Edit Expense
st.subheader("✏️ Edit Expense")

if not df.empty:

    edit_id = st.selectbox(
        "Select expense to edit",
        df.index,
        format_func=lambda x: (
            f"{df.loc[x, 'Date'].date()} - "
            f"{df.loc[x, 'Category']} - "
            f"₹{df.loc[x, 'Amount']}"
        ),
        key="edit_expense"
    )

    with st.form("edit_expense_form"):

        edit_date = st.date_input(
            "Edit Date",
            value=df.loc[edit_id, "Date"].date()
        )

        edit_category = st.selectbox(
            "Edit Category",
            ["Food", "Travel", "Shopping", "Bills", "Education", "Other"],
            index=[
                "Food", "Travel", "Shopping",
                "Bills", "Education", "Other"
            ].index(df.loc[edit_id, "Category"])
        )

        edit_amount = st.number_input(
            "Edit Amount",
            min_value=0.0,
            value=float(df.loc[edit_id, "Amount"]),
            step=10.0
        )

        edit_description = st.text_input(
            "Edit Description",
            value=str(df.loc[edit_id, "Description"])
        )

        update_button = st.form_submit_button(
            "Update Expense"
        )

    if update_button:

        if edit_amount > 0:

            df.loc[edit_id, "Date"] = str(edit_date)
            df.loc[edit_id, "Category"] = edit_category
            df.loc[edit_id, "Amount"] = edit_amount
            df.loc[edit_id, "Description"] = edit_description

            df.to_csv(FILE, index=False)

            st.success("Expense updated successfully!")

            st.rerun()

        else:
            st.warning("Amount must be greater than zero.")

else:
    st.info("No expenses available to edit.")

# Delete Expense
st.subheader("🗑️ Delete Expense")

if not df.empty:

    delete_id = st.selectbox(
        "Select expense to delete",
        df.index,
        format_func=lambda x: (
            f"{df.loc[x, 'Date'].date()} - "
            f"{df.loc[x, 'Category']} - "
            f"₹{df.loc[x, 'Amount']}"
        )
    )

    if st.button("Delete Selected Expense"):

        df = df.drop(delete_id)

        df.to_csv(FILE, index=False)

        st.success(
            "Expense deleted successfully!"
        )

        st.rerun()

else:

    st.info("No expenses available.")