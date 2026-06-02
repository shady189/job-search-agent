from googlesearch import search
import logging
results = list(search("Distributed Systems jobs", num_results=2, sleep_interval=5))
print(results)
