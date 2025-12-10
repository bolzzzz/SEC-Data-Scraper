#%%
import pandas as pd
import os
import numpy as np

#%%
files = [file for file in os.listdir("./results") if file.endswith("csv")]
#%%

years_of_filing = [str(year) for year in range(2009, 2020)]
indices_stock = ['S&P 500', 'Russell 3000', 'FT Global 500']

for stock_index in indices_stock:
    for year in years_of_filing:
        file_path = f"{stock_index}_{year}.csv"
        if file_path in files:
            print(file_path)
            results = pd.read_csv(file_path, index_col=0)
            checks = (results['r_Company_Name'] == np.nan) & (results['Company Name'] != results['r_Company_Name'])
            print(checks.sum())

