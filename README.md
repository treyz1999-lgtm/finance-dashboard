# Finance Dashboard

A personal finance dashboard built with Python and Streamlit that allows users to upload transaction data, categorize expenses, and visualize spending patterns.

The dashboard reads financial transactions from a CSV file, separates expenses from payments, and allows users to manually assign categories to transactions. Once a transaction description has been categorized, the application saves that information and automatically applies the same category when that description appears in future uploads.

## Features

* Upload financial transaction data from a CSV file
* Clean and process transaction data with Pandas
* Separate debit and credit transactions
* Create custom expense categories
* Manually categorize transactions using an editable table
* Save transaction descriptions for future automatic categorization
* Persist category data using a JSON file
* View total spending grouped by category
* Visualize expenses with an interactive Plotly pie chart
* View total credits and payments

## Tech Stack

* Python
* Streamlit
* Pandas
* Plotly Express
* JSON
* OS

## How It Works

When a CSV file is uploaded, the application:

1. Reads the file into a Pandas DataFrame.
2. Cleans and normalizes the column names.
3. Converts transaction amounts into numeric values.
4. Converts transaction dates into datetime values.
5. Applies previously saved categories.
6. Separates debit and credit transactions.
7. Displays debit transactions in an editable table.
8. Allows users to create and assign custom categories.
9. Saves transaction descriptions to `categories.json`.
10. Groups expenses by category and displays a summary chart.

## Automatic Categorization

The V1 categorization system uses exact transaction-description matching.

For example, if the following transaction:

```text
SPOTIFY USA
```

is assigned to the `Entertainment` category, the application saves the mapping:

```json
{
  "Entertainment": [
    "SPOTIFY USA"
  ]
}
```

When a future CSV contains the same transaction description, it will automatically be categorized as `Entertainment`.

The current system normalizes capitalization and surrounding whitespace before comparing transaction descriptions.

## Expected CSV Format

The uploaded CSV should contain the following columns:

```text
Date
Details
Amount
Currency
Debit/Credit
Status
```

Example:

```csv
Date,Details,Amount,Currency,Debit/Credit,Status
01 Jan 2026,SPOTIFY USA,11.99,USD,Debit,Completed
02 Jan 2026,PAYROLL DEPOSIT,2450.00,USD,Credit,Completed
03 Jan 2026,STARBUCKS,6.75,USD,Debit,Completed
```

Dates should currently use the following format:

```text
DD Mon YYYY
```

Example:

```text
02 Aug 2026
```

The `Debit/Credit` column should contain either:

```text
Debit
Credit
```

## Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd <your-project-folder>
```

Create and activate a virtual environment.

### macOS or Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install streamlit pandas plotly
```

## Running the Application

Run the Streamlit application from the project directory:

```bash
streamlit run main.py
```

Streamlit will start a local development server and open the dashboard in your browser.

The application is usually available at:

```text
http://localhost:8501
```

## Project Structure

```text
finance-dashboard/
├── main.py
├── categories.json
├── sample_bank_statement.csv
└── README.md
```

### `main.py`

Contains the Streamlit interface, transaction-processing logic, categorization system, and data visualizations.

### `categories.json`

Stores category names and their associated transaction descriptions.

This file is created or updated when users save category changes.

Example:

```json
{
  "Uncategorized": [],
  "Food": [
    "CHIPOTLE",
    "STARBUCKS"
  ],
  "Entertainment": [
    "SPOTIFY USA",
    "NETFLIX.COM"
  ]
}
```

### `sample_bank_statement.csv`

Contains sample financial transaction data that can be used to test the dashboard.

## Current Limitations

* Automatic categorization requires an exact transaction-description match.
* Transaction data is not saved to a database.
* Categories are stored in a local JSON file.
* The application does not currently support separate user accounts.
* Users cannot rename or delete categories.
* Saved transaction descriptions cannot currently be removed through the interface.
* The application assumes the uploaded CSV contains the expected columns.
* The dashboard currently focuses mainly on expense categorization and summary reporting.

## Future Improvements

Potential improvements for future versions include:

* Partial keyword matching
* Merchant-name normalization
* Rule-based categorization
* Machine-learning transaction classification
* OpenAI API category suggestions
* Category editing and deletion
* Transaction search and filtering
* Monthly and yearly spending trends
* Budget creation and tracking
* Income-versus-expense comparisons
* Date-range filtering
* Downloadable categorized CSV files
* User authentication
* PostgreSQL database integration
* REST API backend
* React and TypeScript frontend
* Deployment to a cloud platform

## Example Workflow

1. Upload a CSV containing bank transactions.
2. Open the `Expenses (Debits)` tab.
3. Create categories such as:

   * Food
   * Entertainment
   * Transportation
   * Bills
   * Shopping
4. Select a category for each transaction.
5. Click `Save Changes`.
6. Upload another transaction file.
7. Transactions with previously categorized descriptions will automatically receive their saved categories.
8. Review the expense summary and category pie chart.

## Skills Demonstrated

This project demonstrates experience with:

* Python application development
* Streamlit interface development
* Pandas data cleaning and transformation
* CSV file processing
* Session-state management
* JSON data persistence
* Interactive data tables
* Data aggregation
* Financial data visualization
* Error handling
* User-driven categorization workflows

## Roadmap

### Version 1

* CSV upload
* Manual categorization
* JSON category persistence
* Exact-match automatic categorization
* Expense summary
* Interactive expense chart
* Credit summary

### Version 2

* Improved automatic categorization
* Additional analytics and filtering
* Persistent transaction storage
* User accounts
* React and TypeScript frontend
* Python API backend
* Database integration

