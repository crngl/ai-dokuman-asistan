from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)


@app.get("/")
def home():
    return render_template("index.html")


def wiki_search(question: str):
    """
    Wikipedia üzerinden arama yapar.
    Önce Türkçe, sonuç bulunamazsa İngilizce Wikipedia'ya bakar.
    """
    headers = {
        "User-Agent": "ai-dokuman-asistan/1.0 (https://example.com)"
    }

    for lang in ["tr", "en"]:
        search_url = f"https://{lang}.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": question,
            "format": "json",
            "srlimit": 1,
        }

        r = requests.get(search_url, params=params, headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json()

        search_results = data.get("query", {}).get("search", [])
        if not search_results:
            continue

        title = search_results[0]["title"]

        summary_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}"
        r2 = requests.get(summary_url, headers=headers, timeout=10)
        r2.raise_for_status()
        data2 = r2.json()

        return {
            "title": data2.get("title", title),
            "summary": data2.get("extract"),
            "url": data2.get("content_urls", {}).get("desktop", {}).get("page"),
        }

    return None


@app.route("/ask", methods=["POST"])
def ask():
    """
    Tüm soruları internette (Wikipedia) arayıp cevaplayan endpoint.
    """
    data = request.get_json(force=True) or {}
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify({"error": "Soru boş olamaz"}), 400

    try:
        wiki = wiki_search(question)
    except requests.RequestException as e:
        return jsonify({"error": f"İnternet aramasında bir hata oluştu: {e}"}), 500

    if not wiki or not wiki.get("summary"):
        return jsonify({
            "question": question,
            "answer": None,
            "source": None,
            "title": None,
            "error": "Uygun bir sonuç bulunamadı."
        }), 404

    return jsonify({
        "question": question,
        "answer": wiki["summary"],
        "source": wiki["url"],
        "title": wiki["title"],
    })


if __name__ == "__main__":
    app.run(debug=True)