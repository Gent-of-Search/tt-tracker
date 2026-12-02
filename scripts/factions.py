"""Faction rules for matching Tabletop Tactics post URL slugs.

Order matters: more specific names come first, and matched text is removed
from the slug so a shorter name can't match it again (e.g. "chaos-space-marines"
is not also counted as "space-marines").

Each entry: (faction, game, group, regex)
Groups for 40K follow the Games Workshop store's "Shop by faction" menu.
"""
import re

SM = "Space Marines"
IMP = "Armies of the Imperium"
CHAOS = "Armies of Chaos"
XENOS = "Xenos Armies"
TOW = "The Old World"
AOS = "Age of Sigmar"

FACTIONS = [
    ("Chaos Space Marines", "40K", CHAOS, r"chaos-space-marines?|-csm-"),
    ("Chaos Knights", "40K", CHAOS, r"chaos-knights?"),
    ("Chaos Daemons", "40K", CHAOS, r"chaos-daemons?"),
    ("Daemons of Chaos", "The Old World", TOW, r"daemons-of-chaos"),
    ("Chaos Dwarfs", "The Old World", TOW, r"chaos-dwar(?:f|v)e?s"),
    ("Warriors of Chaos", "The Old World", TOW, r"warriors-of-chaos"),
    ("Slaves to Darkness", "Age of Sigmar", AOS, r"slaves-to-darkness"),
    ("Black Legion", "40K", CHAOS, r"black-legion"),
    ("Death Guard", "40K", CHAOS, r"death-guard"),
    ("Thousand Sons", "40K", CHAOS, r"thousand-sons"),
    ("World Eaters", "40K", CHAOS, r"world-eaters"),
    ("Emperor's Children", "40K", CHAOS, r"emperors?-children"),
    ("Blood Angels", "40K", SM, r"blood-angels"),
    ("Dark Angels", "40K", SM, r"dark-angels"),
    ("Space Wolves", "40K", SM, r"space-wolves"),
    ("Black Templars", "40K", SM, r"black-templars?"),
    ("Ultramarines", "40K", SM, r"ultramarines"),
    ("Iron Hands", "40K", SM, r"iron-hands"),
    ("Imperial Fists", "40K", SM, r"imperial-fists"),
    ("Salamanders", "40K", SM, r"salamanders"),
    ("Raven Guard", "40K", SM, r"raven-guard"),
    ("White Scars", "40K", SM, r"white-scars"),
    ("Deathwatch", "40K", SM, r"deathwatch"),
    ("Space Marines (generic)", "40K", SM, r"space-marines?|adeptus-astartes"),
    ("Grey Knights", "40K", IMP, r"grey-knights"),
    ("Adeptus Custodes", "40K", IMP, r"custodes"),
    ("Adepta Sororitas", "40K", IMP, r"adepta-sororitas|sisters-of-battle"),
    ("Astra Militarum", "40K", IMP, r"astra-militarum|imperial-guard"),
    ("Adeptus Mechanicus", "40K", IMP, r"adeptus-mechanicus|admech"),
    ("Imperial Knights", "40K", IMP, r"imperial-knights?"),
    ("Imperial Agents", "40K", IMP, r"imperial-agents|agents-of-the-imperium"),
    ("Genestealer Cults", "40K", XENOS, r"genestealer-cults?"),
    ("Leagues of Votann", "40K", XENOS, r"votann"),
    ("Necrons", "40K", XENOS, r"necrons?"),
    ("Tyranids", "40K", XENOS, r"tyranids?"),
    ("T'au Empire", "40K", XENOS, r"-t-?au-empire|tau-empire|-t-?au-"),
    ("Drukhari", "40K", XENOS, r"drukhari|dark-eldar"),
    ("Harlequins", "40K", XENOS, r"harlequins?"),
    ("Ynnari", "40K", XENOS, r"ynnari"),
    ("Aeldari", "40K", XENOS, r"aeldari|eldar|craftworlds?"),
    ("Orks", "40K", XENOS, r"-orks-"),
    ("Orcs & Goblins", "The Old World", TOW, r"orcs?-(?:and-|&-)?goblins?|orc-goblin"),
    ("High Elves", "The Old World", TOW, r"high-elv"),
    ("Dark Elves", "The Old World", TOW, r"dark-elv"),
    ("Wood Elves", "The Old World", TOW, r"wood-elv"),
    ("Dwarfs", "The Old World", TOW, r"dwarf|dwarven|dwarfen"),
    ("Bretonnia", "The Old World", TOW, r"bretonnia"),
    ("Empire of Man", "The Old World", TOW, r"empire-of-man|-the-empire-|-empire-vs|vs-empire"),
    ("Tomb Kings", "The Old World", TOW, r"tomb-kings"),
    ("Vampire Counts", "The Old World", TOW, r"vampire-counts"),
    ("Beastmen", "The Old World", TOW, r"beastmen|beast-herds"),
    ("Lizardmen", "The Old World", TOW, r"lizardmen"),
    ("Ogre Kingdoms", "The Old World", TOW, r"ogre-kingdoms|-ogres-"),
    ("Grand Cathay", "The Old World", TOW, r"cathay"),
    ("Skaven", "The Old World / AoS", TOW, r"skaven"),
    ("Stormcast Eternals", "Age of Sigmar", AOS, r"stormcast"),
    ("Seraphon", "Age of Sigmar", AOS, r"seraphon"),
    ("Lumineth", "Age of Sigmar", AOS, r"lumineth"),
    ("Idoneth Deepkin", "Age of Sigmar", AOS, r"idoneth"),
    ("Kharadron Overlords", "Age of Sigmar", AOS, r"kharadron"),
    ("Sylvaneth", "Age of Sigmar", AOS, r"sylvaneth"),
    ("Nighthaunt", "Age of Sigmar", AOS, r"nighthaunt"),
    ("Ossiarch Bonereapers", "Age of Sigmar", AOS, r"ossiarch"),
    ("Flesh-eater Courts", "Age of Sigmar", AOS, r"flesh-?eater"),
    ("Soulblight Gravelords", "Age of Sigmar", AOS, r"soulblight"),
    ("Gloomspite Gitz", "Age of Sigmar", AOS, r"gloomspite"),
    ("Orruk Warclans", "Age of Sigmar", AOS, r"orruk|ironjawz|kruleboyz"),
    ("Cities of Sigmar", "Age of Sigmar", AOS, r"cities-of-sigmar"),
    ("Fyreslayers", "Age of Sigmar", AOS, r"fyreslayers"),
    ("Daughters of Khaine", "Age of Sigmar", AOS, r"daughters-of-khaine"),
    ("Sons of Behemat", "Age of Sigmar", AOS, r"behemat"),
    ("Ogor Mawtribes", "Age of Sigmar", AOS, r"ogor"),
    ("Chaos god armies (AoS)", "Age of Sigmar", AOS, r"hedonites|disciples-of-tzeentch|blades-of-khorne|maggotkin"),
]

_COMPILED = [(name, game, group, re.compile(rx)) for name, game, group, rx in FACTIONS]


def match_factions(slug):
    """Return the factions named in a URL slug, each at most once."""
    s = "-" + slug.lower() + "-"
    found = []
    for name, _game, _group, rx in _COMPILED:
        if rx.search(s):
            found.append(name)
            s = rx.sub("-#-", s)
    return found


INFO = {name: {"game": game, "group": group} for name, game, group, _ in FACTIONS}
