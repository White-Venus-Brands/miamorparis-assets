"""ONE Story a day (Tannay, 4 Dec 2026): a new fun, true fact every day + occasion + weather-led product.
  - a different fact every day (FACTS below; never repeat one; every fact checked by web search, source on the Story)
  - occasion pill: Christmas countdown, Merry Christmas, New Year countdown/gifting, year-end corporate gifting, ...
  - weather: in winter (Dec-Feb) moisturisers lead (at least 2 of every 3 Stories); perfumes on scent/smell facts
  - real product: studio cutout (tubes: assets/cutouts/tubes, perfumes: assets/cutouts) standing in front of a heavily
    blurred real festive photo (his Christmas renders) so the scene looks real; gift-box photo on corporate days
No prices ('REPLY GIFT FOR PRICES'). Never link perfume to puja. Product words only from the Shopify listing.
Usage: python3 ops/stories/daily.py OUT.jpg FACT_KEY PRODUCT OCCASION [DAYS]
  PRODUCT: tube:<name> (bouquet flora5 holdmi loveair marhaba missaqua misspoem moksha mraqua ombre derossa smuggler)
           perf:<name> (derossa moksha liita flora5_perf mraqua_perf missaqua_perf)   box:<giftbox key>
  OCCASION: christmas | xmasday | newyear | newyearday | corporate | winter
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diwali import inter, lora, pop, wrap_center, pill, boxphoto, rounded, LOGO, W, H, GOLD, IVORY

R = os.path.dirname(os.path.abspath(__file__)) + "/../../"
# key: (headline, detail, tie-in line, source label, best product type)  -- verified 4 Dec 2026, URLs in daily_sources.md
FACTS = {
    "winter_water": ("Your skin loses more water in winter.", "Cold air outside, heaters inside: dermatologists say water loss through the skin goes up by about 25% in winter.",
                     "So winter skin needs a little extra.", "UC Davis Health dermatology", "tube"),
    "three_minutes": ("Dermatologists have a 3-minute rule.", "Put your moisturiser on within about three minutes of your shower, before the dry air pulls the water off your skin.",
                      "Set a timer. Or just keep the tube by the towel.", "Cleveland Clinic", "tube"),
    "glycerin": ("Glycerin is a water magnet.", "It's a humectant: it pulls water into the top layer of your skin and holds it there. Your skin even makes some of its own.",
                 "Ours pairs it with shea butter.", "Dermatologists via Stylist / CNN Underscored", "tube"),
    "shea_200": ("A shea tree can give nuts for up to 200 years.", "Shea butter comes from those nuts. The tree grows wild across Africa's savannah belt, from Senegal to Sudan.",
                 "Some gifts are worth the wait.", "Wikipedia / FAO", "tube"),
    "jingle_space": ("'Jingle Bells' was the first song played in space.", "16 December 1965: two Gemini 6 astronauts sneaked a harmonica and bells on board and played it for Mission Control.",
                     "Christmas really is out of this world.", "Guinness World Records", "perf"),
    "jingle_name": ("'Jingle Bells' had a different name first.", "James Lord Pierpont wrote it in 1857 as 'One Horse Open Sleigh'.",
                    "Same song. Better name. Like a good glow-up.", "Guinness World Records", "tube"),
    "smell_memory": ("Smell takes a shortcut to memory.", "Signals from your nose go straight to the brain's emotion and memory centres, the amygdala and hippocampus.",
                     "Gift a scent, and you become a memory.", "Harvard Gazette", "perf"),
    "flavour_smell": ("Most of what you call taste is smell.", "Pinch your nose and eat ice cream: you only get 'sweet'. The flavour comes from your nose.",
                      "Your nose is doing all the work this season.", "Harvard Gazette", "perf"),
    "kiribati": ("The New Year arrives first in Kiribati.", "Kiritimati, also called Christmas Island, sits at UTC+14, so it rings in 1 January before anywhere else on Earth.",
                 "Start your year a little early.", "National Geographic", "tube"),
    "first_sms": ("The first text message ever said 'Merry Christmas'.", "It was sent in December 1992.",
                  "Some messages are better as gifts.", "Smithsonian", "tube"),
    "trillion_smells": ("Your nose can tell apart over a trillion smells.", "A 2014 Rockefeller University study tested mixes of scent molecules and estimated people can tell at least 1 trillion odours apart.",
                        "So choose the one that feels like you.", "Rockefeller University", "perf"),
    "auld_lang_syne": ("'Auld Lang Syne' means 'old long since'.", "Robert Burns sent the Scots song to a music museum in 1788. It's about old friends and days gone by.",
                       "Here's to the old friends this New Year.", "Britannica", "tube"),
    "xmas_tree_1848": ("One picture made the Christmas tree famous.", "In 1848 the Illustrated London News printed Queen Victoria and Prince Albert around a decorated tree at Windsor Castle.",
                       "Some traditions start with one picture.", "Royal Collection Trust", "tube"),
    "first_card": ("The first Christmas card was printed in 1843.", "Sir Henry Cole asked the artist John Callcott Horsley to design it, so he didn't have to write so many letters.",
                   "Gifting shortcuts are a 180-year-old tradition.", "V&A Museum", "tube"),
    # added 15 Dec 2026, verified by web search (URLs in daily_sources.md)
    "cracker_1847": ("A sweet-shop owner invented the Christmas cracker.", "London confectioner Tom Smith wrapped sweets with little love notes, then added the 'pop'. His first cracker came in 1847.",
                     "The best gifts come with a surprise inside.", "V&A Museum", "tube"),
    "tinsel_silver": ("The first tinsel was real silver.", "Tinsel was invented in Nuremberg, Germany, in 1610, and was first made from shredded silver.",
                      "Some sparkle was always meant to be precious.", "Wikipedia", "tube"),
    "cold_air": ("Cold air holds less moisture.", "Winter air outside is drier than in summer, and running the heater indoors lowers the humidity even more.",
                 "So your skin feels it, inside and out.", "Cleveland Clinic", "tube"),
    # added 18 Dec 2026, verified by web search (URLs in daily_sources.md)
    "rudolph_1939": ("Rudolph started life as a shop giveaway.", "In 1939 Robert L. May wrote the story of Rudolph the Red-Nosed Reindeer as a free Christmas booklet for the Montgomery Ward department store.",
                     "The best gifts become legends.", "Smithsonian", "tube"),
    "reindeer_antlers": ("Girl reindeer grow antlers too.", "Both male and female reindeer grow antlers. The males drop theirs in early winter, but the females keep theirs right through the cold months.",
                         "Some girls just own winter.", "U.S. FDA", "tube"),
    # added 20 Dec 2026, verified by web search (URLs in daily_sources.md)
    "gift_wrap_1917": ("Modern gift wrap began with a sell-out.", "Christmas 1917: Hallmark's founders in Kansas City ran out of tissue paper, so they sold fancy French envelope liners instead. Those sold out too.",
                       "Pretty wrapping was always half the gift.", "Hallmark", "tube"),
    "xmas_lights_1882": ("The first electric Christmas tree lit up in 1882.", "Edward H. Johnson, a partner of Thomas Edison, hand-wired 80 red, white and blue bulbs on his tree in New York.",
                         "Some people just love to sparkle.", "Library of Congress", "tube"),
    # added 22 Dec 2026, verified by web search (URLs in daily_sources.md)
    "xmas_island_1643": ("An island is named after Christmas Day.", "Captain William Mynors of the East India Company sailed past it on 25 December 1643 and called it Christmas Island.",
                         "Some days deserve a name that lasts.", "Wikipedia / History Hit", "tube"),
    "ball_drop_1907": ("The New Year ball drop began in 1907.", "New York banned the fireworks at its Times Square party, so on 31 December 1907 an iron and wood ball lit with light bulbs was lowered from a flagpole instead.",
                       "A new tradition, one shine at a time.", "Smithsonian", "tube"),
    # added 24 Dec 2026, verified by web search (URLs in daily_sources.md)
    "santa_call_1955": ("Santa tracking began with a wrong number.", "In 1955 a store ad printed the wrong phone number and kids reached a US air defence centre. Col. Harry Shoup played along and told them where Santa was.",
                        "Some mistakes turn into traditions.", "NPR / Smithsonian", "tube"),
    "petrichor_1964": ("The smell of rain has a name: petrichor.", "Two Australian CSIRO scientists, Isabel Joy Bear and Richard Thomas, made up the word in 1964 for that earthy scent after rain.",
                       "Some scents deserve their own word.", "CSIRO", "perf"),
    "smell_400": ("Your nose has about 400 kinds of smell receptors.", "Each kind picks up different scent molecules, and your brain reads the mix like a code. That's how one perfume can smell of flowers and wood at once.",
                  "Every scent is a little secret code.", "HHMI / Harvard BioNumbers", "perf"),
    # added 27 Dec 2026, verified by web search (URLs in daily_sources.md)
    "grapes_midnight": ("In Spain, New Year comes with 12 grapes.", "At midnight on 31 December, people eat one grape for each of the 12 clock strikes. The best-known countdown is at Puerta del Sol in Madrid.",
                        "Twelve chimes, twelve wishes.", "Wikipedia: Twelve Grapes", "tube"),
    "snowflake_1885": ("The first snowflake photo was taken in 1885.", "Vermont farmer Wilson Bentley put a microscope on his camera to catch a single snowflake. He went on to take thousands more.",
                       "Every winter moment is one of a kind.", "Smithsonian", "tube"),
    # added 29 Dec 2026, verified by web search (URLs in daily_sources.md)
    "julian_45bc": ("1 January became New Year's Day in 45 BC.", "That's when Julius Caesar's new Julian calendar took effect. Before that, the Roman year began in March.",
                    "Some fresh starts are 2,000 years old.", "History.com", "tube"),
    "wish_confetti": ("Times Square's New Year confetti carries real wishes.", "Visitors write their hopes for the year on paper at a Wishing Wall, and those wishes are mixed into the confetti that falls at midnight.",
                      "Make a wish, then make it happen.", "NBC New York", "tube"),
    # added 31 Dec 2026, verified by web search (URLs in daily_sources.md)
    "resolutions_babylon": ("New Year's resolutions are about 4,000 years old.", "The ancient Babylonians made New Year promises, like paying back debts and returning things they had borrowed.",
                            "Some promises are worth keeping.", "History.com", "tube"),
    "snow_clear": ("Snow isn't really white.", "Each ice crystal is clear. Snow looks white because its many crystal edges bounce all colours of light back at you.",
                   "Winter's glow is all about the light.", "Live Science / Univ. of Alaska Fairbanks", "tube"),
    # added 2 Jan 2027, verified by web search (URLs in daily_sources.md)
    "perfume_smoke": ("'Perfume' means 'through smoke'.", "The word comes from Latin per (through) and fumare (to smoke). The first scents were made by burning fragrant woods and resins.",
                      "Every fragrance has a story.", "Etymonline", "perf"),
    "vanilla_saffron": ("Vanilla is the second most expensive spice.", "Only saffron costs more. Vanilla flowers open for just one day and are still pollinated by hand.",
                        "Good scents take patience.", "NC State Extension", "perf"),
}

def label(occ, days):
    return {"christmas": f"CHRISTMAS IN {days} DAYS" if days and days > 1 else "CHRISTMAS TOMORROW",
            "xmasday": "MERRY CHRISTMAS", "newyear": f"NEW YEAR IN {days} DAYS" if days and days > 1 else "NEW YEAR'S EVE",
            "newyearday": "HAPPY NEW YEAR", "corporate": "YEAR-END CORPORATE GIFTING", "winter": "WINTER IS HERE"}[occ]

def scene(occ, product):
    """real festive photo, blurred into a backdrop; New Year gets black and gold"""
    name = product.split(":")[1].replace("_perf", "").replace("liita", "loveair")
    src = R + f"posts/2026-11-28-moisturiser-xmas/xmas12/{name}.png"
    if not os.path.exists(src): src = R + f"posts/2026-11-27-jingle-shorts/xmas12/{name.replace('loveair', 'liita')}.png"
    ph = Image.open(src).convert("RGB"); s = max(W / ph.width, H / ph.height); ph = ph.resize((int(ph.width * s) + 1, int(ph.height * s) + 1), Image.LANCZOS)
    ph = ph.crop(((ph.width - W) // 2, (ph.height - H) // 2, (ph.width - W) // 2 + W, (ph.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(28))
    if occ in ("newyear", "newyearday", "corporate"):
        ph = Image.blend(ph.convert("L").convert("RGB"), Image.new("RGB", (W, H), (10, 9, 8)), .55)
    im = Image.blend(ph, Image.new("RGB", (W, H), (8, 6, 6)), .25).convert("RGBA")
    yy = np.linspace(0, 1, H)[:, None]; a = (np.clip(1 - yy / .62, 0, 1) * 170).astype(np.uint8) * np.ones((1, W), np.uint8)
    top = Image.new("RGBA", (W, H), (6, 4, 4, 255)); top.putalpha(Image.fromarray(a)); im.alpha_composite(top)
    if occ in ("newyear", "newyearday"):
        rng = np.random.default_rng(7); d = ImageDraw.Draw(im)
        for _ in range(90):
            x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(3, 9)
            if 150 < y < 880 and 60 < x < W - 60: continue                 # keep the text clear
            d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(rng.uniform(60, 200)),))
    return im

def product_layer(im, product, y_floor):
    kind, name = product.split(":")
    if kind == "box":
        card = rounded(boxphoto(name), 600); im.alpha_composite(card, ((W - card.width) // 2, int(y_floor - card.height))); return
    p = R + ("assets/cutouts/tubes/" if kind == "tube" else "assets/cutouts/") + name + ".png"
    b = Image.open(p).convert("RGBA"); h = 700 if kind == "tube" else 560; b = b.resize((int(b.width * h / b.height), h), Image.LANCZOS)
    sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).ellipse((W / 2 - b.width * .75, y_floor - 22, W / 2 + b.width * .75, y_floor + 22), fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(b, ((W - b.width) // 2, int(y_floor - b.height)))

def story(out, fact_key, product, occ, days=None, pick=None):
    head, detail, tie, src, _ = FACTS[fact_key]
    im = scene(occ, product); d = ImageDraw.Draw(im)
    pill(im, 200, label(occ, days), inter(50, "Black"), h=92, padx=46)
    d.text((W / 2, 322), "DID YOU KNOW?", font=pop(34, "Bold"), fill=(255, 214, 160), anchor="ma")
    y = wrap_center(d, 390, head, inter(76, "Black"), IVORY, maxw=940, lh=1.1)
    y = wrap_center(d, y + 26, detail, lora(44), (240, 220, 190), maxw=920, lh=1.28)
    y = wrap_center(d, y + 22, tie, inter(40, "ExtraBold"), GOLD, maxw=940, lh=1.15)
    product_layer(im, product, 1620); d = ImageDraw.Draw(im)
    if pick:
        f = lora(42)
        while d.textlength(pick, font=f) > 980 and f.size > 30: f = lora(f.size - 2)
        d.text((W / 2, 1650), pick, font=f, fill=IVORY, anchor="ma", stroke_width=2, stroke_fill=(8, 6, 6))
    pill(im, 1722, "REPLY 'GIFT' FOR PRICES", inter(38, "Black"), h=80)
    d = ImageDraw.Draw(im); d.text((W / 2, 1828), "Source: " + src, font=pop(24, "Medium"), fill=(200, 190, 175), anchor="ma")
    lg = LOGO.resize((110, int(110 * LOGO.height / LOGO.width)), Image.LANCZOS); im.alpha_composite(lg, ((W - lg.width) // 2, 70))
    im.convert("RGB").save(out, quality=92); return out

if __name__ == "__main__":
    a = sys.argv[1:]; days = int(a[4]) if len(a) > 4 and a[4] != "-" else None; pick = a[5] if len(a) > 5 else None
    print(story(a[0], a[1], a[2], a[3], days, pick))
