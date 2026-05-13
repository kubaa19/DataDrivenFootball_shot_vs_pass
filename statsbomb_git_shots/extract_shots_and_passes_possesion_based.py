
import os
import json

# =========================
# CONFIG
# =========================

BASE_PATH = r"C:\Users\Kuba\Desktop\Pulpit2025\GIT\open-data\data"
MATCHES_PATH = os.path.join(BASE_PATH, "matches")
EVENTS_PATH = os.path.join(BASE_PATH, "events")

OUTPUT_FILE = "laliga_shots_passes.json"

COMPETITION_ID = 11
SEASON_IDS = [90,42]

# La Liga 20/21, 19/20 - "competition_id" : 11,  "season_id" : 90,42
# Ligue 1 22/23, 21/22 - "competition_id" : 7,  "season_id" : 235,108
# Premier League 15/16 - "competition_id" : 2,  "season_id" : 27,                         380 matches
# Serie A 15/16 -   "competition_id" : 12,  "season_id" : 27,                             380 matches  


# =========================
# ZONE DEFINITION
# =========================

def is_in_zone(location):
    """
    Checks if a location is inside the target zone:
    Wide channels inside the penalty area (StatsBomb pitch 120x80).
    """
    if not location:
        return False

    x, y = location

    zone_1 = (114 <= x <= 120 and 18 <= y <= 30)
    zone_2 = (114 <= x <= 120 and 50 <= y <= 62)

    return zone_1 or zone_2


# =========================
# COLLECT MATCH IDs
# =========================

def get_match_ids():
    match_ids = []

    comp_folder = os.path.join(MATCHES_PATH, str(COMPETITION_ID))
    if not os.path.exists(comp_folder):
        print(f"Folder not found: {comp_folder}")
        return match_ids

    for season_id in SEASON_IDS:
        season_file = os.path.join(comp_folder, f"{season_id}.json")

        if not os.path.exists(season_file):
            print(f"Season file not found: {season_file}")
            continue

        with open(season_file, "r", encoding="utf-8") as f:
            matches = json.load(f)

        for match in matches:
            match_ids.append(match.get("match_id"))

    return match_ids



# =========================
# MAIN EXTRACTION LOGIC
# =========================

def extract_events(match_ids):
    results = []

    for match_id in match_ids:
        event_file = os.path.join(EVENTS_PATH, f"{match_id}.json")

        if not os.path.exists(event_file):
            continue

        with open(event_file, "r", encoding="utf-8") as f:
            events = json.load(f)

        zone_passes = []  # stores passes from the zone (for possession-based linking)

        for event in events:
            event_type = event.get("type", {}).get("name")
            loc = event.get("location")
            team = event.get("team", {}).get("name")

            # =========================
            # PASSES FROM ZONE
            # =========================
            if event_type == "Pass" and is_in_zone(loc):
                zone_passes.append({
                    "id": event.get("id"),
                    "index": event.get("index"),
                    "possession": event.get("possession"),
                    "team": team
                })

                results.append({
                    "match_id": match_id,
                    "event_type": "Pass",

                    "id": event.get("id"),
                    "index": event.get("index"),
                    "period": event.get("period"),
                    "timestamp": event.get("timestamp"),
                    "play_pattern": event.get("play_pattern", {}).get("name"),
                    "position": event.get("position", {}).get("name"),
                    "related_events": event.get("related_events"),

                    "location": loc,
                    "end_location": event.get("pass", {}).get("end_location"),

                    "length": event.get("pass", {}).get("length"),
                    "angle": event.get("pass", {}).get("angle"),
                    "height": event.get("pass", {}).get("height", {}).get("name"),
                    "body_part": event.get("pass", {}).get("body_part", {}).get("name"),
                    "cut_back": event.get("pass", {}).get("cut_back"),
                    "cross": event.get("pass", {}).get("cross"),

                    "team": team,
                    "player": event.get("player", {}).get("name")
                })

            # =========================
            # SHOTS
            # =========================
            elif event_type == "Shot":
                shot = event.get("shot", {})
                loc = event.get("location")

                # CASE 1: direct shot from zone
                if is_in_zone(loc):
                    results.append({
                        "match_id": match_id,
                        "event_type": "Shot_direct_from_zone",

                        "id": event.get("id"),
                        "index": event.get("index"),
                        "period": event.get("period"),
                        "timestamp": event.get("timestamp"),
                        "play_pattern": event.get("play_pattern", {}).get("name"),
                        "position": event.get("position", {}).get("name"),
                        "related_events": event.get("related_events"),

                        "location": loc,
                        "end_location": shot.get("end_location"),

                        "outcome": shot.get("outcome", {}).get("name"),
                        "first_time": shot.get("first_time"),
                        "technique": shot.get("technique", {}).get("name"),
                        "body_part": shot.get("body_part", {}).get("name"),
                        "shot_type": shot.get("type", {}).get("name"),

                        "xg": shot.get("statsbomb_xg"),

                        "team": team,
                        "player": event.get("player", {}).get("name")
                    })

                # CASE 2: shot after zone pass (same possession)
                else:
                    shot_possession = event.get("possession")

                    for zp in zone_passes:
                        if (
                            zp["possession"] == shot_possession and
                            zp["team"] == team and
                            zp["index"] < event.get("index")
                        ):
                            results.append({
                                "match_id": match_id,
                                "event_type": "Shot_after_pass_from_zone",

                                "id": event.get("id"),
                                "index": event.get("index"),
                                "period": event.get("period"),
                                "timestamp": event.get("timestamp"),
                                "play_pattern": event.get("play_pattern", {}).get("name"),
                                "position": event.get("position", {}).get("name"),
                                "related_events": event.get("related_events"),

                                "location": loc,
                                "end_location": shot.get("end_location"),

                                "outcome": shot.get("outcome", {}).get("name"),
                                "first_time": shot.get("first_time"),
                                "technique": shot.get("technique", {}).get("name"),
                                "body_part": shot.get("body_part", {}).get("name"),
                                "shot_type": shot.get("type", {}).get("name"),

                                "xg": shot.get("statsbomb_xg"),

                                "team": team,
                                "player": event.get("player", {}).get("name")
                            })
                            break

    return results


# =========================
# RUN
# =========================

if __name__ == "__main__":
    match_ids = get_match_ids()
    print(f"Found {len(match_ids)} matches")

    results = extract_events(match_ids)
    print(f"Extracted {len(results)} events")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for row in results:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Saved to: {OUTPUT_FILE}")



# if __name__ == "__main__":
#     match_ids = get_match_ids()
#     print(f"Found {len(match_ids)} matches")

#     results = extract_events(match_ids)
#     print(f"Extracted {len(results)} events")

#     with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
#         json.dump(results, f, indent=2, ensure_ascii=False)

#     print(f"Saved to: {OUTPUT_FILE}")
