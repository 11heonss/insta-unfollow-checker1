from flask import Flask, request, render_template, send_file
from utils import extract_followers, diff_snapshots
import io, csv

app = Flask(__name__)

last_result = {}  # 최근 결과 저장

@app.route("/", methods=["GET", "POST"])
def index():
    global last_result
    if request.method == "POST":
        prev_zip = request.files["prev_zip"].read()
        curr_zip = request.files["curr_zip"].read()

        prev_followers = extract_followers(prev_zip)
        curr_followers = extract_followers(curr_zip)

        diff = diff_snapshots(prev_followers, curr_followers)
        last_result = diff

        return render_template("result.html", **diff)

    return render_template("index.html")

@app.route("/download_csv")
def download_csv():
    global last_result
    if not last_result:
        return "먼저 비교를 실행하세요.", 400

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["언팔로우한 계정"])
    for u in last_result.get("unfollowed", []):
        writer.writerow([u])

    writer.writerow([])
    writer.writerow(["새로 팔로우한 계정"])
    for u in last_result.get("new_followers", []):
        writer.writerow([u])

    mem = io.BytesIO()
    mem.write(output.getvalue().encode("utf-8-sig"))
    mem.seek(0)
    return send_file(mem, as_attachment=True,
                     download_name="insta_unfollow_result.csv",
                     mimetype="text/csv")

@app.route("/privacy")
def privacy():
    return render_template("privacy.html")

if __name__ == "__main__":
    # Render 배포 시 gunicorn이 실행하므로 아래 코드 필요 없음
    # 로컬 테스트용
    app.run(host="0.0.0.0", port=5000, debug=True)
