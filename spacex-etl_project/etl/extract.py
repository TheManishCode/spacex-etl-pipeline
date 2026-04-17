import requests
import pandas as pd
import time

def extract(max_retries=5):
    url = "https://api.spacexdata.com/v5/launches"
    headers = {"User-Agent": "Mozilla/5.0"}

    for attempt in range(max_retries):
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            data = response.json()
            df = pd.DataFrame(data)
            print("Extracted rows:", len(df))
            return df

        elif response.status_code == 429:
            print("Rate limited. Retrying in 5 seconds...")
            time.sleep(5)

        else:
            print("Request failed:", response.status_code, response.text)
            return None

    print("Max retries reached")
    return None


# Example usage
if __name__ == "__main__":
    df = extract()
    if df is not None:
        print(df.head())
