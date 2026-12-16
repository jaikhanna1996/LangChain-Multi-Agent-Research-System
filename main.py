from src.tools.tools import scrape_url, web_search

web_results = web_search.invoke({"query": "hi what is the weather in delhi"})
print(web_results)

scrape_results = scrape_url.invoke({"url": "https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI"})
print(scrape_results)