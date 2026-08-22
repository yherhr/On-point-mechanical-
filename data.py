# -*- coding: utf-8 -*-
"""
On Point Mechanical & PDR — site data.
Everything a human needs to change lives in THIS file. build.py holds no copy.
"""

# ---------------------------------------------------------------- deployment
# Absolute origin for canonicals / sitemap / og:url. No trailing slash.
SITE = "https://onpointmechanical.com.au"

# DRAFT MODE. While True every page carries <meta name="robots" content=
# "noindex,nofollow"> and robots.txt disallows everything, so the GitHub Pages
# preview cannot be indexed and cannot compete with the live site.
# FLIP THIS TO False ON GO-LIVE, rebuild, and resubmit the sitemap.
DRAFT = True

# Web3Forms access key for the booking form. Create free at https://web3forms.com
# using blake@onpointmechanicalpdr.com, paste the key here, rebuild.
# Left empty -> the form falls back to a mailto: compose (still works, less tidy).
WEB3FORMS_KEY = ""

# ---------------------------------------------------------------- the business
BIZ = {
    "name": "On Point Mechanical & PDR",
    "short": "On Point",
    "tagline": "The Southern Highlands home of automotive.",
    "licence": "MVRL64232",
    "street": "82 Main Street",
    "suburb": "Mittagong",
    "state": "NSW",
    "postcode": "2575",
    "phone_display": "(02) 4861 7953",
    "phone_tel": "+61248617953",
    # Mobile taken from the logo artwork the client supplied.
    "mobile_display": "0427 036 611",
    "mobile_tel": "+61427036611",
    "email": "blake@onpointmechanicalpdr.com",
    "lat": -34.4459,
    "lng": 150.4470,
    # Google Maps embed: ADDRESS ONLY in the query. Business-name prefixes
    # break the pin geocoding.
    "map_query": "82 Main Street, Mittagong NSW 2575",
}

# Links. Facebook + email + phone were supplied by the client, byte-for-byte.
# CONFIRM: Instagram handle found via search, not supplied — verify or delete.
# Brand, sampled from the supplied logo artwork:
#   black #070707 · orange #D86B2A · bracket grey #737373 · white #FFFFFF
SOCIAL = [
    {"label": "Facebook", "url": "https://www.facebook.com/p/On-Point-Mechanical-PDR-100085563451775/", "icon": "facebook"},
    {"label": "Instagram", "url": "https://www.instagram.com/onpointmechanical_pdr/", "icon": "instagram"},
]

# CONFIRM WITH BLAKE before launch — these are the usual Highlands workshop hours.
HOURS = [
    ("Monday – Friday", "8:00am – 5:00pm"),
    ("Saturday", "By appointment"),
    ("Sunday", "Closed"),
]

# ---------------------------------------------------------------- services
# Each service becomes a page and a band on the home page.
# "img" is looked for in gen/img/. Missing files get a branded stripe-board
# placeholder generated automatically, named the same, so nothing ever 404s.
SERVICES = [
    {
        "slug": "paintless-dent-removal",
        "nav": "Dent removal",
        "title": "Paintless dent removal",
        "kicker": "PDR",
        "lede": "Dents pushed back out from behind the panel. Your factory paint stays on the car — no filler, no respray, no colour match to argue with.",
        "meta": "Paintless dent removal in Mittagong and across the Southern Highlands. Door dings, creases and hail damage repaired without touching your factory paint. Licence MVRL64232.",
        "img": "working_PDR.jpg",
        "img_alt": "Working a dent out of a front guard by hand",
        "points": [
            ("Door dings and car park dents", "The everyday ones. Most are out in an hour or two and there is nothing left to see."),
            ("Creases and sharp knocks", "Longer damage gets worked down in stages — slower, but still no filler and no paint."),
            ("Hail damage", "Whole-panel work, insurer or private. We assess every panel and tell you which ones PDR can carry."),
            ("Pre-sale and lease return", "Straightening the small stuff before a valuation or handback is the cheapest money you will spend on the car."),
        ],
        "why": [
            ("Factory paint stays factory", "Once a panel has been filled and resprayed it is on the car's history forever. PDR leaves the original finish untouched."),
            ("Days become hours", "No prep, no bake, no cure. Small jobs are same-day."),
            ("It costs less", "You are paying for the tech's hands and time, not paint, materials and a booth."),
        ],
    },
    {
        "slug": "hail-damage-repair",
        "nav": "Hail damage",
        "title": "Hail damage repair",
        "kicker": "Storm work",
        "lede": "The Highlands cop it. When a storm comes through we go panel by panel and get the car back to straight without a respray wherever the paint will allow it.",
        "meta": "Hail damage repair for the Southern Highlands. Panel-by-panel PDR assessment, insurer and private work, Mittagong workshop. On Point Mechanical & PDR.",
        "img": "BeforePDR.jpg",
        "img_alt": "Damage read under the workshop light lines before repair",
        "points": [
            ("Panel-by-panel assessment", "Roof, bonnet and boot usually take the worst of it. We count and map every dent before quoting."),
            ("Insurance or private", "We will write the assessment up for your insurer, or quote it straight to you if you would rather not claim."),
            ("Aluminium and high-strength panels", "Modern bonnets and tailgates move differently. They need heat, patience and the right tools."),
            ("Honest limits", "Where paint has split or a dent sits on a body line, we say so and price the conventional repair instead."),
        ],
        "why": [
            ("Your excess may be more than the job", "Small hail events often cost less to fix privately than to claim. We will tell you which side of that line you sit on."),
            ("No respray means no history", "A hail claim with a respray follows the car. PDR does not."),
            ("Storm season books out", "Get in early. The queue after a big cell is measured in weeks, not days."),
        ],
    },
    {
        "slug": "mechanical-repairs",
        "nav": "Repairs",
        "title": "Mechanical repairs",
        "kicker": "Workshop",
        "lede": "A full repair workshop behind the dent bench. Brakes, suspension, clutches, timing, cooling, electrical faults — diagnosed properly and quoted before we touch it.",
        "meta": "Mechanical repairs in Mittagong NSW — brakes, suspension, clutch, timing belts, cooling and auto electrical diagnostics. Licensed repairer MVRL64232, Southern Highlands.",
        "img": "inspection.jpg",
        "img_alt": "Four-wheel drive up on the hoist being inspected",
        "points": [
            ("Brakes and suspension", "Pads, rotors, lines, bushes, shocks and steering. The stuff that decides whether the car stops and sits where it should."),
            ("Clutches and timing", "Clutch kits, timing belts and chains, water pumps — the jobs where doing it once properly is the whole point."),
            ("Cooling and leaks", "Radiators, hoses, thermostats, head gaskets. Highlands winters find every weak seal."),
            ("Auto electrical and faults", "Scan tool on, fault traced, cause explained. We do not throw parts at a warning light."),
        ],
        "why": [
            ("You get told first", "Nothing gets done that you have not seen a price for. If we find something else, you get a call, not a surprise."),
            ("Licensed and accountable", "Repairer licence MVRL64232, on the wall, on the invoice."),
            ("One shop for the whole car", "Mechanical and panel damage under the one roof means you are not shuttling between two bookings."),
        ],
    },
    {
        "slug": "logbook-servicing",
        "nav": "Servicing",
        "title": "Logbook servicing",
        "kicker": "Scheduled",
        "lede": "Your book stamped, your warranty intact, your car back the same day. Manufacturer schedule, manufacturer-spec parts and fluids, independent workshop price.",
        "meta": "Logbook servicing in Mittagong NSW that keeps your new car warranty intact. Manufacturer schedule and spec parts, same-day turnaround. On Point Mechanical & PDR.",
        "img": "filters.jpg",
        "img_alt": "Filters and service kit laid out before a logbook service",
        "points": [
            ("New car warranty stays intact", "Australian law lets any licensed workshop do your logbook service. Doing it here does not void anything."),
            ("Manufacturer schedule, to the letter", "Every item on the interval, ticked, stamped and dated."),
            ("Correct oils and filters", "Right viscosity, right spec, right filter. Not whatever is cheapest on the shelf."),
            ("A written health report", "You get told what is fine, what is wearing and what needs doing next visit — with a rough cost so you can plan."),
        ],
        "why": [
            ("Same-day turnaround", "Drop it in the morning, drive it home that afternoon."),
            ("No upsell theatre", "If it does not need doing, we do not do it."),
            ("Records kept here too", "Lost the book? We can still show the service history."),
        ],
    },
    {
        "slug": "performance-and-tuning",
        "nav": "Performance",
        "title": "Performance & LS builds",
        "kicker": "Build shop",
        "lede": "Intakes and exhaust through to cam packages, full rebuilds and dyno tuning. Built to a plan and a budget you agreed to before the spanners came out.",
        "meta": "Performance work and LS engine builds in the Southern Highlands — cold air intakes, exhaust, cam packages, full rebuilds and dyno tuning. On Point Mechanical & PDR, Mittagong NSW.",
        "img": "harrop_necxt_to_ute_prior_to_install.jpg",
        "img_alt": "Supercharger kit laid out in front of the ute before install",
        "points": [
            ("Bolt-ons done right", "Cold air intakes and exhaust — matched to the tune, not just bolted on and hoped for."),
            ("Cam packages", "Cam, springs, pushrods and the supporting parts, specced for how you actually drive it."),
            ("Full engine rebuilds", "Stripped, measured, machined and assembled with a build sheet you keep."),
            ("Dyno tuning", "Tuned on the rollers so the numbers are real and the fuelling is safe."),
        ],
        "why": [
            ("A plan before a price", "We talk about the goal and the budget first, then spec the parts to it."),
            ("Street cars stay street cars", "Reliable and registrable unless you tell us otherwise."),
            ("The whole build in one shop", "Engine, driveline and the panel work if it needs it."),
        ],
    },
]

# ---------------------------------------------------------------- PDR triage
# Feeds the "Can it be pushed out?" tool on the PDR page.
TRIAGE = {
    "questions": [
        {
            "id": "paint",
            "q": "Is the paint broken?",
            "help": "Look closely at the lowest point of the dent. Cracked, chipped or scratched through to primer.",
            "options": [
                ("intact", "Paint is intact", 0),
                ("scratched", "Surface scratch only", 1),
                ("cracked", "Cracked or chipped", 3),
            ],
        },
        {
            "id": "size",
            "q": "How big is it?",
            "help": "Compare it to something in your pocket.",
            "options": [
                ("coin", "Coin or smaller", 0),
                ("palm", "Around a palm", 1),
                ("large", "Bigger than a dinner plate", 2),
            ],
        },
        {
            "id": "where",
            "q": "Where on the panel?",
            "help": "Edges, body lines and double-skinned areas are harder to reach from behind.",
            "options": [
                ("flat", "Open, flat area", 0),
                ("line", "On or near a body line", 2),
                ("edge", "Right on a panel edge", 3),
            ],
        },
    ],
    "verdicts": [
        (0, 1, "Textbook PDR", "This is the bread and butter. Expect it out in an hour or two with nothing left to see."),
        (2, 3, "PDR, with time", "Very likely paintless, worked down over a few stages. Bring it in and we will put a board on it."),
        (4, 5, "Needs a look", "It could still go paintless, but body lines and larger damage are a hands-on call. Photos or a five-minute visit will settle it."),
        (6, 99, "Likely conventional repair", "Once paint is broken or the dent is on an edge, filler and paint is usually the honest answer. We will quote that instead."),
    ],
}

# ---------------------------------------------------------------- towns
# Real, differentiated local copy — not a doorway-page mill.
TOWNS = [
    {"slug": "mittagong", "name": "Mittagong", "postcode": "2575", "mins": "0",
     "blurb": "We are on Main Street, so Mittagong is home. Drop the car in on your way past and walk to the shops while we work.",
     "note": "Old Hume Highway traffic, roundabout kerbs and tight angle parking make Mittagong a door-ding town. Most of them come straight back out."},
    {"slug": "bowral", "name": "Bowral", "postcode": "2576", "mins": "8",
     "blurb": "Eight minutes up the road. A lot of our dent work comes out of the Bong Bong Street car parks and the Tulip Time crowds.",
     "note": "Bowral is heavy on European and prestige cars, which is exactly where keeping factory paint matters most at resale."},
    {"slug": "moss-vale", "name": "Moss Vale", "postcode": "2577", "mins": "15",
     "blurb": "Our old home. We moved the workshop to Mittagong, but the Moss Vale regulars followed us up the road.",
     "note": "Plenty of utes and work vehicles down here — tray knocks, tailgate dents and gravel-road suspension are the usual jobs."},
    {"slug": "berrima", "name": "Berrima", "postcode": "2577", "mins": "15",
     "blurb": "Fifteen minutes via the Old Hume. Weekend visitor traffic through the village keeps the car park dents coming.",
     "note": "Narrow historic streets and angled kerbside parking are hard on wheel arches, sills and door edges."},
    {"slug": "burradoo", "name": "Burradoo", "postcode": "2576", "mins": "10",
     "blurb": "Ten minutes. Quiet streets, big driveways and a lot of cars that are worth keeping original.",
     "note": "Tree-lined streets mean falling branches. Small roof and bonnet dents with the paint intact are ideal PDR work."},
    {"slug": "bundanoon", "name": "Bundanoon", "postcode": "2578", "mins": "25",
     "blurb": "Twenty-five minutes down the Highlands Way. Worth the run for a job that keeps your paint on the car.",
     "note": "Long commutes to Sydney and the coast put real kilometres on Bundanoon cars — servicing and brakes come up fast."},
    {"slug": "robertson", "name": "Robertson", "postcode": "2577", "mins": "30",
     "blurb": "Half an hour east over the range. Book it in and make a day of the run down Macquarie Pass.",
     "note": "Wet, cold and hard on cooling systems and brakes. Descending the Pass regularly is a genuine brake-wear pattern."},
    {"slug": "colo-vale", "name": "Colo Vale", "postcode": "2575", "mins": "10",
     "blurb": "Ten minutes north. Same postcode as us, same short trip in.",
     "note": "Wilson Drive gravel edges and roadside parking account for a lot of the stone chips and lower-panel knocks we see."},
    {"slug": "braemar", "name": "Braemar", "postcode": "2575", "mins": "5",
     "blurb": "Five minutes down the road. Easily the shortest drop-off in the Highlands.",
     "note": "Industrial estate traffic and reversing in tight yards — rear quarter and tailgate dents are the common one."},
    {"slug": "hill-top", "name": "Hill Top", "postcode": "2575", "mins": "15",
     "blurb": "Fifteen minutes up Wilson Drive. Plenty of Hill Top cars in the workshop each week.",
     "note": "Cold starts and long unsealed driveways. Batteries, suspension bushes and CV boots are the recurring theme."},
]

# ---------------------------------------------------------------- gallery
# Drop files into gen/img/ with these names and they appear automatically.
GALLERY = [
    ("working_PDR.jpg", "Working a dent out of a front guard", "Dent work"),
    ("afterPDR.jpg", "Light lines running clean across the repaired panel", "Dent work"),
    ("HC_ute_on_hoist.jpg", "Commodore ute up on the hoist with the bonnet open", "Workshop"),
    ("LC300_on_hoist.jpg", "LandCruiser raised for an underbody inspection", "Workshop"),
    ("inspections.jpg", "Checking suspension and driveline from underneath", "Workshop"),
    ("inspections__2_.jpg", "Torch on the underbody during an inspection", "Workshop"),
    ("tools.jpg", "The tool drawer open mid-job", "Workshop"),
    ("servicing.jpg", "Draining oil during a service", "Servicing"),
    ("servicing__2_.jpg", "Underbody access on a lifted four-wheel drive", "Servicing"),
    ("putting_in_oil.jpg", "Fresh oil going into a HiLux", "Servicing"),
    ("LS_before_harrop_kit.jpg", "LS engine bay before the supercharger goes on", "Performance"),
    ("harrop_necxt_to_ute_prior_to_install.jpg", "Supercharger kit unboxed and ready to fit", "Performance"),
    ("branding_logos_on_ute.jpg", "The shop ute", "Shop"),
    ("office.jpg", "The front counter and showroom floor", "Shop"),
]

# BEFORE / AFTER PAIR — shown side by side on the dent removal page.
# The drag slider below stays off until a locked-off tripod pair exists:
# these two were shot handheld from slightly different positions, so a slider
# would swim. Side by side, they read perfectly.
BEFORE_AFTER = {
    "before": "BeforePDR.jpg",
    "after": "afterPDR.jpg",
    "caption": "Same panel, same light. The kink in the reflection is the dent — "
               "once the metal is back where it started, the lines run straight again.",
}

# Drag comparator. Needs two frames shot from an IDENTICAL camera position.
# Fill both filenames and the slider appears on the dent removal page.
COMPARE = {"before": "", "after": "", "caption": ""}

# ---------------------------------------------------------------- reviews
# DELIBERATELY EMPTY. No invented testimonials.
# Paste real ones as ("quote", "name", "suburb") and the section switches on.
REVIEWS = []

# ---------------------------------------------------------------- about
ABOUT = {
    "img": "Blake_in_office_.jpg",
    "img_alt": "Blake at the front desk in the Mittagong workshop",
    "body": [
        "On Point started as a dent bench and a set of rods. Paintless dent removal is a craft trade — you read a panel by the way light bends across it, then push the metal back to where the factory left it, a fraction of a millimetre at a time. Get it right and there is nothing to see. No filler, no respray, no note on the car's history.",
        "That work brought people in, and then they asked whether we could do the service while it was here. So the workshop grew around it. Today the same shop does logbook servicing, brakes, suspension, clutches and diagnostics, and on the other side of the floor, cam packages, full engine rebuilds and dyno tuning.",
        "We are at 82 Main Street, Mittagong, licensed repairer MVRL64232, and we look after cars from Braemar to Bundanoon. Whatever comes in, the rule is the same: you get told what it needs, what it costs and why, before anyone picks up a tool.",
    ],
    "stats": [
        ("MVRL64232", "Licensed NSW repairer"),
        ("Mittagong", "Main Street workshop"),
        ("PDR + full workshop", "One shop, whole car"),
    ],
}

# ---------------------------------------------------------------- form
FORM_SUBJECTS = [
    "Paintless dent removal",
    "Hail damage",
    "Logbook service",
    "Mechanical repair",
    "Performance / engine build",
    "Something else",
]


# ---------------------------------------------------------------- FAQ
# Answers people actually search before booking PDR. Feeds /faq.html and
# its FAQPage schema. Keep answers factual — no promises about insurers.
FAQ = [
    ("Will paintless dent removal damage my paint?",
     "No. That is the whole point of it. The panel is worked from behind with rods, so nothing touches the outside of the paint. If the paint is already cracked or chipped at the dent, PDR will not fix that — we will tell you up front and quote a conventional repair instead."),
    ("How long does a dent take?",
     "A single door ding on an open, flat panel is usually an hour or two, and you can wait for it. Creases, body lines and multi-panel hail work take longer because the metal has to be moved in stages. We will give you a time when we look at it, not before."),
    ("How much does it cost?",
     "It depends on size, depth, location on the panel and how hard the back of the panel is to reach — which is why nobody honest quotes a dent sight unseen. Send a photo through and we can usually give you a range before you drive anywhere."),
    ("Can I claim it on insurance?",
     "That depends on your policy and your excess. For small hail events the excess is often more than the repair, so paying privately works out cheaper. We will write the assessment up either way, and you can decide once you have the number in front of you."),
    ("Does servicing here void my new car warranty?",
     "No. Under Australian Consumer Law your manufacturer warranty stays intact as long as the service is done to the manufacturer's schedule using parts and fluids that meet their specification, by a licensed repairer. That is exactly how we do a logbook service, and we stamp the book."),
    ("What dents cannot be fixed paintlessly?",
     "Broadly: paint that is already broken, dents right on a panel edge, damage over a sharp body line, and panels where there is no way to get a tool behind the metal. Aluminium and high-strength panels can still go paintless but they need heat and more time."),
    ("Do you do panel and paint as well?",
     "Where a repair genuinely needs filler and paint we will say so and quote it. We would rather tell you that than push a paintless repair that will not come out right."),
    ("Do you do pink slips?",
     "Not at this stage. A registration inspection needs a separate authorisation to the repairer licence. Call us and we will point you at someone local who holds one."),
    ("Where are you and do I need to book?",
     "82 Main Street, Mittagong. Booking is better, especially after a storm — hail work fills the diary quickly. For a single small dent it is worth ringing on the day, we can often fit it in."),
]


# ---------------------------------------------------------------- image handling
# Photos are cropped to fill each slot. FOCUS moves the crop window when the
# middle of the frame is not the subject — mostly the portrait shots, which
# lose two thirds of their height going into a landscape slot.
# Values are 0-1 (x, y) of the source frame.
FOCUS = {
    "working_PDR.jpg": (0.55, 0.52),
    "HC_ute_on_hoist.jpg": (0.50, 0.60),
    "LC300_on_hoist.jpg": (0.45, 0.46),
    "inspections.jpg": (0.50, 0.48),
    "inspections__2_.jpg": (0.42, 0.52),
    "putting_in_oil.jpg": (0.50, 0.50),
    "office.jpg": (0.45, 0.46),
    "BeforePDR.jpg": (0.55, 0.55),
    "afterPDR.jpg": (0.58, 0.58),
    "branding_logos_on_ute.jpg": (0.45, 0.55),
}

# Number plates on CUSTOMER vehicles, blurred on output. Boxes are
# (x0, y0, x1, y1) as fractions of the source frame.
# The orange Commodore ute is the shop's own signed vehicle, so it is left alone.
REDACT = {
    "LC300_on_hoist.jpg": [(0.226, 0.338, 0.320, 0.370)],
}

# Longest edge and JPEG quality for generated derivatives.
IMG_MAX_W = 1400   # slots render at ~620px CSS; 1400 covers retina with headroom
IMG_QUALITY = 80
