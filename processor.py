import asyncio
import json
import random
import time
import httpx
from pydantic import BaseModel
from validator import DocumentSchema, load_and_validate_docs


class ProcessedResult(BaseModel):
    doc_id: str
    title: str
    word_count: int
    status: str
    api_echo: str


async def mock_llm_endpoint(request: httpx.Request) -> httpx.Response:
    """Simulates a real remote LLM API with latency and occasional rate limits."""
    await asyncio.sleep(random.uniform(0.5, 1.2))  # Simulate 0.5s - 1.2s network latency

    # Simulate a 20% chance of a temporary 429 Rate Limit error to test retries
    if random.random() < 0.2:
        return httpx.Response(status_code=429, json={"error": "Rate limit exceeded"}, request=request)

    body = json.loads(request.content.decode("utf-8"))
    return httpx.Response(
        status_code=200,
        json={"id": body["doc_id"], "title": body["title"], "summary": f"Processed {body['title']}"},
        request=request,
    )


async def call_api_with_retry(
    client: httpx.AsyncClient,
    doc: DocumentSchema,
    semaphore: asyncio.Semaphore,
    max_retries: int = 3,
) -> ProcessedResult | None:
    """Sends a document to the API with concurrency limits and exponential backoff retries."""
    url = "https://mock-llm.local"
    payload = {"doc_id": doc.id, "title": doc.title, "body": doc.content}

    async with semaphore:
        for attempt in range(1, max_retries + 1):
            try:
                print(f"[START] Sending {doc.id} (Attempt {attempt})...")
                response = await client.post(url, json=payload, timeout=10.0)
                response.raise_for_status()

                data = response.json()
                echoed_title = data["title"]

                print(f"[DONE]  Finished {doc.id}")
                return ProcessedResult(
                    doc_id=doc.id,
                    title=doc.title,
                    word_count=len(doc.content.split()),
                    status="success",
                    api_echo=f"Received: {echoed_title}",
                )

            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                if attempt == max_retries:
                    print(f"[FAIL]  {doc.id} failed permanently after {max_retries} attempts: {exc}")
                    return None

                wait_time = 2 ** (attempt - 1)
                print(f"[RETRY] {doc.id} hit {exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else 'error'}. Retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)

    return None


async def process_all_documents(
    docs: list[DocumentSchema], max_concurrency: int = 3
) -> list[ProcessedResult]:
    semaphore = asyncio.Semaphore(max_concurrency)
    transport = httpx.MockTransport(mock_llm_endpoint)

    async with httpx.AsyncClient(transport=transport) as client:
        tasks = [call_api_with_retry(client, doc, semaphore) for doc in docs]
        raw_results = await asyncio.gather(*tasks)

    return [res for res in raw_results if res is not None]


if __name__ == "__main__":
    start_time = time.perf_counter()

    valid_docs = load_and_validate_docs("raw_docs")
    print(f"\nProcessing {len(valid_docs)} documents (max 3 concurrent requests)...\n")

    results = asyncio.run(process_all_documents(valid_docs, max_concurrency=3))

    elapsed = time.perf_counter() - start_time
    print(f"\nCompleted {len(results)}/{len(valid_docs)} documents in {elapsed:.2f} seconds.")

    for r in results:
        print(f" -> {r.doc_id}: {r.word_count} words | {r.api_echo}")