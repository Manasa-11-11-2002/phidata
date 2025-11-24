import streamlit as st
import pandas as pd
import yfinance as yf
import os
import re
import requests
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get API Key from .env
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Check if the API key is available
if not GROQ_API_KEY:
    st.error("❌ Error: GROQ_API_KEY is missing. Please add it to your .env file.")
else:
    # Initialize Groq client
    client = Groq(api_key=GROQ_API_KEY)

# Function to fetch ticker using Groq LLM
def get_ticker_from_llm(company_name):
    try:
        prompt = f"Give me only the stock ticker symbol for {company_name}. Do not include any extra text."
        response = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        ticker = response.choices[0].message.content.strip()
       
        # Extract ticker symbol from response (handle cases where Groq returns full sentences)
        match = re.search(r'\b[A-Z]{1,5}\b', ticker)
        if match:
            return match.group(0)
        else:
            return None
    except Exception as e:
        st.error(f"Error fetching ticker from LLM: {e}")
        return None

# Function to fetch stock data
def get_stock_data(ticker, period):
    try:
        st.write(f"Fetching data for {ticker} over {period}")
        stock = yf.Ticker(ticker)
        data = stock.history(period=period)
        if data.empty:
            raise ValueError("No data returned for the given ticker.")
        return data
    except Exception as e:
        st.error(f"❌ Error: {str(e)}. Please check the ticker symbol.")
        return None

# Extract ticker and time period from user query
def extract_ticker_and_period(query):
    ticker = None
    period = "1wk"  # Default period to 1 week

    # Extract time period
    period_match = re.search(r"(\d+)\s*(day|week|month|year)s?", query, re.IGNORECASE)
    if period_match:
        period_value = int(period_match.group(1))
        period_unit = period_match.group(2).lower()
        if period_unit == "day":
            period = f"{period_value}d"
        elif period_unit == "week":
            period = f"{period_value}wk"
        elif period_unit == "month":
            period = f"{period_value}mo"
        elif period_unit == "year":
            period = f"{period_value}y"

    # Extract company name
    query_without_period = re.sub(r"(\d+)\s*(day|week|month|year)s?", "", query, flags=re.IGNORECASE).strip()
    stock_keywords = ['stock', 'stocks', 'share', 'shares', 'price', 'chart', 'graph',
                      'visualization', 'plot', 'table', 'current', 'today','give','provide','show','me','for']
    query_words = query_without_period.split()
    company_name = ' '.join([word for word in query_words if word.lower() not in stock_keywords])

    # Get ticker from LLM
    ticker = get_ticker_from_llm(company_name)
    return ticker, period

# Streamlit UI
st.title("📈 Stock Bot")

# User input
user_query = st.text_input("Ask anything (Stock-related):")

# Process user query
if user_query:
    ticker, period = extract_ticker_and_period(user_query)

    if ticker:
        if len(ticker) < 2:
            st.error("❌ Ticker symbol seems invalid. Please check your input.")
        else:
            # Check if user asked for the current stock price
            if "current" in user_query.lower() or "today" in user_query.lower():
                stock_info = yf.Ticker(ticker).info
                price = stock_info.get("currentPrice", "N/A")
                currency = stock_info.get("currency", "N/A")
                st.success(f"💰 **{ticker} Current Price:** {price} {currency}")
            else:
                data = get_stock_data(ticker, period)
               
                if data is not None and not data.empty:
                    min_price, max_price = data['Close'].min(), data['Close'].max()
                    stock_info = yf.Ticker(ticker).info
                    price = stock_info.get("currentPrice", "N/A")
                    currency = stock_info.get("currency", "N/A")
                    st.write(f"💰 **{ticker} Current Price:** {price} {currency}")

                    if any(word in user_query.lower() for word in ["graph", "visualization", "plot"]):
                        st.success(f"📊 Showing chart for **{ticker}** over **{period}**")
                        st.line_chart(data['Close'])
                    elif any(word in user_query.lower() for word in ["chart", "bar chart"]):
                        st.success(f"Showing chart for **{ticker}** over **{period}**")
                        st.bar_chart(data['Close'])
                    elif any(word in user_query.lower() for word in ["min", "max","min price","max price",]):
                        st.write(f"📉 **Min Price:** {min_price}")
                        st.write(f"📈 **Max Price:** {max_price}")
                    elif "table" in user_query.lower():
                        st.success(f"📊 Showing **data table** for **{ticker}** over **{period}**")
                        st.dataframe(data[['Close']])        
                    else:
                        st.success(f"📊 Showing **data table** for **{ticker}** over **{period}**")
                        st.dataframe(data[['Close']])  
    else:
        st.error("❌ Could not find a valid ticker symbol. Please check your input.")
