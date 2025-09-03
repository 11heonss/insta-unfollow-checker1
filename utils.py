import zipfile, io, json

def extract_followers(zip_bytes, target="followers.json"):
    users = set()
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        candidates = [n for n in z.namelist() if n.endswith(target)]
        if not candidates:
            return users
        data = json.loads(z.read(candidates[0]).decode("utf-8"))
        for entry in data:
            if "string_list_data" in entry:
                users.add(entry["string_list_data"][0]["value"].lstrip("@"))
    return users

def diff_snapshots(prev_followers, curr_followers):
    unfollowed = sorted(prev_followers - curr_followers)
    new_followers = sorted(curr_followers - prev_followers)
    return {"unfollowed": unfollowed, "new_followers": new_followers}
