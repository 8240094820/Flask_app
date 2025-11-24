
def irregular_interest_received(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)

    # Filter only 'Interest Received'
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")
    unique_month_count = df["Date"].dt.to_period("M").nunique()
    interest_df = df[df['Transaction Purpose'] == 'Interest Received'].reset_index(drop=True)

    if not interest_df.empty:
        # Add Year-Month column
        interest_df["Year-Month"] = interest_df["Date"].dt.to_period("M").astype(str)

        interest_df = interest_df.sort_values("Year-Month", ascending=True)
        first_month = interest_df['Year-Month'].iloc()[0]
        # print(first_month)


        first_group_key = interest_df["Year-Month"].unique()[0]
        first_group = interest_df[interest_df["Year-Month"] == first_group_key]

        second_month_df = interest_df[~(interest_df['Year-Month'] == first_month)]


        # Create a dictionary to store results
        # print(first_group)
        # print(second_month_df)

        results = {}

        # Iterate over each base month
        column_name_list = []
        for idx, base_row in first_group.iterrows():
            base_month = base_row['Year-Month']
            base_day = base_row['Date'].day
            column_name = f"match_with_{base_month}_{base_day}"
            column_name_list.append(column_name)

            # Initialize column with False
            interest_df[column_name] = False

            # Compare base_day with other months' days
            for i, row in second_month_df.iterrows():
                current_month = row['Year-Month']
                if current_month == base_month:
                    continue
                if abs(row['Date'].day - base_day) <= 5:
                    interest_df.loc[idx,column_name] = True

                    interest_df.loc[i, column_name] = True

        interest_df['final_analsysis'] = interest_df[column_name_list].any(axis=1)

        # print(df)
        interest_final_df = interest_df[interest_df['final_analsysis'] == False]
        interest_final_df = interest_final_df[["Date", "Description", "Debit","Credit","Balance"]].copy()
        
        flag = "No"

        if not interest_final_df.empty:
            # print("fff")
            flag = "Yes"
    else:
        interest_final_df = pd.DataFrame()
        flag = 'No'

    if len(interest_final_df) == 1 and unique_month_count ==1:

        interest_final_df = pd.DataFrame()
        flag = 'No'
 
    return interest_final_df, flag

def irregular_salary(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)

    # Filter only 'Interest Received'
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")
    unique_month_count = df["Date"].dt.to_period("M").nunique()
    interest_df = df[df['Transaction Purpose'] == 'Salary'].reset_index(drop=True)

    # Add Year-Month column
    interest_df["Year-Month"] = interest_df["Date"].dt.to_period("M").astype(str)

    interest_df = interest_df.sort_values("Year-Month", ascending=True)

    if not interest_df.empty:
        first_month = interest_df['Year-Month'].iloc()[0]
        # print(first_month)


        first_group_key = interest_df["Year-Month"].unique()[0]
        first_group = interest_df[interest_df["Year-Month"] == first_group_key]

        second_month_df = interest_df[~(interest_df['Year-Month'] == first_month)]


        # Create a dictionary to store results
        # print(first_group)
        # print(second_month_df)

        results = {}

        # Iterate over each base month
        column_name_list = []
        for idx, base_row in first_group.iterrows():
            base_month = base_row['Year-Month']
            base_day = base_row['Date'].day
            column_name = f"match_with_{base_month}_{base_day}"
            column_name_list.append(column_name)

            # Initialize column with False
            interest_df[column_name] = False

            # Compare base_day with other months' days
            for i, row in second_month_df.iterrows():
                current_month = row['Year-Month']
                if current_month == base_month:
                    continue
                if abs(row['Date'].day - base_day) <= 5:
                    interest_df.loc[idx,column_name] = True

                    interest_df.loc[i, column_name] = True

        interest_df['final_analsysis'] = interest_df[column_name_list].any(axis=1)

        # print(df)
        interest_final_df = interest_df[interest_df['final_analsysis'] == False]
        interest_final_df = interest_final_df[["Date", "Description", "Debit","Credit","Balance"]].copy()
        
        flag = "No"

        if not interest_final_df.empty:
            flag = "Yes"
            
        return interest_final_df, flag
    
    else:
        interest_final_df = pd.DataFrame()
    #     interest_final_df = pd.DataFrame({
    #     "Date": [""],
    #     "Description": [""],
    #     "Credit": [""],
    #     "Debit": [""],
    #     "Balance": [""]
    # })

        # interest_final_df = pd.DataFrame({})
        flag = "No"

    if len(interest_final_df) == 1 and unique_month_count ==1:

        interest_final_df = pd.DataFrame()
        flag = 'No'

    return interest_final_df, flag


def suspicious_atm_withdrwal(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)

    # Filter only 'Interest Received'
    # interest_df = df[[df['Transaction Method'] == 'Cash - ATM Withdrawal' ]& [df['Transaction Purpose'] == 'Cash Withdrawal']].reset_index(drop=True)

    interest_df = df[
        (df['Transaction Method'] == 'Cash - ATM Withdrawal') & 
        (df['Transaction Purpose'] == 'Cash Withdrawal')
    ].reset_index(drop=True)

    # Add column to mark close match
    # print("interest_df",interest_df)
    
    interest_df["Date"] = pd.to_datetime(interest_df["Date"],format=format_date).dt.floor("D")
    ATM_fraud_Indicator = "No"
    ATM_fraud_Transactions = []

    if not interest_df.empty:
        for idx, row in interest_df.iterrows():
            # if row['Debit'] % 100 != 0:
            #     ATM_fraud_Indicator = "Yes"
            #     ATM_fraud_Transactions.append(row)
            debit_value = row.get('Debit', None)

            # Ensure it's a valid number (not NaN or non-numeric)
            if isinstance(debit_value, (int, float)) and not pd.isna(debit_value):
                if debit_value % 100 != 0:
                    ATM_fraud_Indicator = "Yes"
                    ATM_fraud_Transactions.append(row)
    else:
        ATM_fraud_Transactions = pd.DataFrame()

    # Print result
    # print("ATM Fraud Indicator:", ATM_fraud_Indicator)
    # print("Suspicious Transactions:")
    # print(pd.DataFrame(ATM_fraud_Transactions))


    ATM_fraud_Transactions = pd.DataFrame(ATM_fraud_Transactions)
    if not ATM_fraud_Transactions.empty:
        ATM_fraud_Transactions = ATM_fraud_Transactions[["Date", "Description", "Debit","Credit","Balance"]].copy()

    else:
        ATM_fraud_Transactions = pd.DataFrame()
        # ATM_fraud_Transactions = pd.DataFrame({
        #     "Date": [""],
        #     "Description": [""],
        #     "Credit": [""],
        #     "Debit":[""],
        #     "Balance":[""]
        # })


    return ATM_fraud_Transactions,ATM_fraud_Indicator



def holiday_transaction(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")
    year = df['Date'].dt.year.unique().tolist() 
    year = pd.Series(year).dropna()
    year = year[year != 0].tolist()
    country_holidays = holidays.country_holidays('IN', years=year)  
    all_holidays = {**country_holidays}
    holiday_rows = df[df['Date'].isin(all_holidays.keys())]
    holiday_rows['Year-Month'] = holiday_rows['Date'].dt.to_period('M').astype(str) 

    # Converts to "YYYY-MM"
    # hoilday_transaction = []
    # hoilday_tranaction_fraud_idicator = False


    hoilday_tranaction_fraud_idicator = not holiday_rows.empty
    if hoilday_tranaction_fraud_idicator:
        hoilday_tranaction_fraud_idicator = "Yes"
    else:
        hoilday_tranaction_fraud_idicator = 'No'

    # for i in holiday_rows:
    #         print("ttt",i)
    #         hoilday_transaction.append(i)
    #         hoilday_tranaction_fraud_idicator = True
        
    # hoilday_transaction = pd.DataFrame(hoilday_transaction)

    # print(hoilday_transaction)
    holiday_rows = holiday_rows[["Date", "Description", "Debit","Credit","Balance"]].copy()

    return holiday_rows, hoilday_tranaction_fraud_idicator


def suspicious_salary_credit(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")
    year = df['Date'].dt.year.unique().tolist() 
    year = pd.Series(year).dropna()
    year = year[year != 0].tolist()
    country_holidays = holidays.country_holidays('IN', years=year)  # Change 'IN' to your country code
    all_holidays = {**country_holidays}
    # Filter rows where the date is either a government bank holiday or a Sunday
    holiday_rows = df[df['Date'].isin(all_holidays.keys()) & df["Transaction Purpose"] == "Salary"]
    holiday_rows['Year-Month'] = holiday_rows['Date'].dt.to_period('M').astype(str) 

    # Converts to "YYYY-MM"
    hoilday_transaction = []
    hoilday_tranaction_fraud_idicator = "No"

    for i in holiday_rows:
            hoilday_transaction.append(i)
            hoilday_tranaction_fraud_idicator = "Yes"


    hoilday_transaction = pd.DataFrame(hoilday_transaction)
    hoilday_transaction = hoilday_transaction[["Date", "Description", "Debit","Credit","Balance"]].copy()


    return hoilday_transaction, hoilday_tranaction_fraud_idicator


def eod_balance_greater(transactions):
    df = pd.DataFrame(transactions)
    df["Date"] = pd.to_datetime(df["Date"], format=format_date).dt.floor("D")

    # Compute end-of-day balances
    df["Month-Year"] = df["Date"].dt.strftime("%Y-%m")
    daily_close = (
        df.groupby(["Month-Year", "Date"])
        .last()                # last() keeps Description, Debit, Credit, Balance
        .reset_index()
    )

    # Flag negative and very high days
    neg_dates  = daily_close.loc[daily_close["Balance"] < 0,  "Date"]
    high_dates = daily_close.loc[daily_close["Balance"] > 1500000, "Date"]

    neg_flag  = "Yes" if not neg_dates.empty  else "No"
    high_flag = "Yes" if not high_dates.empty else "No"

    # Grab the full transaction row for those dates
    negative_balance_rows = df[df["Date"].isin(neg_dates)].groupby("Date").last().reset_index()
    high_balance_rows     = df[df["Date"].isin(high_dates)].groupby("Date").last().reset_index()

    # Only keep the columns you want
    cols = ["Date", "Description", "Debit", "Credit", "Balance"]
    return (
        high_balance_rows[cols].copy(), high_flag,
        negative_balance_rows[cols].copy(), neg_flag
    )


def is_round_figure(x):
    if x < 1000:  # Optional threshold: skip values less than 1000
        return False
    return x % 1000 == 0

def salary_round_figure(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"], format=format_date).dt.floor("D")

    df = df[df["Transaction Purpose"] == "Salary"]

    df = df.fillna(0)

    df = df[
        (df["Credit"] > 0) &
        df["Credit"].apply(is_round_figure)
    ]

    flag ="No"

    if not df.empty:
        flag = "Yes"

    df = df[["Date", "Description", "Debit","Credit","Balance"]].copy()

    return df, flag   


def suspicious_rtgs_transaction(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)
    # Step 1: Filter salary rows
    rtgs_df = df[df['Transaction Method'] == 'Transfer - RTGS'].copy()
    rtgs_df["Date"] = pd.to_datetime(rtgs_df["Date"],format=format_date).dt.floor("D")

    # print("ff",rtgs_df)

    filtered_rtgs = rtgs_df[
        ((rtgs_df['Credit'] < 200000) & (rtgs_df['Credit'].notna())) |
        ((rtgs_df['Debit'] < 200000) & (rtgs_df['Debit'].notna()))
    ]


    flag = "No"
    if not filtered_rtgs.empty:
        flag = "Yes"

    filtered_rtgs = filtered_rtgs[["Date", "Description", "Debit","Credit","Balance"]].copy()
    
    return filtered_rtgs, flag

def atm_withdrwal_after_rtgs(transaction_method_purpose_json):
    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.date

    # 1. Identify NEFT/RTGS rows and total by date
    neft_rtgs_df = df[df['Transaction Method'].isin(['Transfer - NEFT','Transfer - RTGS'])]
    neft_rtgs_sum = neft_rtgs_df.groupby('Date')['Credit'].sum()
    high_value_dates = neft_rtgs_sum[neft_rtgs_sum > 1000000].index  # Over 10 lakhs

    # 2. Create a list of dates to check: same day or next day
    check_dates = set(high_value_dates)
    check_dates.update(high_value_dates + pd.Timedelta(days=1))

    # 3. Filter ATM withdrawals on those dates
    atm_withdrawals = df[
        (df['Transaction Method'] == 'Cash - ATM Withdrawal') &
        (df['Date'].isin(check_dates))
    ]

    # print(atm_withdrawals)

    flag ="No"

    if not atm_withdrawals.empty:
        flag = "Yes"

    atm_withdrawals = atm_withdrawals[["Date", "Description", "Debit","Credit","Balance"]].copy()
    

    return atm_withdrawals, flag

def interest_credit_transaction(transaction_method_purpose_json):
    
    df= pd.DataFrame(transaction_method_purpose_json)
    # Filter only 'Interest Received'
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")

    interest_df = df[df['Transaction Purpose'] == 'Interest Received'].sort_values(by='Date').reset_index(drop=True)

    # Calculate difference in days between consecutive dates
    interest_df['diff_days'] = interest_df['Date'].diff().dt.days

    # Drop the first NaN difference
    diffs = interest_df['diff_days'].dropna()
    # print("diffs",diffs)
    interest_df = interest_df[interest_df['diff_days'].notna()]
    interest_df['indicator'] =  interest_df['diff_days'].apply(lambda x: (25 <= x <= 35) or (85 <= x <= 95) or (175 <= x <= 185))
    # interest_df['indicator'] =  interest_df['diff_days'].apply(lambda x: (25 <= x <= 35) or (85 <= x <= 95) or (175 <= x <= 185))

    final_value = interest_df[interest_df['indicator'] == False]
    value = final_value[["Date", "Description", "Debit","Credit","Balance"]].copy()

    # print("value",value)
    # Analyze the frequency
    flag = "No"
    if diffs.between(25, 35).all():
        frequency = 'Monthly'
        flag = "No"
    elif diffs.between(85, 95).all():
        frequency = 'Quarterly'
        flag = "No"
    elif diffs.between(175, 185).all():
        frequency = 'Half-Yearly'
        flag = "No"
    else:
        frequency = 'Irregular'
        flag = "Yes"

    # print(f"The 'Interest Received' pattern is: {frequency}")

    # interest_df
    return value,flag


def equal_cr_dr(transaction_method_purpose_json):
    df = pd.DataFrame(transaction_method_purpose_json)

    credit_sum = df["Credit"].sum()
    debit_sum = df['Debit'].sum()

    flag = "No"
    if credit_sum == debit_sum:

        flag = "yes"

    return flag

def immedicate_big_trns_salary_cr(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")

    # Separate salary credits and other transactions
    salary_df = df[df['Transaction Purpose'] == 'Salary'].sort_values('Date').reset_index(drop=True)
    other_df = df[(df['Transaction Purpose'] != 'Salary') & (df['Debit'] > 0) & (df['Debit'].notna())].reset_index(drop=True)

    # Find forged entries
    forged_entries = []

    for _, salary_row in salary_df.iterrows():
        salary_date = salary_row['Date']
        salary_amount = salary_row['Credit']
        
        # Define the 5-day window after salary credit
        window_start = salary_date
        window_end = salary_date + pd.Timedelta(days=5)
        min_withdrawal = 0.7 * salary_amount
        
        # Find withdrawals in the time window that exceed the 70% threshold
        matching_withdrawals = other_df[
            (other_df['Date'] > window_start) &
            (other_df['Date'] <= window_end) &
            (other_df['Debit'] >= min_withdrawal)
        ]
        
        if not matching_withdrawals.empty:
            forged_entries.append(matching_withdrawals)

    # Combine all matching forged withdrawals
    flag = "No"
    if forged_entries:
        forged_entries = pd.concat(forged_entries).drop_duplicates().reset_index(drop=True)
        flag = "Yes"


    if len(forged_entries) > 0:
        forged_entries = forged_entries[["Date", "Description", "Debit","Credit","Balance"]].copy()
    else:
        forged_entries = pd.DataFrame()
    return forged_entries, flag


def frequence_refund(transaction_method_purpose_json):
    df = pd.DataFrame(transaction_method_purpose_json)

    # Create 'month-year' column
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")

    df['month-year'] = df['Date'].dt.to_period("M").astype(str)

    # Get all months in the data
    all_months = df['month-year'].unique()

    # Get months where refund occurred
    refund_months = df[df['Transaction Purpose'] == 'Refunds & Reversals']['month-year'].unique()
    refrund_value = df[df['Transaction Purpose'] == 'Refunds & Reversals']
    refrund_value = refrund_value[["Date", "Description", "Debit","Credit","Balance"]].copy()

    # print("ddd",refund_months)
    # print("ggg",all_months)
    # Check for missing months
    # if len(refund_months) > 0:
    #     missing_months = set(all_months) - set(refund_months)

    #     # print(missing_months)

    # missing_count = len(missing_months)
    total_months = len(set(all_months)) 

    flag = "No"
    # print("missing_count",missing_count)
    # print("total_months",total_months)
    # print("ffh",int(total_months/2))

    if len(set(refund_months)) >=  int(total_months/2):
        flag = "Yes"
    else:
        flag = "No"
        refrund_value = pd.DataFrame()
    return refrund_value,flag

def frquence_return_cheque(transaction_method_purpose_json): 
    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"], format=format_date).dt.floor("D")

    # Calculate counts (number of transactions)
    inward_count = df[df['Transaction Purpose'] == 'cheque inward'].shape[0]
    return_count = df[df['Transaction Purpose'] == 'cheque return'].shape[0]
    return_df = df[df['Transaction Purpose'] == 'cheque return']
    return_df = return_df[["Date", "Description", "Debit","Credit","Balance"]].copy()

    # Check if return count is more than 50% of inward count
    threshold = 0.5 * inward_count

    # print(f"Total Cheque Inward Transactions: {inward_count}")
    # print(f"Total Cheque Return Transactions: {return_count}")
    # print(f"50% of Inward Transactions: {threshold}")


    flag = "No"
    if return_count  > threshold:
        flag = "Yes"
        
    return return_df, flag



def is_round_figure(x):
    if x < 1000:  # Optional threshold: skip values less than 1000
        return False
    return x % 1000 == 0


def rounded_amount_trasaction(transaction_method_purpose_json):
    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"], format=format_date).dt.floor("D")

    # Flag round figures
    df['credit_indicator'] = df['Credit'].apply(is_round_figure)
    df['debit_indicator']  = df['Debit'].apply(is_round_figure)

    # Count total credit & debit transactions (positive and non-null)
    count_credit = df['Credit'].gt(0).sum()
    count_debit  = df['Debit'] .gt(0).sum()

    # Count how many of those are round figures
    count_credit_indicator = df.loc[df['Credit'] > 0, 'credit_indicator'].sum()
    count_debit_indicator  = df.loc[df['Debit']  > 0, 'debit_indicator'].sum()

    # Compute thresholds
    credit_threshold = 0.5 * count_credit
    debit_threshold  = 0.5 * count_debit

    # print(count_credit_indicator)
    # print(credit_threshold)
    # print(count_debit_indicator)
    # print(debit_threshold)
    # Flag if more than 50% are round amounts
    flag = (
        (count_credit_indicator > credit_threshold)
        or
        (count_debit_indicator  > debit_threshold)
    )

    indicator = "No"
    if flag:
        indicator = "Yes"


    return indicator


def suspicious_expense(transaction_method_purpose_json):
    df = pd.DataFrame(transaction_method_purpose_json)

    # Step 1: Filter salary data
    expense_df = df[df['Transaction Purpose'].isin(["Payment - Travel & Transport","Payment - Hotel Accommodation","Payment - Food","Payment - Education & Learning","Payment - Health & Medical","Payment - Entertainment","Payment - Shopping/Purchase"])].copy()

    # Step 2: Extract year-month
    expense_df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")
    expense_df['month'] = expense_df['Date'].dt.to_period('M')
    # print()

    # Step 3: Group by month and sum
    monthly_expense = expense_df.groupby('month')['Debit'].sum().reset_index()
    # monthly_expense['month'] = monthly_expense['month'].dt.to_timestamp()

    # # Step 4: Calculate percentage change
    monthly_expense['pct_change'] = abs((monthly_expense['Debit'].pct_change())* 100)

    # # Step 5: Flag if increase is more than 10%
    # print(monthly_expense['pct_change'])
    monthly_expense['increase_gt_10pct'] = monthly_expense['pct_change'] > 10

    increased_months = monthly_expense[monthly_expense['increase_gt_10pct']]

    # print("ff",increased_months['month'])

    # for month in increased_months['month']:
    #     print("Month with >10% change:", month)

    expense_df1 = expense_df[expense_df["month"].isin(increased_months['month'])].reset_index(drop=True)

    flag = "No"
    if not expense_df1.empty:
        flag = "Yes"
    
        expense_df1 = expense_df1[["Date", "Description", "Debit","Credit","Balance"]].copy()

    else:
        expense_df1 = pd.DataFrame()

    return expense_df1, flag

def metadata_analysis(file_bytes, file_ext):
    if file_ext.lower() != 'pdf':
        return "No"

    # Load your PDF file
    reader = PdfReader(io.BytesIO(file_bytes))
    # reader = PdfReader(r"C:\Users\b24020\Downloads\01104583_MAIN_Bank_Statement (1).pdf")

    # Extract metadata
    metadata = reader.metadata

    # for key, value in metadata.items():
    #     print(f"{key}: {value}")

    # Check if modified date exists and is different from creation date
    creation = metadata.get('/CreationDate', '')
    modified = metadata.get('/ModDate', '')

    flag = "No"
    if modified and creation and modified != creation:
        print(" The PDF was modified after creation.")
        flag = "Yes"
        
    elif modified and not creation:
        flag = "Yes" 
        print("\nThe PDF has a modified date but no creation date.")
    else:
        flag = "No"
        print("\nNo evidence of editing (modification date matches creation date or missing).")

    return flag


def salary_unchage(transaction_method_purpose_json):
    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df["Date"],format=format_date).dt.floor("D")
    df = df.sort_values('Date').reset_index(drop=True)
    

    buffer = 0.10

    df['unchanged_3m'] = 'No'

    salary_idx = df[df['Transaction Purpose'] == 'Salary'].index
    amounts = df.loc[salary_idx, 'Credit']

    rolling_flags = (amounts.rolling(3)
                    .apply(lambda x: (x.max() - x.min()) <= buffer * x.min(), raw=True)
                    .fillna(0).astype(bool))

    df.loc[salary_idx, 'unchanged_3m'] = rolling_flags.values

    result_df = df[df['unchanged_3m'] == True]
    flag = 'No'
    if not result_df.empty:
        flag = 'Yes'
    # Display resulting DataFrame

    result_df = result_df[["Date", "Description", "Debit","Credit","Balance"]].copy()
    

    return result_df, flag


def cash_deposit(transaction_method_purpose_json):

    df = pd.DataFrame(transaction_method_purpose_json)
    df["Date"] = pd.to_datetime(df['Date'], format = format_date).dt.floor("D")
    df["Year-Month"] = df['Date'].dt.to_period("M").astype(str)

    df_cash_deposit = df[df['Transaction Purpose'].isin(['Cash - ATM Deposit','Cash - Deposit'])]
    df_salary = df[df['Transaction Purpose'].isin(['Salary'])]

    # df_cash_deposit = df[df['Transaction purpose'].isin(['Cash - ATM Deposit','Cash - Deposit'])]
    # df_salary = df[df['Transaction purpose'] == 'Salary']

    flag = "No"
    flagged_rows = []

    # for _, data in df_cash_deposit.iterrows():
    #     if data['Year-Month'] in df_salary['Year-Month'].values:
    #         df_1_salary = df_salary[df_salary['Year-Month'] == data['Year-Month']]
    #         if data['Credit'] > df_1_salary['Credit'].sum():
    #             flag = "Yes"
    #             final_list.append(data.to_dict())

    for _, deposit in df_cash_deposit.iterrows():
        ym = deposit['Year-Month']
        matching_salary = df_salary[df_salary['Year-Month'] == ym]
        if not matching_salary.empty and deposit['Credit'] > matching_salary['Credit'].sum():
            flag = "Yes"
            flagged_rows.append(deposit)

    
    if flagged_rows:
        final_df = pd.DataFrame(flagged_rows)
        final_df = final_df[["Date", "Description", "Debit","Credit","Balance"]].copy()
        final_df["Date"] = final_df["Date"].astype(str)
    else:
        final_df = pd.DataFrame()

    

    return final_df, flag



def fraud_indicator(final_json_transaction_method_purpose, file_bytes, file_ext):
    whole_result= {}
    each_dic = {}
    each_list= []
    colored_row_indices = []
    current_index = 0

    frau_indicator_dict = {}

    output_rows = []
    empty_row = pd.DataFrame({
        "Date": [""],
        "Description": [""],
        "Credit": [""],
        "Debit": [""],
        "Balance": [""]
    })

    df = pd.DataFrame(final_json_transaction_method_purpose)
    # df = pd.read_excel(r"C:\Users\b24020\Desktop\Aadhar housing 2\fraud_indicator\Banking_Applicant_transaction_method_purpose.xlsx")
    # file_path = r"C:\Users\b24020\Downloads\Chanda Devi - Bank acct stmt.pdf"
    
    interest_df, interest_flag = irregular_interest_received(df)
    if interest_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Irregular Interest Charges"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        interest_df["Date"] = interest_df["Date"].astype(str)
        # interest_df = interest_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(interest_df.to_json(orient="records")))
        frau_indicator_dict["Irregular Interest Charges"] = output_rows

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Irregular Interest Charges",
    'Description': "Interest Charges which are not in all months within narrow date range.",
    'Identified?': interest_flag,
    'Count of Triggers': len(interest_df)
    }
    output_rows = []

    each_list.append(pd.DataFrame([each_dic]))
    irregular_salary_df, irregular_salary_flag = irregular_salary(df)
    if irregular_salary_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Irregular Salary Credits"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })

        irregular_salary_df["Date"] = irregular_salary_df["Date"].astype(str)
        # irregular_salary_df = irregular_salary_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(irregular_salary_df.to_json(orient="records")))    
        frau_indicator_dict["Irregular Salary Credits"] = output_rows

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Irregular Salary Credits",
    'Description': "Salary credits which are not in every months within a narrow date range.",
    'Identified?': irregular_salary_flag,
    'Count of Triggers': len(irregular_salary_df)
    }

    each_list.append(pd.DataFrame([each_dic]))

    # result['Irregular Salary Credits'] =  irregular_salary_flag
    output_rows = []
    atm_df , atm_flag = suspicious_atm_withdrwal(df)


    if atm_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Suspicious ATM Withdrawals"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })

        atm_df["Date"] = atm_df["Date"].astype(str)
        # atm_df = atm_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(atm_df.to_json(orient="records")))    
        frau_indicator_dict["ISuspicious ATM Withdrawals"] = output_rows


    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Suspicious ATM Withdrawals",
    'Description': "ATM Withdrawals having amount not being multiple of 100 or outside of permissible range.",
    'Identified?': atm_flag,
    'Count of Triggers': len(atm_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    # result['Suspicious ATM Withdrawals'] =  atm_flag

    output_rows = []
    holiday_df, holiday_flag= holiday_transaction(df)

    if holiday_flag == "Yes":
        first_row = pd.DataFrame({
                "Date": ["Transactions on Bank Holidays"],
                "Description": [""],
                "Credit": [""],
                "Debit": [""],
                "Balance": [""]
            })
        holiday_df["Date"] = holiday_df["Date"].astype(str)
        # holiday_df = holiday_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(holiday_df.to_json(orient="records")))    
        frau_indicator_dict["Transactions on Bank Holidays"] = output_rows

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Transactions on Bank Holidays",
    'Description': "Transactions cannot happen on Bank Holidays.",
    'Identified?': holiday_flag,
    'Count of Triggers': len(holiday_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['Transactions on Bank Holidays'] =  holiday_flag

    output_rows = []
    eod_df, eod_flag,neg_eod_df, neg_eod_flag = eod_balance_greater(df)

    if eod_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["EOD Balance Exceeds 15 lacs"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        eod_df["Date"] = eod_df["Date"].astype(str)
        # eod_df = eod_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(eod_df.to_json(orient="records")))    
        frau_indicator_dict["EOD Balance Exceeds 15 lacs"] = output_rows

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "EOD Balance Exceeds 15 lacs",
    'Description': "EOD balance of 15 lacs on any particular day",
    'Identified?': eod_flag,
    'Count of Triggers': len(eod_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['EOD Balance Exceeds 15 lacs'] =  eod_flag
    output_rows =[]
    if neg_eod_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Negative EOD Balance"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        neg_eod_df["Date"] = neg_eod_df["Date"].astype(str)
        # neg_eod_df = neg_eod_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(neg_eod_df.to_json(orient="records")))    
        frau_indicator_dict["Negative EOD Balance"] = output_rows

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Negative EOD Balance",
    'Description': "EOD bank balance on any day is unlikely to be negative in Savings Account.",
    'Identified?': neg_eod_flag,
    'Count of Triggers': len(neg_eod_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['Negative EOD Balance'] =  neg_eod_flag
    output_rows = []
    round_df, round_flag = salary_round_figure(df)
    if round_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Salary on round figure credits"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        round_df["Date"] = round_df["Date"].astype(str)
        # round_df = round_df.applymap(safe_float)

        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(round_df.to_json(orient="records")))    
        frau_indicator_dict["Salary on round figure credits"] = output_rows



    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Salary on round figure credits",
    'Description': "round figure salary is received",
    'Identified?': round_flag,
    'Count of Triggers': len(round_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['Salary on bank holidays or round figure credits'] =  round_flag

    output_rows = []
    salary_unchaged_df, salary_unchaged_flag = salary_unchage(df)
    if salary_unchaged_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Salary Credit Amount Remains Unchanged over extended period"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        salary_unchaged_df["Date"] = salary_unchaged_df["Date"].astype(str)
        # salary_unchaged_df = salary_unchaged_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(salary_unchaged_df.to_json(orient="records")))    
        frau_indicator_dict["Salary Credit Amount Remains Unchanged over extended period"] = output_rows


    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Salary Credit Amount Remains Unchanged over extended period",
    'Description': "Salary amount usually changes over time, continously unchaged for 3 month",
    'Identified?': salary_unchaged_flag,
    'Count of Triggers': len(salary_unchaged_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['Salary Credit Amount Remains Unchanged over extended period'] =  salary_unchaged_flag

    output_rows = []
    rtgs_df, rtgs_flag= suspicious_rtgs_transaction(df)

    if rtgs_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Suspicious RTGS Transactions"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        rtgs_df["Date"] = rtgs_df["Date"].astype(str)
        # rtgs_df = rtgs_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(rtgs_df.to_json(orient="records")))    
        frau_indicator_dict["Suspicious RTGS Transactions"] = output_rows



    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Suspicious RTGS Transactions",
    'Description': "RTGS transaction have a minimum amount limit as prescribed by RBI.",
    'Identified?': rtgs_flag,
    'Count of Triggers': len(rtgs_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['Suspicious RTGS Transactions'] =  rtgs_flag

    output_rows = []
    atm_after_rtgs_df, atm_after_rtgs_flag = atm_withdrwal_after_rtgs(df)

    if atm_after_rtgs_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["ATM Withdrawal after big NEFT/RTGS transactions"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        atm_after_rtgs_df["Date"] = atm_after_rtgs_df["Date"].astype(str)
        # atm_after_rtgs_df = atm_after_rtgs_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(atm_after_rtgs_df.to_json(orient="records")))    
        frau_indicator_dict["ATM Withdrawal after big NEFT/RTGS transactions"] = output_rows


    each_dic = {}
    each_dic = {
    'Fraud Indicator': "ATM Withdrawal after big NEFT/RTGS transactions",
    'Description': "ATM Withdrawals happening on the same day or next day after NEFT/RTGS of more than 10 lacs in a day",
    'Identified?': atm_after_rtgs_flag,
    'Count of Triggers': len(atm_after_rtgs_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['ATM Withdrawal after big NEFT/RTGS transactions'] =  atm_after_rtgs_flag

    output_rows = []
    interset_credit_df, interset_credit_flag = interest_credit_transaction(df)

    if interset_credit_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Interest Credit Transactions"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        interset_credit_df["Date"] = interset_credit_df["Date"].astype(str)
        # interset_credit_df = interset_credit_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(interset_credit_df.to_json(orient="records")))    
        frau_indicator_dict["Interest Credit Transactions"] = output_rows



    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Interest Credit Transactions",
    'Description': "Interest Credit transactions should be periodic(montly/quarterly/half yearly).",
    'Identified?': interset_credit_flag,
    'Count of Triggers': len(interset_credit_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    
    # result['Interest Credit Transactions'] =  interset_credit_flag

    output_rows = []
    equal_dr_cr_flag = equal_cr_dr(df)

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Equal Credit Debit",
    'Description': "Total amount of credit/debit or total number of credit/debit cannot be same. Both scenarios are extremly unlikely.",
    'Identified?': equal_dr_cr_flag,
    'Count of Triggers': ""
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['Equal Credit Debit'] =  equal_dr_cr_flag

    output_rows = []
    immedicate_big_trn_salary_df, immedicate_big_trn_salary_flag= immedicate_big_trns_salary_cr(df)

    if immedicate_big_trn_salary_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Immediate big transactions after Salary Credits"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        immedicate_big_trn_salary_df["Date"] = immedicate_big_trn_salary_df["Date"].astype(str)
        # immedicate_big_trn_salary_df = immedicate_big_trn_salary_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(immedicate_big_trn_salary_df.to_json(orient="records")))    
        frau_indicator_dict["Interest Credit Transactions"] = output_rows



    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Immediate big transactions after Salary Credits",
    'Description': "Withdrawal of big amount after salary credit is due to forged salary entries.",
    'Identified?': immedicate_big_trn_salary_flag,
    'Count of Triggers': len(immedicate_big_trn_salary_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    

    # result['Immediate big transactions after Salary Credits'] =  immedicate_big_trn_salary_flag
    output_rows = []
    frequence_refund_df, frequence_refund_flag= frequence_refund(df)
    print("frequence_refund_df",frequence_refund_df)
    if frequence_refund_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Frequent Reversal Transactions"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        frequence_refund_df["Date"] = frequence_refund_df["Date"].astype(str)
        # frequence_refund_df = frequence_refund_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(frequence_refund_df.to_json(orient="records")))    
        frau_indicator_dict["Frequent Reversal Transactions"] = output_rows


    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Frequent Reversal Transactions",
    'Description': "Frequent transaction reversals, refunds, or chargebacks",
    'Identified?': frequence_refund_flag,
    'Count of Triggers': len(frequence_refund_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    
    # result['Frequent Reversal Transactions'] =  frequence_refund_flag
    output_rows = []
    frquence_return_cheque_df, frquence_return_cheque_flag= frquence_return_cheque(df)

    if frquence_return_cheque_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Frequent Cheque Returns"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        frquence_return_cheque_df["Date"] = frquence_return_cheque_df["Date"].astype(str)
        # frquence_return_cheque_df = frquence_return_cheque_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(frquence_return_cheque_df.to_json(orient="records")))    
        frau_indicator_dict["Frequent Cheque Returns"] = output_rows


    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Frequent Cheque Returns",
    'Description': "Multiple cheque returns or bounced cheque occurrences",
    'Identified?': frquence_return_cheque_flag,
    'Count of Triggers': len(frquence_return_cheque_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    # result['Frequent Cheque Returns'] =  frquence_return_cheque_flag

    rounded_amount_trasaction_flag= rounded_amount_trasaction(df)

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Rounded Amount Transactions",
    'Description': "Excessively frequent round-number deposits or withdrawals (₹10,000, ₹20,000).",
    'Identified?': rounded_amount_trasaction_flag,
    'Count of Triggers': ""
    }

    each_list.append(pd.DataFrame([each_dic]))

    # result['Rounded Amount Transactions'] =  rounded_amount_trasaction_flag

    metadata_flag = metadata_analysis(file_bytes, file_ext)

    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Metadata Analysis (for digital statements)",
    'Description': "PDF metadata (created/modified dates, author, software used) indicating recent editing.",
    'Identified?': metadata_flag,
    'Count of Triggers': ""
    }

    each_list.append(pd.DataFrame([each_dic]))

    output_rows = []
    suspicious_expense_df, suspicious_expense_flag =  suspicious_expense(df)

    if suspicious_expense_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Significant Change in Spending Pattern"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        suspicious_expense_df["Date"] = suspicious_expense_df["Date"].astype(str)
        # suspicious_expense_df = suspicious_expense_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(suspicious_expense_df.to_json(orient="records")))    
        frau_indicator_dict["Significant Change in Spending Pattern"] = output_rows


    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Significant Change in Spending Pattern",
    'Description': "Sudden unexplained change in typical expenditure patterns",
    'Identified?': suspicious_expense_flag,
    'Count of Triggers': len(suspicious_expense_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    
    output_rows = []
    cash_deposit_df, cash_deposit_flag =  cash_deposit(df)

    if cash_deposit_flag == "Yes":
        first_row = pd.DataFrame({
            "Date": ["Cash Deposits Larger than Salary"],
            "Description": [""],
            "Credit": [""],
            "Debit": [""],
            "Balance": [""]
        })
        cash_deposit_df["Date"] = cash_deposit_df["Date"].astype(str)
        # cash_deposit_df = cash_deposit_df.applymap(safe_float)
        output_rows.append(json.loads(first_row.to_json(orient="records")))
        output_rows.append(json.loads(cash_deposit_df.to_json(orient="records")))    
        frau_indicator_dict["Cash Deposits Larger than Salary"] = output_rows


    each_dic = {}
    each_dic = {
    'Fraud Indicator': "Cash Deposits Larger than Salary",
    'Description': "Cash Deposits Larger than Salary",
    'Identified?': cash_deposit_flag,
    'Count of Triggers': len(cash_deposit_df)
    }

    each_list.append(pd.DataFrame([each_dic]))
    # res



    # result['Metadata Analysis (for digital statements)'] =  metadata_flag

    # final_df = pd.concat(output_rows, ignore_index=True)
    # final_df["Date"] = final_df["Date"].astype(str)


    # final_df.to_excel("Top5_Fund_Transfers_Summary.xlsx", index=False)

    indicator_df = pd.concat(each_list, ignore_index=True)
    # indicator_df.to_excel("fraud_indicator.xlsx", index=False)
    # final_df = final_df.to_json(orient="records", indent=2)
    indicator_df = json.loads(indicator_df.to_json(orient="records", indent=2))


    return frau_indicator_dict, indicator_df
