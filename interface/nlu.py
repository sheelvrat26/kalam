"""
Kalam Hinglish NLU Pipeline — 3-stage extraction.

Stage 1: normalize() — alias dictionary for spelling normalization
Stage 2: extract_structured() — regex for numeric + categorical slots
Stage 3: extract_freeform() — Gemini/Ollama for ambiguous/complex slots

Design: regex layer fails loud (escalates to LLM) rather than guessing.
"""

import re
import json
import os

# ---------------------------------------------------------------------------
# Stage 1 — Alias Dictionary (spelling normalization)
# ---------------------------------------------------------------------------

ALIASES = {
    # Age / umar
    "umar": "age", "umr": "age", "umer": "age",
    "saal": "years", "sal": "years", "yrs": "years",
    # Farmer / kisan
    "kisan": "farmer", "kisaan": "farmer", "kysan": "farmer",
    "kheti": "farming", "khetee": "farming", "krishi": "farming",
    # Aadhaar
    "aadhaar": "aadhaar", "aadhar": "aadhaar", "adhar": "aadhaar",
    "adhaar": "aadhaar", "aadhaar": "aadhaar",
    # Age / aayu
    "aayu": "age", "umra": "age",
    "varsh": "years",
    # Widow
    "vidhwa": "widow", "vidhava": "widow", "vidhva": "widow", "bewa": "widow",
    # Location
    "gaon": "village", "gaav": "village", "ganv": "village",
    "dihaat": "village", "dehaat": "village", "pind": "village",
    "sheher": "city", "shahar": "city", "sehar": "city", "shehr": "city",
    # Gender
    "aurat": "woman", "mahila": "woman", "stree": "woman",
    "aadmi": "man", "purush": "man", "mard": "man",
    # Income
    "kamaai": "income", "kamai": "income", "amdani": "income",
    "kamaayi": "income", "aay": "income",
    "tankhwah": "salary", "tankha": "salary", "talab": "salary", "vetan": "salary",
    "rupaye": "rupees", "rupee": "rupees", "rs": "rupees",
    "paisa": "rupees", "paise": "rupees", "paaise": "rupees",
    "lakh": "lakh", "lac": "lakh", "laakh": "lakh",
    "hazaar": "thousand", "hazar": "thousand", "hajaar": "thousand",
    "mahine": "month", "mahina": "month", "maheene": "month",
    "rozana": "daily", "roz": "daily",
    # Land
    "zameen": "land", "zamiin": "land", "jamin": "land", "zamin": "land", "bhumi": "land",
    "bigha": "bigha", "beegha": "bigha", "bighaa": "bigha",
    "hectare": "hectare", "hektar": "hectare",
    "kanal": "kanal", "kanaal": "kanal",
    "khet": "field", "khait": "field",
    # BPL / ration
    "garibi": "poverty", "garib": "poor", "gareeb": "poor",
    "rashan": "ration", "raashan": "ration",
    # Caste
    "anusuchit": "scheduled", "anusoochit": "scheduled",
    "pichhda": "backward", "pichhada": "backward", "pichda": "backward",
    # Disability
    "viklang": "disabled", "viklangta": "disability",
    "divyang": "disabled", "divyaang": "disabled",
    "apahij": "disabled",
    # Documents
    "bank": "bank", "baink": "bank",
    "khata": "account", "khaata": "account",
    # Family
    "beti": "daughter", "betee": "daughter", "bitiya": "daughter", "gudiya": "daughter",
    "beta": "son", "betaa": "son", "chhora": "son",
    "bacche": "children", "bachche": "children", "bacchhe": "children",
    "bache": "children", "aulaad": "children",
    "pati": "husband", "patee": "husband", "miya": "husband",
    "patni": "wife", "patnee": "wife", "biwi": "wife",
    "gharwali": "wife", "begum": "wife",
    "maa": "mother", "mata": "mother", "amma": "mother", "ammi": "mother",
    "parivaar": "family", "parivar": "family",
    # Occupation
    "dukan": "shop", "dukaan": "shop",
    "thela": "cart", "thelaa": "cart", "rehdi": "cart", "patri": "cart", "khomcha": "cart",
    "mazdoor": "laborer", "majdoor": "laborer", "mazdur": "laborer",
    "karigar": "artisan", "kaarigar": "artisan",
    "rozgaar": "employment", "naukri": "job", "kaam": "work",
    "lohar": "blacksmith", "lohaar": "blacksmith",
    "kumhar": "potter", "kumhaar": "potter",
    "darzi": "tailor", "darzee": "tailor",
    "nai": "barber", "naai": "barber",
    "dhobi": "washerman", "dhobee": "washerman",
    "sunar": "goldsmith", "sunaar": "goldsmith",
    "badhai": "carpenter", "barhai": "carpenter", "barhaaee": "carpenter",
    "chamar": "cobbler",
    "mali": "gardener", "maalee": "gardener",
    "machhuara": "fisherman", "machhuwara": "fisherman",
    "halwai": "confectioner", "halwaai": "confectioner",
    "mochi": "cobbler", "mochee": "cobbler",
    # Pregnancy
    "garbhvati": "pregnant", "garbhwati": "pregnant",
    "pet": "stomach",  # context-dependent: "pet se" = pregnant
    # Government / scheme
    "sarkari": "government", "sarkaari": "government",
    "yojana": "scheme", "yojna": "scheme", "yojnaa": "scheme",
    "aawedan": "application", "praman": "certificate",
    "penshan": "pension",
    # House
    "makaan": "house", "makan": "house", "ghar": "house",
    # Boolean markers
    "haan": "yes", "ha": "yes", "ji": "yes",
    "nahi": "no", "nhi": "no", "nahin": "no",
    "bilkul": "yes", "zaroor": "yes",
}


def normalize(text):
    """Stage 1: Normalize Hinglish spelling variants to canonical forms."""
    tokens = text.lower().strip().split()
    return " ".join(ALIASES.get(t, t) for t in tokens)


# ---------------------------------------------------------------------------
# Stage 2 — Structured Extraction (regex + dictionary)
# ---------------------------------------------------------------------------

# State dictionary (name -> canonical)
STATES = {}
_state_raw = {
    "andhra pradesh": "andhra_pradesh", "ap": "andhra_pradesh",
    "arunachal pradesh": "arunachal_pradesh", "arunachal": "arunachal_pradesh",
    "assam": "assam",
    "bihar": "bihar",
    "chhattisgarh": "chhattisgarh", "chattisgarh": "chhattisgarh",
    "goa": "goa",
    "gujarat": "gujarat",
    "haryana": "haryana",
    "himachal pradesh": "himachal_pradesh", "himachal": "himachal_pradesh", "hp": "himachal_pradesh",
    "jharkhand": "jharkhand",
    "karnataka": "karnataka",
    "kerala": "kerala",
    "madhya pradesh": "madhya_pradesh", "mp": "madhya_pradesh",
    "maharashtra": "maharashtra",
    "manipur": "manipur",
    "meghalaya": "meghalaya",
    "mizoram": "mizoram",
    "nagaland": "nagaland",
    "odisha": "odisha", "orissa": "odisha",
    "punjab": "punjab",
    "rajasthan": "rajasthan",
    "sikkim": "sikkim",
    "tamil nadu": "tamil_nadu", "tn": "tamil_nadu",
    "telangana": "telangana",
    "tripura": "tripura",
    "uttar pradesh": "uttar_pradesh", "up": "uttar_pradesh",
    "uttarakhand": "uttarakhand", "uk": "uttarakhand",
    "west bengal": "west_bengal", "wb": "west_bengal",
    "delhi": "delhi", "new delhi": "delhi",
    "jammu and kashmir": "jammu_kashmir", "j&k": "jammu_kashmir", "jk": "jammu_kashmir",
    "ladakh": "ladakh",
    "chandigarh": "chandigarh",
    "puducherry": "puducherry", "pondicherry": "puducherry",
    "lakshadweep": "lakshadweep",
    "dadra and nagar haveli": "dadra_nagar_haveli",
    "andaman and nicobar": "andaman_nicobar",
}
# Build lookup: match longest first
for k, v in _state_raw.items():
    STATES[k] = v

# City -> state mapping for common cities
CITY_TO_STATE = {
    "mumbai": "maharashtra", "pune": "maharashtra", "nagpur": "maharashtra",
    "lucknow": "uttar_pradesh", "noida": "uttar_pradesh", "agra": "uttar_pradesh",
    "varanasi": "uttar_pradesh", "kanpur": "uttar_pradesh", "prayagraj": "uttar_pradesh",
    "jaipur": "rajasthan", "udaipur": "rajasthan", "jodhpur": "rajasthan",
    "patna": "bihar", "gaya": "bihar",
    "kolkata": "west_bengal",
    "chennai": "tamil_nadu", "madras": "tamil_nadu",
    "bangalore": "karnataka", "bengaluru": "karnataka",
    "hyderabad": "telangana",
    "bhopal": "madhya_pradesh", "indore": "madhya_pradesh",
    "raipur": "chhattisgarh",
    "ranchi": "jharkhand",
    "bhubaneswar": "odisha",
    "guwahati": "assam",
    "chandigarh": "chandigarh",
    "dehradun": "uttarakhand",
    "shimla": "himachal_pradesh",
    "srinagar": "jammu_kashmir",
    "gurugram": "haryana", "gurgaon": "haryana", "faridabad": "haryana",
    "amritsar": "punjab", "ludhiana": "punjab",
    "ahmedabad": "gujarat", "surat": "gujarat",
    "thiruvananthapuram": "kerala", "kochi": "kerala",
}

# Gender patterns
GENDER_MAP = {
    "male": "male", "man": "male", "purush": "male", "mard": "male",
    "ladka": "male", "ladke": "male",
    "female": "female", "woman": "female", "mahila": "female",
    "stree": "female", "ladki": "female", "ladkee": "female",
    "aurat": "female",
    "other": "other", "transgender": "other", "kinnar": "other",
}

# Caste category patterns
CASTE_MAP = {
    "sc": "sc", "scheduled caste": "sc", "scheduled": None,  # ambiguous alone
    "st": "st", "scheduled tribe": "st",
    "obc": "obc", "backward": None,  # need context
    "obc non-creamy": "obc", "obc non creamy": "obc",
    "obc creamy": "obc_creamy", "obc creamy layer": "obc_creamy",
    "general": "general", "gen": "general",
    "ews": "ews", "economically weaker": "ews",
    "unreserved": "general",
}

# Marital status
MARITAL_MAP = {
    "single": "single", "unmarried": "single", "kunwara": "single",
    "kunwari": "single", "bachelor": "single",
    "married": "married", "shaadi": "married", "vivahit": "married",
    "shaadee": "married", "byaah": "married", "nikaah": "married",
    "widow": "widow", "widowed": "widow", "vidhwa": "widow", "bewa": "widow",
    "divorced": "divorced", "talaq": "divorced",
    "separated": "separated",
}

# Ration card
RATION_MAP = {
    "aay": "AAY", "antyodaya": "AAY", "antyoday": "AAY",
    "phh": "PHH", "priority": "PHH", "priority household": "PHH",
    "bpl": "PHH",  # BPL ration card is usually PHH category
    "apl": "APL", "above poverty": "APL",
}

# Vishwakarma trades
VISHWAKARMA_TRADES = {
    "carpenter": "carpenter", "barhai": "carpenter", "badhai": "carpenter",
    "blacksmith": "blacksmith", "lohar": "blacksmith", "lohaar": "blacksmith",
    "goldsmith": "goldsmith", "sunar": "goldsmith", "sunaar": "goldsmith",
    "potter": "potter", "kumhar": "potter", "kumhaar": "potter",
    "sculptor": "sculptor", "moortikar": "sculptor",
    "cobbler": "cobbler", "mochi": "cobbler", "chamar": "cobbler",
    "mason": "mason", "rajmistri": "mason", "mistri": "mason",
    "basket_weaver": "basket_weaver", "tokri": "basket_weaver",
    "doll_maker": "doll_maker", "gudiya": "doll_maker",
    "barber": "barber", "nai": "barber", "naai": "barber",
    "garland_maker": "garland_maker", "maalaakar": "garland_maker",
    "washerman": "washerman", "dhobi": "washerman", "dhobee": "washerman",
    "tailor": "tailor", "darzi": "tailor", "darzee": "tailor",
    "fishing_net_maker": "fishing_net_maker",
    "hammer_toolkit_maker": "hammer_toolkit_maker",
    "locksmith": "locksmith", "taalasaaz": "locksmith",
    "boat_maker": "boat_maker",
    "armourer": "armourer",
}

# Occupation patterns (broader than Vishwakarma)
OCCUPATION_MAP = {
    "farmer": "farmer", "kisan": "farmer", "kisaan": "farmer",
    "farming": "farmer", "kheti": "farmer",
    "laborer": "laborer", "mazdoor": "laborer", "majdoor": "laborer",
    "mazdur": "laborer",
    "street vendor": "street_vendor", "vendor": "street_vendor",
    "hawker": "street_vendor", "pheriwala": "street_vendor",
    "cart": "street_vendor",  # "thela lagata hoon" -> after normalize
    "shopkeeper": "shopkeeper", "dukandar": "shopkeeper", "dukaandar": "shopkeeper",
    "driver": "driver", "chalak": "driver", "auto": "driver",
    "teacher": "teacher", "shikshak": "teacher",
    "student": "student", "vidyarthi": "student",
    "housewife": "housewife", "grihini": "housewife",
    "retired": "retired", "sevanivrtt": "retired",
    "unemployed": "unemployed", "berozgar": "unemployed",
    "fisherman": "fisherman", "machhuwara": "fisherman",
    "artisan": "artisan", "karigar": "artisan",
    "confectioner": "confectioner", "halwai": "confectioner",
    "gardener": "gardener", "mali": "gardener",
}
# Merge Vishwakarma trades into occupation map
OCCUPATION_MAP.update(VISHWAKARMA_TRADES)


def _extract_age(text):
    """Extract age from text. Returns int or None."""
    # "meri age 45 years hai" / "45 years" / "age 32"
    # Negative lookahead: exclude numbers followed by % (disability percentages)
    patterns = [
        r'(?:age|umar|umr)\s*(?:hai\s*)?(\d{1,3})(?![\d%])\s*(?:years|saal|sal)?',
        r'(\d{1,3})(?![\d%])\s+(?:years|saal|sal)\s*(?:ka\s*(?:hoon|hun|hu)|ki\s*(?:hoon|hun|hu)|hai|old)?',
        r'(?:i\s*am|i\'m|main)\s+(\d{1,3})(?![\d%])\s+(?:years|saal|sal)',
        r'(\d{1,3})(?![\d%])\s*(?:years?\s*old)',
        # Bare number at start of comma-separated input (e.g., "45, mahila, sheher")
        r'^(\d{1,3})(?![\d%])\s*,',
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = int(m.group(1))
            if 1 <= val <= 130:
                return val
    return None


def _extract_income(text):
    """Extract annual income. Returns int or None."""
    # Multipliers
    mult_map = {"lakh": 100000, "lac": 100000, "thousand": 1000,
                "hazaar": 1000, "hazar": 1000, "hajaar": 1000,
                "k": 1000, "cr": 10000000, "crore": 10000000}

    # Hindi number words: "dedh lakh" = 1.5L, "dhaai lakh" = 2.5L, "saadhe teen" = 3.5
    hindi_num_map = {
        "dedh": 1.5, "dhai": 2.5, "dhaai": 2.5, "dhaayi": 2.5,
        "saadhe": None,  # prefix: "saadhe teen" = 3.5 — handled below
        "paune": None,  # prefix: "paune do" = 1.75 — handled below
        "ek": 1, "do": 2, "teen": 3, "chaar": 4, "paanch": 5,
        "chhe": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10,
        "gyarah": 11, "barah": 12, "pandrah": 15, "bees": 20,
        "pachees": 25, "tees": 30, "pachaas": 50, "sau": 100,
    }
    # Check for Hindi number word patterns first: "dedh lakh", "dhaai hazaar", "das hazaar"
    hindi_num_pat = r'(dedh|dhai|dhaai|dhaayi|saadhe\s+\w+|paune\s+\w+|ek|do|teen|chaar|paanch|chhe|saat|aath|nau|das|gyarah|barah|pandrah|bees|pachees|tees|pachaas|sau)\s+(lakh|lac|thousand|hazaar|hazar|hajaar|k|cr|crore)'
    m = re.search(hindi_num_pat, text.lower())
    if m:
        num_word = m.group(1).strip()
        unit_word = m.group(2).lower()
        multiplier = mult_map.get(unit_word, 1)
        if num_word in hindi_num_map and hindi_num_map[num_word] is not None:
            amount = hindi_num_map[num_word] * multiplier
        elif num_word.startswith("saadhe"):
            base_word = num_word.split()[-1] if " " in num_word else ""
            base_val = hindi_num_map.get(base_word, None)
            if base_val:
                amount = (base_val + 0.5) * multiplier
            else:
                amount = None
        elif num_word.startswith("paune"):
            base_word = num_word.split()[-1] if " " in num_word else ""
            base_val = hindi_num_map.get(base_word, None)
            if base_val:
                amount = (base_val - 0.25) * multiplier
            else:
                amount = None
        else:
            amount = None
        if amount is not None:
            is_daily = bool(re.search(r'(?:rozana|daily|roz|din\s*ka|per\s*day)', text))
            is_monthly = bool(re.search(r'(?:month|mahina|maheene|monthly|per\s*month)', text))
            is_annual = bool(re.search(r'(?:year|saal|annual|yearly|per\s*(?:year|annum))', text))
            if is_daily:
                amount *= 360
            elif is_monthly:
                amount *= 12
            return int(amount)

    # "2.5 lakh per year" / "15000 rupees month" / "20000 mahina"
    # NOTE: "saal" alone is excluded from first pattern — it conflicts with age ("45 saal").
    # "saal" is only valid after "per" (i.e. "per saal") or with "ki kamai" context.
    patterns = [
        # Range: "15-17 lakh" — take midpoint
        r'(\d[\d,]*\.?\d*)\s*[-–to]+\s*(\d[\d,]*\.?\d*)\s*(lakh|lac|thousand|hazaar|hazar|k|cr|crore)',
        r'(\d[\d,]*\.?\d*)\s*(lakh|lac|thousand|hazaar|hazar|k|cr|crore)?\s*(?:rupees|rs|per\s*(?:month|year|annum|mahina|saal)|monthly|yearly|mahina|annual)',
        r'(?:income|kamai|amdani|salary|tankhwah)\s*(?:hai\s*)?(?:about\s*|around\s*|approx\s*)?(\d[\d,]*\.?\d*)\s*(lakh|lac|thousand|hazaar|hazar|k|cr|crore)?',
        r'(\d[\d,]*\.?\d*)\s*(lakh|lac|thousand|hazaar|hazar|k|cr|crore)\s*(?:kamate|kamata|kamati|milta|milte|ki\s*kamai|saal\s*ki\s*kamai)',
        r'(\d[\d,]*\.?\d*)\s*(lakh|lac|thousand|hazaar|hazar|k|cr|crore)\s+(?:per\s*)?saal',
        # Daily wage: "rozana 300", "daily 400", "roz 350 milte hain"
        r'(?:rozana|daily|roz|din\s*ka)\s*(\d[\d,]*\.?\d*)\s*(lakh|lac|thousand|hazaar|hazar|k|cr|crore)?',
    ]

    for pat in patterns:
        m = re.search(pat, text)
        if m:
            groups = m.groups()
            # Range pattern has 3 groups: (low, high, unit)
            if len(groups) == 3 and groups[1] and re.match(r'\d', groups[1]):
                try:
                    low = float(groups[0].replace(",", ""))
                    high = float(groups[1].replace(",", ""))
                except ValueError:
                    continue
                mult_key = groups[2].lower()
                multiplier = mult_map.get(mult_key, 1)
                amount = ((low + high) / 2) * multiplier
            else:
                num_str = m.group(1).replace(",", "")
                try:
                    num = float(num_str)
                except ValueError:
                    continue
                multiplier = 1
                if m.group(2):
                    mult_key = m.group(2).lower()
                    multiplier = mult_map.get(mult_key, 1)
                amount = num * multiplier

            # Detect daily vs monthly vs annual
            is_daily = bool(re.search(r'(?:rozana|daily|roz|din\s*ka|per\s*day)', text))
            is_monthly = bool(re.search(r'(?:month|mahina|maheene|monthly|per\s*month)', text))
            is_annual = bool(re.search(r'(?:year|saal|annual|yearly|per\s*(?:year|annum))', text))

            if is_daily and not is_monthly and not is_annual:
                amount *= 360  # approximate working days in a year
            elif is_monthly and not is_annual:
                amount *= 12
            # If neither specified and amount < 50000, likely monthly
            elif not is_daily and not is_monthly and not is_annual and amount < 50000:
                return None  # ambiguous — escalate to LLM

            return int(amount)
    return None


def _extract_land(text):
    """Extract land ownership in acres. Returns float or None."""
    conversions = {"acre": 1.0, "bigha": 0.625, "hectare": 2.47, "kanal": 0.125}

    patterns = [
        r'(\d+\.?\d*)\s*(acre|bigha|hectare|kanal|beegha)',
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = float(m.group(1))
            unit = m.group(2).lower()
            if unit == "beegha":
                unit = "bigha"
            factor = conversions.get(unit, 1.0)
            return round(val * factor, 2)
    return None


def _extract_child_age(text):
    """Extract child's age."""
    patterns = [
        r'(?:beti|daughter|beta|son|bacch[ea])\s*(?:ki\s*)?(?:age|umar)?\s*(\d{1,2})\s*(?:saal|years|sal)?',
        r'(\d{1,2})\s*(?:saal|years|sal)\s*(?:ki\s*)?(?:beti|daughter|beta|son|bacch[ea])',
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = int(m.group(1))
            if 0 <= val <= 25:
                return val
    return None


def _extract_disability_pct(text):
    """Extract disability percentage."""
    patterns = [
        r'(\d{1,3})\s*(?:%|percent|pratishat)\s*(?:disabled|disability|viklang|divyang|pwd)',
        r'(?:disabled|disability|viklang|divyang|pwd)\s+\w*\s*(\d{1,3})\s*(?:%|percent|pratishat)?',
        r'(?:disabled|disability|viklang|divyang|pwd)\s*(\d{1,3})\s*(?:%|percent|pratishat)?',
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = int(m.group(1))
            if 1 <= val <= 100:
                return val
    return None


def _dict_match(text, mapping):
    """Find longest matching key in text from a mapping. Returns mapped value or None."""
    # Sort by length descending so "obc non-creamy" matches before "obc"
    text_lower = text.lower()
    for key in sorted(mapping.keys(), key=len, reverse=True):
        if re.search(r'\b' + re.escape(key) + r'\b', text_lower):
            return mapping[key]
    return None


def _extract_state(text):
    """Extract state from text — check state names first, then city names."""
    text_lower = text.lower()
    # Try state names (longest first)
    for key in sorted(STATES.keys(), key=len, reverse=True):
        if re.search(r'\b' + re.escape(key) + r'\b', text_lower):
            return STATES[key]
    # Try city -> state
    for city, state in sorted(CITY_TO_STATE.items(), key=lambda x: len(x[0]), reverse=True):
        if re.search(r'\b' + re.escape(city) + r'\b', text_lower):
            return state
    return None


def _extract_urban_rural(text):
    """Extract urban/rural from text. Returns None on migrant ambiguity."""
    text_lower = text.lower()
    rural_markers = ["village", "gaon", "gaav", "ganv", "rural", "gramin", "dehaat", "dihaat", "panchayat", "pind"]
    urban_markers = ["city", "shahar", "sheher", "shehr", "urban", "nagar", "municipal", "town", "metro"]

    has_rural = any(re.search(r'\b' + re.escape(m) + r'\b', text_lower) for m in rural_markers)
    has_urban = any(re.search(r'\b' + re.escape(m) + r'\b', text_lower) for m in urban_markers)

    # Migrant ambiguity: both markers present, or "aaya hoon" / "aayi hoon" suggesting migration
    migration_markers = ["aaya hoon", "aayi hoon", "kaam ke liye", "migrate", "originally"]
    has_migration = any(m in text_lower for m in migration_markers)

    if has_rural and (has_urban or has_migration):
        return None  # flag for clarification
    if has_rural:
        return "rural"
    if has_urban:
        return "urban"
    return None


def _negated_in_clause(keyword_pattern, text):
    """Check if a keyword is negated within its clause (split by comma/period/aur/and)."""
    NEG = r'(nahi|nhi|no|nahin|without|bina|never|kabhi\s*nahi)'
    # Split into clauses on punctuation and conjunctions
    clauses = re.split(r'[,.]|\baur\b|\band\b|\bpar\b|\bbut\b|\blekin\b|\bmagar\b', text)
    for clause in clauses:
        if re.search(keyword_pattern, clause):
            return bool(re.search(NEG, clause))
    return False


def _extract_booleans(text):
    """Extract boolean flags from text. Uses clause-level negation detection."""
    text_lower = text.lower()
    bools = {}

    # Aadhaar
    if re.search(r'\b(aadhaar|aadhar|adhar)\b', text_lower):
        if _negated_in_clause(r'\b(aadhaar|aadhar|adhar)\b', text_lower):
            bools["has_aadhaar"] = False
        else:
            bools["has_aadhaar"] = True

    # Bank account
    if re.search(r'\b(bank|account|khata|khaata)\b', text_lower):
        if _negated_in_clause(r'\b(bank|account|khata|khaata)\b', text_lower):
            bools["has_bank_account"] = False
        else:
            bools["has_bank_account"] = True

    # Aadhaar linked to bank
    if re.search(r'(aadhaar|aadhar).*(link|seed).*(bank|account|khata)', text_lower) or \
       re.search(r'(bank|account).*(link|seed).*(aadhaar|aadhar)', text_lower):
        if _negated_in_clause(r'link|seed', text_lower):
            bools["aadhaar_linked_to_bank"] = False
        else:
            bools["aadhaar_linked_to_bank"] = True

    # Income tax
    if re.search(r'\b(tax|income\s*tax|itr)\b', text_lower):
        if _negated_in_clause(r'\b(tax|income\s*tax|itr)\b', text_lower):
            bools["income_tax_payer"] = False
        else:
            bools["income_tax_payer"] = True

    # BPL
    if re.search(r'\b(bpl|below poverty|garibi rekha)\b', text_lower):
        if _negated_in_clause(r'\b(bpl|below poverty|garibi rekha)\b', text_lower):
            bools["bpl_status"] = False
        else:
            bools["bpl_status"] = True

    # Pregnancy
    if re.search(r'\b(pregnant|garbhwati|garbhvati)\b', text_lower) or \
       re.search(r'pet\s*se\s*(hoon|hun|hu|hai)', text_lower):
        bools["pregnant_or_lactating"] = True

    # LPG
    if re.search(r'\b(lpg|gas\s*cylinder|gas\s*connection)\b', text_lower):
        if _negated_in_clause(r'\b(lpg|gas\s*cylinder|gas\s*connection)\b', text_lower):
            bools["existing_lpg_in_household"] = False
        else:
            bools["existing_lpg_in_household"] = True

    # Own house
    if re.search(r'\b(pakka|pucca|own\s*house|apna\s*ghar|ghar)\b', text_lower):
        if _negated_in_clause(r'\b(pakka|pucca|own\s*house|apna\s*ghar|ghar)\b', text_lower):
            bools["owns_house_anywhere"] = False

    # Government employee
    if re.search(r'\b(sarkari|government|govt)\s*(naukri|job|employee|servant)\b', text_lower):
        bools["regular_govt_employee"] = True

    # Vending credential
    if re.search(r'\b(vending\s*certificate|vendor\s*(?:id|card|certificate)|patri\s*(?:license|permit))\b', text_lower):
        bools["has_vending_credential"] = True

    # e-Shram
    if re.search(r'\b(eshram|e-shram|e\s*shram)\b', text_lower):
        bools["has_eshram_card"] = True

    # MGNREGA job card
    if re.search(r'\b(mgnrega|nrega|mnrega)\s*(card|job\s*card)?\b', text_lower):
        bools["has_mgnrega_job_card"] = True

    # Willing to do manual work
    if re.search(r'\b(manual|mazdoori|shram|mehnat)\b.*\b(karna|ready|taiyar|willing)\b', text_lower) or \
       re.search(r'\b(ready|taiyar|willing)\b.*\b(manual|mazdoori|kaam)\b', text_lower):
        bools["willing_to_do_unskilled_manual_work"] = True

    return bools


def extract_structured(text):
    """Stage 2: Regex + dictionary extraction. Returns dict of extracted fields."""
    fields = {}

    age = _extract_age(text)
    if age is not None:
        fields["age"] = age

    income = _extract_income(text)
    if income is not None:
        fields["annual_income"] = income

    land = _extract_land(text)
    if land is not None:
        fields["land_ownership_acres"] = land

    child_age = _extract_child_age(text)
    if child_age is not None:
        fields["child_age"] = child_age

    disability = _extract_disability_pct(text)
    if disability is not None:
        fields["disability_percentage"] = disability

    gender = _dict_match(text, GENDER_MAP)
    if gender:
        fields["gender"] = gender

    # Child gender — look for "beti/daughter" or "beta/son" in context
    text_lower = text.lower()
    if re.search(r'\b(beti|betee|daughter|ladki)\b', text_lower):
        fields["child_gender"] = "female"
    elif re.search(r'\b(beta|betaa|son|ladka)\b', text_lower) and "child" not in fields.get("gender", ""):
        # Only set child_gender if there's enough child context
        if re.search(r'\b(bacch|child|kid|saal\s*k[aie])\b', text_lower):
            fields["child_gender"] = "male"

    caste = _dict_match(text, CASTE_MAP)
    if caste:
        fields["caste_category"] = caste

    marital = _dict_match(text, MARITAL_MAP)
    if marital:
        fields["marital_status"] = marital

    state = _extract_state(text)
    if state:
        fields["state"] = state

    urban_rural = _extract_urban_rural(text)
    if urban_rural:
        fields["urban_rural"] = urban_rural

    occupation = _dict_match(text, OCCUPATION_MAP)
    if occupation:
        fields["occupation"] = occupation

    ration = _dict_match(text, RATION_MAP)
    if ration:
        fields["ration_card_type"] = ration

    bools = _extract_booleans(text)
    fields.update(bools)

    return fields


# ---------------------------------------------------------------------------
# Stage 3 — Freeform Extraction (LLM fallback for ambiguous slots)
# ---------------------------------------------------------------------------

FREEFORM_EXTRACTION_PROMPT = """You are a structured data extractor for Indian government welfare schemes.
Extract profile fields from the user's message. Return ONLY a JSON object, no explanation.

IMPORTANT RULES:
- If you are uncertain about a field, set it to null — NEVER guess.
- If the message is ONLY a greeting, question, or request (e.g., "hello", "namaste", "bhai koi scheme hai kya", "mujhe madad chahiye") with NO profile information, return {{}}. DO NOT set annual_income=0 just because they didn't mention income.
- Convert all income to ANNUAL rupees (monthly * 12, daily * 360).
- ONLY set annual_income=0 if user EXPLICITLY says they have no income: "nahi kamata", "kuch nahi kamati", "koi kamai nahi", "unemployed", "berozgar", "bachcho pe nirbhar". Never infer zero from silence.
- Daily wage patterns: "rozana 400 milte hain" / "daily 300" / "roz ka 500" → multiply by 360 for annual (e.g., 400×360 = 144000).
- Land units: 1 bigha = 0.625 acres, 1 hectare = 2.47 acres, 1 kanal = 0.125 acres.
- "pet se hoon" / "pati nahi rahe" = understand euphemisms correctly.
- "thela lagata hoon" / "patri lagata hoon" / "rehdi" / "khomcha" = street_vendor occupation.
- Migrant ambiguity: if user mentions being FROM a village but WORKING in a city ("gaon X hai kaam Y mein", "dehaat se aaya kaam ke liye sheher"), set urban_rural to null — do NOT guess. Let the conversational layer clarify.

ALLOWED VALUES:
- gender: "male", "female", "other"
- marital_status: "single", "married", "widow", "divorced", "separated"
- urban_rural: "urban", "rural", "peri-urban"
- caste_category: "general", "obc", "obc_creamy", "sc", "st", "ews"
- ration_card_type: "AAY", "PHH", "APL", null
- occupation: "farmer", "laborer", "street_vendor", "shopkeeper", "driver", "teacher",
  "student", "housewife", "retired", "unemployed", "fisherman", "artisan",
  or any of the 18 Vishwakarma trades (carpenter, blacksmith, goldsmith, potter,
  sculptor, cobbler, mason, basket_weaver, doll_maker, barber, garland_maker,
  washerman, tailor, fishing_net_maker, hammer_toolkit_maker, locksmith, boat_maker, armourer)

FIELDS TO EXTRACT (only include fields you can confidently extract):
{schema}

User message: "{user_input}"

Previously extracted fields (do NOT override these unless the user explicitly corrects them):
{existing_fields}

Output: JSON object only."""


# The fields the LLM should try to extract — used to build the schema dynamically
ALL_EXTRACTABLE_FIELDS = {
    "age": "int (1-130)",
    "gender": "male / female / other",
    "marital_status": "single / married / widow / divorced / separated",
    "state": "Indian state (snake_case)",
    "urban_rural": "urban / rural / peri-urban",
    "occupation": "see allowed values above",
    "annual_income": "int (annual, in rupees)",
    "income_tax_payer": "bool",
    "bpl_status": "bool",
    "ration_card_type": "AAY / PHH / APL / null",
    "secc_2011_eligible": "bool",
    "land_ownership_acres": "float",
    "owns_house_anywhere": "bool",
    "has_bank_account": "bool",
    "bank_account_active": "bool",
    "has_aadhaar": "bool",
    "aadhaar_linked_to_bank": "bool",
    "pregnant_or_lactating": "bool",
    "child_gender": "male / female",
    "child_age": "int (0-25)",
    "disability_percentage": "int (0-100)",
    "caste_category": "general / obc / obc_creamy / sc / st / ews",
    "regular_govt_employee": "bool",
    "in_formal_employment": "bool",
    "has_vending_credential": "bool",
    "existing_lpg_in_household": "bool",
    "willing_to_do_unskilled_manual_work": "bool",
    "has_eshram_card": "bool",
    "has_mgnrega_job_card": "bool",
    "family_ssy_accounts": "int (0-2)",
    "indian_citizen": "bool",
}


def build_extraction_prompt(user_input, existing_fields, missing_fields=None):
    """Build the LLM extraction prompt for specific missing fields."""
    if missing_fields:
        schema = {k: v for k, v in ALL_EXTRACTABLE_FIELDS.items() if k in missing_fields}
    else:
        schema = ALL_EXTRACTABLE_FIELDS

    schema_str = json.dumps(schema, indent=2)
    existing_str = json.dumps(existing_fields, indent=2, default=str)

    return FREEFORM_EXTRACTION_PROMPT.format(
        schema=schema_str,
        user_input=user_input,
        existing_fields=existing_str,
    )


def parse_llm_extraction(response_text):
    """Parse JSON from LLM extraction response."""
    # Try to find JSON in the response
    # First try: raw JSON
    try:
        return json.loads(response_text.strip())
    except json.JSONDecodeError:
        pass

    # Second try: JSON in code block
    match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Third try: find first { ... } in text
    match = re.search(r'\{[^{}]*\}', response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return {}


def validate_extracted_fields(fields):
    """Validate extracted fields against allowed values. Drop invalid ones."""
    validated = {}

    for key, val in fields.items():
        if val is None:
            continue
        if key not in ALL_EXTRACTABLE_FIELDS:
            continue

        # Type validation
        if key == "age" and isinstance(val, (int, float)) and 1 <= val <= 130:
            validated[key] = int(val)
        elif key == "annual_income" and isinstance(val, (int, float)) and val >= 0:
            validated[key] = int(val)
        elif key == "land_ownership_acres" and isinstance(val, (int, float)) and val >= 0:
            validated[key] = float(val)
        elif key == "child_age" and isinstance(val, (int, float)) and 0 <= val <= 25:
            validated[key] = int(val)
        elif key == "disability_percentage" and isinstance(val, (int, float)) and 0 <= val <= 100:
            validated[key] = int(val)
        elif key == "family_ssy_accounts" and isinstance(val, (int, float)) and 0 <= val <= 2:
            validated[key] = int(val)
        elif key == "gender" and val in ("male", "female", "other"):
            validated[key] = val
        elif key == "marital_status" and val in ("single", "married", "widow", "divorced", "separated"):
            validated[key] = val
        elif key == "urban_rural" and val in ("urban", "rural", "peri-urban"):
            validated[key] = val
        elif key == "caste_category" and val in ("general", "obc", "obc_creamy", "sc", "st", "ews"):
            validated[key] = val
        elif key == "ration_card_type" and val in ("AAY", "PHH", "APL"):
            validated[key] = val
        elif key in ("income_tax_payer", "bpl_status", "secc_2011_eligible",
                      "owns_house_anywhere", "has_bank_account", "bank_account_active",
                      "has_aadhaar", "aadhaar_linked_to_bank", "pregnant_or_lactating",
                      "regular_govt_employee", "in_formal_employment",
                      "has_vending_credential", "existing_lpg_in_household",
                      "willing_to_do_unskilled_manual_work", "has_eshram_card",
                      "has_mgnrega_job_card", "indian_citizen") and isinstance(val, bool):
            validated[key] = val
        elif key == "state" and isinstance(val, str):
            validated[key] = val
        elif key == "occupation" and isinstance(val, str):
            validated[key] = val
        elif key == "child_gender" and val in ("male", "female"):
            validated[key] = val

    return validated


# ---------------------------------------------------------------------------
# Pipeline orchestrator
# ---------------------------------------------------------------------------

def extract_profile_fields(raw_input, existing_fields=None, llm_fn=None):
    """
    LLM-first field extraction with regex fallback.

    Args:
        raw_input: raw user text (Hinglish/Hindi/English)
        existing_fields: dict of previously extracted fields (won't be overridden)
        llm_fn: callable(prompt) -> str, for LLM extraction. If None, falls back to regex only.

    Returns:
        dict of newly extracted fields (does not include existing_fields)
    """
    if existing_fields is None:
        existing_fields = {}

    new_fields = {}

    # Primary: LLM extraction (handles all Hinglish variations)
    if llm_fn and len(raw_input.strip()) >= 2:
        missing = [k for k in ALL_EXTRACTABLE_FIELDS if k not in existing_fields]
        if missing:
            prompt = build_extraction_prompt(raw_input, existing_fields, missing)
            try:
                llm_response = llm_fn(prompt)
                llm_fields = parse_llm_extraction(llm_response)
                llm_fields = validate_extracted_fields(llm_fields)
                for k, v in llm_fields.items():
                    if k not in existing_fields:
                        new_fields[k] = v
            except Exception:
                pass  # Fall through to regex

    # Fallback: regex extraction (if LLM unavailable or failed)
    if not new_fields:
        normalized = normalize(raw_input)
        structured = extract_structured(normalized)
        structured_raw = extract_structured(raw_input.lower())
        for k, v in structured_raw.items():
            if k not in structured:
                structured[k] = v
        for k, v in structured.items():
            if k not in existing_fields:
                new_fields[k] = v

    return new_fields
