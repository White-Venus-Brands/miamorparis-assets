"""Wedding-season Stories (after Bhai Dooj, 11 Nov 2026). Same two-story format as diwali.py:
  09:00  fact(n)  -> a light, CONFIRMED wedding-season fact, soft gifting line, real gift-box photo.
  21:00  gift(n)  -> "For the ... who ..." wedding-guest gift idea on a REAL gift-box photo.
1080x1920. No prices ("Reply 'GIFT' for prices"). Gift-box offer wording exactly as in ops/PLAYBOOK.md.
Usage: python3 ops/stories/weddings.py OUTDIR fact 1 flora5 gift 1
Sources for facts: ops/stories/diwali_sources.md (Wedding season section).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diwali import (W, H, GOLD, IVORY, background, wrap_center, pill, rounded, boxphoto, inter, lora, pop)

OFFER = "Buy one perfume, get the whole Diwali set"   # playbook wording (Tannay 3 Nov); change only when he does

WFACTS = [  # (headline, detail, gifting line). Verified by web search; sources in diwali_sources.md
    ("46 lakh weddings. 45 days.", "Traders' body CAIT's estimate for India's 2025 wedding season, from 1 November to 14 December.", "So many shaadis. Gifts sorted?"),
    ("Delhi alone: 4.8 lakh weddings.", "CAIT's estimate for the capital in the 2025 wedding season, 1 November to 14 December.", "Your shaadi calendar full too?"),
    ("Shaadi season:\n1 crore jobs.", "CAIT expected India's 2025 wedding season to create over 1 crore temporary jobs, in catering, event setup, logistics and hospitality.", "Big season. Long guest list. Gifts sorted?"),
    ("70% made in India.", "CAIT says over 70% of wedding-related purchases in the 2025 season were expected to be Indian-made.", "Long shaadi list? Gifts sorted?"),
    ("Jewellery: 15% of the shaadi spend.", "CAIT's study of India's 2025 wedding season: jewellery about 15% of spending, apparel and sarees 10%, catering 10%.", "Long shaadi list? We've got you."),
    ("6.5 lakh crore rupees of shaadi business.", "CAIT's estimate for India's 2025 wedding season: 46 lakh weddings in about 45 days, 1 November to 14 December.", "One of those shaadis is yours. Gifts sorted?"),
    ("Delhi: 1.8 lakh crore rupees of wedding trade.", "CAIT's estimate for the capital's 2025 wedding season, from about 4.8 lakh weddings, 1 November to 14 December.", "Delhi shaadi this weekend? Gifts sorted?"),
    ("2024: 48 lakh weddings in two months.", "CAIT's estimate for India's November-December 2024 wedding season: about 5.9 lakh crore rupees of business.", "Invites piling up? Gifts sorted?"),
    ("2023: 38 lakh weddings in about 3 weeks.", "CAIT's estimate for India's 2023 wedding season, 23 November to 15 December: about 4.74 lakh crore rupees of business.", "This season's invites in? Gifts sorted?"),
    ("42 lakh weddings, January to July.", "CAIT's estimate for India's 15 January to 15 July 2024 wedding season: about 5.5 lakh crore rupees of business.", "Shaadis all year round. Gifts sorted?"),
    ("52 lakh weddings. Starting now.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: over 2 lakh weddings a day.", "Invites already in? Gifts sorted?"),
    ("1.25 crore jobs this shaadi season.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: temporary and seasonal work for decorators, caterers, photographers and more.", "Everyone's busy. Gifts sorted?"),
    ("Weddings: India's no. 2 spend.", "Jefferies (2024) puts India's wedding industry at about 10 lakh crore rupees a year, second only to food and grocery.", "Big spend, bigger guest list. Gifts sorted?"),
    ("Delhi-NCR: 5 lakh weddings this season.", "CAIT's estimate for 21 November to 15 December 2026: about 2.5 lakh crore rupees of business in Delhi-NCR alone.", "Delhi shaadi this week? Gifts sorted?"),
    ("Shaadi outfits: 90,000 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: apparel about 90,000 crore rupees, jewellery about 1.2 lakh crore.", "Outfit sorted. Gift sorted?"),
    ("Shaadi catering: 75,000 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: catering alone about 75,000 crore rupees.", "Menu sorted. Gift sorted?"),
    ("Venues & banquets: 60,000 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: marriage venues, banquet halls and hotels about 60,000 crore rupees.", "Venue booked. Gift sorted?"),
    ("Shaadi gifts: 37,500 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: gifts and wedding accessories about 37,500 crore rupees.", "Shagun ready. Gift sorted?"),
    ("Flowers & decor: 37,500 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: floral decoration and wedding decor about 37,500 crore rupees.", "Mandap decorated. Gift sorted?"),
    ("Shaadi beauty & grooming: 22,500 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: beauty services about 22,500 crore rupees, photography and videography the same.", "Look sorted. Scent sorted?"),
    ("Shaadi music & DJ: 30,000 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: music and entertainment about 30,000 crore rupees.", "Playlist sorted. Gift sorted?"),
    ("Shaadi mithai & dry fruits: 30,000 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: dry fruits and sweets about 30,000 crore rupees.", "Mithai sorted. Gift sorted?"),
    ("Shaadi travel & transport: 30,000 crore rupees.", "CAIT's estimate for India's 2026 wedding season, 21 November to 15 December: travel and transportation about 30,000 crore rupees.", "Baraat bus booked. Gift sorted?"),
]
WGIFTS = [  # (box key, who it's for, set name, scent words FROM THE SHOPIFY LISTING TITLE)
    ("smuggler", "For the baraati who dances first, leaves last", "Smuggler gift set", "sweet, vanilla, coffee"),
    ("moksha", "For the groom who got ready in 10 minutes", "Moksha gift set", "citrus, woody, musky"),
    ("mraqua", "For the cousin who becomes the DJ at every sangeet", "Mr Aqua gift set", "woody, citrus, spicy"),
    ("misspoem", "For the bride's best friend who planned the whole sangeet", "Miss Poem gift set", "floral, sweet, elegant"),
    ("holdmi", "For the friend who flew in just for the baraat", "Hold Mi gift set", "citrus, fresh spicy, woody"),
    ("smuggler", "For the cousin who's been 'bas 5 minute' since the haldi", "Smuggler gift set", "sweet, vanilla, coffee"),
    ("moksha", "For the friend who's always late, but always smells on time", "Moksha gift set", "citrus, woody, musky"),
    ("mraqua", "For the guy who changes outfits three times a shaadi", "Mr Aqua gift set", "woody, citrus, spicy"),
    ("misspoem", "For the bride who said 'no gifts please' (she didn't mean it)", "Miss Poem gift set", "floral, sweet, elegant"),
    ("holdmi", "For the jiju who wins every joota chupai negotiation", "Hold Mi gift set", "citrus, fresh spicy, woody"),
    ("smuggler", "For the chacha who requests the same song at every sangeet", "Smuggler gift set", "sweet, vanilla, coffee"),
    ("moksha", "For the brother running the whole baraat on WhatsApp", "Moksha gift set", "citrus, woody, musky"),
    ("mraqua", "For the mama ji who gives the longest speech at the reception", "Mr Aqua gift set", "woody, citrus, spicy"),
    ("misspoem", "For the bhabhi who outshines everyone at the sangeet", "Miss Poem gift set", "floral, sweet, elegant"),
    ("holdmi", "For the dost who knows every sangeet step by heart", "Hold Mi gift set", "citrus, fresh spicy, woody"),
    ("smuggler", "For the uncle who rates every shaadi by its dessert counter", "Smuggler gift set", "sweet, vanilla, coffee"),
    ("moksha", "For the cousin who knows the caterer by name", "Moksha gift set", "citrus, woody, musky"),
    ("mraqua", "For the friend who's in every single shaadi photo", "Mr Aqua gift set", "woody, citrus, spicy"),
    ("misspoem", "For the sister who's been practising her sangeet dance since Diwali", "Miss Poem gift set", "floral, sweet, elegant"),
    ("holdmi", "For the bhai who takes every vendor call at the shaadi", "Hold Mi gift set", "citrus, fresh spicy, woody"),
    ("smuggler", "For the yaar with five shaadis left this December", "Smuggler gift set", "sweet, vanilla, coffee"),
    ("moksha", "For the bhai who carried the groom on his shoulders all baraat", "Moksha gift set", "citrus, woody, musky"),
    ("mraqua", "For the cousin who drives the whole family to every shaadi", "Mr Aqua gift set", "woody, citrus, spicy"),
]
SETNAME = {"flora5": "Flora 5 gift set", "smuggler": "Smuggler gift set", "bouquet": "Bouquet gift set", "misspoem": "Miss Poem gift set",
           "liita": "Love Is In The Air gift set", "marhaba": "Marhaba Oudh gift set", "holdmi": "Hold Mi gift set",
           "derossa": "De Rossa Oudh gift set", "moksha": "Moksha gift set", "mraqua": "Mr Aqua gift set"}

def toran(im, y, n=13):
    """a string of marigolds: the wedding-gate garland"""
    glow = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(glow); core = Image.new("RGBA", (W, H)); c = ImageDraw.Draw(core)
    pts = [(60 + (W - 120) * k / (n - 1), y + 70 * (1 - (2 * k / (n - 1) - 1) ** 2)) for k in range(n)]
    c.line(pts, fill=(150, 110, 60, 255), width=3)
    for k, (x, yy) in enumerate(pts):
        col = (255, 150, 20) if k % 2 == 0 else (255, 196, 40)
        g.ellipse((x - 40, yy - 40, x + 40, yy + 40), fill=col + (90,))
        for r, sh in ((26, 0), (19, 30), (11, 60)):
            c.ellipse((x - r, yy - r, x + r, yy + r), fill=(max(col[0] - sh, 0), max(col[1] - sh, 0), max(col[2] - 10, 0), 255))
        if k % 3 == 1:  # small hanging drop
            c.line((x, yy + 26, x, yy + 70), fill=(150, 110, 60, 255), width=2)
            c.ellipse((x - 12, yy + 64, x + 12, yy + 88), fill=(255, 170, 30, 255))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(core)

def fact(n, out, box):
    title, body, tie = WFACTS[(n - 1) % len(WFACTS)]
    im = background(300 + n, top=(36, 8, 30), bot=(80, 14, 24)); d = ImageDraw.Draw(im)
    pill(im, 230, f"WEDDING SEASON FACT  #{n}", inter(40, "Black"))
    y = wrap_center(d, 420, title, inter(92, "Black"), IVORY, maxw=920, lh=1.1)
    y = wrap_center(d, y + 36, body, lora(48), (240, 214, 178), maxw=900, lh=1.3)
    ty = max(y + 40, 800); toran(im, ty); d = ImageDraw.Draw(im)
    y2 = ty + 150
    y2 = wrap_center(d, y2, tie, inter(46, "ExtraBold"), IVORY, maxw=940, lh=1.15)
    d.text((W / 2, y2 + 4), "Today's pick: " + SETNAME[box], font=lora(46), fill=GOLD, anchor="ma")
    cs = int(min(540, 1640 - (y2 + 80))); card = rounded(boxphoto(box), cs); im.alpha_composite(card, ((W - card.width) // 2, int(y2 + 75)))
    yp = y2 + 75 + card.height + 30
    pill(im, yp, "REPLY 'GIFT' FOR PRICES", inter(40, "Black"), h=84)
    d = ImageDraw.Draw(im); d.text((W / 2, yp + 108), OFFER, font=pop(32, "Medium"), fill=(240, 214, 178), anchor="ma")
    im.convert("RGB").save(out, quality=92); return out

def gift(n, out):
    box, who, setname, mood = WGIFTS[(n - 1) % len(WGIFTS)]
    im = background(400 + n, top=(52, 10, 24), bot=(24, 6, 12))
    photo = boxphoto(box).convert("RGB").resize((W, W), Image.LANCZOS).convert("RGBA")
    fade = Image.linear_gradient("L").resize((W, W)).point(lambda v: 255 if v < 150 else int(255 * max(0, 1 - (v - 150) / 105)))
    photo.putalpha(fade); im.alpha_composite(photo, (0, 0))
    top = Image.new("RGBA", (W, 420)); top.putalpha(Image.linear_gradient("L").rotate(180).resize((W, 420)).point(lambda v: int(v * 0.65)))
    im.alpha_composite(Image.composite(Image.new("RGBA", (W, 420), (10, 2, 6, 255)), Image.new("RGBA", (W, 420)), top.getchannel("A")), (0, 0))
    pill(im, 215, "WEDDING SEASON GIFT IDEA", inter(40, "Black"), h=78, padx=50)
    d = ImageDraw.Draw(im)
    y = wrap_center(d, 1010, who, inter(80, "Black"), IVORY, maxw=900, lh=1.1)
    d.text((W / 2, y + 24), setname, font=lora(56), fill=GOLD, anchor="ma")
    d.text((W / 2, y + 104), f"body wash  +  perfume  +  moisturiser   ·   {mood}", font=pop(30, "Medium"), fill=(236, 214, 190), anchor="ma")
    y = y + 190
    d.text((W / 2, y), OFFER, font=pop(38, "Bold"), fill=IVORY, anchor="ma")
    d.text((W / 2, y + 62), "Delhi NCR delivery in 2-3 hours*", font=pop(34, "Medium"), fill=(255, 214, 160), anchor="ma")
    pill(im, y + 140, "REPLY 'GIFT' FOR PRICES", inter(40, "Black"), h=84)
    d.text((W / 2, y + 250), "*During office hours  ·  O-17, Lajpat Nagar-II", font=pop(26, "Medium"), fill=(220, 200, 180), anchor="ma")
    im.convert("RGB").save(out, quality=92); return out

if __name__ == "__main__":
    outdir = sys.argv[1]; os.makedirs(outdir, exist_ok=True); a = sys.argv[2:]; i = 0
    while i < len(a):
        if a[i] == "fact": print(fact(int(a[i + 1]), f"{outdir}/wfact_{a[i+1]}_{a[i+2]}.jpg", a[i + 2])); i += 3
        else: print(gift(int(a[i + 1]), f"{outdir}/wgift_{a[i+1]}.jpg")); i += 2
