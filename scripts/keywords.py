# Niche -> search keywords. 30 niches x 5 keywords = 150 keywords.
# "excluded_final" niches are measured for comparison only (user asked to avoid them in the final pick).
NICHES = {
 "great_lakes":        ["great lakes shipwreck", "lake superior documentary", "lake michigan history", "great lakes history documentary", "lake erie mystery"],
 "us_places":          ["american town history documentary", "appalachia documentary", "alaska history documentary", "us geography explained", "american state history"],
 "canada_places":      ["canada geography documentary", "northern canada history", "hudson bay documentary", "canadian town history", "newfoundland history"],
 "uk_aus_places":      ["scotland history documentary", "english village history", "australia outback documentary", "australian history documentary", "london underground history"],
 "world_geography":    ["geography documentary", "why nobody lives here", "most remote place on earth", "border explained geography", "island documentary"],
 "rivers_lakes_oceans":["mississippi river history", "lake documentary", "ocean documentary", "what if we drained", "river documentary"],
 "maritime_ships":     ["shipwreck documentary", "ocean liner history", "lighthouse history", "navy ship history", "ghost ship documentary"],
 "railroads":          ["railroad history documentary", "abandoned railway", "train history documentary", "transcontinental railroad", "steam locomotive history"],
 "roads_infrastructure":["highway history documentary", "bridge history documentary", "dam documentary", "canal history", "tunnel engineering documentary"],
 "old_trades_machines":["old machines documentary", "lost trades", "how it was made 1900s", "vintage factory documentary", "blacksmith history"],
 "industry_mining":    ["mining history documentary", "abandoned mine", "coal town history", "gold rush documentary", "steel industry history"],
 "engineering":        ["engineering documentary", "megaprojects", "world's biggest machine", "construction history", "engineering explained"],
 "disasters":          ["disaster documentary", "engineering disaster", "flood history documentary", "volcano eruption history", "worst storm history"],
 "nostalgia":          ["80s 90s nostalgia", "dead mall", "dead brands", "retro technology", "abandoned theme park"],
 "ghost_towns_abandoned":["ghost town documentary", "abandoned places documentary", "abandoned city", "forgotten places", "urban exploration history"],
 "history_general":    ["history documentary", "forgotten history", "medieval history documentary", "american history documentary", "world war 2 documentary"],
 "ancient_archaeology":["ancient civilizations documentary", "ancient egypt documentary", "roman empire documentary", "lost civilization", "archaeology discovery"],
 "military_history":   ["military history documentary", "cold war documentary", "battleship history", "ww1 documentary", "nuclear bunker history"],
 "aviation":           ["aviation history documentary", "aircraft history", "concorde documentary", "abandoned airfield", "airport history"],
 "science":            ["science documentary", "physics explained", "biology documentary", "chemistry history", "science history"],
 "space":              ["space documentary", "universe documentary", "planets explained", "nasa history", "black hole documentary"],
 "nature_earth":       ["geology documentary", "nature documentary", "deep sea creatures", "weather explained", "volcano documentary"],
 "mysteries":          ["unsolved mysteries documentary", "unexplained mystery", "creepy places", "mystery history", "strange discoveries"],
 "sleep_history":      ["history for sleep", "boring history for sleep", "sleep documentary", "fall asleep history", "documentary to fall asleep to"],
 "economics_geopolitics":["economics explained", "geopolitics explained", "why is this country rich", "business history documentary", "how cities make money"],
 "food_history":       ["food history documentary", "history of food", "how food is made factory", "fast food history", "old recipes history"],
 "architecture_cities":["city history documentary", "architecture documentary", "skyscraper history", "urban planning explained", "castle history"],
 "true_crime":         ["true crime documentary", "cold case", "serial killer documentary", "missing person case", "crime story"],
 "finance":            ["personal finance", "investing for beginners", "stock market explained", "passive income", "money tips"],
 "ai_tools":           ["ai tools", "chatgpt tutorial", "best ai tools", "ai news", "ai automation"],
}
EXCLUDED_FINAL = {"true_crime", "finance", "ai_tools"}
# Search page variants (YouTube 'sp' filter parameter)
VARIANTS = {
 "views_year":  "CAMSBAgFEAE=",  # sort by view count, uploaded in past year, videos only
 "views_month": "CAMSBAgEEAE=",  # sort by view count, uploaded in past month, videos only
 "rel_month":   "EgQIBBAB",      # relevance, uploaded in past month, videos only (shows small/new uploaders too)
}
