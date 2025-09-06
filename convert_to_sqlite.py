
import json
import sqlite3

# Paths
BIBLE_JSON = "bible/merge_bible.min.json"
DB_FILE = "ethiopian_bible.db"

# Initial mapping for full names → short names
BOOK_MAPPING = {
    "Genesis": "Gen", "Exodus": "Ex", "Leviticus": "Lev", "Numbers": "Num",
    "Deuteronomy": "Deut", "Joshua": "Josh", "Judges": "Judg", "Ruth": "Ruth",
    "1 Samuel": "1 Sam", "2 Samuel": "2 Sam", "1 Kings": "1 Kings", "2 Kings": "2 Kings",
    "1 Chronicles": "1 Chron", "2 Chronicles": "2 Chron", "Jubilees": "Jubil", "Enoch": "Enoch",
    "Ezra": "Ezr", "Nehemiah": "Neh", "3 Book of Ezra": "3 Ezr", "4 Book of Ezra": "4 Ezr",
    "Book of Tobit": "tobit", "Book of Judith": "Judith", "Esther": "Est",
    "1 Meqabyan": "1 Meqa", "2 Meqabyan": "2 Meqa", "3 Meqabyan": "3 Meqa", "Job": "Job",
    "Psalms": "Ps", "Proverbs": "Prov", "Book of Admonition": "admo", "Wisdom of Solomon": "wos",
    "Ecclesiastes": "Ecc", "Song of Solomon": "Song", "book of sirach": "sir", "Isaiah": "Isa",
    "Jeremiah": "Jer", "Baruch": "Baru", "Lamentations": "Lam", "Teref Ermias": "teer",
    "Teref Baruch": "TBar", "Ezekiel": "Ezek", "Daniel": "Dan", "Hosea": "Hos", "Amos": "Amos",
    "Micah": "Micah", "Joel": "Joel", "Obadiah": "Obad", "Jonah": "Jonah", "Nahum": "Nahum",
    "Habakkuk": "Hab", "Zephaniah": "Zeph", "Haggai": "Hag", "Zechariah": "Zech",
    "Malachi": "Mal", "Matthew": "Matt", "Mark": "Mark", "Luke": "Luke", "John": "John",
    "Acts": "Acts", "Romans": "Rom", "1 Corinthians": "1 Cor", "2 Corinthians": "2 Cor",
    "Galatians": "Gal", "Ephesians": "Eph", "Philippians": "Phil", "Colossians": "Col",
    "1 Thessalonians": "1 Thess", "2 Thessalonians": "2 Thess", "1 Timothy": "1 Tim",
    "2 Timothy": "2 Tim", "Titus": "Titus", "Philemon": "Philem", "Hebrews": "Heb",
    "1 Peter": "1 Pet", "2 Peter": "2 Pet", "1 John": "1 Joh", "2 John": "2 John",
    "3 John": "3 John", "James": "James", "Jude": "Jud", "Revelation": "Rev"
}

def create_db(db_file=DB_FILE):
    """Create SQLite database with tables and indexes."""
    conn = sqlite3.connect(db_file)
    c = conn.cursor()

    # Drop tables if they exist
    c.execute("DROP TABLE IF EXISTS refs")
    c.execute("DROP TABLE IF EXISTS verses")
    c.execute("DROP TABLE IF EXISTS books")

    # Create tables
    c.execute("""
        CREATE TABLE books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_number INTEGER,
            book_name_am TEXT,
            book_short_name_am TEXT,
            book_name_en TEXT,
            book_short_name_en TEXT,
            testament TEXT
        )
    """)
    c.execute("""
        CREATE TABLE verses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            chapter INTEGER NOT NULL,
            verse INTEGER NOT NULL,
            text TEXT NOT NULL,
            FOREIGN KEY (book_id) REFERENCES books(id)
        )
    """)
    c.execute("CREATE UNIQUE INDEX idx_verse_key ON verses(book_id, chapter, verse)")

    c.execute("""
        CREATE TABLE refs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_verse_id INTEGER NOT NULL,
            to_book_id INTEGER NOT NULL,
            to_chapter_start INTEGER NOT NULL,
            to_verse_start INTEGER NOT NULL,
            to_chapter_end INTEGER,
            to_verse_end INTEGER,
            FOREIGN KEY (from_verse_id) REFERENCES verses(id),
            FOREIGN KEY (to_book_id) REFERENCES books(id)
        )
    """)
    c.execute("CREATE INDEX idx_from_verse ON refs(from_verse_id)")
    c.execute("CREATE INDEX idx_to_verse ON refs(to_book_id, to_chapter_start, to_verse_start)")

    conn.commit()
    return conn


def normalize_book_name(name: str) -> str:
    """Remove spaces for consistent lookup."""
    return name.replace(" ", "")

def build_book_mapping(bible_data):
    """Build normalized BOOK_MAPPING that handles full and short names."""
    mapping = BOOK_MAPPING.copy()
    for book in bible_data:
        short_name = book["book_short_name_en"]
        mapping[short_name] = short_name  # allow short name itself
    return mapping

def seed_db(conn, bible_json_path):
    """Seed books, verses, and references into the SQLite database."""
    with open(bible_json_path, "r", encoding="utf-8") as f:
        bible = json.load(f)

    c = conn.cursor()

    # Insert books
    book_id_map = {}
    for book in bible:
        c.execute("""
            INSERT INTO books (book_number, book_name_am, book_short_name_am,
                book_name_en, book_short_name_en, testament)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            book["book_number"], book["book_name_am"], book["book_short_name_am"],
            book["book_name_en"], book["book_short_name_en"], book["testament"]
        ))
        book_id_map[book["book_short_name_en"]] = c.lastrowid

    # Build mapping for cross-reference normalization
    normalized_mapping = build_book_mapping(bible)

    # Insert verses and references
    for book in bible:
        book_id = book_id_map[book["book_short_name_en"]]
        for chapter in book["chapters"]:
            chap_num = chapter["chapter"]
            for section in chapter["sections"]:
                for verse in section["verses"]:
                    verse_num = verse["verse"]
                    text = verse["text"]
                    c.execute("""
                        INSERT INTO verses (book_id, chapter, verse, text)
                        VALUES (?, ?, ?, ?)
                    """, (book_id, chap_num, verse_num, text))
                    from_verse_id = c.lastrowid

                    # Insert references if any
                    for ref in verse.get("refs", []):
                        to_ref = ref["to"]
                        if isinstance(to_ref, str):
                            # Single verse like "Isa.51.16"
                            b, ch, v = to_ref.split(".")
                            to_book_id = book_id_map[normalized_mapping[b]]
                            c.execute("""
                                INSERT INTO refs (from_verse_id, to_book_id, to_chapter_start, to_verse_start)
                                VALUES (?, ?, ?, ?)
                            """, (from_verse_id, to_book_id, int(ch), int(v)))
                        else:
                            # Range object
                            to_book_id = book_id_map[to_ref["book"]]
                            c.execute("""
                                INSERT INTO refs (from_verse_id, to_book_id, to_chapter_start, to_verse_start,
                                                  to_chapter_end, to_verse_end)
                                VALUES (?, ?, ?, ?, ?, ?)
                            """, (
                                from_verse_id, to_book_id, to_ref["chapter_start"], to_ref["verse_start"],
                                to_ref.get("chapter_end"), to_ref.get("verse_end")
                            ))

    conn.commit()
    print("✅ Bible and references seeded successfully!")

if __name__ == "__main__":
    conn = create_db()
    seed_db(conn, BIBLE_JSON)
