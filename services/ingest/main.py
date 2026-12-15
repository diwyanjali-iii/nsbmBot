"""CLI entrypoint for the separate ingestion pipeline container."""

import argparse
import uuid

from services.api.embeddings.fastembed_provider import FastEmbedProvider
from services.ingest.jobs import IngestJobStore
from services.ingest.publisher import run_ingest_job
from shared.settings import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest NSBM Faculty of Computing corpus into Qdrant.")
    parser.add_argument("--manifest", default="corpus/manifest.yaml")
    parser.add_argument("--docs-dir", default="corpus/docs")
    args = parser.parse_args()

    settings = get_settings()
    embedder = FastEmbedProvider(model_name=settings.embed_model, dim=settings.embed_dim)
    job_store = IngestJobStore()
    job_id = str(uuid.uuid4())
    job_store.create(job_id)

    run_ingest_job(
        job_id=job_id,
        job_store=job_store,
        manifest_path=args.manifest,
        docs_dir=args.docs_dir,
        doc_ids=None,
        settings=settings,
        embedder=embedder,
    )
    job = job_store.get(job_id)
    print(job.model_dump_json() if job else "{}")
    if job and job.status == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
