import argparse
import asyncio
import logging
import time
from pathlib import Path
from processor import ProcessedResult, process_all_documents
from validator import load_and_validate_docs

# Configure clean, timestamped production logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def save_to_jsonl(results: list[ProcessedResult], output_path: Path) -> None:
    """Writes Pydantic models to a JSON Lines (.jsonl) file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        for item in results:
            f.write(item.model_dump_json() + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Concurrent AI Document Processor CLI"
    )
    parser.add_argument(
        "--input",
        type=str,
        default="raw_docs",
        help="Folder containing input JSON documents (default: raw_docs)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/processed_docs.jsonl",
        help="Path to save the output JSONL file (default: output/processed_docs.jsonl)",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=3,
        help="Maximum number of simultaneous API requests (default: 3)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    start_time = time.perf_counter()

    logger.info(f"Loading and validating documents from '{args.input}'...")
    valid_docs = load_and_validate_docs(args.input)

    if not valid_docs:
        logger.warning("No valid documents found. Exiting.")
        return

    logger.info(
        f"Processing {len(valid_docs)} valid docs (concurrency={args.concurrency})..."
    )
    results = asyncio.run(
        process_all_documents(valid_docs, max_concurrency=args.concurrency)
    )

    output_file = Path(args.output)
    save_to_jsonl(results, output_file)

    elapsed = time.perf_counter() - start_time
    logger.info(
        f"Done! Saved {len(results)}/{len(valid_docs)} records to '{output_file}' in {elapsed:.2f}s."
    )


if __name__ == "__main__":
    main()