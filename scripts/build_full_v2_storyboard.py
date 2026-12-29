import json
import os
import re
from collections import Counter

PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\night-of-the-ninjas-cinema-v2'
DATA_DIR = os.path.join(PROJ, 'data')
ASIDE_SESSION = r'C:\Users\고보민\.aside\u\0\sessions\2026-12-29_6jEHgJwbUgUyuFiP'

STYLE_BASE = (
    "Ultra-realistic 35mm Kodak live-action cinema film still, natural film grain, "
    "optical lens depth, authentic human skin and fabric textures, dramatic theatrical lighting, "
    "strictly NO anime, NO cartoon, NO illustration, NO CGI look, NO text or subtitles"
)

# 16 Ultra-Dynamic Cinematography Shots across 4 Categories (A/B/C/D)
SHOTS = {
    # A. Scale & Altitude
    "A1_worms_eye_extreme_low": {
        "cat": "A",
        "desc": "18mm anamorphic worm's-eye extreme low-angle shot from ground level tilting sharply upward, foreground grass/floorboards framing the bottom edge, towering vertical depth"
    },
    "A2_gods_eye_top_down_90": {
        "cat": "A",
        "desc": "28mm 90-degree vertical top-down bird's-eye overhead shot looking straight down, dramatic geometric floor/ground layout and shadows"
    },
    "A3_crane_diagonal_plunge": {
        "cat": "A",
        "desc": "35mm sweeping crane diagonal high-angle plunging shot looking down through foreground branches or wooden rafters into the scene"
    },
    "A4_deep_focus_3layer_wide": {
        "cat": "A",
        "desc": "24mm deep-focus 3-layer cinema wide shot with distinct blurred foreground element, sharp midground subject, and atmospheric distant background"
    },
    # B. Speed, Action & Suspense
    "B1_diagonal_tracking_sprint": {
        "cat": "B",
        "desc": "35mm dynamic diagonal tracking shot with kinetic forward motion, foreground foliage/mist streaking past, urgent physical energy"
    },
    "B2_dutch_tilt_20_suspense": {
        "cat": "B",
        "desc": "35mm intense 20-degree Dutch-tilt canted-angle suspense shot with sharp chiaroscuro shadows and dramatic off-kilter tension"
    },
    "B3_frame_within_frame_stealth": {
        "cat": "B",
        "desc": "50mm stealth frame-within-frame shot peering tightly through foreground wooden beam, pine branches, or rock crevice"
    },
    "B4_foreshortened_impact_24mm": {
        "cat": "B",
        "desc": "24mm dramatic wide-angle foreshortened perspective with outstretched hand, prop, or stepping foot thrusting toward the lens"
    },
    # C. Immersion POV & Psychological Confrontation
    "C1_first_person_pov": {
        "cat": "C",
        "desc": "35mm immersive first-person POV shot from child eye-level looking directly at the subject with subtle foreground shoulder/hand edge"
    },
    "C2_tight_ots_confrontation": {
        "cat": "C",
        "desc": "50mm tight over-the-shoulder shot past foreground character's blurred shoulder onto the facing subject's expressive reaction"
    },
    "C3_split_diopter_dual_focus": {
        "cat": "C",
        "desc": "35mm classic split-diopter dual-focus cinema shot keeping both the sharp close foreground face/prop and the sharp distant background simultaneously in focus"
    },
    "C4_reflection_water_glasses": {
        "cat": "C",
        "desc": "85mm intimate cinematic shot capturing dramatic light reflections across Jack's round glasses lenses, wet stream water, or candlelit eyes"
    },
    # D. Dramatic Lighting, Silhouette & Macro
    "D1_extreme_macro_85mm": {
        "cat": "D",
        "desc": "85mm extreme macro close-up with razor-thin bokeh focusing tightly on expressive eyes, trembling hands, tiny mouse, or key prop"
    },
    "D2_chiaroscuro_rimlight_silhouette": {
        "cat": "D",
        "desc": "50mm dramatic chiaroscuro rim-lit silhouette shot with glowing moonlight or warm candle/sunset backlight outlining the figures against mist"
    },
    "D3_ground_level_footstep_rush": {
        "cat": "D",
        "desc": "35mm ultra-low ground-skimming 10cm shot tracking footsteps, sneakers, wooden floorboards, or splashing icy stream water"
    },
    "D4_doorway_hatch_backlight": {
        "cat": "D",
        "desc": "35mm dramatic backlit frame through the square wooden floor opening, cave mouth, or tree-line archway casting long theatrical beams"
    },
}

# Shot preference order by scene mood/type
POOL_DIALOGUE = [
    "C2_tight_ots_confrontation", "D1_extreme_macro_85mm", "B3_frame_within_frame_stealth",
    "A4_deep_focus_3layer_wide", "C3_split_diopter_dual_focus", "D2_chiaroscuro_rimlight_silhouette",
    "B2_dutch_tilt_20_suspense", "A1_worms_eye_extreme_low", "C4_reflection_water_glasses"
]
POOL_ACTION = [
    "B1_diagonal_tracking_sprint", "D3_ground_level_footstep_rush", "A1_worms_eye_extreme_low",
    "C1_first_person_pov", "B4_foreshortened_impact_24mm", "A2_gods_eye_top_down_90",
    "D2_chiaroscuro_rimlight_silhouette", "A3_crane_diagonal_plunge", "B2_dutch_tilt_20_suspense"
]
POOL_SUSPENSE = [
    "B2_dutch_tilt_20_suspense", "C1_first_person_pov", "D4_doorway_hatch_backlight",
    "A3_crane_diagonal_plunge", "B3_frame_within_frame_stealth", "C3_split_diopter_dual_focus",
    "D1_extreme_macro_85mm", "A1_worms_eye_extreme_low", "D2_chiaroscuro_rimlight_silhouette"
]
POOL_PROP = [
    "D1_extreme_macro_85mm", "C4_reflection_water_glasses", "A2_gods_eye_top_down_90",
    "B4_foreshortened_impact_24mm", "C1_first_person_pov", "D2_chiaroscuro_rimlight_silhouette",
    "A4_deep_focus_3layer_wide", "B3_frame_within_frame_stealth"
]

# Character Canonical Wardrobe Tokens (Novel-specific verified wardrobe)
CHAR_JACK_DOWN = "Jack (8-year-old boy, messy brown hair, round tortoiseshell glasses, dark-navy pullover hoodie sweatshirt with hood DOWN and front pouch pocket, dark-blue jeans, sneakers, brown leather backpack)"
CHAR_JACK_UP = "Jack (8-year-old boy, round glasses, dark-navy pullover hoodie sweatshirt with hood PULLED UP tightly tied around face, dark-blue jeans, sneakers, brown leather backpack)"
CHAR_JACK_WET = "Jack (8-year-old boy, drenched messy brown hair, round glasses with water droplets, soaking-wet dark-navy hoodie sweatshirt with hood DOWN, drenched jeans, sneakers, wet backpack)"
CHAR_JACK_WET_UP = "Jack (8-year-old boy, round glasses, soaking-wet dark-navy hoodie sweatshirt with hood PULLED UP tightly around face, drenched jeans, sneakers, wet backpack)"

CHAR_ANNIE_DOWN = "Annie (7-year-old girl, blonde twin pigtails, deep-navy pullover hoodie sweatshirt with hood DOWN and big front kangaroo pouch pocket, dark jeans, pink-accent sneakers)"
CHAR_ANNIE_UP = "Annie (7-year-old girl, deep-navy pullover hoodie sweatshirt with hood PULLED UP tightly tied around face hiding pigtails and front kangaroo pouch pocket, dark jeans, sneakers)"
CHAR_ANNIE_WET = "Annie (7-year-old girl, damp blonde twin pigtails, damp deep-navy hoodie sweatshirt with hood DOWN and front kangaroo pouch, damp jeans, sneakers)"

CHAR_PEANUT = "Peanut (tiny brown-and-white field mouse with bright black eyes and twitching whiskers)"
CHAR_NINJAS = "two silent feudal Japanese ninjas (one tall, one short) clad head-to-toe in matte dark-charcoal/black shinobi shozoku, dark face masks showing only calm eyes, dark cloth wraps, tabi boots"
CHAR_MASTER = "elderly Japanese Ninja Master (dignified older man with serene wise eyes, short grey-white hair, NO mask, wearing simple dark-indigo kimono robes and woven sash)"
CHAR_SAMURAI = "fierce feudal Japanese samurai warrior in lacquered dark-iron o-yoroi armor, horned kabuto helmet, katana at waist, carrying a blazing wooden torch"

# Spatial Blueprint Invariant for Magic Tree House
TH_BLUEPRINT = (
    "SPATIAL BLUEPRINT: rustic wooden Magic Tree House interior with rough plank walls, "
    "ONE open square wooden window on the side wall looking out, and ONE square wooden FLOOR OPENING (trapdoor hatch) in the wooden floorboards; "
    "the rope ladder connects EXCLUSIVELY through the square wooden FLOOR OPENING and NEVER hangs from the wall window"
)

# All 56 Pure Film Beats covering #001..#904 (1-indexed clean scenes)
BEATS = [
    # === CH.01: 1. Back into the Woods (#001..#095) ===
    {
        "beat_id": "ch01_b01_woods_edge",
        "range": (1, 16),
        "camera_side": "OUTDOOR",
        "static_set": "Late-afternoon golden-hour Frog Creek Pennsylvania suburban woods edge, dappled amber sunlight filtering through green oak leaves, dirt footpath along tall trees, NO tree house visible anywhere",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["tree house", "mouse", "ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left looking right toward Annie; both walking left-to-right into the trees",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Jack wearing brown leather backpack",
        "mood": "action",
    },
    {
        "beat_id": "ch01_b02_deep_woods_search",
        "range": (17, 39),
        "camera_side": "OUTDOOR",
        "static_set": "Deep shaded Frog Creek oak forest at late afternoon, cool twilight shadows gathering beneath dense leafy canopy, mossy tree trunks and ferns, NO tree house visible yet",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["tree house", "mouse", "ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie leading ahead on right peering upward through branches, Jack trailing slightly left",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Jack holding backpack straps",
        "mood": "suspense",
    },
    {
        "beat_id": "ch01_b03_spot_treehouse",
        "range": (40, 47),
        "camera_side": "OUTDOOR",
        "static_set": "Tallest ancient oak tree in Frog Creek woods at golden-dusk, rustic wooden tree house perched high in the upper branches with a wooden rope ladder hanging straight down from the underside floor hatch to the forest floor",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["mouse", "ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie at base of oak tree tilting heads high upward toward the tree house",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Jack wearing backpack",
        "mood": "suspense",
    },
    {
        "beat_id": "ch01_b04_climb_ladder",
        "range": (48, 52),
        "camera_side": "OUTDOOR",
        "static_set": "Vertical wooden rope ladder hanging straight down from the underside floor opening of the high oak tree house in golden-dusk Frog Creek woods, leafy branches framing the climb",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["mouse", "ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie climbing higher above, Jack climbing right behind her looking upward",
        "wardrobe": "Dry navy hoodies (hoods DOWN), sneakers gripping wooden ladder rungs",
        "mood": "action",
    },
    {
        "beat_id": "ch01_b05_indoor_empty",
        "range": (53, 64),
        "camera_side": "INDOOR",
        "static_set": f"Warm amber late-afternoon sunlight slanting through the side window into the rustic wooden Magic Tree House interior, dusty wooden floorboards with a faintly glowing carved letter 'M' on the floor, neat stacks of old hardcover books along the wall. {TH_BLUEPRINT}. NO mouse visible yet",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["mouse", "ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left scanning the quiet wooden room, Annie on right kneeling near the wooden floorboards",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Jack setting backpack by wall",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch01_b06_indoor_peanut_m",
        "range": (65, 85),
        "camera_side": "INDOOR",
        "static_set": f"Warm late-afternoon sunbeams inside the rustic wooden Magic Tree House interior, carved letter 'M' glowing softly on the wooden floorboards, stacks of old hardcover books against plank walls. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie on right cradling/talking gently to tiny brown mouse Peanut on the floor, Jack on left leaning in curiously",
        "wardrobe": "Dry navy hoodies (hoods DOWN)",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch01_b07_indoor_morgans_note",
        "range": (86, 95),
        "camera_side": "INDOOR",
        "static_set": f"Warm amber dusk light inside the rustic wooden Magic Tree House interior, a small folded parchment note with neat handwritten ink resting on the wooden floorboards beside old hardcover books. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left holding and reading the small handwritten paper note, Annie on right peering closely over his arm with Peanut nearby",
        "wardrobe": "Dry navy hoodies (hoods DOWN)",
        "mood": "prop",
    },

    # === CH.02: 2. The Book (#096..#164) ===
    {
        "beat_id": "ch02_b01_indoor_reading_book",
        "range": (96, 154),
        "camera_side": "INDOOR",
        "static_set": f"Warm late-afternoon sunlight inside the rustic wooden Magic Tree House interior, wooden floorboards, stacks of old hardcover books, Jack and Annie examining an open old illustrated hardcover book with painted ink pages. {TH_BLUEPRINT}. STRICTLY NO Japanese warriors or outside figures",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left holding the open illustrated hardcover book, Annie on right pointing excitedly at the page, tiny Peanut perched nearby",
        "wardrobe": "Dry navy hoodies (hoods DOWN)",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch02_b02_indoor_pouch_peanut",
        "range": (155, 158),
        "camera_side": "INDOOR",
        "static_set": f"Warm twilight light inside the rustic wooden Magic Tree House interior as evening breeze rustles through the open side window. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie on right gently scooping tiny Peanut into the front kangaroo pouch pocket of her navy hoodie, Jack watching from left",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Peanut nestled safely in Annie's front pouch",
        "mood": "prop",
    },
    {
        "beat_id": "ch02_b03_indoor_spinning",
        "range": (159, 164),
        "camera_side": "INDOOR",
        "static_set": f"Inside the rustic wooden Magic Tree House as a magical rushing wind swirls leaves and golden dust outside the open side window, motion-blurred swirling twilight sky beyond the window frame while the wooden floor and books vibrate. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left clutching the open book and bracing against the wooden wall, Annie on right holding her sweatshirt pouch tight",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Peanut tucked inside Annie's front pouch",
        "mood": "action",
    },

    # === CH.03: 3. Eek! (#165..#233) ===
    {
        "beat_id": "ch03_b01_indoor_arrival_quiet",
        "range": (165, 169),
        "camera_side": "INDOOR",
        "static_set": f"Silvery cool Japanese night moonlight pouring through the open side window into the completely still rustic wooden Magic Tree House interior, wooden floorboards, open book resting beside Jack. {TH_BLUEPRINT}. NO ninjas anywhere",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left and Annie on right slowly rising and peering cautiously toward the moonlit open side window",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Peanut tucked inside Annie's front pouch",
        "mood": "suspense",
    },
    {
        "beat_id": "ch03_b02_outdoor_japan_scenery",
        "range": (170, 172),
        "camera_side": "WINDOW_POV_OUT",
        "static_set": "High-angle moonlit view looking down from the tree house window through pale white tree-blossom branches onto a misty feudal Japanese mountain valley, rushing silver moonlit stream below and towering jagged pine mountains in silver-teal mist. EMPTY tranquil landscape, NO people yet",
        "chars": [],
        "absent": ["ninjas", "samurai", "master", "Morgan", "Jack", "Annie"],
        "eyeline": "High-angle POV looking down from upper tree branches toward the moonlit stream below",
        "wardrobe": "Pure atmospheric landscape establishing view",
        "mood": "suspense",
    },
    {
        "beat_id": "ch03_b03_window_pov_distant_ninjas",
        "range": (173, 180),
        "camera_side": "WINDOW_POV_OUT",
        "static_set": "High-angle downward POV from the rustic wooden tree house window frame looking FAR DOWN across misty white-blossom branches to the distant moonlit riverbank below where two tiny distant dark-clad silhouettes stand silently by the water",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie in dark foreground leaning slightly at the wooden window sill looking FAR DOWN at the two distant dark figures by the stream below (NOT at the window!)",
        "wardrobe": "Dry navy hoodies (hoods DOWN); distant ninjas far below on the riverbank",
        "mood": "suspense",
    },
    {
        "beat_id": "ch03_b04_indoor_crouch_read",
        "range": (181, 207),
        "camera_side": "INDOOR",
        "static_set": f"Dim silvery-blue moonlight inside the rustic wooden Magic Tree House interior, Jack and Annie crouched low below the wooden window sill against the plank wall reading an open old illustrated hardcover book in hushed whispers. {TH_BLUEPRINT}. STRICTLY ONLY Jack and Annie inside, NO ninjas anywhere in frame",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left crouched low studying the open hardcover book, Annie on right huddled beside him whispering",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Peanut hidden in Annie's pouch",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch03_b05_window_pov_ninjas_dash",
        "range": (208, 212),
        "camera_side": "WINDOW_POV_OUT",
        "static_set": "High-angle downward POV from the tree house window looking FAR DOWN through misty white-blossom branches to the moonlit ground below where the two dark-clad ninjas glance up toward the tree and sprint swiftly toward the tree trunk",
        "chars": [CHAR_JACK_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Jack peeking over the wooden window sill in close foreground looking sharply down at the two ninjas dashing across the ground below",
        "wardrobe": "Dry navy hoodies (hoods DOWN); ninjas running on the moonlit ground far below",
        "mood": "action",
    },
    {
        "beat_id": "ch03_b06_indoor_pull_ladder_floor",
        "range": (213, 226),
        "camera_side": "INDOOR",
        "static_set": f"Dim silvery-blue moonlight inside the rustic wooden Magic Tree House interior, Jack and Annie frantically hauling the wooden rope ladder STRAIGHT UP through the square wooden FLOOR OPENING (trapdoor hatch) in the center of the wooden floorboards and piling it on the floor. {TH_BLUEPRINT}. STRICTLY ONLY Jack and Annie inside, NO ninjas yet",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left and Annie on right kneeling over the square FLOOR OPENING pulling rope rungs straight up from below",
        "wardrobe": "Dry navy hoodies (hoods DOWN), coiled rope ladder piling onto wooden floorboards",
        "mood": "action",
    },
    {
        "beat_id": "ch03_b07_outdoor_trunk_climb",
        "range": (227, 230),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit feudal Japanese night outdoors, thick gnarled trunk of the tall white-blossom tree bathed in silver mist, NO rope ladder hanging anywhere — two agile dark-clad ninjas silently scaling straight up the bare tree bark with bare hands and tabi feet toward the tree house above",
        "chars": [CHAR_NINJAS],
        "absent": ["Jack", "Annie", "samurai", "master", "Morgan"],
        "eyeline": "Two ninjas climbing swiftly upward along the vertical bark trunk",
        "wardrobe": "Matte black shinobi shozoku, dark masks, NO rope ladder on trunk",
        "mood": "action",
    },
    {
        "beat_id": "ch03_b08_indoor_ninjas_emerge_floor",
        "range": (231, 233),
        "camera_side": "INDOOR",
        "static_set": f"Dramatic silver moonlight inside the rustic wooden Magic Tree House interior, coiled rope ladder lying on the wooden floorboards, the two dark-clad ninjas silently rising straight UP through the open square wooden FLOOR OPENING (trapdoor) into the room (NEVER through the wall window!). {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie pressed back against the far left wooden plank wall in shock, looking right as the two ninjas rise smoothly out of the square FLOOR OPENING",
        "wardrobe": "Dry navy hoodies (hoods DOWN), ninjas in matte black shinobi gear",
        "mood": "suspense",
    },

    # === CH.04: 4. Night Crossing (#234..#345) ===
    {
        "beat_id": "ch04_b01_indoor_note_exchange",
        "range": (234, 259),
        "camera_side": "INDOOR",
        "static_set": f"Silvery moonlit interior of the rustic wooden Magic Tree House, coiled rope ladder resting on the wooden floorboards beside the square FLOOR OPENING, tense quiet standoff as Annie holds out Morgan's small paper note to the tall masked ninja. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie on left facing right toward the tall and short masked ninjas standing calmly on the right",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Morgan's small folded paper note",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch04_b02_indoor_drop_ladder_floor",
        "range": (260, 270),
        "camera_side": "INDOOR",
        "static_set": f"Silvery moonlit interior of the rustic wooden Magic Tree House, the tall ninja dropping the coiled wooden rope ladder STRAIGHT DOWN through the square wooden FLOOR OPENING (trapdoor) in the wooden floorboards (NEVER through the window!). {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Tall ninja on right feeding rope ladder down through the square FLOOR OPENING, Jack and Annie watching from left",
        "wardrobe": "Dry navy hoodies (hoods DOWN)",
        "mood": "action",
    },
    {
        "beat_id": "ch04_b03_outdoor_ninjas_descend",
        "range": (271, 276),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit Japanese white-blossom tree at night, rope ladder hanging straight down from the underside floor opening of the tree house, two dark-clad ninjas descending swiftly and silently hand-over-hand into the silver mist below",
        "chars": [CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Two ninjas sliding swiftly downward along the vertical rope ladder",
        "wardrobe": "Matte black shinobi shozoku",
        "mood": "action",
    },
    {
        "beat_id": "ch04_b04_indoor_kids_pack_descend",
        "range": (277, 296),
        "camera_side": "INDOOR",
        "static_set": f"Silvery moonlit interior of the rustic wooden Magic Tree House — the two ninjas have ALREADY descended outside — Jack stuffing the hardcover book into his brown leather backpack and climbing with Annie down through the square wooden FLOOR OPENING onto the rope ladder. {TH_BLUEPRINT}. STRICTLY ONLY Jack and Annie inside, NO ninjas in frame",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left packing book into backpack, Annie on right gesturing toward the square FLOOR OPENING",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Jack strapping on brown leather backpack",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch04_b05_outdoor_moonlit_forest_walk",
        "range": (297, 309),
        "camera_side": "OUTDOOR",
        "static_set": "Misty moonlit feudal Japanese pine forest at night, towering dark cedar and pine trees casting long silver-teal shadows over mossy forest floor, cool silver moonlight filtering through swirling ground mist",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Tall and short ninjas gliding silently ahead on the right, Jack and Annie hurrying behind on the left moving left-to-right",
        "wardrobe": "Dry navy hoodies (hoods DOWN), Jack wearing brown leather backpack",
        "mood": "action",
    },
    {
        "beat_id": "ch04_b06_outdoor_icy_stream_wade",
        "range": (310, 339),
        "camera_side": "OUTDOOR",
        "static_set": "Wide rushing moonlit Japanese mountain stream at night, cold silver-white churning rapids foaming over dark river rocks, misty pine-covered riverbanks in silver-teal moonlight",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Ninjas stepping calmly into the rushing stream ahead on right, Jack and Annie shivering at the water's edge on left",
        "wardrobe": "Navy hoodies (hoods DOWN), sneakers and jeans getting splashed by freezing stream water",
        "mood": "suspense",
    },
    {
        "beat_id": "ch04_b07_outdoor_ninjas_carry_stream",
        "range": (340, 345),
        "camera_side": "OUTDOOR",
        "static_set": "Middle of the wide rushing moonlit Japanese mountain stream at night, foaming icy whitewater swirling around dark rocks, misty pine valley in silver moonlight",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Tall ninja carrying Jack perched securely on his shoulders and short ninja carrying Annie on his shoulders wading steadily left-to-right across the foaming stream",
        "wardrobe": "Navy hoodies (hoods DOWN), Peanut safely tucked in Annie's pouch",
        "mood": "action",
    },

    # === CH.05: 5. Up the Mountain (#346..#409) ===
    {
        "beat_id": "ch05_b01_outdoor_far_bank_land",
        "range": (346, 363),
        "camera_side": "OUTDOOR",
        "static_set": "Grassy misty far riverbank of the moonlit Japanese mountain stream at night, shallow glistening water lapping over smooth pebbles, steep dark mountain slope rising in the silver-teal mist behind",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS, CHAR_PEANUT],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Ninjas setting Jack and Annie gently onto the grassy bank, tiny mouse Peanut peeking briefly out of Annie's pouch",
        "wardrobe": "Navy hoodies (hoods DOWN), damp sneakers",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch05_b02_outdoor_rocky_hillside_torches",
        "range": (364, 379),
        "camera_side": "OUTDOOR",
        "static_set": "Steep rocky Japanese mountain hillside at night in swirling silver mist and pine scrub, FAR BELOW in the distant dark valley tiny flickering orange pinpricks of torchlight move through the fog (NO close-up samurai visible)",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Ninjas leading upward to the right on the rocky slope, Jack and Annie panting behind glancing back toward distant tiny valley torch glows",
        "wardrobe": "Navy hoodies (hoods DOWN), Jack wearing brown leather backpack",
        "mood": "suspense",
    },
    {
        "beat_id": "ch05_b03_outdoor_ninjas_vanish",
        "range": (380, 384),
        "camera_side": "OUTDOOR",
        "static_set": "Steep moonlit rocky Japanese mountain slope shrouded in swirling silver mist and jagged dark boulders, eerie moonlight shadows",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Two dark-clad ninjas melting like shadows into the dark boulders on the right as Jack and Annie stare from the left",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "suspense",
    },
    {
        "beat_id": "ch05_b04_outdoor_alone_read_book",
        "range": (385, 402),
        "camera_side": "OUTDOOR",
        "static_set": "Quiet moonlit rocky Japanese mountainside at night, dark boulders and misty pine shadows — the ninjas are COMPLETELY GONE — Jack and Annie huddle beside a boulder reading the open old illustrated hardcover book in silver moonlight. STRICTLY ONLY Jack and Annie, NO ninjas anywhere in frame",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left holding open hardcover book tilted to catch moonlight, Annie on right peering intently at the page",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch05_b05_outdoor_cave_entrance",
        "range": (403, 409),
        "camera_side": "OUTDOOR",
        "static_set": "Hidden dark rocky cave mouth carved into a steep mossy Japanese mountain cliffside at night, cool silver moonlight outside contrasting with deep pitch-black shadows inside the arched rock entrance",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "The two returned ninjas standing by the dark cave entrance on right gesturing silently inside, Jack and Annie stepping forward from left",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "suspense",
    },

    # === CH.06: 6. Shadow Warrior (#410..#494) ===
    {
        "beat_id": "ch06_b01_indoor_cave_enter",
        "range": (410, 421),
        "camera_side": "INDOOR",
        "static_set": "Deep inside a rugged natural stone mountain cave at night, dozens of warm flickering beeswax candles lining rocky ledges casting golden amber glow across rough stone walls, elderly unmasked Japanese Ninja Master seated serenely on a woven bamboo mat",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_MASTER],
        "absent": ["samurai", "Morgan", "ninjas"],
        "eyeline": "Jack and Annie stepping forward on left into the warm candlelight looking right at the calm elderly Ninja Master seated on the mat",
        "wardrobe": "Navy hoodies (hoods DOWN), elderly Master in simple dark-indigo kimono robes (NO mask)",
        "mood": "suspense",
    },
    {
        "beat_id": "ch06_b02_indoor_cave_master_peanut",
        "range": (422, 439),
        "camera_side": "INDOOR",
        "static_set": "Warm golden candlelit interior of the natural stone mountain cave, dozens of flickering candles glowing softly on rocky shelves, woven bamboo mat on the smooth stone floor",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_MASTER, CHAR_PEANUT],
        "absent": ["samurai", "Morgan", "ninjas"],
        "eyeline": "Tiny mouse Peanut poking its nose out of Annie's sweatshirt pouch on left while the elderly unmasked Ninja Master on right watches gently",
        "wardrobe": "Navy hoodies (hoods DOWN), elderly Master in dark-indigo kimono (NO mask)",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch06_b03_indoor_cave_note_warning",
        "range": (440, 466),
        "camera_side": "INDOOR",
        "static_set": "Warm flickering candlelit interior of the natural stone mountain cave, deep amber chiaroscuro shadows dancing on rock walls as the elderly Ninja Master holds Morgan's small handwritten note and speaks calmly of approaching danger. STRICTLY inside cave — NO samurai warriors anywhere in frame",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_MASTER],
        "absent": ["samurai", "Morgan", "ninjas"],
        "eyeline": "Elderly Ninja Master seated on right holding out Morgan's paper note and speaking with quiet gravity, Jack and Annie listening intently on left",
        "wardrobe": "Navy hoodies (hoods DOWN), Morgan's small folded paper note",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch06_b04_indoor_cave_three_lessons",
        "range": (467, 489),
        "camera_side": "INDOOR",
        "static_set": "Warm golden candlelit interior of the natural stone mountain cave, flickering candle flames reflecting in the children's eyes as the elderly unmasked Ninja Master teaches the three quiet principles of nature and direction. STRICTLY inside cave — NO samurai anywhere",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_MASTER],
        "absent": ["samurai", "Morgan", "ninjas"],
        "eyeline": "Elderly Master on right gesturing gently with calm authority, Jack and Annie sitting rapt on left absorbing every word",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch06_b05_indoor_cave_master_vanish",
        "range": (490, 490),
        "camera_side": "INDOOR",
        "static_set": "Warm candlelit natural stone mountain cave interior with flickering candles casting deep shadows toward the dark rear stone recess as the elderly Ninja Master melts silently into the cave shadows",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_MASTER],
        "absent": ["samurai", "Morgan", "ninjas"],
        "eyeline": "Jack and Annie on left watching in awe as the elderly Master fades into the dark shadowed rear of the cave on right",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "suspense",
    },
    {
        "beat_id": "ch06_b06_outdoor_cave_exit_ninjas",
        "range": (491, 492),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit rocky Japanese mountain ledge just outside the dark cave mouth at night, silver-teal mist and dark pine silhouettes below",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN, CHAR_NINJAS],
        "absent": ["samurai", "master", "Morgan"],
        "eyeline": "Two dark-clad ninjas guiding Jack and Annie out of the cave mouth on left and pointing eastward toward the moonlit pines on right",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "action",
    },
    {
        "beat_id": "ch06_b07_outdoor_cave_alone",
        "range": (493, 494),
        "camera_side": "OUTDOOR",
        "static_set": "Quiet moonlit rocky Japanese mountainside outside the dark cave mouth at night, silver mist drifting across dark rocks — the ninjas have completely vanished into the darkness. STRICTLY ONLY Jack and Annie, NO ninjas anywhere",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie standing close together in the silver moonlight looking out toward the dark pine woods on right",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "suspense",
    },

    # === CH.07: 7. To the East (#495..#592) ===
    {
        "beat_id": "ch07_b01_outdoor_east_plan",
        "range": (495, 506),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit rocky Japanese mountainside outside the dark cave at night, cool silver moonlight illuminating boulders and pine trees below. STRICTLY ONLY Jack and Annie, NO ninjas or samurai",
        "chars": [CHAR_JACK_DOWN, CHAR_ANNIE_DOWN],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie on right pointing eastward toward the dark pine forest, Jack on left nodding thoughtfully",
        "wardrobe": "Navy hoodies (hoods DOWN)",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch07_b02_outdoor_pull_hoods_up",
        "range": (507, 512),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit rocky Japanese mountainside at night, silver moonlight casting crisp shadows over boulders as Jack and Annie pull their dark-navy sweatshirt hoods UP over their heads and tie the hood strings tightly around their faces so only their eyes show like shadows",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie on right tying her navy hood strings snugly, Jack on left pulling his navy hood up over his head and glasses",
        "wardrobe": "Navy hoodies with HOODS PULLED UP and strings tied tightly around faces",
        "mood": "prop",
    },
    {
        "beat_id": "ch07_b03_outdoor_pine_woods_east",
        "range": (513, 542),
        "camera_side": "OUTDOOR",
        "static_set": "Dense moonlit feudal Japanese pine forest at night, towering dark pine trunks, thick needles on the forest floor, silver moonbeams slicing through swirling mist. STRICTLY ONLY Jack and Annie with hoods UP, NO ninjas or samurai",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie moving cautiously left-to-right among dark pine trunks, stopping to peer around uncertainly",
        "wardrobe": "Navy hoodies with HOODS PULLED UP tightly tied, Jack wearing backpack",
        "mood": "suspense",
    },
    {
        "beat_id": "ch07_b04_outdoor_stick_compass",
        "range": (543, 558),
        "camera_side": "OUTDOOR",
        "static_set": "Small moonlit clearing in the Japanese pine forest at night, bright silver moonlight casting a crisp straight dark shadow across the dirt from a slender wooden stick pushed upright into the earth. STRICTLY ONLY Jack and Annie with hoods UP",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie on right planting a wooden stick upright in the moonlit dirt, Jack on left crouching to study the stick's crisp moon shadow pointing east",
        "wardrobe": "Navy hoodies with HOODS PULLED UP tightly tied",
        "mood": "prop",
    },
    {
        "beat_id": "ch07_b05_outdoor_rocky_slope_down",
        "range": (559, 569),
        "camera_side": "OUTDOOR",
        "static_set": "Open moonlit rocky Japanese mountainside sloping downward out of the pine trees at night, silver-lit boulders and dry mountain grass stretching toward a misty valley. STRICTLY ONLY Jack and Annie with hoods UP, NO samurai visible yet",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie hurrying downhill left-to-right checking their moon shadows on the rocky ground",
        "wardrobe": "Navy hoodies with HOODS PULLED UP tightly tied",
        "mood": "action",
    },
    {
        "beat_id": "ch07_b06_outdoor_distant_torches_book",
        "range": (570, 585),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit rocky Japanese mountainside at night, far across the dark rocky slopes distant flickering orange torchlight glows move through the mist while Jack freezes behind a rock checking his open hardcover book. STRICTLY NO close-up armored warrior yet — only distant orange torchlights in mist",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left frozen in alarm clutching the open hardcover book, Annie on right tapping his shoulder and pointing fearfully toward the dark slope",
        "wardrobe": "Navy hoodies with HOODS PULLED UP tightly tied",
        "mood": "suspense",
    },
    {
        "beat_id": "ch07_b07_outdoor_samurai_appears",
        "range": (586, 592),
        "camera_side": "OUTDOOR",
        "static_set": "Dramatic moonlit rocky Japanese mountainside at night, stark silver moonlight and flickering orange torch glow illuminating a fierce armored samurai warrior striding across the rocky slope with a gleaming katana and blazing wooden torch",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP, CHAR_SAMURAI],
        "absent": ["ninjas", "master", "Morgan"],
        "eyeline": "Jack and Annie crouched low in dark foreground shadows on left staring wide-eyed at the towering armored samurai marching past on the right",
        "wardrobe": "Navy hoodies with HOODS PULLED UP tightly tied; samurai in dark-iron o-yoroi armor and horned kabuto helmet",
        "mood": "suspense",
    },

    # === CH.08: 8. The Icy Stream (#593..#699) ===
    {
        "beat_id": "ch08_b01_outdoor_hide_like_rock",
        "range": (593, 616),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit rocky Japanese mountainside at night, Jack and Annie crouched motionless curled tightly like dark boulders against a mossy rock as fierce armored samurai warriors pass close by with blazing orange torches casting sweeping shadows across the stones",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP, CHAR_SAMURAI],
        "absent": ["ninjas", "master", "Morgan"],
        "eyeline": "Jack and Annie curled completely still like dark rocks in left foreground while the armored samurai looms and sweeps his torch nearby on right",
        "wardrobe": "Navy hoodies with HOODS PULLED UP tightly tied so kids blend into dark rocks",
        "mood": "suspense",
    },
    {
        "beat_id": "ch08_b02_outdoor_samurai_gone_east",
        "range": (617, 629),
        "camera_side": "OUTDOOR",
        "static_set": "Quiet empty moonlit rocky Japanese mountainside at night, cool silver-teal mist and silent boulders — ALL samurai and torches are COMPLETELY GONE. STRICTLY ONLY Jack and Annie with hoods UP, NO samurai anywhere",
        "chars": [CHAR_JACK_UP, CHAR_ANNIE_UP],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack and Annie slowly uncurling from the rock on left, exchanging relieved whispers and heading east to the right",
        "wardrobe": "Navy hoodies with HOODS PULLED UP tightly tied",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch08_b03_outdoor_stream_fall_in",
        "range": (630, 664),
        "camera_side": "OUTDOOR",
        "static_set": "Wide freezing moonlit Japanese mountain stream at night, dark grove of pine trees across the far bank (NO tree house visible yet), slippery wet river stones and churning icy silver rapids where Jack slips and splashes into the freezing water before scrambling back onto the bank",
        "chars": [CHAR_JACK_WET_UP, CHAR_ANNIE_UP, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan", "tree house"],
        "eyeline": "Jack stepping into and slipping in the foaming icy stream on right, Annie reaching anxiously from the mossy bank on left",
        "wardrobe": "Navy hoodies with HOODS PULLED UP; Jack soaking wet from icy stream",
        "mood": "action",
    },
    {
        "beat_id": "ch08_b04_outdoor_pull_hoods_off",
        "range": (665, 670),
        "camera_side": "OUTDOOR",
        "static_set": "Misty moonlit grassy bank beside the wide icy Japanese mountain stream at night, silver moonlight glistening on wet pebbles as shivering Jack and Annie pull their navy sweatshirt hoods OFF their heads",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET],
        "absent": ["ninjas", "samurai", "master", "Morgan", "tree house"],
        "eyeline": "Shivering wet Jack on left pulling off his soaked hood, Annie on right pulling off her hood revealing blonde twin pigtails",
        "wardrobe": "Jack soaking-wet navy hoodie (hood NOW DOWN), Annie damp navy hoodie (hood NOW DOWN)",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch08_b05_outdoor_peanut_runs_bank",
        "range": (671, 690),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit grassy riverbank along the rushing icy Japanese mountain stream at night, silver dew glistening on tall riverside grass as tiny brown field mouse Peanut leaps from Annie's pouch and darts swiftly along the moonlit bank",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan", "tree house"],
        "eyeline": "Tiny mouse Peanut scampering swiftly right through moonlit grass while drenched Jack and Annie chase eagerly behind from left",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN)",
        "mood": "action",
    },
    {
        "beat_id": "ch08_b06_outdoor_branch_bridge",
        "range": (691, 699),
        "camera_side": "OUTDOOR",
        "static_set": "Narrow rushing section of the moonlit icy Japanese mountain stream at night, a single slender pale moonlit fallen tree branch spanning like a natural bridge from bank to bank just above the foaming dark water",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan", "tree house"],
        "eyeline": "Tiny mouse Peanut scurrying effortlessly across the narrow fallen branch toward the far right bank while drenched Jack and Annie stare in disbelief from the left bank",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN)",
        "mood": "suspense",
    },

    # === CH.09: 9. Mouse Walk (#700..#834) ===
    {
        "beat_id": "ch09_b01_outdoor_cross_branch",
        "range": (700, 747),
        "camera_side": "OUTDOOR",
        "static_set": "Narrow rushing section of the moonlit icy Japanese mountain stream at night, slender moonlit fallen tree branch spanning across the foaming dark rapids, tall grass and misty pines on the far bank. Peanut has ALREADY vanished into the far grass — ONLY Jack and Annie crossing the branch",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET],
        "absent": ["ninjas", "samurai", "master", "Morgan", "tree house"],
        "eyeline": "Drenched Jack balancing lightly and darting swiftly left-to-right across the narrow moonlit branch above foaming water, Annie cheering and following right behind",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN)",
        "mood": "action",
    },
    {
        "beat_id": "ch09_b02_outdoor_spot_treehouse_torches",
        "range": (748, 768),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit feudal Japanese white-blossom tree clearing on the far side of the icy stream at night, the rustic wooden Magic Tree House perched high in the white-blossom branches with its wooden rope ladder hanging straight down from the underside floor opening; FAR across the dark river distant orange samurai torch glows flicker through the mist (NO close samurai)",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Drenched Jack and Annie sprinting through tall grass left-to-right toward the white-blossom tree and glancing back at distant torch glows across the stream",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN)",
        "mood": "action",
    },
    {
        "beat_id": "ch09_b03_outdoor_climb_ladder_up",
        "range": (769, 778),
        "camera_side": "OUTDOOR",
        "static_set": "Moonlit white-blossom tree in feudal Japan at night, wooden rope ladder hanging straight down from the underside floor opening of the high rustic wooden Magic Tree House, mist swirling around the trunk as drenched Jack and Annie scramble urgently upward",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Annie climbing fast above, soaked Jack scrambling right behind her up the rope ladder toward the square underside floor opening",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN)",
        "mood": "action",
    },
    {
        "beat_id": "ch09_b04_indoor_arrive_search_peanut",
        "range": (779, 781),
        "camera_side": "INDOOR",
        "static_set": f"Silvery moonlit interior of the rustic wooden Magic Tree House in feudal Japan, wooden floorboards, open side window showing silver mist outside, square wooden FLOOR OPENING in the floorboards. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Drenched Jack and Annie scrambling up onto the wooden floorboards looking urgently around the shadowy corners of the room",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN)",
        "mood": "suspense",
    },
    {
        "beat_id": "ch09_b05_indoor_master_moonstone",
        "range": (782, 819),
        "camera_side": "INDOOR",
        "static_set": f"Silvery moonlit interior of the rustic wooden Magic Tree House in feudal Japan, the serene elderly unmasked Japanese Ninja Master sitting calmly in the moonlit corner cradling tiny mouse Peanut and holding out a softly luminous pearlescent round moonstone. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET, CHAR_MASTER, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "Morgan"],
        "eyeline": "Elderly unmasked Ninja Master on right handing the glowing pale moonstone and tiny Peanut gently to drenched Jack and Annie on left",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN), elderly Master in dark-indigo kimono (NO mask), luminous pale moonstone",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch09_b06_indoor_master_exit_floor",
        "range": (820, 821),
        "camera_side": "INDOOR",
        "static_set": f"Silvery moonlit interior of the rustic wooden Magic Tree House, the elderly unmasked Ninja Master gracefully bowing and descending STRAIGHT DOWN through the square wooden FLOOR OPENING (trapdoor) onto the rope ladder (NEVER through the wall window!). {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET, CHAR_MASTER],
        "absent": ["ninjas", "samurai", "Morgan"],
        "eyeline": "Jack and Annie on left watching in quiet gratitude as the elderly Master disappears down through the square FLOOR OPENING on right",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN), Jack holding the pale glowing moonstone",
        "mood": "suspense",
    },
    {
        "beat_id": "ch09_b07_indoor_spin_home",
        "range": (822, 834),
        "camera_side": "INDOOR",
        "static_set": f"Inside the rustic wooden Magic Tree House as the wind rises and the room begins spinning rapidly — blurred swirling night sky and mist outside the open side window — Jack pointing at the Pennsylvania book while holding the pale moonstone. The Ninja Master is COMPLETELY GONE. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left pointing firmly at the Pennsylvania book on the floor, Annie on right holding tiny Peanut close as the wind swirls",
        "wardrobe": "Jack soaking-wet navy hoodie (hood DOWN), Annie damp navy hoodie (hood DOWN), glowing moonstone in Jack's pocket/hand",
        "mood": "action",
    },

    # === CH.10: 10. Night-Night (#835..#904) ===
    {
        "beat_id": "ch10_b01_indoor_frog_creek_sunset",
        "range": (835, 886),
        "camera_side": "INDOOR",
        "static_set": f"Warm deep-amber and twilight-indigo sunset light pouring through the open side window of the rustic wooden Magic Tree House back in peaceful Frog Creek Pennsylvania woods, wooden floorboards with the carved letter 'M', pale luminous moonstone resting on the 'M' beside a cozy folded wool sock bed for tiny mouse Peanut. {TH_BLUEPRINT}",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET, CHAR_PEANUT],
        "absent": ["ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack on left placing the pale moonstone gently on the wooden 'M', Annie on right tucking tiny mouse Peanut into a cozy folded sock bed",
        "wardrobe": "Jack drying navy hoodie (hood DOWN), Annie navy hoodie (hood DOWN), warm Frog Creek dusk lighting",
        "mood": "dialogue",
    },
    {
        "beat_id": "ch10_b02_indoor_jack_goodnight_peanut",
        "range": (887, 893),
        "camera_side": "INDOOR",
        "static_set": f"Deep twilight dusk inside the quiet rustic wooden Magic Tree House in Frog Creek woods — Annie has ALREADY climbed down — ONLY Jack remains kneeling warmly beside tiny mouse Peanut curled snugly in the soft sock bed next to the glowing moonstone on the carved 'M'. {TH_BLUEPRINT}. STRICTLY ONLY Jack and Peanut inside",
        "chars": [CHAR_JACK_WET, CHAR_PEANUT],
        "absent": ["Annie", "ninjas", "samurai", "master", "Morgan"],
        "eyeline": "Jack kneeling tenderly over tiny sleeping Peanut curled in the sock bed, leaning in for a gentle whisper",
        "wardrobe": "Jack navy hoodie (hood DOWN), warm intimate twilight glow",
        "mood": "prop",
    },
    {
        "beat_id": "ch10_b03_outdoor_climb_down_night",
        "range": (894, 896),
        "camera_side": "OUTDOOR",
        "static_set": "Pitch-dark deep-indigo Frog Creek Pennsylvania oak woods at night, tall oak trunk with wooden rope ladder hanging straight down from the underside floor opening of the tree house into the quiet dark shadows below",
        "chars": [CHAR_JACK_WET],
        "absent": ["ninjas", "samurai", "master", "Morgan", "Peanut"],
        "eyeline": "Jack climbing carefully downward on the wooden rope ladder toward the dark forest floor below",
        "wardrobe": "Jack navy hoodie (hood DOWN), brown leather backpack",
        "mood": "action",
    },
    {
        "beat_id": "ch10_b04_outdoor_dark_woods_run_home",
        "range": (897, 904),
        "camera_side": "OUTDOOR",
        "static_set": "Quiet dark-indigo Frog Creek Pennsylvania woods footpath at night, cool starry twilight above dark oak silhouettes, warm distant amber porch lights of home glowing far ahead through the trees, NO tree house visible",
        "chars": [CHAR_JACK_WET, CHAR_ANNIE_WET],
        "absent": ["ninjas", "samurai", "master", "Morgan", "Peanut", "tree house"],
        "eyeline": "Jack and Annie running silently and lightly like shadow-mice left-to-right along the dark woodland path toward distant warm home lights",
        "wardrobe": "Jack and Annie in navy hoodies (hoods DOWN), sneakers moving lightly over leaves",
        "mood": "action",
    },
]

# Non-visual word sanitization when entities are in absent_guard
SANITIZE_RULES = {
    "ninjas": [
        (r"\bninja book\b", "old illustrated hardcover book"),
        (r"\bninja\b", "mysterious shadow-figure mentioned in words"),
        (r"\bninjas\b", "mysterious figures spoken of"),
    ],
    "samurai": [
        (r"\bsamurai\b", "distant unseen danger mentioned in words"),
    ],
    "master": [
        (r"\bninja master\b", "unseen wise figure mentioned in words"),
        (r"\bmaster\b", "unseen wise figure mentioned in words"),
    ],
    "Morgan": [
        (r"\bMorgan le Fay\b", "the absent librarian mentioned in the note"),
        (r"\bMorgan\b", "the absent librarian mentioned"),
    ],
    "tree house": [
        (r"\btree house\b", "hidden place they are searching for"),
    ],
    "mouse": [
        (r"\bmouse\b", "tiny rustling sound"),
    ],
}


def sanitize_action(text, absent_list):
    s = text.strip()
    for entity in absent_list:
        for pat, rep in SANITIZE_RULES.get(entity, []):
            s = re.sub(pat, rep, s, flags=re.IGNORECASE)
    return s


def pick_shot(mood, text, prev_shot, prev_cat, shot_counts, beat_pos):
    t = text.lower()
    if any(k in t for k in ["book", "note", "moonstone", "stick", "shadow", "pouch", "hood", "sock", "letter m", "picture", "page"]):
        pool = POOL_PROP
    elif mood == "action" or any(k in t for k in ["ran", "run", "climb", "leap", "dart", "splash", "spin", "hurr", "stepped", "pulled", "dropped"]):
        pool = POOL_ACTION
    elif mood == "suspense" or any(k in t for k in ["whisper", "froze", "heart", "dark", "crouch", "stared", "gasp", "eek", "peek", "torch", "vanish"]):
        pool = POOL_SUSPENSE
    else:
        pool = POOL_DIALOGUE

    # Prefer least-used shot in pool that violates NEITHER prev_shot NOR prev_cat
    candidates = [s for s in pool if s != prev_shot and SHOTS[s]["cat"] != prev_cat]
    if not candidates:
        candidates = [s for s in SHOTS.keys() if s != prev_shot and SHOTS[s]["cat"] != prev_cat]
    # Balance global 16-shot usage while preserving mood fit
    candidates.sort(key=lambda s: (shot_counts[s], (pool.index(s) if s in pool else 99)))
    chosen = candidates[0]
    return chosen


def build():
    # 1. Load clean 904 scenes from data/reader_bundle.js (window.READER_DATA)
    bundle_path = os.path.join(DATA_DIR, 'reader_bundle.js')
    with open(bundle_path, 'r', encoding='utf-8') as f:
        raw_js = f.read()
    m = re.search(r'window\.READER_DATA\s*=\s*(\{.*\})\s*;?\s*$', raw_js, re.S)
    if not m:
        raise RuntimeError("Could not parse window.READER_DATA")
    bundle = json.loads(m.group(1))
    bundle['subtitle'] = "Magic Tree House #5 — Full v2.0 Beat-Pure 16-Shot Cinema Storyboard Edition (904 Clean Scenes)"

    flat_scenes = bundle['scenes']
    total = len(flat_scenes)
    assert total == 904, f"Expected 904 clean scenes, got {total}"

    # Verify beat ranges cover 1..904 contiguously with 0 gaps and 0 overlaps
    covered = []
    beat_by_idx = {}
    for b in BEATS:
        lo, hi = b['range']
        for idx in range(lo, hi + 1):
            assert idx not in beat_by_idx, f"Overlap at #{idx}"
            beat_by_idx[idx] = b
            covered.append(idx)
    assert len(covered) == total and min(covered) == 1 and max(covered) == total, (
        f"Beat coverage error: len={len(covered)}, min={min(covered)}, max={max(covered)}"
    )

    # Assign 16-shot ultra-dynamic angles + build scenes.json
    scenes_out = []
    prev_shot = None
    prev_cat = None
    shot_counts = Counter()

    for idx_1, sc in enumerate(flat_scenes, start=1):
        beat = beat_by_idx[idx_1]
        beat_pos = idx_1 - beat['range'][0]
        shot_id = pick_shot(beat['mood'], sc['text'], prev_shot, prev_cat, shot_counts, beat_pos)
        shot_info = SHOTS[shot_id]
        shot_counts[shot_id] += 1
        prev_shot = shot_id
        prev_cat = shot_info['cat']

        clean_action = sanitize_action(sc['text'], beat['absent'])
        chars_str = "; ".join(beat['chars']) if beat['chars'] else "EMPTY atmospheric landscape — NO characters"
        absent_str = ", ".join(beat['absent'])

        # Update bundle scene metadata too
        sc['index'] = idx_1
        sc['beat_id'] = beat['beat_id']
        sc['camera_side'] = beat['camera_side']
        sc['camera_angle'] = shot_id
        sc['image'] = f"assets/scenes/{sc['scene_id']}.jpg"

        ch_num = int(sc.get('book_page', 1))
        scenes_out.append({
            "index": idx_1,
            "scene_id": sc['scene_id'],
            "chapter_id": f"ch{ch_num:02d}",
            "chapter_title": sc.get('chapter', f"Chapter {ch_num}"),
            "book_page": sc.get('orig_page', sc.get('book_page')),
            "text": sc['text'],
            "beat_id": beat['beat_id'],
            "camera_side": beat['camera_side'],
            "static_set": beat['static_set'],
            "on_stage_characters": beat['chars'],
            "absent_guard": beat['absent'],
            "wardrobe_and_prop_state": beat['wardrobe'],
            "eyeline_and_direction": beat['eyeline'],
            "camera_angle": shot_id,
            "camera_category": shot_info['cat'],
            "camera_desc": shot_info['desc'],
            "single_beat_action": clean_action,
            "chars_summary": chars_str,
            "absent_summary": absent_str,
        })

    # Beat-Pure 3x2 Packing (NEVER mix different beat_ids on the same 3x2 sheet!)
    sheets = []
    sheet_num = 0
    for b in BEATS:
        lo, hi = b['range']
        beat_scenes = [scenes_out[i - 1] for i in range(lo, hi + 1)]
        for chunk_start in range(0, len(beat_scenes), 6):
            chunk = beat_scenes[chunk_start : chunk_start + 6]
            sheet_num += 1
            sid = f"sheet_{sheet_num:03d}"
            # Pad trailing panels with the last scene of THIS SAME BEAT so 0% cross-beat contamination
            padded = list(chunk)
            while len(padded) < 6:
                padded.append(chunk[-1])

            panel_lines = []
            for p_i, p_sc in enumerate(padded, start=1):
                row_lbl = "Top" if p_i <= 3 else "Bottom"
                col_lbl = ["Left", "Center", "Right"][(p_i - 1) % 3]
                panel_lines.append(
                    f"Panel {p_i} ({row_lbl}-{col_lbl}): [{p_sc['camera_angle']}] {p_sc['camera_desc']}. "
                    f"Single-beat moment: \"{p_sc['single_beat_action']}\""
                )

            absent_clause = (
                f"STRICTLY ONLY [{', '.join(c.split('(')[0].strip() for c in b['chars']) or 'EMPTY LANDSCAPE'}] — "
                f"ABSOLUTE ZERO [{', '.join(b['absent'])}] ANYWHERE in any panel."
            )

            prompt = (
                f"Create a crisp 16:9 horizontal film storyboard contact sheet divided strictly as follows: "
                f"LEFT 84% contains a neat 3-column × 2-row grid of 6 equal 1:1 square cinematic panels separated by thin pure-white (#FFFFFF) 6px borders; "
                f"RIGHT 16% of the entire 16:9 canvas is a COMPLETELY EMPTY pure solid white (#FFFFFF) blank margin for watermark isolation (NO art, NO text, NO borders in the right 16%).\n"
                f"STYLE: {STYLE_BASE}.\n"
                f"BEAT CONTINUITY ({b['beat_id']} | {b['camera_side']}): {b['static_set']}.\n"
                f"ON-STAGE CHARACTERS & WARDROBE: {('; '.join(b['chars']) if b['chars'] else 'NONE — pure landscape')}. {b['wardrobe']}.\n"
                f"EYELINE & 180-DEGREE RULE: {b['eyeline']}.\n"
                f"ABSENT GUARD: {absent_clause}\n"
                + "\n".join(panel_lines)
            )

            sheets.append({
                "sheet_id": sid,
                "beat_id": b['beat_id'],
                "camera_side": b['camera_side'],
                "chapter_id": chunk[0]['chapter_id'],
                "scene_ids": [x['scene_id'] for x in chunk],
                "scene_indices": [x['index'] for x in chunk],
                "real_panel_count": len(chunk),
                "prompt": prompt,
            })

    # === 7 AUTOMATED PRE-RENDER QA GATES (0 CREDITS) ===
    print("=== RUNNING 7 AUTOMATED PRE-RENDER QA GATES ===")

    # Gate 1: 0 UI boilerplate strings
    ui_bad = [s['scene_id'] for s in scenes_out if any(k in s['text'] for k in ["Magic Tree House #5", "10 Chapters", "등장인물", "이전 챕터", "다음 챕터"])]
    assert len(ui_bad) == 0, f"Gate 1 FAILED: UI junk in {ui_bad}"
    print(f"[PASS] Gate 1 (UI Cleanliness): 0 UI junk lines across {total} scenes")

    # Gate 2: 0 future-event spoiler words in static_set
    # Ensure Ch.01 b01/b02 don't describe tree house as present, Ch.03 b01/b04/b06 don't describe ninjas present inside
    spoiler_bad = []
    for b in BEATS:
        st_l = b['static_set'].lower()
        if "ninjas" in b['absent'] and ("two dark-clad ninjas" in st_l or "tall masked ninja" in st_l):
            spoiler_bad.append(b['beat_id'])
        if "samurai" in b['absent'] and ("armored samurai" in st_l):
            spoiler_bad.append(b['beat_id'])
    assert len(spoiler_bad) == 0, f"Gate 2 FAILED: static_set spoiler in {spoiler_bad}"
    print(f"[PASS] Gate 2 (Static Set Spoiler-Free): 0 spoilers across {len(BEATS)} beats")

    # Gate 3: 0 absent character leaks in single_beat_action
    leak_bad = []
    for s in scenes_out:
        act_l = s['single_beat_action'].lower()
        for ab in s['absent_guard']:
            if ab in ("ninjas", "samurai", "Morgan", "tree house"):
                tok = ab.lower().rstrip('s')
                if re.search(rf"\b{re.escape(tok)}s?\b", act_l):
                    leak_bad.append((s['scene_id'], ab, s['single_beat_action']))
    assert len(leak_bad) == 0, f"Gate 3 FAILED: absent entity leaks: {leak_bad[:5]}"
    print(f"[PASS] Gate 3 (Absent Character Guard): 0 absent-character leaks in single_beat_action")

    # Gate 4: Spatial Blueprint (rope ladder NEVER on wall window)
    ladder_bad = [sh['sheet_id'] for sh in sheets if "ladder" in sh['prompt'].lower() and "hanging from the window" in sh['prompt'].lower()]
    assert len(ladder_bad) == 0, f"Gate 4 FAILED: ladder blueprint violation in {ladder_bad}"
    print(f"[PASS] Gate 4 (Spatial Blueprint): 100% floor-opening ladder compliance")

    # Gate 5: 0% consecutive duplicate shots AND 0% consecutive duplicate categories (A/B/C/D)
    dup_shot = 0
    dup_cat = 0
    for i in range(1, len(scenes_out)):
        if scenes_out[i]['camera_angle'] == scenes_out[i - 1]['camera_angle']:
            dup_shot += 1
        if scenes_out[i]['camera_category'] == scenes_out[i - 1]['camera_category']:
            dup_cat += 1
    assert dup_shot == 0 and dup_cat == 0, f"Gate 5 FAILED: dup_shot={dup_shot}, dup_cat={dup_cat}"
    print(f"[PASS] Gate 5 (16-Shot Rhythm): 0 consecutive duplicate shots, 0 consecutive duplicate categories (A/B/C/D)")

    # Gate 6: 100% Beat-Pure 3x2 sheet packing
    mixed_sheets = []
    for sh in sheets:
        b_set = {scenes_out[i - 1]['beat_id'] for i in sh['scene_indices']}
        if len(b_set) != 1:
            mixed_sheets.append(sh['sheet_id'])
    assert len(mixed_sheets) == 0, f"Gate 6 FAILED: mixed beats in {mixed_sheets}"
    print(f"[PASS] Gate 6 (Beat-Pure 3x2 Packing): {len(sheets)} sheets, 100% single-beat pure")

    # Gate 7: All 16 shots used with balanced distribution
    used_shots = len(shot_counts)
    assert used_shots == 16, f"Gate 7 FAILED: only {used_shots}/16 shots used"
    cat_counts = Counter(SHOTS[s]['cat'] for s in [x['camera_angle'] for x in scenes_out])
    print(f"[PASS] Gate 7 (16-Shot Balance): all 16/16 shots active | Categories: {dict(sorted(cat_counts.items()))}")

    # Save outputs
    with open(os.path.join(DATA_DIR, 'scenes.json'), 'w', encoding='utf-8') as f:
        json.dump({
            "version": "v2.0-beat-pure-cinema",
            "total_scenes": total,
            "total_beats": len(BEATS),
            "total_sheets": len(sheets),
            "shot_distribution": dict(sorted(shot_counts.items())),
            "scenes": scenes_out,
        }, f, ensure_ascii=False, indent=2)

    with open(os.path.join(DATA_DIR, 'scene_sheets_3x2.json'), 'w', encoding='utf-8') as f:
        json.dump({
            "version": "v2.0-beat-pure-cinema",
            "total_sheets": len(sheets),
            "total_scenes": total,
            "sheets": sheets,
        }, f, ensure_ascii=False, indent=2)

    # Update data/reader_bundle.js with v2.0 beat & shot metadata
    with open(bundle_path, 'w', encoding='utf-8') as f:
        f.write('window.READER_DATA = ' + json.dumps(bundle, ensure_ascii=False) + ';\n')

    # Stage sheets JSON to current Aside REPL session directory
    os.makedirs(ASIDE_SESSION, exist_ok=True)
    staged_path = os.path.join(ASIDE_SESSION, 'cinema_v2_sheets.json')
    with open(staged_path, 'w', encoding='utf-8') as f:
        json.dump({"sheets": sheets}, f, ensure_ascii=False)

    print(f"\nALL 7 QA GATES PASSED! Saved {total} scenes -> {len(sheets)} Beat-Pure 3x2 sheets.")
    print(f"Staged for Aside Flow 10-tab runner: {staged_path}")


if __name__ == '__main__':
    build()
