"""
Vintrack - Module d'accès à l'API Vinted
Encapsule les appels à vinted-scraper pour simplifier l'utilisation
"""
from vinted_scraper import VintedWrapper

# Instance globale du wrapper Vinted (réutilise le cookie de session)
_vinted = None


def get_vinted():
    """Récupère ou crée l'instance VintedWrapper (pattern singleton)"""
    global _vinted
    if _vinted is None:
        _vinted = VintedWrapper('https://www.vinted.fr')
    return _vinted


def search_vinted(query, price_from=None, price_to=None, order='relevance', per_page=48):
    """
    Recherche des articles sur Vinted et retourne une liste simplifiée.

    Args:
        query (str): Texte de recherche
        price_from (float): Prix minimum (optionnel)
        price_to (float): Prix maximum (optionnel)
        order (str): Ordre de tri ('relevance', 'newest', 'price_low_to_high', 'price_high_to_low')
        per_page (int): Nombre de résultats par page (max 96)

    Returns:
        list: Liste de dictionnaires avec les infos simplifiées de chaque article
    """
    wrapper = get_vinted()

    # Construire les paramètres de recherche
    params = {
        'search_text': query,
        'per_page': min(per_page, 96),
    }

    if price_from is not None:
        params['price_from'] = price_from
    if price_to is not None:
        params['price_to'] = price_to
    if order and order != 'relevance':
        params['order'] = order

    try:
        raw = wrapper.search(params)
        items = raw.get('items', [])
    except Exception as e:
        print(f"Erreur API Vinted: {e}")
        return []

    # Simplifier les données pour le template
    results = []
    for item in items:
        price_data = item.get('price', {})
        photo = item.get('photo') or {}

        results.append({
            'id': item.get('id'),
            'title': item.get('title', 'Sans titre'),
            'price': float(price_data.get('amount', 0)) if price_data.get('amount') else None,
            'currency': price_data.get('currency_code', 'EUR'),
            'brand': item.get('brand_title', ''),
            'size': item.get('size_title', ''),
            'url': f"https://www.vinted.fr{item.get('path', '')}",
            'photo': photo.get('url', '') if photo else '',
            'is_visible': item.get('is_visible', True),
        })

    # Filtrer les articles non visibles et sans prix
    results = [r for r in results if r['is_visible'] and r['price'] is not None]

    return results


def get_item(item_id):
    """
    Récupère les détails d'un article spécifique.

    Args:
        item_id (int): ID de l'article Vinted

    Returns:
        dict: Détails de l'article
    """
    wrapper = get_vinted()
    try:
        raw = wrapper.item(item_id)
        item = raw.get('item', raw)
        price_data = item.get('price', {})
        photo = item.get('photo') or {}

        return {
            'id': item.get('id'),
            'title': item.get('title', 'Sans titre'),
            'price': float(price_data.get('amount', 0)) if price_data.get('amount') else None,
            'currency': price_data.get('currency_code', 'EUR'),
            'brand': item.get('brand_title', ''),
            'size': item.get('size_title', ''),
            'description': item.get('description', ''),
            'url': f"https://www.vinted.fr/items/{item_id}",
            'photo': photo.get('url', '') if photo else '',
        }
    except Exception as e:
        print(f"Erreur récupération article {item_id}: {e}")
        return None
