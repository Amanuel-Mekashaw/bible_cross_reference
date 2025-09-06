
import json

# Mapping between OpenBible short names and your Bible JSON short names
BOOK_MAPPING = {
    "Genesis": "Gen",
    "Exodus": "Ex",
    "Leviticus": "Lev",
    "Numbers": "Num",
    "Deuteronomy": "Deut",
    "Joshua": "Josh",
    "Judges": "Judg",
    "Ruth": "Ruth",
    "1 Samuel": "1 Sam",
    "2 Samuel": "2 Sam",
    "1 Kings": "1 Kings",
    "2 Kings": "2 Kings",
    "1 Chronicles": "1 Chron",
    "2 Chronicles": "2 Chron",
    "Jubilees": "Jubil",
    "Enoch": "Enoch",
    "Ezra": "Ezr",
    "Nehemiah": "Neh",
    "3 Book of Ezra": "3 Ezr",
    "4 Book of Ezra": "4 Ezr",
    "Book of Tobit": "tobit",
    "Book of Judith": "Judith",
    "Esther": "Est",
    "1 Meqabyan": "1 Meqa",
    "2 Meqabyan": "2 Meqa",
    "3 Meqabyan": "3 Meqa",
    "Job": "Job",
    "Psalms": "Ps",
    "Proverbs": "Prov",
    "Book of Admonition": "admo",
    "Wisdom of Solomon": "wos",
    "Ecclesiastes": "Ecc",
    "Song of Solomon": "Song",
    "book of sirach": "sir",
    "Isaiah": "Isa",
    "Jeremiah": "Jer",
    "Baruch": "Baru",
    "Lamentations": "Lam",
    "Teref Ermias": "teer",
    "Teref Baruch": "TBar",
    "Ezekiel": "Ezek",
    "Daniel": "Dan",
    "Hosea": "Hos",
    "Amos": "Amos",
    "Micah": "Micah",
    "Joel": "Joel",
    "Obadiah": "Obad",
    "Jonah": "Jonah",
    "Nahum": "Nahum",
    "Habakkuk": "Hab",
    "Zephaniah": "Zeph",
    "Haggai": "Hag",
    "Zechariah": "Zech",
    "Malachi": "Mal",
    "Matthew": "Matt",
    "Mark": "Mark",
    "Luke": "Luke",
    "John": "John",
    "Acts": "Acts",
    "Romans": "Rom",
    "1 Corinthians": "1 Cor",
    "2 Corinthians": "2 Cor",
    "Galatians": "Gal",
    "Ephesians": "Eph",
    "Philippians": "Phil",
    "Colossians": "Col",
    "1 Thessalonians": "1 Thess",
    "2 Thessalonians": "2 Thess",
    "1 Timothy": "1 Tim",
    "2 Timothy": "2 Tim",
    "Titus": "Titus",
    "Philemon": "Philem",
    "Hebrews": "Heb",
    "1 Peter": "1 Pet",
    "2 Peter": "2 Pet",
    "1 John": "1 Joh",
    "2 John": "2 John",
    "3 John": "3 John",
    "James": "James",
    "Jude": "Jud",
    "Revelation": "Rev",
}

def merge_bible_and_refs(bible_path, refs_path, output_path):
    with open(bible_path, "r", encoding="utf-8") as f:
        bible = json.load(f)
    with open(refs_path, "r", encoding="utf-8") as f:
        refs = json.load(f)

    # Invert mapping for quick lookup
    reverse_mapping = {v: k for k, v in BOOK_MAPPING.items()}

    for book in bible:
        book_short = book["book_short_name_en"]

        # Map to OpenBible equivalent
        openbible_key = reverse_mapping.get(book_short, book_short)

        for chapter in book["chapters"]:
            chap_num = chapter["chapter"]
            for section in chapter["sections"]:
                for verse in section["verses"]:
                    verse_num = verse["verse"]

                    key = f"{openbible_key}.{chap_num}.{verse_num}"

                    if key in refs:
                        verse["refs"] = refs[key]

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(bible, f, ensure_ascii=False, indent=2)

    print(f"✅ Merged Bible + refs saved to {output_path}")

bible_path = "bible/80-weahadu.json"
refs_path="bible/cross_refs_no_vote.json"
output_path="bible/merge_bible.json"

merge_bible_and_refs(
    bible_path ,
    refs_path,
    output_path,
)
