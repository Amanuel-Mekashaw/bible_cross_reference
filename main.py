import json

def parse_ref(ref_str, votes):

    if "-" not in ref_str:
        # single verse
        book, chapter, verse = ref_str.split(".")
        # return {"to": f"{book}.{int(chapter)}.{int(verse)}", "votes": votes}
        return {"to": f"{book}.{int(chapter)}.{int(verse)}"}

    # Range case (Ps.89.11-Ps.89.12)
    start, end = ref_str.split("-")
    book1, chap1, verse1 = start.split(".")
    book2, chap2, verse2 = end.split(".")
    return {
        "to": {
            "book": book1,
            "chapter_start": int(chap1),
            "verse_start": int(verse1),
            "chapter_end": int(chap2),
            "verse_end": int(verse2),
        },
        # "votes": votes,
    }

def parse_cross_refs(text_path, output_path):
    refs = {}

    with open(text_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # slip header
    for line in lines[1:]:
        parts = line.strip().split("\t")
        if len(parts) < 3:
            continue

        from_ref, to_ref, votes_str = parts[:3]
        votes = int(votes_str) if votes_str.isdigit() else 0

        if from_ref not in refs:
            refs[from_ref] = []

        refs[from_ref].append(parse_ref(to_ref, votes))

    # save to json
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(refs, f, ensure_ascii=False, indent=2)

    print(f"✅ Parsed cross references saved to {output_path}")



parse_cross_refs(
    text_path="cross_references.txt",
    output_path="cross_refs_no_vote.json"
)















        
