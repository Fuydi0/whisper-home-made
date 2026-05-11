CATALOG = [
    {
        "id": "tiny",
        "label": "Tiny",
        "size_mb": 75,
        "vram_mb": 500,
        "desc": "Ultra-rapide, qualité basique. Debug ou usage minimal.",
    },
    {
        "id": "base",
        "label": "Base",
        "size_mb": 145,
        "vram_mb": 700,
        "desc": "Léger, qualité moyenne. Bonne baseline rapide.",
    },
    {
        "id": "small",
        "label": "Small",
        "size_mb": 480,
        "vram_mb": 1000,
        "desc": "Bon compromis vitesse/qualité.",
    },
    {
        "id": "medium",
        "label": "Medium",
        "size_mb": 1500,
        "vram_mb": 2000,
        "desc": "Solide pour dictée FR courante.",
    },
    {
        "id": "large-v3-turbo",
        "label": "Large v3 Turbo  ⭐",
        "size_mb": 1600,
        "vram_mb": 3000,
        "desc": "Recommandé : qualité ~large-v3, plus rapide.",
    },
    {
        "id": "large-v3",
        "label": "Large v3",
        "size_mb": 3000,
        "vram_mb": 4000,
        "desc": "Précision max. Meilleur sur accents, jargon, longues phrases.",
    },
]


def by_id(model_id: str) -> dict | None:
    for m in CATALOG:
        if m["id"] == model_id:
            return m
    return None
