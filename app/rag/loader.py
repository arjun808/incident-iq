from pathlib import Path
import frontmatter

RUNBOOK_DIR = (
    Path(__file__).resolve().parents[2]
    / "knowledge_base" / "runbooks"
)


def load_runbooks():
    documents = []

    for path in sorted(RUNBOOK_DIR.glob("*.md")):
        with path.open(encoding="utf-8") as file:
            post = frontmatter.load(file)

        documents.append({
            "metadata": post.metadata,
            "content": post.content,
            "source": path.name
        })

    return documents


if __name__ == "__main__":
    print(load_runbooks())