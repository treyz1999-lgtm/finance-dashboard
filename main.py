
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import json
import os

from streamlit import exception, column_config

st.set_page_config(page_title= 'finance dashboard', page_icon =  "🤑", layout="wide")

category_file = "categories.json"

if "categories" not in st.session_state:
    st.session_state.categories = {
        "Uncategorized": []
    }

if os.path.exists(category_file):
    with open(category_file, "r") as f:
        st.session_state.categories = json.load(f)

def save_categories():
    with open(category_file, "w") as f:
        json.dump(st.session_state.categories, f)

def categorize_transactions(df):
    df["Category"] = "Uncategorized"

    for category, keywords in st.session_state.categories.items(): #loop through all the categories, normalize them, go through each row and check if the details match any category
        if category == "Uncategorized" or not keywords:
            continue #if the column is empty, move on

        lower_keywords = [keyword.lower().strip() for keyword in keywords]

        for idx, row in df.iterrows(): #iterate over each row in the df as if it were a list
            details = row["Details"].lower().strip() #get the details of the transaction
            if details in lower_keywords:
                df.at[idx, "Category"] = category

    return df


def load_transactions(file):
    try:
        df = pd.read_csv(file)
        df.columns = [col.strip() for col in df.columns]
        df["Amount"] = df["Amount"].str.replace("," , "").astype(float)
        df["Date"] = pd.to_datetime(df["Date"], format = "%d %b %Y")
        st.write(df)
        return categorize_transactions(df)

    except exception as e:
        st.error(f'Error with file: {str(e)}')
        return None

def add_keyword(category, keyword):
    keyword = keyword.strip()
    if keyword and keyword not in st.session_state.categories[category]:
        st.session_state.categories[category].append(keyword)
        save_categories()
        return True

    return False


def main():
    st.title("Financial Dashboard")
    upload = st.file_uploader("Choose a CSV file", type = ["csv"])

    if upload is not None:
        df = load_transactions(upload)

        if df is not None:
            df_debits = df[df["Debit/Credit"] == "Debit"].copy()
            df_credits = df[df["Debit/Credit"] == "Credit"].copy()

            st.session_state.df_debits = df_debits.copy()

            tab1, tab2 = st.tabs(["Expenses (Debits)", "Payments (Credits)"])
            with tab1:
                new_category = st.text_input("New category name: ")
                add_button = st.button("Add new category")

                if add_button and new_category:
                    if new_category not in st.session_state.categories:
                        st.session_state.categories[new_category] = []
                        save_categories()
                        #st.success(f"Category {new_category} added to dashboard")
                        st.rerun()


                st.subheader("Your Expenses")
                edited_df = st.data_editor(
                    st.session_state.df_debits[["Date","Details","Amount","Category"]],
                    column_config = {
                        "Date": st.column_config.DateColumn("Date",format = "DD/MM/YYYY"),
                        "Amount": st.column_config.NumberColumn("Amount",format = "%.2f USD"),
                        "Category": st.column_config.SelectboxColumn("Category", options =list(st.session_state.categories.keys()))
                    },
                    hide_index=True,
                    use_container_width=True,
                    key = "category_editor"

                )

                save = st.button("Save Changes", type = "primary")
                if save:
                    for idx, row in edited_df.iterrows():
                        new_category = row["Category"]
                        if new_category == st.session_state.df_debits.at[idx, "Category"]:
                            continue #no change was made

                        details = row["Details"]
                        st.session_state.df_debits.at[idx, "Category"] = new_category
                        add_keyword(new_category, details)

                st.subheader('Expense Summary')
                category_totals = st.session_state.df_debits.groupby("Category")["Amount"].sum().reset_index()
                category_totals = category_totals.sort_values("Amount", ascending=False)

                st.dataframe(
                    category_totals,
                    column_config={
                        "Amount": st.column_config.NumberColumn("Amount", format="%.2f USD")
                    },
                    use_container_width=True,
                    hide_index=True
                )

                fig = px.pie(
                    category_totals,
                    values="Amount",
                    names="Category",
                    title="Expenses by Category"
                )
                st.plotly_chart(fig, use_container_width=True)

            with tab2:
                st.subheader("Payments Summary")
                total_payments = df_credits["Amount"].sum()
                st.metric("Total Payments", f"{total_payments:,.2f} USD")
                st.write(df_credits)


main()