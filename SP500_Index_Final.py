import requests #Used to fetch webpages
import pandas as pd 
from io import StringIO #Used to simulate file objects
import yfinance as yf

#Define the URL of the wikipedia page containing the S&P500 companies
url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"

#Create a headers dictionary to mimic a browser request (helps to prevent 403 Forbidden errors)
headers = {"User-Agent": "Mozilla/5.0"}

#Send a GET request to the Wikipedia page
response = requests.get(url, headers=headers) #gets the raw HTML from the webpage

#Parse all of the HTML tables
tables = pd.read_html(StringIO(response.text))

#Initialize a variable to hold the correct S&P500 table
sp500_table = None

#Loop through all of the tables found on the page
for table in tables:
    #Check if the table contains the correct information (which is the column name "Symbol")
    if "Symbol" in table.columns:
        sp500_table = table
        break
#If no table with "Symbol" column was found, then raise an error
if sp500_table is None:
    raise ValueError("Could not find a table with the correct information")

#Define the base Wikipedia URL for linking each of the stock ticker symbols
base_url = "https://en.wikipedia.org/wiki/"

#Create a new column called "Symbol Link"
sp500_table["Symbol Link"] = base_url + sp500_table["Symbol"]

#Create a new column called "Market Cap" that contains the market cap of the company
sp500_table["Market Cap"] = sp500_table["Symbol"].apply(lambda x: (yf.Ticker(str(x))).info.get('marketCap'))

#Calculate Index Cap
indexCap = sp500_table["Market Cap"].sum()

#Create a new column called "Weight" that contains the weight of each stock in the index
sp500_table["Weight"] = sp500_table["Market Cap"]/indexCap


sp500_table.sort_values(by='Weight', ascending=False, inplace=True) 

print(f"Index Cap: {indexCap}")
print(sp500_table.head(10))