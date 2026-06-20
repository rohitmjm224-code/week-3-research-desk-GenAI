import os
import requests
import trafilatura
from dotenv import load_dotenv

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")


def web_search(query):

    try:

        url = "https://google.serper.dev/search"

        headers = {
            "X-API-KEY": SERPER_API_KEY,
            "Content-Type": "application/json"
        }

        response = requests.post(
            url,
            headers=headers,
            json={"q": query},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        results = []

        for item in data.get("organic", [])[:5]:

            results.append(
                {
                    "title": item.get("title", ""),
                    "link": item.get("link", ""),
                    "snippet": item.get("snippet", "")
                }
            )

        if not results:
            return {
                "error": "No search results found."
            }

        return {
            "content": results
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def web_fetch(url):

    try:

        response = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            timeout=10
        )

        response.raise_for_status()

        downloaded = response.text

        content = trafilatura.extract(
            downloaded
        )

        if not content:

            return {
                "error": "No content found."
            }

        return {
            "content": content[:5000]
        }

    except Exception as e:

        return {
            "error": str(e)
        }