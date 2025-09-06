
import json

# Path to your Bible JSON file
BIBLE_JSON_PATH = "bible/80-weahadu.json"

def extract_book_mapping(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        bible_data = json.load(f)

    mapping = {}
    for book in bible_data:
        full_name = book.get("book_name_en")
        short_name = book.get("book_short_name_en")
        mapping[full_name] = short_name

    return mapping

def main():
    mapping = extract_book_mapping(BIBLE_JSON_PATH)

    print("BOOK_MAPPING = {")
    for k, v in mapping.items():
        print(f'    "{k}": "{v}",')
    print("}")

if __name__ == "__main__":
    main()
