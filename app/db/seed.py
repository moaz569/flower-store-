from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.category import Category
from app.models.marketing import PromoCode
from app.models.product import Product
from app.models.user import User


DEFAULT_CARE_GUIDE = [
    "Trim stems at a crisp 45-degree angle every two days to keep hydration channels open.",
    "Refresh cool, filtered water daily and remove any foliage resting below the waterline.",
    "Display away from direct midday sunlight, heating vents, and ripening fruit.",
    "Mist delicate petals lightly in dry rooms to extend bloom longevity up to 7–10 days.",
]


def seed_database(db: Session) -> None:
    """Populate initial luxury floral catalog, categories, promo codes, and demo accounts if empty."""
    if db.query(Category).count() > 0:
        return

    categories_data = [
        {
            "name": "Signature Bouquets",
            "slug": "signature-bouquets",
            "subtitle": "Hand-tied couture arrangements crafted daily in our atelier",
            "description": "Our quintessential hand-tied bouquets blending heirloom garden roses, lush peonies, and silvery eucalyptus.",
            "image_url": "/images/blush-peony.jpg",
            "is_featured": True,
            "display_order": 1,
        },
        {
            "name": "Seasonal Atelier",
            "slug": "seasonal-atelier",
            "subtitle": "Limited-harvest stems gathered at peak natural beauty",
            "description": "Ephemeral seasonal compositions celebrating the finest blooms from sustainable family-owned farms.",
            "image_url": "/images/apricot-garden.jpg",
            "is_featured": True,
            "display_order": 2,
        },
        {
            "name": "Wedding & Romance",
            "slug": "wedding-romance",
            "subtitle": "Soft romantic palettes for anniversaries and timeless vows",
            "description": "Poetic arrangements of blush peonies, O'Hara garden roses, and trailing silk ribbon.",
            "image_url": "/images/dusty-rose.jpg",
            "is_featured": True,
            "display_order": 3,
        },
        {
            "name": "Architectural Vessels",
            "slug": "architectural-vessels",
            "subtitle": "Sculptural botanicals styled in honed stoneware & travertine",
            "description": "Gallery-inspired orchid and ranunculus arrangements ready to elevate serene interiors.",
            "image_url": "/images/sculptural-orchid.jpg",
            "is_featured": True,
            "display_order": 4,
        },
    ]

    category_map: dict[str, Category] = {}
    for item in categories_data:
        cat = Category(**item)
        db.add(cat)
        db.flush()
        category_map[cat.slug] = cat

    products_data = [
        {
            "name": "The Versailles Blush",
            "slug": "the-versailles-blush",
            "sku": "AUR-PEO-001",
            "short_description": "Heirloom blush peonies, ivory O'Hara garden roses, and silver-dollar eucalyptus wrapped in cream linen.",
            "description": "Our signature statement bouquet pairs cloud-like Sarah Bernhardt peonies with fragrant ivory O'Hara garden roses and fluttering white sweet pea. Finished by hand in Belgian linen with a trailing blush silk ribbon, The Versailles Blush arrives ready to transform any dining table or bedside into a sunlit sanctuary.",
            "price": 148.00,
            "compare_at_price": 175.00,
            "flower_type": "Peonies",
            "occasion": "Anniversary",
            "color": "Blush Pink",
            "stock_quantity": 24,
            "is_featured": True,
            "is_bestseller": True,
            "is_seasonal": False,
            "rating": 4.9,
            "review_count": 128,
            "stems_included": ["6 Sarah Bernhardt Peonies", "5 Ivory O'Hara Garden Roses", "4 White Sweet Pea Stems", "Silver-Dollar Eucalyptus"],
            "care_instructions": DEFAULT_CARE_GUIDE,
            "image_url": "/images/blush-peony.jpg",
            "gallery_images": ["/images/blush-peony.jpg", "/images/hero-peony.jpg"],
            "category_id": category_map["signature-bouquets"].id,
        },
        {
            "name": "Ivory Meadow Atelier",
            "slug": "ivory-meadow-atelier",
            "sku": "AUR-RAN-002",
            "short_description": "Creamy Clooney ranunculus, ivory spray roses, and olive branches styled in matte stoneware.",
            "description": "Inspired by early morning light across Tuscan courtyards, Ivory Meadow Atelier layers petal-dense Clooney ranunculus with delicate white astilbe and silvery olive foliage. Presented in a reusable hand-thrown matte ceramic vessel.",
            "price": 132.00,
            "compare_at_price": None,
            "flower_type": "Ranunculus",
            "occasion": "Housewarming",
            "color": "Cream & Ivory",
            "stock_quantity": 18,
            "is_featured": True,
            "is_bestseller": True,
            "is_seasonal": False,
            "rating": 4.9,
            "review_count": 84,
            "stems_included": ["7 Clooney Ranunculus", "5 Majolica Ivory Spray Roses", "4 White Astilbe Plumes", "Fresh Olive Branches"],
            "care_instructions": DEFAULT_CARE_GUIDE,
            "image_url": "/images/ivory-ranunculus.jpg",
            "gallery_images": ["/images/ivory-ranunculus.jpg", "/images/hero-peony.jpg"],
            "category_id": category_map["architectural-vessels"].id,
        },
        {
            "name": "Rose Quartz & Sage",
            "slug": "rose-quartz-sage",
            "sku": "AUR-ROS-003",
            "short_description": "Quicksand dusty roses, mauve lisianthus, and blush hellebores tied with champagne silk.",
            "description": "An understated study in muted romance. Rose Quartz & Sage combines sought-after Quicksand roses in warm champagne-blush hues with ruffled mauve lisianthus, nodding hellebores, and seeded eucalyptus.",
            "price": 124.00,
            "compare_at_price": 145.00,
            "flower_type": "Garden Roses",
            "occasion": "Romance",
            "color": "Dusty Rose",
            "stock_quantity": 22,
            "is_featured": True,
            "is_bestseller": True,
            "is_seasonal": True,
            "rating": 4.8,
            "review_count": 96,
            "stems_included": ["8 Quicksand Roses", "5 Mauve Lisianthus", "4 Blush Hellebores", "Seeded Sage Eucalyptus"],
            "care_instructions": DEFAULT_CARE_GUIDE,
            "image_url": "/images/dusty-rose.jpg",
            "gallery_images": ["/images/dusty-rose.jpg", "/images/blush-peony.jpg"],
            "category_id": category_map["wedding-romance"].id,
        },
        {
            "name": "Golden Hour Peony & Juliet",
            "slug": "golden-hour-juliet",
            "sku": "AUR-GAR-004",
            "short_description": "Apricot David Austin Juliet roses, peach dahlias, and cream butterfly ranunculus.",
            "description": "Warm apricot petals glow against muted sage foliage in this joyful seasonal composition. Hand-tied with David Austin Juliet garden roses, café-au-lait toned dahlias, and airy cream butterfly ranunculus.",
            "price": 138.00,
            "compare_at_price": None,
            "flower_type": "Garden Roses",
            "occasion": "Birthday",
            "color": "Apricot & Peach",
            "stock_quantity": 16,
            "is_featured": True,
            "is_bestseller": True,
            "is_seasonal": True,
            "rating": 5.0,
            "review_count": 73,
            "stems_included": ["6 David Austin Juliet Roses", "4 Apricot Ball Dahlias", "5 Cream Butterfly Ranunculus", "Gunni Eucalyptus"],
            "care_instructions": DEFAULT_CARE_GUIDE,
            "image_url": "/images/apricot-garden.jpg",
            "gallery_images": ["/images/apricot-garden.jpg", "/images/hero-peony.jpg"],
            "category_id": category_map["seasonal-atelier"].id,
        },
        {
            "name": "Sculptural White Phalaenopsis",
            "slug": "sculptural-white-phalaenopsis",
            "sku": "AUR-ORC-005",
            "short_description": "Cascading white moth orchids, calla lilies, and pillow moss in a honed travertine bowl.",
            "description": "Architectural serenity designed for contemporary living spaces and executive gifts. Two double-spike Phalaenopsis orchids arch gracefully beside sculptural white calla lilies, rooted in lush preserved green moss.",
            "price": 185.00,
            "compare_at_price": 215.00,
            "flower_type": "Orchids",
            "occasion": "Sympathy",
            "color": "Pure White",
            "stock_quantity": 12,
            "is_featured": True,
            "is_bestseller": False,
            "is_seasonal": False,
            "rating": 4.9,
            "review_count": 51,
            "stems_included": ["2 Cascading White Phalaenopsis Orchids", "3 Architectural Calla Lilies", "Natural Cushion Moss", "Honed Travertine Bowl"],
            "care_instructions": [
                "Mist orchid aerial roots twice weekly and water moss sparingly with 2 tablespoons of filtered water.",
                "Place in bright, indirect light away from cold drafts.",
                "Calla stems may be refreshed independently while the living orchid blooms for weeks.",
            ],
            "image_url": "/images/sculptural-orchid.jpg",
            "gallery_images": ["/images/sculptural-orchid.jpg", "/images/ivory-ranunculus.jpg"],
            "category_id": category_map["architectural-vessels"].id,
        },
        {
            "name": "Atelier Grand Celebration",
            "slug": "atelier-grand-celebration",
            "sku": "AUR-SIG-006",
            "short_description": "Our most abundant bespoke bouquet of blush peonies, champagne roses, and cascading silk.",
            "description": "Crafted for milestone celebrations, engagements, and unforgettable gestures. Atelier Grand Celebration gathers thirty-two premium stems in our signature blush, cream, and sage palette, wrapped in pure linen and trailing hand-dyed silk.",
            "price": 210.00,
            "compare_at_price": 245.00,
            "flower_type": "Peonies",
            "occasion": "Congratulations",
            "color": "Blush Pink",
            "stock_quantity": 14,
            "is_featured": False,
            "is_bestseller": True,
            "is_seasonal": True,
            "rating": 5.0,
            "review_count": 64,
            "stems_included": ["10 Blush Peonies", "10 Champagne Garden Roses", "6 Ivory Ranunculus", "Italian Ruscus & Eucalyptus"],
            "care_instructions": DEFAULT_CARE_GUIDE,
            "image_url": "/images/hero-peony.jpg",
            "gallery_images": ["/images/hero-peony.jpg", "/images/blush-peony.jpg"],
            "category_id": category_map["signature-bouquets"].id,
        },
        {
            "name": "Champagne Silk Bridal Posy",
            "slug": "champagne-silk-bridal-posy",
            "sku": "AUR-WED-007",
            "short_description": "Intimate hand-tied rose and hellebore posy crafted for bridal mornings and thank-you gifts.",
            "description": "Delicate, fragrant, and effortlessly poised. This petite luxury arrangement features dusty blush garden roses, sweet pea, and sage greenery wrapped in whisper-soft champagne ribbon.",
            "price": 96.00,
            "compare_at_price": None,
            "flower_type": "Garden Roses",
            "occasion": "Thank You",
            "color": "Dusty Rose",
            "stock_quantity": 30,
            "is_featured": False,
            "is_bestseller": False,
            "is_seasonal": False,
            "rating": 4.8,
            "review_count": 42,
            "stems_included": ["6 Dusty Blush Roses", "4 Cream Lisianthus", "3 Hellebore Blooms", "Seeded Eucalyptus"],
            "care_instructions": DEFAULT_CARE_GUIDE,
            "image_url": "/images/dusty-rose.jpg",
            "gallery_images": ["/images/dusty-rose.jpg"],
            "category_id": category_map["wedding-romance"].id,
        },
        {
            "name": "Sunlit Linen Bouquet",
            "slug": "sunlit-linen-bouquet",
            "sku": "AUR-SEA-008",
            "short_description": "Warm peach dahlias, apricot roses, and cream ranunculus wrapped in Belgian flax linen.",
            "description": "Designed to bring golden warmth indoors, Sunlit Linen pairs velvety peach dahlias with sweet-scented Juliet roses and crisp eucalyptus leaves.",
            "price": 115.00,
            "compare_at_price": 135.00,
            "flower_type": "Dahlias",
            "occasion": "Just Because",
            "color": "Apricot & Peach",
            "stock_quantity": 19,
            "is_featured": False,
            "is_bestseller": False,
            "is_seasonal": True,
            "rating": 4.9,
            "review_count": 37,
            "stems_included": ["5 Peach Dahlias", "5 Apricot Garden Roses", "4 Cream Ranunculus", "Silver Eucalyptus"],
            "care_instructions": DEFAULT_CARE_GUIDE,
            "image_url": "/images/apricot-garden.jpg",
            "gallery_images": ["/images/apricot-garden.jpg"],
            "category_id": category_map["seasonal-atelier"].id,
        },
    ]

    for item in products_data:
        db.add(Product(**item))

    promos = [
        PromoCode(
            code="BLOOM15",
            description="15% off seasonal and signature bouquets",
            discount_percent=15.0,
            min_order_amount=75.0,
            is_active=True,
        ),
        PromoCode(
            code="WELCOME10",
            description="10% welcome gift on your first order",
            discount_percent=10.0,
            min_order_amount=50.0,
            is_active=True,
        ),
    ]
    db.add_all(promos)

    if not db.query(User).filter(User.email == "claire@aureliaflorals.com").first():
        db.add(
            User(
                email="claire@aureliaflorals.com",
                full_name="Claire Laurent",
                hashed_password=hash_password("AureliaBloom2026!"),
                phone="+1 (212) 555-0194",
                is_admin=True,
            )
        )

    db.commit()
