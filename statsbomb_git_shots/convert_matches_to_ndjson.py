import json
from pathlib import Path

INPUT_DIR = Path(
    r"C:\Users\Kuba\Desktop\Pulpit2025\GIT\data-driven-football\sql_json_load\matches"
)

OUTPUT_DIR = INPUT_DIR / "ndjson"
OUTPUT_FILE = OUTPUT_DIR / "matches_all.ndjson"


def extract_match_fields(match: dict) -> dict:
    """
    Extract only the fields required by the matches table schema.
    """
    return {
        "match_id": match["match_id"],
        "match_date": match["match_date"],
        "competition_id": match["competition"]["competition_id"],
        "competition_name": match["competition"]["competition_name"],
        "season_id": match["season"]["season_id"],
        "season_name": match["season"]["season_name"],
        "home_team_id": match["home_team"]["home_team_id"],
        "home_team_name": match["home_team"]["home_team_name"],
        "away_team_id": match["away_team"]["away_team_id"],
        "away_team_name": match["away_team"]["away_team_name"],
        "home_score": match["home_score"],
        "away_score": match["away_score"],
    }


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    json_files = [f for f in INPUT_DIR.glob("*.json") if f.is_file()]

    print(f"Found {len(json_files)} JSON files")

    total_records = 0

    with open(OUTPUT_FILE, "w", encoding="utf-8") as outfile:
        for json_file in json_files:
            print(f"Processing: {json_file.name}")

            with open(json_file, "r", encoding="utf-8") as infile:
                data = json.load(infile)

                for match in data:
                    flat_match = extract_match_fields(match)
                    outfile.write(json.dumps(flat_match, ensure_ascii=False) + "\n")
                    total_records += 1

    print(f"\nSaved: {OUTPUT_FILE}")
    print(f"Total matches written: {total_records}")


if __name__ == "__main__":
    main()
