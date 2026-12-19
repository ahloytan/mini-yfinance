from flask_cors import CORS
from flask import Flask, jsonify, request
import os
import json
from timeit import default_timer as timer
from concurrent.futures import ThreadPoolExecutor
from ._telegram import *

if os.getenv('ENV') == 'production':
    from ._util import conversion, is_float, get_soup
    from ._methods import *
    from ._variables import yahoo_url, default_stock
else:
    from ._util import *
    from ._methods import *
    from ._variables import yahoo_url, default_stock

app = Flask(__name__)
CORS(app)

@app.route('/', methods=['GET'])
def health_check():
    return "ok"

@app.route('/yfinance_data', methods=['GET'])
def yfinance_data():
    try:
        start = timer()
        stock = request.args.get('stock', default=default_stock)

        with ThreadPoolExecutor(max_workers=5) as executor:
            try:
                #company name
                full_name, last_close = executor.submit(get_company_name_and_last_close, stock).result()           
                
                #eps
                eps_next_5y = executor.submit(get_eps_next_5y, stock).result()

                #income statement
                total_revenue, income_statement_ttm, net_income_from_continuing_operations_ttm, net_income_from_operating_continuing_operations = executor.submit(get_income_statement_data, stock).result()

                #balance sheet                
                cash_equivalent_and_short_term_investments, total_debt = executor.submit(get_balance_sheet_data, stock).result()

                #cash flow         
                operating_cash_flow, operating_cash_flow_ttm, free_cash_flow, free_cash_flow_ttm = executor.submit(get_cash_flow_data, stock).result()

            except Exception as e:
                print(f"Error type: {type(e).__name__}")
                print(f"Error message: {str(e)}")
                return jsonify({'error': 'Financials not found for this ticker'}), 500   
            
        end = timer()
        data = {
            'timeTaken': end-start,
            'epsNext5Y': eps_next_5y * 100,
            'lastClose': round(last_close, 2),
            'fullName': full_name,
            'totalRevenue': json.dumps(total_revenue),
            'incomeStatementTTM': round(income_statement_ttm, 2),
            'cashEquivalentAndShortTermInvestments': json.dumps(cash_equivalent_and_short_term_investments),
            'totalDebt': json.dumps(total_debt), #Total debt is calculated using Current Debt + Long Term Debt (excluding Long Term Capital Lease Obligation)
            'operatingCashFlow': json.dumps(operating_cash_flow),
            'netIncomeFromContinuingOperations': json.dumps(net_income_from_operating_continuing_operations),
            'freeCashFlow': json.dumps(free_cash_flow),
            'operatingCashFlowTTM': round(operating_cash_flow_ttm, 2),
            'netIncomeFromContinuingOperationsTTM': round(net_income_from_continuing_operations_ttm, 2),
            'freeCashFlowTTM': round(free_cash_flow_ttm, 2)
        }

        return jsonify({"code": 200, "data": data}), 200
    
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500   

@app.route('/finviz_data', methods=['GET'])
def finviz_data():
    try: 
        stock = request.args.get('stock', default=default_stock)

        finviz_finance_data = {}
        website = get_soup(f'{finviz_url}?t={stock}')
        for row in website.find_all('tr', class_='table-dark-row'):
            
            label_cell = row.find('td', attrs={'data-boxover-html': True})
            
            if label_cell:
                field_name = label_cell['data-boxover-html']
                
                value_cell = row.find('div', class_='snapshot-td-content')
                
                if value_cell:
                    field_value = value_cell.text.strip()
                    
                    finviz_finance_data[field_name] = field_value

        peg = finviz_finance_data['Price-to-Earnings-to-Growth']
        current_ratio = finviz_finance_data['Current Ratio (mrq)']
        roe = finviz_finance_data['Return on Equity (ttm)']
        eps_next_5y = finviz_finance_data['Long term annual growth estimate (5 years)']
        beta = finviz_finance_data['Beta']
        shs_outstanding = finviz_finance_data['Shares outstanding']

        data = {
            'peg': peg,
            'currentRatio': current_ratio,
            'roe': roe,
            'epsNext5Y': is_float(eps_next_5y[:-1]),
            'beta': float(beta[:-1]),
            'shsOutstanding': shs_outstanding
        }

        return jsonify({"code": 200, "data": data}), 200
    
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500       

@app.route('/yfinance_data_v0', methods=['GET'])
def yfinance_data_v0():
    try: 
        start = timer()
        
        stock = request.args.get('stock', default=default_stock)
        ticker = yf.Ticker(stock)

        last_close = ticker.history()['Close'].iloc[-1]
        exchange_rate = 1

        eps_next_5y = get_soup_fcf_growth_rate(stock)
        
        #income statement
        quarterly_income_statement = conversion(ticker.quarterly_income_stmt, exchange_rate)
        annual_income_statement = conversion(ticker.income_stmt, exchange_rate)
        total_revenue = annual_income_statement.loc['Total Revenue'][::-1]
        income_statement_scraped = get_soup_income_statement_processor(f'{yahoo_url}/{stock}/financials?p={stock}', ticker)
        income_statement_ttm = income_statement_scraped[1][1] if income_statement_scraped else quarterly_income_statement.loc['Total Revenue'][:-1].sum()
        income_statement_ttm = conversion(process_yfinance_scraped_value(income_statement_ttm), exchange_rate)

        #balance sheet
        quarterly_balance_sheet = conversion(ticker.quarterly_balance_sheet, exchange_rate)
        cash_equivalent_and_short_term_investments = quarterly_balance_sheet.loc['Cash Cash Equivalents And Short Term Investments']

        try:
            current_debt = quarterly_balance_sheet.loc['Current Debt']
        except KeyError:
            current_debt = 0
        long_term_debt = quarterly_balance_sheet.loc['Long Term Debt']
        total_debt = current_debt.add(long_term_debt, fill_value=0)

        #cash flow
        quarterly_cash_flow = conversion(ticker.quarterly_cash_flow, exchange_rate)
        annual_cash_flow = conversion(ticker.cash_flow, exchange_rate)
        operating_cash_flow = annual_cash_flow.loc['Operating Cash Flow'][::-1]
        net_income_from_continuing_operations = annual_cash_flow.loc['Net Income From Continuing Operations'][::-1]
        free_cash_flow = annual_cash_flow.loc['Free Cash Flow'][::-1]

        cash_flow_scraped_l1, hasCurrency = get_soup_cash_flow_level1_processor_and_currency(f'{yahoo_url}/{stock}/cash-flow?p={stock}', ticker)

        #Currency
        if hasCurrency:
            exchange_rate = get_exchange_rate_to_usd(hasCurrency)

        operating_cash_flow_ttm = cash_flow_scraped_l1[1][1] if cash_flow_scraped_l1 else quarterly_cash_flow.loc['Operating Cash Flow'][:-1].sum()
        operating_cash_flow_ttm = conversion(process_yfinance_scraped_value(operating_cash_flow_ttm), exchange_rate)

        net_income_from_continuing_operations_ttm = income_statement_scraped[-1][1] if income_statement_scraped else quarterly_cash_flow.loc['Net Income From Continuing Operations'][:-1].sum()
        net_income_from_continuing_operations_ttm = conversion(process_yfinance_scraped_value(net_income_from_continuing_operations_ttm), exchange_rate)
        free_cash_flow_ttm = cash_flow_scraped_l1[-1][1] if cash_flow_scraped_l1 else quarterly_cash_flow.loc['Free Cash Flow'][:-1].sum()
        free_cash_flow_ttm = conversion(process_yfinance_scraped_value(free_cash_flow_ttm), exchange_rate)
        end = timer()
        data = {
            'timeTaken': end-start,
            'epsNext5Y': float(eps_next_5y[:-1]),
            'lastClose': round(last_close, 2),
            # 'fullName': ticker.info["longName"], //.info currently not working because yahoo API end point change. Waiting for fix https://github.com/ranaroussi/yfinance/issues/1729#issuecomment-1793803181
            'fullName': finvizfinance(stock).ticker_fundament()['Company'],
            'totalRevenue': total_revenue.to_json(),
            'incomeStatementTTM': round(income_statement_ttm, 2),
            'cashEquivalentAndShortTermInvestments': cash_equivalent_and_short_term_investments.to_json(),
            'totalDebt': total_debt.to_json(),
            'operatingCashFlow': operating_cash_flow.to_json(),
            'netIncomeFromContinuingOperations': net_income_from_continuing_operations.to_json(),
            'freeCashFlow': free_cash_flow.to_json(),
            'operatingCashFlowTTM': round(operating_cash_flow_ttm, 2),
            'netIncomeFromContinuingOperationsTTM': round(net_income_from_continuing_operations_ttm, 2),
            'freeCashFlowTTM': round(free_cash_flow_ttm, 2),
        }

        return jsonify({"code": 200, "data": data}), 200
    
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500       

@app.route('/get_fcf_growth_rate_yr_1_to_5', methods=['GET'])
def get_fcf_growth_rate_yr_1_to_5():
    stock = request.args.get('stock', default=default_stock)
    get_soup_fcf_growth_rate(stock)

@app.route('/search', methods=['GET'])
def search_tickers():
    query = request.args.get('query')
    response = get_suggested_stocks(query)

    return jsonify({"code": 200, "data": response['quotes']}), 200

@app.route("/webhook", methods=["POST"])
def webhook():
    update = request.get_json()
    if not update or "message" not in update:
        return {"ok": True}, 200

    message = update["message"]
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()
    if not text.startswith("/"):
        return {"ok": True}, 200

    parts = text.split(maxsplit=1)
    command = parts[0].split("@")[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    try:
        if command == "/start":
            reply = "Welcome fellow investor! Get started by typing /info &lt;ticker&gt; or /strategy."
            # send_message(chat_id, reply, reply_markup=get_main_menu())

            # return {"ok": True}, 200

        elif command == "/fng":
            reply = get_fng_data()
        elif command == "/info":
            reply = get_stock_info(arg) if arg else "Usage: /info cspx"
        elif command == "/strategy":
            reply = (
                "<b>📉 Drawdown Guide (From 52w High)</b>\n\n"
                "🟢 <b>0% to -5% — Normal</b>\n"
                "Near the high. Just continue your usual buying.\n\n"
                "🟡 <b>-5% to -10% — Routine Pullback</b>\n"
                "Happens several times a year.\n\n"
                "🟠 <b>-10% to -20% — Correction</b>\n"
                "Deploying extra cash starts to make sense.\n\n"
                "🔴 <b>Below -20% — Bear Market</b>\n"
                "Deploy in stages rather than all at once."
            )
        else:
            return {"ok": True}, 200
        
    except Exception as e:
        reply = f"Error fetching data: {e}"

    send_message(chat_id, reply)

    return {"ok": True}, 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)