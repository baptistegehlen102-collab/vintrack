"""
Vintrack - Site d'analyse et statistiques Vinted
Fichier principal : configure le serveur Flask et les routes
"""

from flask import Flask, render_template, request, jsonify
from vinted_scraper import VintedScraper
import statistics

# Création de l'application Flask
app = Flask(__name__)

# On crée une seule instance du scraper Vinted (pour ne pas le recréer à chaque requête)
scraper = VintedScraper("https://www.vinted.be", session_cookie={"_vinted_fr_session":"Nk44d3o4QWpFcTdTSWZnaGhrSjdXN0VCalBXb3AxMGFoSHdObVlGRllTZHEzaG5TVXFRNHduUGU2SXZCTUdKU0x0NmRZN1dmbVhya2ZFaWdxUEV0TDVrZ1RzLzRySEw0VUlhQjRoejFxS3I3R1Q1RjRQSy8vYStwU1RvcFdzT1l6OTFMSDhodTFNUnkxeW95WHlmTEN1RTd0MDVnZHBzVXhEb21RTVloNm5WdENFK1QrVWhxWTJlTFVhOE1yS0tXWFBvUzU1ZUY4TDJiRXVuUi96U3Y4bjZwdGcvN0prY2EvR1I4UjhVSlhGR0xhd2xMN2RhT0t5eDM5dGY1SDFIMVp1a2tkcTBiMlg3KzFVWmsrVlZxSHZ6Z1dMZkFoRCt6RlRsVHZPQnE2WnhJdkVtSmhLOGpDMURNRzJKUjNQSUMtLTZGbGliUWIvR1ozcFJ0TENOMUU3NEE9PQ%3D%3D--278dfc7bca19e505a895c80108e9d2a80167f624"})


# ============================================================
# ROUTE 1 : Page d'accueil (/)
# ============================================================
@app.route("/")
def index():
    """Affiche la page d'accueil avec la barre de recherche."""
    return render_template("index.html")


# ============================================================
# ROUTE 2 : Page de résultats de recherche (/search)
# ============================================================
@app.route("/search")
def search():
    query = request.args.get("q", "").strip()

    if not query:
        return render_template("results.html", query="", items=[], stats=None, error="Tape un mot-clé pour rechercher.")

    try:
        # Syntaxe correcte : on passe un dictionnaire de paramètres
        items = scraper.search({"search_text": query, "per_page": 96})

        if not items:
            return render_template("results.html", query=query, items=[], stats=None, error="Aucun résultat pour " + query + ".")

        # --- Calcul des statistiques ---
        # Les items sont des objets VintedItem, on accède aux attributs avec item.price
        prices = []
        for item in items:
            try:
                price = float(item.price)
                prices.append(price)
            except (ValueError, TypeError, AttributeError):
                pass  # On ignore les prix invalides

        stats = None
        if prices:
            stats = {
                "average": round(statistics.mean(prices), 2),
                "median": round(statistics.median(prices), 2),
                "min": round(min(prices), 2),
                "max": round(max(prices), 2),
                "count": len(prices),
            }

        return render_template("results.html", query=query, items=items[:50], stats=stats, error=None)

    except Exception as e:
        return render_template("results.html", query=query, items=[], stats=None, error="Erreur lors de la recherche : " + str(e))


# ============================================================
# ROUTE 3 : API JSON pour les graphiques (/api/price-distribution)
# ============================================================
@app.route("/api/price-distribution")
def api_price_distribution():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Paramètre q manquant"}), 400

    try:
        items = scraper.search({"search_text": query, "per_page": 96})

        prices = []
        for item in items:
            try:
                prices.append(float(item.price))
            except (ValueError, TypeError, AttributeError):
                pass

        if not prices:
            return jsonify({"labels": [], "data": []})

        max_price = int(max(prices)) + 5
        step = 5
        labels = []
        counts = []

        for i in range(0, max_price, step):
            lower = i
            upper = i + step
            label = f"{lower}-{upper} €"
            count = len([p for p in prices if lower <= p < upper])
            labels.append(label)
            counts.append(count)

        return jsonify({"labels": labels, "data": counts, "prices": prices})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# ROUTE 4 : Page classements (/rankings)
# ============================================================
@app.route("/rankings")
def rankings():
    category = request.args.get("category", "").strip()

    try:
        if category:
            items = scraper.search({"search_text": category, "per_page": 96})
        else:
            items = scraper.search({"per_page": 96})

        return render_template("rankings.html", items=items[:50], category=category, error=None)

    except Exception as e:
        return render_template("rankings.html", items=[], category=category, error="Erreur : " + str(e))


# ============================================================
# DÉMARRAGE DU SERVEUR
# ============================================================
if __name__ == "__main__":
    app.run(debug=True, port=5000)