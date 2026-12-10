from pathlib import Path
import re

def load_documents():
    file = Path("./policies")
    chunks = []
    for file in sorted(file.glob("*.md")):
        content = file.read_text(encoding="utf-8")
        sections = re.split(
            r"^#{1,6}[ \t]+(\d+)\.[ \t]+",
            content,
            flags=re.MULTILINE
        )[1:]
        for i in range(0,len(sections),2):
            chunk = {
                "doc_id": file.stem,
                "section": sections[i],
                "text": sections[i+1].strip(),
            }
            chunks.append(chunk)
    return chunks

if __name__ == "__main__":
    chunks = load_documents()
    print(len(chunks))