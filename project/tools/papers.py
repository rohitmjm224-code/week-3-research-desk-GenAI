import requests


def paper_search(query):

    try:

        url = (
            "https://huggingface.co/api/papers/search"
        )

        response = requests.get(
            url,
            params={
                "q": query
            },
            timeout=10
        )

        response.raise_for_status()

        papers = response.json()

        results = []

        for paper in papers[:5]:

            results.append(
                {
                    "id": paper.get("id"),
                    "title": paper.get("title"),
                    "authors": paper.get("authors")
                }
            )

        return {
            "content": results
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def read_paper(arxiv_id):

    try:

        url = (
            f"https://huggingface.co/api/papers/{arxiv_id}"
        )

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        paper = response.json()

        return {
            "content": {
                "title": paper.get("title"),
                "abstract": paper.get("summary")
            }
        }

    except Exception as e:

        return {
            "error": str(e)
        }