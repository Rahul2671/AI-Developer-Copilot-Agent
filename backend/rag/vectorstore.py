import chromadb

client = chromadb.PersistentClient(path="data/vectorstore")


def get_collection(project_id):
    return client.get_or_create_collection(name=project_id)



def add_chunks(project_id, chunks):
    collection = get_collection(project_id)

    if not chunks:
        raise ValueError(
            "No supported source code files were found in the uploaded repository."
        )

    new_ids = [c["id"] for c in chunks]

    # Insert new chunks or update chunks with existing IDs.
    collection.upsert(
        ids=new_ids,
        documents=[c["text"] for c in chunks],
        metadatas=[
            {
                "source": c["source"],
                "start_line": c["start_line"],
                "end_line": c["end_line"],
                "symbol": c["symbol"] or "",
                "kind": c["kind"],
            }
            for c in chunks
        ],
    )

    # Remove outdated chunks that are no longer present.
    existing_ids = collection.get()["ids"]
    stale_ids = list(set(existing_ids) - set(new_ids))

    if stale_ids:
        collection.delete(ids=stale_ids)



def search_chunks(project_id, query, top_k=5):
    collection = get_collection(project_id)
    results = collection.query(query_texts=[query], n_results=top_k)
    return results


def search_by_file(project_id, file_path, limit=200):
    collection = get_collection(project_id)
    results = collection.get(
        where={"source": file_path},
        limit=limit,
    )
    return results


def list_indexed_files(project_id):
    collection = get_collection(project_id)
    results = collection.get(include=["metadatas"])
    files = sorted(set(m["source"] for m in results["metadatas"]))
    return files