"""The official linkup-sdk client, answered by SpecStream: the one line that moves is base_url.

    pip install -r requirements.txt
    export SPECSTREAM_API_KEY=your_key
    python python/linkup_sdk_example.py "which EU startups raised a Series B in November 2026"
"""
import os
import sys

from linkup import LinkupClient

client = LinkupClient(
    api_key=os.environ.get("SPECSTREAM_API_KEY"),
    base_url=os.environ.get("LINKUP_BASE_URL", "https://api.specstream.ai/linkup/v1"),  # was https://api.linkup.so/v1
)


def main(question: str) -> None:
    results = client.search(query=question, depth="standard", output_type="searchResults", max_results=10)
    for n, result in enumerate(results.results, 1):
        print(f"{n:>2}. {result.name}\n    {result.url}\n    {(result.content or '')[:200]}")

    answer = client.search(query=question, depth="standard", output_type="sourcedAnswer")
    print(f"\nAnswer: {answer.answer}")
    for source in answer.sources[:3]:
        print(f"  {source.name}: {source.url}")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "which EU startups raised a Series B in November 2026")
