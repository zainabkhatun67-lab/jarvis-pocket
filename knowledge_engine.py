
import os
import re
import sqlite3
from html.parser import HTMLParser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_DIR = os.path.join(BASE_DIR, "Knowledge")
DB_PATH = os.path.join(KNOWLEDGE_DIR, "jarvis_knowledge.db")

os.makedirs(KNOWLEDGE_DIR, exist_ok=True)


# HTML text extractor
class HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


# Read supported documents
def read_document(path):
    extension = os.path.splitext(path)[1].lower()

    try:
        if extension in (".txt", ".md"):
            with open(path, "r", encoding="utf-8", errors="ignore") as file:
                return file.read()

        elif extension == ".html":
            parser = HTMLText()
            with open(path, "r", encoding="utf-8", errors="ignore") as file:
                parser.feed(file.read())
            return " ".join(parser.parts)

        elif extension == ".pdf":
            try:
                from pypdf import PdfReader
                reader = PdfReader(path)
                return "\n".join(
                    page.extract_text() or "" for page in reader.pages
                )
            except ImportError:
                print("PDF support missing. Install pypdf.")
                return ""

    except Exception as error:
        print("Could not read:", path, error)

    return ""


# Split documents into smaller chunks
def split_text(text, chunk_size=1200):
    text = re.sub(r"\s+", " ", text).strip()

    return [
        text[i:i + chunk_size]
        for i in range(0, len(text), chunk_size)
        if text[i:i + chunk_size].strip()
    ]


# Database setup
def connect():
    db = sqlite3.connect(DB_PATH)

    db.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY,
            filename TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)

    db.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_search
        USING fts5(filename, content)
    """)

    return db


# Import one document
def import_document(path):
    filename = os.path.basename(path)
    content = read_document(path)

    if not content.strip():
        print("No readable text:", filename)
        return

    pieces = split_text(content)
    db = connect()

    db.execute("DELETE FROM chunks WHERE filename = ?", (filename,))
    db.execute("DELETE FROM chunks_search WHERE filename = ?", (filename,))

    for piece in pieces:
        db.execute(
            "INSERT INTO chunks(filename, content) VALUES (?, ?)",
            (filename, piece)
        )

        db.execute(
            "INSERT INTO chunks_search(filename, content) VALUES (?, ?)",
            (filename, piece)
        )

    db.commit()
    db.close()

    print("Imported:", filename, "| Chunks:", len(pieces))


# Import all documents in Knowledge folder
def import_all():
    count = 0

    for filename in os.listdir(KNOWLEDGE_DIR):
        path = os.path.join(KNOWLEDGE_DIR, filename)

        if filename.lower().endswith((".txt", ".md", ".html", ".pdf")):
            import_document(path)
            count += 1

    print("Import complete. Documents processed:", count)


# Search the knowledge library
def search_knowledge(question, limit=5):
    words = re.findall(r"[a-zA-Z0-9]+", question.lower())

    if not words:
        return []

    db = connect()
    results = []

    # Search using individual words
    for word in words:
        try:
            rows = db.execute("""
                SELECT filename, content
                FROM chunks_search
                WHERE chunks_search MATCH ?
                LIMIT ?
            """, ('"' + word.replace('"', '""') + '"', limit)
            ).fetchall()

            results.extend(rows)

        except sqlite3.Error:
            pass

    db.close()

    # Remove duplicate results
    unique = []
    seen = set()

    for filename, content in results:
        key = (filename, content)
        if key not in seen:
            unique.append({
                "source": filename,
                "content": content
            })
            seen.add(key)

    return unique[:limit]


# Display library information
def library_info():
    db = connect()

    documents = db.execute(
        "SELECT COUNT(DISTINCT filename) FROM chunks"
    ).fetchone()[0]

    chunks = db.execute(
        "SELECT COUNT(*) FROM chunks"
    ).fetchone()[0]

    db.close()

    print("JARVIS KNOWLEDGE LIBRARY")
    print("Documents:", documents)
    print("Knowledge chunks:", chunks)


# Main menu
if __name__ == "__main__":

    while True:
        print("\n====== JARVIS KNOWLEDGE ENGINE ======")
        print("1. Import documents")
        print("2. Search knowledge")
        print("3. Library information")
        print("4. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            import_all()

        elif choice == "2":
            question = input("Ask JARVIS: ")
            results = search_knowledge(question)

            if not results:
                print("No matching information found.")

            for item in results:
                print("\nSOURCE:", item["source"])
                print(item["content"])

        elif choice == "3":
            library_info()

        elif choice == "4":
            break

        else:
            print("Invalid option.")
