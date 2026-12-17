import os
from dotenv import load_dotenv

load_dotenv()

default_stock = 'AAPL'
financials_api_url = 'https://query2.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/'
summary_api_url = 'https://query2.finance.yahoo.com/v8/finance/chart/'
eps_api_url = 'https://finance.yahoo.com/quote/AAPL/analysis/'
ofx_api_url = 'https://api.ofx.com/PublicSite.ApiService/OFX/spotrate/Individual/USD/'
yahoo_url = 'https://finance.yahoo.com/quote'
search_url = 'https://query2.finance.yahoo.com/v1/finance/search'
finviz_url = 'https://finviz.com/quote.ashx'
telegram_url = f'https://api.telegram.org/bot{os.getenv("TELEGRAM_BOT_TOKEN")}/sendMessage'
cnn_fng_url = 'https://production.dataviz.cnn.io/index/fearandgreed/graphdata'
headers = {
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36",
    'accept': 'application/json',
    'cookie': 'cf_clearance=fF3MakRFHi18UqVieAxVkRgkO7xzmd74KfFrYaF2e80-1789280763-1.2.1.1-OC6rDd0c4SSBQu63jGkmP0nxCx2N6TH16GwJ_wPmXGwlTKfqZWNtx6mjSIFiRh_.SoMZflBd4X1p9YaIDrSu3nHzGP_oBDnaBctpkoiw4DF3ZM3Y9p_RtLCNSGrE8ApcrLAE2qImZtGxYeUqUyLqQyMz_GO4ZevCGwB9Qxu7ADUPuRDVHOyPVuKXFHU.UuO.tnIuWGQwKhFJZm3SKOmetEGOzmskT6HB57tUEmbNdgocnl.NU.mUAP0PrPt_iTz.TWMLqIYbhkdHbTLwQ5osOzhcEWjPyL0Vp4AYOA6.WzfJcc91AFNc1PEd4nAIIlU5cz4M.dF4HiqKN_4bwWOTIBgXEeUvzoVoZsYhYd_6PuQ.J0dlWDnxqGUmjMzeXB9EZyn_cHZ3GxkO0oCpYtnb.TfQsPwwNk7psgOq7Wj9Nu7mAmyh4lHeTnrDJq2jDhnxZdbJXViJaxaB6h3eW1RCMAoJP8U0MLRpjNCc8hPVoMljIYQ20ZWJ8qYrsjtkx3Co_pzhLumi7n4R0KvXv78CVw;gam_id=y-TjEDJPZE2uK4i9QlUnuBYCL0ic4L15gV~A; tbla_id=ae1c33c9-968b-4267-acf9-8d840d8251a1-tuctbc9f210; GUC=AQEBCAFliYBltEIeiQSX&s=AQAAAH7EZOHq&g=ZYgwYg; A1=d=AQABBCVi3WACEIUwHsGub3w6lx5fuudrkAsFEgEBCAGAiWW0Za-0b2UB_eMBAAcIJWLdYOdrkAs&S=AQAAAhJfv3S_GzYP5xLa4zsXGW4; A3=d=AQABBCVi3WACEIUwHsGub3w6lx5fuudrkAsFEgEBCAGAiWW0Za-0b2UB_eMBAAcIJWLdYOdrkAs&S=AQAAAhJfv3S_GzYP5xLa4zsXGW4; gpp=DBAA; gpp_sid=-1; axids=gam=y-TjEDJPZE2uK4i9QlUnuBYCL0ic4L15gV~A&dv360=eS1uRzhBUjVaRTJ1RTBabUt6OWdjeDZwRmJhdG5NZ0UyMn5B&ydsp=y-Y2zOWI5E2uLK1Zgb88WuWLWVD3l.xMMh~A; cmp=t=1703656357&j=0&u=1---; PRF=t%3DAMD%252BAAPL%252BBABA%252BTCEHY%26newChartbetateaser%3D0%252C1704775172404; A1S=d=AQABBCVi3WACEIUwHsGub3w6lx5fuudrkAsFEgEBCAGAiWW0Za-0b2UB_eMBAAcIJWLdYOdrkAs&S=AQAAAhJfv3S_GzYP5xLa4zsXGW4&j=WORLD',
    "content-type": "application/json",
    "referer": "https://finviz.com/",
}
proxies = {
    "http": os.getenv("WEBSHARE_HTTP"),
    "https": os.getenv("WEBSHARE_HTTPS")
}

tickers_map = {
    # --- Irish-Domiciled UCITS ETFs (London Stock Exchange - USD) ---
    "CSPX": "CSPX.L",   # iShares Core S&P 500 UCITS ETF
    "VUAA": "VUAA.L",   # Vanguard S&P 500 UCITS ETF (Acc)
    "VUSD": "VUSD.L",   # Vanguard S&P 500 UCITS ETF (Dist)
    "VWRA": "VWRA.L",   # Vanguard FTSE All-World UCITS ETF (Acc)
    "VWRD": "VWRD.L",   # Vanguard FTSE All-World UCITS ETF (Dist)
    "IWDA": "IWDA.L",   # iShares Core MSCI World UCITS ETF
    "SWRD": "SWRD.L",   # SPDR MSCI World UCITS ETF
    "EIMI": "EIMI.L",   # iShares Core MSCI EM IMI UCITS ETF
    "EQQQ": "EQQQ.L",   # Invesco EQQQ NASDAQ-100 UCITS ETF
    "CNDX": "CNDX.L",   # iShares NASDAQ 100 UCITS ETF
    "WSML": "WSML.L",   # iShares MSCI World Small Cap UCITS ETF
    "IGLN": "IGLN.L",   # iShares Physical Gold ETC

    # --- Singapore Exchange (SGX - SGD) ---
    "ES3": "ES3.SI",     # SPDR Straits Times Index ETF
    "G3B": "G3B.SI",     # Nikko AM Singapore STI ETF
    "CLR": "CLR.SI",     # Lion-Phillip S-REIT ETF
    "CFA": "CFA.SI",     # NikkoAM-StraitsTrading Asia ex Japan REIT ETF
    "D05": "D05.SI",     # DBS Group Holdings
    "O39": "O39.SI",     # OCBC Bank
    "U11": "U11.SI",     # UOB
    "Z74": "Z74.SI",     # Singtel
    "C6L": "C6L.SI",     # Singapore Airlines
    "A17U": "A17U.SI",   # CapitaLand Ascendas REIT
    "C38U": "C38U.SI",   # CapitaLand Integrated Commercial Trust
    "ME8U": "ME8U.SI",   # Mapletree Industrial Trust
    "M44U": "M44U.SI",   # Mapletree Logistics Trust
}
