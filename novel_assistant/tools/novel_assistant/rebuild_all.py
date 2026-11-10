from __future__ import annotations

import build_canon_relations
import build_index
import build_story_graph
import build_vector_index
import build_vector_manifest
import build_wiki_index
import wiki_projection


def main() -> None:
    wiki = build_wiki_index.build()
    print(f"wiki index: {wiki['stats']['pages']} pages, {wiki['stats']['links']} links")

    canon = build_canon_relations.build()
    print(f"canon assertions: {canon['stats']['assertions']}")

    graph = build_story_graph.build()
    print(
        "story graph: "
        f"{graph['stats']['nodes']} nodes, {graph['stats']['edges']} edges; "
        f"{graph['stats'].get('manuscript_candidate_nodes', 0)} candidate nodes, "
        f"{graph['stats'].get('manuscript_candidate_edges', 0)} candidate edges"
    )

    index = build_index.build()
    print(f"search index: {index['stats']['documents']} documents, {index['stats']['chunks']} chunks")

    vector = build_vector_manifest.build()
    print(f"vector manifest: {vector['stats']['chunks']} chunks")

    vector_index = build_vector_index.build()
    print(
        "vector index: "
        f"{vector_index['stats']['chunks']} chunks, "
        f"{vector_index['stats']['non_empty_embeddings']} embedded"
    )

    projection = wiki_projection.export_all(wiki=wiki)
    print(
        "setting collection: "
        f"{len(projection['written'])} updated, {len(projection['unchanged'])} unchanged"
    )


if __name__ == "__main__":
    main()
