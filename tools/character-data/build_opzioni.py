"""Blocco 2: opzioni delle classi base del Core Rulebook (PRD ufficiale Paizo, legacy.aonprd.com, 17-12-2026).
Gli incantesimi sono indicati con il nome inglese finché non esiste il database incantesimi."""
from build_base import n, salva, CORE
from incantesimi_util import rif


def pot(i, en, it, livello, testo, **extra):
    p = {"id": i, "nome": n(en, it), "livello": livello, "testo": testo}
    p.update(extra)
    return p


def sp(*nomi):
    return {str(i + 1): rif(s) for i, s in enumerate(nomi)}


RAGGIO = "3 + Wis modifier times per day"

# ---------------------------------------------------------------- domini
def dominio(i, en, it, poteri, incantesimi, **extra):
    d = {"id": i, "nome": n(en, it), "fonte": CORE, "poteri": poteri, "incantesimi": incantesimi}
    d.update(extra)
    return d


def resist(i, en, it, energia):
    return pot(i, en, it, 6, f"Resist {energia} 10, 20 at 12th level, immunity at 20th.",
               valori={"6": 10, "12": 20, "20": "immunita"})


def raggio(i, en, it, energia):
    return pot(i, en, it, 1, f"Ranged touch within 6 hexes: 1d6 {energia} + 1 per two cleric levels. {RAGGIO}.")


ARMA_ALLINEATA = "Touch a weapon to give it the {q} quality for half cleric level rounds; 1/day at 8th, +1 every 4 levels beyond 8th."

DOMINI = [
    dominio("aria", "Air", "Aria", [raggio("arco-elettrico", "Lightning Arc", "Arco elettrico", "electricity"),
                                    resist("resistenza-all-elettricita", "Electricity Resistance", "Resistenza all'elettricità", "electricity")],
            sp("obscuring mist", "wind wall", "gaseous form", "air walk", "control winds", "chain lightning",
               "elemental body IV (air only)", "whirlwind", "elemental swarm (air only)")),
    dominio("animale", "Animal", "Animale", [
        pot("parlare-con-gli-animali", "Speak with Animals", "Parlare con gli animali", 1, "Speak with animals for 3 + cleric level rounds per day."),
        pot("compagno-animale", "Animal Companion", "Compagno animale", 4, "Gain an animal companion (effective druid level = cleric level - 3).")],
            sp("calm animals", "hold animal", "dominate animal", "summon nature's ally IV (animals only)", "beast shape III (animals only)",
               "antilife shell", "animal shapes", "summon nature's ally VIII (animals only)", "shapechange"),
            abilitaDiClasse=["conoscenze-natura"]),
    dominio("artificio", "Artifice", "Artificio", [
        pot("tocco-dell-artefice", "Artificer's Touch", "Tocco dell'artefice", 1, f"Mending at will; a melee touch deals 1d6 + 1 per two levels to objects and constructs, ignoring hardness and DR up to cleric level. {RAGGIO}."),
        pot("armi-danzanti", "Dancing Weapons", "Armi danzanti", 8, "Give a weapon the dancing quality for 4 rounds; 1/day at 8th, +1 every 4 levels beyond 8th.")],
            sp("animate rope", "wood shape", "stone shape", "minor creation", "fabricate", "major creation", "wall of iron", "statue", "prismatic sphere")),
    dominio("caos", "Chaos", "Caos", [
        pot("tocco-del-caos", "Touch of Chaos", "Tocco del caos", 1, f"For 1 round the target rolls d20 twice and takes the worse result. {RAGGIO}."),
        pot("lama-del-caos", "Chaos Blade", "Lama del caos", 8, ARMA_ALLINEATA.format(q="anarchic"))],
            sp("protection from law", "align weapon (chaos only)", "magic circle against law", "chaos hammer", "dispel law",
               "animate objects", "word of chaos", "cloak of chaos", "summon monster IX (chaos only)"), richiedeAllineamento="caotico"),
    dominio("charme", "Charm", "Charme", [
        pot("tocco-frastornante", "Dazing Touch", "Tocco frastornante", 1, f"A melee touch dazes a living creature with no more HD than your level for 1 round. {RAGGIO}."),
        pot("sorriso-ammaliante", "Charming Smile", "Sorriso ammaliante", 8, "Swift action: charm person on one target at a time, for cleric level rounds per day.")],
            sp("charm person", "calm emotions", "suggestion", "heroism", "charm monster", "geas/quest", "insanity", "demand", "dominate monster")),
    dominio("comunita", "Community", "Comunità", [
        pot("tocco-calmante", "Calming Touch", "Tocco calmante", 1, f"A touch heals 1d6 + cleric level nonlethal damage and removes fatigued, shaken and sickened. {RAGGIO}."),
        pot("unita", "Unity", "Unità", 8, "Allies within 6 hexes may use your saving throw against an effect; 1/day at 8th, +1 every 4 levels beyond 8th.")],
            sp("bless", "shield other", "prayer", "imbue with spell ability", "telepathic bond", "heroes' feast", "refuge", "mass cure critical wounds", "miracle")),
    dominio("oscurita", "Darkness", "Oscurità", [
        pot("tocco-dell-oscurita", "Touch of Darkness", "Tocco dell'oscurità", 1, f"The target suffers a 20% miss chance for half cleric level rounds (min 1). {RAGGIO}. Grants Blind-Fight.", talento="combattere-alla-cieca"),
        pot("occhi-dell-oscurita", "Eyes of Darkness", "Occhi dell'oscurità", 8, "See normally in any darkness for half cleric level rounds per day.")],
            sp("obscuring mist", "blindness/deafness (blindness only)", "deeper darkness", "shadow conjuration", "summon monster V (1d3 shadows)",
               "shadow walk", "power word blind", "greater shadow evocation", "shades")),
    dominio("morte", "Death", "Morte", [
        pot("tocco-sanguinante", "Bleeding Touch", "Tocco sanguinante", 1, f"A living creature takes 1d6 damage per round for half cleric level rounds (min 1). {RAGGIO}."),
        pot("abbraccio-della-morte", "Death's Embrace", "Abbraccio della morte", 8, "Channeled negative energy heals you instead of harming you.")],
            sp("cause fear", "death knell", "animate dead", "death ward", "slay living", "create undead", "destruction", "create greater undead", "wail of the banshee")),
    dominio("distruzione", "Destruction", "Distruzione", [
        pot("punizione-distruttiva", "Destructive Smite", "Punizione distruttiva", 1, f"One melee attack gains a morale bonus on damage equal to half cleric level (min 1). {RAGGIO}."),
        pot("aura-distruttiva", "Destructive Aura", "Aura distruttiva", 8, "A 6-hex aura: allies gain the damage bonus and critical threats confirm automatically, for cleric level rounds per day.")],
            sp("true strike", "shatter", "rage", "inflict critical wounds", "shout", "harm", "disintegrate", "earthquake", "implosion")),
    dominio("terra", "Earth", "Terra", [raggio("dardo-acido", "Acid Dart", "Dardo acido", "acid"),
                                        resist("resistenza-all-acido", "Acid Resistance", "Resistenza all'acido", "acid")],
            sp("magic stone", "soften earth and stone", "stone shape", "spike stones", "wall of stone", "stoneskin",
               "elemental body IV (earth only)", "earthquake", "elemental swarm (earth only)")),
    dominio("male", "Evil", "Male", [
        pot("tocco-del-male", "Touch of Evil", "Tocco del male", 1, f"A melee touch sickens the target for half cleric level rounds (min 1). {RAGGIO}."),
        pot("falce-del-male", "Scythe of Evil", "Falce del male", 8, ARMA_ALLINEATA.format(q="unholy"))],
            sp("protection from good", "align weapon (evil only)", "magic circle against good", "unholy blight", "dispel good",
               "create undead", "blasphemy", "unholy aura", "summon monster IX (evil only)"), richiedeAllineamento="malvagio"),
    dominio("fuoco", "Fire", "Fuoco", [raggio("dardo-di-fuoco", "Fire Bolt", "Dardo di fuoco", "fire"),
                                       resist("resistenza-al-fuoco", "Fire Resistance", "Resistenza al fuoco", "fire")],
            sp("burning hands", "produce flame", "fireball", "wall of fire", "fire shield", "fire seeds",
               "elemental body IV (fire only)", "incendiary cloud", "elemental swarm (fire only)")),
    dominio("gloria", "Glory", "Gloria", [
        pot("tocco-della-gloria", "Touch of Glory", "Tocco della gloria", 1, f"The target adds cleric level to one Cha-based check within 1 hour. {RAGGIO}."),
        pot("presenza-divina", "Divine Presence", "Presenza divina", 8, "A 6-hex aura protects allies as sanctuary for cleric level rounds per day (DC 10 + half level + Wis modifier).")],
            sp("shield of faith", "bless weapon", "searing light", "holy smite", "righteous might", "undeath to death", "holy sword", "holy aura", "gate")),
    dominio("bene", "Good", "Bene", [
        pot("tocco-del-bene", "Touch of Good", "Tocco del bene", 1, f"For 1 round the target gains a sacred bonus on attacks, checks and saves equal to half cleric level (min 1). {RAGGIO}."),
        pot("lancia-sacra", "Holy Lance", "Lancia sacra", 8, ARMA_ALLINEATA.format(q="holy"))],
            sp("protection from evil", "align weapon (good only)", "magic circle against evil", "holy smite", "dispel evil",
               "blade barrier", "holy word", "holy aura", "summon monster IX (good only)"), richiedeAllineamento="buono"),
    dominio("guarigione", "Healing", "Guarigione", [
        pot("rimprovero-alla-morte", "Rebuke Death", "Rimprovero alla morte", 1, f"Touch a creature below 0 hp to heal 1d4 + 1 per two cleric levels. {RAGGIO}."),
        pot("benedizione-del-guaritore", "Healer's Blessing", "Benedizione del guaritore", 6, "Cure spells heal as if empowered (+50%).")],
            sp("cure light wounds", "cure moderate wounds", "cure serious wounds", "cure critical wounds", "breath of life", "heal",
               "regenerate", "mass cure critical wounds", "mass heal")),
    dominio("conoscenza", "Knowledge", "Conoscenza", [
        pot("custode-del-sapere", "Lore Keeper", "Custode del sapere", 1, "A touch reveals a creature's abilities as a Knowledge check of 15 + cleric level + Wis modifier."),
        pot("visione-remota", "Remote Viewing", "Visione remota", 6, "Clairaudience/clairvoyance at will for cleric level rounds per day.")],
            sp("comprehend languages", "detect thoughts", "speak with dead", "divination", "true seeing", "find the path",
               "legend lore", "discern location", "foresight"), abilitaDiClasse="tutte le Conoscenze"),
    dominio("legge", "Law", "Legge", [
        pot("tocco-della-legge", "Touch of Law", "Tocco della legge", 1, f"For 1 round a willing creature treats every d20 roll as a natural 11. {RAGGIO}."),
        pot("bastone-dell-ordine", "Staff of Order", "Bastone dell'ordine", 8, ARMA_ALLINEATA.format(q="axiomatic"))],
            sp("protection from chaos", "align weapon (law only)", "magic circle against chaos", "order's wrath", "dispel chaos",
               "hold monster", "dictum", "shield of law", "summon monster IX (law only)"), richiedeAllineamento="legale"),
    dominio("liberazione", "Liberation", "Liberazione", [
        pot("liberazione", "Liberation", "Liberazione", 1, "Ignore effects that impede movement, as freedom of movement, for cleric level rounds per day."),
        pot("richiamo-della-liberta", "Freedom's Call", "Richiamo della libertà", 8, "A 6-hex aura frees allies from confusion, grappling, fear, paralysis, pinning and slowing, for cleric level rounds per day.")],
            sp("remove fear", "remove paralysis", "remove curse", "freedom of movement", "break enchantment", "greater dispel magic",
               "refuge", "mind blank", "freedom")),
    dominio("fortuna", "Luck", "Fortuna", [
        pot("un-po-di-fortuna", "Bit of Luck", "Un po' di fortuna", 1, f"For 1 round a willing creature rolls d20 twice and takes the better result. {RAGGIO}."),
        pot("buona-sorte", "Good Fortune", "Buona sorte", 6, "Reroll any d20 just rolled; 1/day at 6th, +1 every 6 levels beyond 6th.")],
            sp("true strike", "aid", "protection from energy", "freedom of movement", "break enchantment", "mislead",
               "spell turning", "moment of prescience", "miracle")),
    dominio("follia", "Madness", "Follia", [
        pot("visione-della-follia", "Vision of Madness", "Visione della follia", 1, f"For 3 rounds the target gains a bonus equal to half cleric level on attacks, saves or checks and an equal penalty on the other two. {RAGGIO}."),
        pot("aura-di-follia", "Aura of Madness", "Aura di follia", 8, "A 6-hex aura confuses enemies (Will save negates) for cleric level rounds per day.")],
            sp("lesser confusion", "touch of idiocy", "rage", "confusion", "nightmare", "phantasmal killer", "insanity", "scintillating pattern", "weird")),
    dominio("magia", "Magic", "Magia", [
        pot("mano-dell-accolito", "Hand of the Acolyte", "Mano dell'accolito", 1, f"Throw a melee weapon up to 6 hexes using Wis for the attack roll; it returns. {RAGGIO}."),
        pot("tocco-dissolvente", "Dispelling Touch", "Tocco dissolvente", 8, "A touch makes a targeted dispel magic; 1/day at 8th, +1 every 4 levels beyond 8th.")],
            sp("identify", "magic mouth", "dispel magic", "imbue with spell ability", "spell resistance", "antimagic field",
               "spell turning", "protection from spells", "mage's disjunction")),
    dominio("nobilta", "Nobility", "Nobiltà", [
        pot("parola-ispiratrice", "Inspiring Word", "Parola ispiratrice", 1, f"The target gains +2 morale on attacks, checks and saves for half cleric level rounds (min 1). {RAGGIO}."),
        pot("autorita", "Leadership", "Autorità", 8, "Gain Leadership as a bonus feat, with +2 to the leadership score.", talento="autorita")],
            sp("divine favor", "enthrall", "magic vestment", "discern lies", "greater command", "geas/quest", "repulsion", "demand", "storm of vengeance")),
    dominio("vegetale", "Plant", "Vegetale", [
        pot("pugno-di-legno", "Wooden Fist", "Pugno di legno", 1, "Unarmed strikes deal lethal damage, do not provoke and gain a damage bonus of half cleric level (min 1), for 3 + Wis modifier rounds per day."),
        pot("armatura-di-rovi", "Bramble Armor", "Armatura di rovi", 6, "Thorns deal 1d6 + 1 per two cleric levels to foes hitting you in melee, for cleric level rounds per day.")],
            sp("entangle", "barkskin", "plant growth", "command plants", "wall of thorns", "repel wood", "animate plants", "control plants", "shambler")),
    dominio("protezione", "Protection", "Protezione", [
        pot("tocco-resistente", "Resistant Touch", "Tocco resistente", 1, f"Resistance bonus on saves +1 (+1 every 5 levels); a touch transfers it to an ally for 1 minute. {RAGGIO}."),
        pot("aura-di-protezione", "Aura of Protection", "Aura di protezione", 8, "A 6-hex aura grants a deflection bonus to AC and resist 5 to all energy (10 at 14th), for cleric level rounds per day.")],
            sp("sanctuary", "shield other", "protection from energy", "spell immunity", "spell resistance", "antimagic field",
               "repulsion", "mind blank", "prismatic sphere")),
    dominio("riposo", "Repose", "Riposo", [
        pot("riposo-gentile", "Gentle Rest", "Riposo gentile", 1, f"A touch staggers a living creature for 1 round (undead: for Wis modifier rounds). {RAGGIO}."),
        pot("protezione-dalla-morte", "Ward Against Death", "Protezione dalla morte", 8, "A 6-hex aura grants immunity to death effects, energy drain and negative levels, for cleric level rounds per day.")],
            sp("deathwatch", "gentle repose", "speak with dead", "death ward", "slay living", "undeath to death", "destruction",
               "waves of exhaustion", "wail of the banshee")),
    dominio("rune", "Rune", "Rune", [
        pot("runa-esplosiva", "Blast Rune", "Runa esplosiva", 1, f"Create a rune in an adjacent hex that deals 1d6 energy + 1 per two cleric levels to the first creature entering it. {RAGGIO}. Grants Scribe Scroll.", talento="scrivere-pergamene"),
        pot("runa-incantata", "Spell Rune", "Runa incantata", 8, "Attach a known spell to a blast rune.")],
            sp("erase", "secret page", "glyph of warding", "explosive runes", "lesser planar binding", "greater glyph of warding",
               "instant summons", "symbol of death", "teleportation circle")),
    dominio("forza", "Strength", "Forza", [
        pot("impeto-di-forza", "Strength Surge", "Impeto di forza", 1, f"For 1 round the target adds half cleric level (min 1) on melee attacks, combat maneuvers, Str checks and Str-based skills. {RAGGIO}."),
        pot("potenza-degli-dei", "Might of the Gods", "Potenza degli dei", 8, "Add cleric level to Str checks and skills for cleric level rounds per day.")],
            sp("enlarge person", "bull's strength", "magic vestment", "spell immunity", "righteous might", "stoneskin",
               "grasping hand", "clenched fist", "crushing hand")),
    dominio("sole", "Sun", "Sole", [
        pot("benedizione-del-sole", "Sun's Blessing", "Benedizione del sole", 1, "Positive energy channeled against undead adds cleric level to damage and ignores channel resistance."),
        pot("nimbo-di-luce", "Nimbus of Light", "Nimbo di luce", 8, "A 6-hex daylight aura deals cleric level damage per round to undead, for cleric level rounds per day.")],
            sp("endure elements", "heat metal", "searing light", "fire shield", "flame strike", "fire seeds", "sunbeam", "sunburst", "prismatic sphere")),
    dominio("viaggio", "Travel", "Viaggio", [
        pot("piedi-agili", "Agile Feet", "Piedi agili", 1, f"Base speed +2 hexes; ignore difficult terrain for 1 round. {RAGGIO}."),
        pot("salto-dimensionale", "Dimensional Hop", "Salto dimensionale", 8, "Teleport up to 2 hexes per cleric level per day, in 1-hex steps, as a move action.")],
            sp("longstrider", "locate object", "fly", "dimension door", "teleport", "find the path", "greater teleport", "phase door", "astral projection")),
    dominio("inganno", "Trickery", "Inganno", [
        pot("copia", "Copycat", "Copia", 1, f"Create an illusory double, as mirror image, for cleric level rounds. {RAGGIO}."),
        pot("illusione-del-maestro", "Master's Illusion", "Illusione del maestro", 8, "Disguise yourself and allies within 6 hexes, as veil, for cleric level rounds per day.")],
            sp("disguise self", "invisibility", "nondetection", "confusion", "false vision", "mislead", "screen", "mass invisibility", "time stop"),
            abilitaDiClasse=["raggirare", "camuffare", "furtivita"]),
    dominio("guerra", "War", "Guerra", [
        pot("ira-di-battaglia", "Battle Rage", "Ira di battaglia", 1, f"A touch gives a bonus on melee damage equal to half cleric level (min 1) for 1 round. {RAGGIO}."),
        pot("maestro-d-armi", "Weapon Master", "Maestro d'armi", 8, "Swift action: use a combat feat you qualify for, for cleric level rounds per day.")],
            sp("magic weapon", "spiritual weapon", "magic vestment", "divine power", "flame strike", "blade barrier",
               "power word blind", "power word stun", "power word kill")),
    dominio("acqua", "Water", "Acqua", [raggio("ghiacciolo", "Icicle", "Ghiacciolo", "cold"),
                                        resist("resistenza-al-freddo", "Cold Resistance", "Resistenza al freddo", "cold")],
            sp("obscuring mist", "fog cloud", "water breathing", "control water", "ice storm", "cone of cold",
               "elemental body IV (water only)", "horrid wilting", "elemental swarm (water only)")),
    dominio("clima", "Weather", "Clima", [
        pot("scoppio-della-tempesta", "Storm Burst", "Scoppio della tempesta", 1, f"Ranged touch within 6 hexes: 1d6 nonlethal + 1 per two cleric levels, and -2 on attacks for 1 round. {RAGGIO}."),
        pot("signore-dei-fulmini", "Lightning Lord", "Signore dei fulmini", 8, "Call down a number of lightning bolts per day equal to cleric level, as call lightning.")],
            sp("obscuring mist", "fog cloud", "call lightning", "sleet storm", "ice storm", "control winds", "control weather", "whirlwind", "storm of vengeance")),
]
DOMINI_DRUIDO = ["aria", "animale", "terra", "fuoco", "vegetale", "acqua", "clima"]

# ---------------------------------------------------------------- stirpi
def stirpe(i, en, it, abilita, incantesimi, talenti, arcano, poteri, **extra):
    s = {"id": i, "nome": n(en, it), "fonte": CORE, "abilitaDiClasse": abilita,
         "incantesimi": {str(3 + 2 * k): rif(v) for k, v in enumerate(incantesimi)},
         "talenti": talenti, "arcano": arcano,
         "poteri": [pot(pid, pen, pit, lv, t) for lv, (pid, pen, pit, t) in zip([1, 3, 9, 15, 20], poteri)]}
    s.update(extra)
    return s


AF = "abilita-focalizzata:"
STIRPI = [
    stirpe("aberrante", "Aberrant", "Aberrante", "conoscenze-dungeon",
           ["enlarge person", "see invisibility", "tongues", "black tentacles", "feeblemind", "veil", "plane shift", "mind blank", "shapechange"],
           ["incantare-in-combattimento", "disarmare-migliorato", "lottare-migliorato", "iniziativa-migliorata", "colpo-senz-armi-migliorato", "volonta-di-ferro", "incantesimi-silenziosi", AF + "conoscenze-dungeon"],
           "Polymorph spells last 50% longer.",
           [("raggio-acido", "Acidic Ray", "Raggio acido", "Ranged touch within 6 hexes: 1d6 acid + 1 per two levels, 3 + Cha modifier times per day."),
            ("arti-lunghi", "Long Limbs", "Arti lunghi", "Reach for melee touch attacks +1 hex (2 at 11th, 3 at 17th)."),
            ("anatomia-insolita", "Unusual Anatomy", "Anatomia insolita", "25% chance to ignore critical hits and sneak attacks (50% at 13th)."),
            ("resistenza-aliena", "Alien Resistance", "Resistenza aliena", "Spell resistance equal to sorcerer level + 10."),
            ("forma-aberrante", "Aberrant Form", "Forma aberrante", "Immune to critical hits and sneak attacks, blindsight 12 hexes, DR 5/-.")]),
    stirpe("abissale", "Abyssal", "Abissale", "conoscenze-piani",
           ["cause fear", "bull's strength", "rage", "stoneskin", "dismissal", "transformation", "greater teleport", "unholy aura", "summon monster IX"],
           ["potenziare-evocazione", "incalzare", "potenziare-incantesimi", "tempra-possente", "spingere-migliorato", "spezzare-migliorato", "attacco-poderoso", AF + "conoscenze-piani"],
           "Summoned creatures gain DR/good equal to half sorcerer level.",
           [("artigli", "Claws", "Artigli", "Two claw attacks of 1d4 (1d3 if Small), 1d6 at 7th, +1d6 fire at 11th, for 3 + Cha modifier rounds per day."),
            ("resistenze-demoniache", "Demon Resistances", "Resistenze demoniache", "Resist electricity 5 and +2 on saves against poison (10 and +4 at 9th)."),
            ("forza-dell-abisso", "Strength of the Abyss", "Forza dell'abisso", "+2 inherent bonus to Str (+4 at 13th, +6 at 17th)."),
            ("evocazioni-aggiuntive", "Added Summonings", "Evocazioni aggiuntive", "Summoning a demon or fiendish creature brings one more."),
            ("potenza-demoniaca", "Demonic Might", "Potenza demoniaca", "Immune to electricity and poison, resist acid, cold and fire 10, telepathy 12 hexes.")]),
    stirpe("arcana", "Arcane", "Arcana", "una Conoscenza a scelta",
           ["identify", "invisibility", "dispel magic", "dimension door", "overland flight", "true seeing", "greater teleport", "power word stun", "wish"],
           ["incantare-in-combattimento", "controincantesimo-migliorato", "iniziativa-migliorata", "volonta-di-ferro", "scrivere-pergamene", AF + "conoscenze-arcane", "incantesimi-focalizzati", "incantesimi-immobili"],
           "+1 to the DC of spells cast with a metamagic feat that raises the slot level.",
           [("legame-arcano", "Arcane Bond", "Legame arcano", "An arcane bond as a wizard of your sorcerer level."),
            ("adepto-della-metamagia", "Metamagic Adept", "Adepto della metamagia", "Apply a metamagic feat without extra casting time, 1/day (+1 every 4 levels beyond 3rd)."),
            ("nuovi-arcani", "New Arcana", "Nuovi arcani", "Add one sorcerer/wizard spell to spells known (more at 13th and 17th)."),
            ("potere-della-scuola", "School Power", "Potere della scuola", "+2 to the DC of spells from one chosen school."),
            ("apoteosi-arcana", "Arcane Apotheosis", "Apoteosi arcana", "Metamagic never increases casting time; spell slots can power charged items.")]),
    stirpe("celestiale", "Celestial", "Celestiale", "guarire",
           ["bless", "resist energy", "magic circle against evil", "remove curse", "flame strike", "greater dispel magic", "banishment", "sunburst", "gate"],
           ["schivare", "estendere-incantesimi", "volonta-di-ferro", "mobilita", "combattere-in-sella", "attacco-in-sella", AF + "conoscenze-religioni", "arma-accurata"],
           "Summoned creatures gain DR/evil equal to half sorcerer level.",
           [("fuoco-celeste", "Heavenly Fire", "Fuoco celeste", "Ranged touch within 6 hexes: 1d4 + 1 per two levels to evil creatures, or healing to good ones, 3 + Cha modifier times per day."),
            ("resistenze-celestiali", "Celestial Resistances", "Resistenze celestiali", "Resist acid 5 and cold 5 (10 at 9th)."),
            ("ali-del-paradiso", "Wings of Heaven", "Ali del paradiso", "Fly 12 hexes (good) for sorcerer level minutes per day."),
            ("convinzione", "Conviction", "Convinzione", "Once per day, reroll one check, attack or save."),
            ("ascensione", "Ascension", "Ascensione", "Immune to acid, cold and petrification, resist electricity and fire 10, +4 against poison, unlimited flight.")]),
    stirpe("predestinata", "Destined", "Predestinata", "conoscenze-storia",
           ["alarm", "blur", "protection from energy", "freedom of movement", "break enchantment", "mislead", "spell turning", "moment of prescience", "foresight"],
           ["colpo-arcano", "duro-a-morire", "resistenza-fisica", "autorita", "riflessi-fulminei", "massimizzare-incantesimi", AF + "conoscenze-storia", "arma-focalizzata"],
           "Personal-range spells grant a luck bonus on saves equal to the spell level for 1 round.",
           [("tocco-del-destino", "Touch of Destiny", "Tocco del destino", "A touch grants an insight bonus on attacks, checks and saves equal to half sorcerer level for 1 round, 3 + Cha modifier times per day."),
            ("fato", "Fated", "Fato", "+1 luck bonus on saves and AC during surprise rounds (+1 every 4 levels beyond 3rd)."),
            ("era-destino", "It Was Meant To Be", "Era destino", "Reroll an attack, critical confirmation or spell resistance check, 1/day (2/day at 17th)."),
            ("a-portata-di-mano", "Within Reach", "A portata di mano", "Once per day, a Will save (DC 20) turns a killing blow into -1 hp and stable."),
            ("destino-compiuto", "Destiny Realized", "Destino compiuto", "Critical hits against you need a natural 20 to confirm; your spell criticals confirm automatically.")]),
    stirpe("draconica", "Draconic", "Draconica", "percezione",
           ["mage armor", "resist energy", "fly", "fear", "spell resistance", "form of the dragon I", "form of the dragon II", "form of the dragon III", "wish"],
           ["combattere-alla-cieca", "tempra-possente", "iniziativa-migliorata", "attacco-poderoso", "incantesimi-rapidi", AF + "volare", AF + "conoscenze-arcane", "robustezza"],
           "Spells of your dragon's energy type deal +1 damage per die.",
           [("artigli", "Claws", "Artigli", "Two claw attacks of 1d4 (1d6 at 7th) for 3 + Cha modifier rounds per day."),
            ("resistenze-draconiche", "Dragon Resistances", "Resistenze draconiche", "Resist 5 to your energy type and +1 natural armor (more at 9th and 15th)."),
            ("soffio", "Breath Weapon", "Soffio", "1d6 energy per sorcerer level in a line or cone, Reflex half, 1/day (more at 17th and 20th)."),
            ("ali", "Wings", "Ali", "Fly 12 hexes (average)."),
            ("potere-dei-dragoni", "Power of Wyrms", "Potere dei dragoni", "Immune to paralysis, sleep and your energy type; blindsense 12 hexes.")],
           tipiDrago=[{"id": "nero", "energia": "acido", "soffio": "linea di 12 esagoni"}, {"id": "blu", "energia": "elettricita", "soffio": "linea di 12 esagoni"},
                      {"id": "verde", "energia": "acido", "soffio": "cono di 6 esagoni"}, {"id": "rosso", "energia": "fuoco", "soffio": "cono di 6 esagoni"},
                      {"id": "bianco", "energia": "freddo", "soffio": "cono di 6 esagoni"}, {"id": "ottone", "energia": "fuoco", "soffio": "linea di 12 esagoni"},
                      {"id": "bronzo", "energia": "elettricita", "soffio": "linea di 12 esagoni"}, {"id": "rame", "energia": "acido", "soffio": "linea di 12 esagoni"},
                      {"id": "oro", "energia": "fuoco", "soffio": "cono di 6 esagoni"}, {"id": "argento", "energia": "freddo", "soffio": "cono di 6 esagoni"}]),
    stirpe("elementale", "Elemental", "Elementale", "conoscenze-piani",
           ["burning hands", "scorching ray", "protection from energy", "elemental body I", "elemental body II", "elemental body III", "elemental body IV", "summon monster VIII (elementals only)", "elemental swarm"],
           ["schivare", "potenziare-incantesimi", "tempra-possente", "iniziativa-migliorata", "riflessi-fulminei", "attacco-poderoso", AF + "conoscenze-piani", "arma-accurata"],
           "Energy spells can change their damage type to your element's.",
           [("raggio-elementale", "Elemental Ray", "Raggio elementale", "Ranged touch within 6 hexes: 1d6 energy + 1 per two levels, 3 + Cha modifier times per day."),
            ("resistenza-elementale", "Elemental Resistance", "Resistenza elementale", "Resist 10 to your energy type (20 at 9th)."),
            ("esplosione-elementale", "Elemental Blast", "Esplosione elementale", "4-hex burst of 1d6 energy per level, Reflex half; failures become vulnerable to it. 1/day (more at 17th and 20th)."),
            ("movimento-elementale", "Elemental Movement", "Movimento elementale", "A movement mode from your element."),
            ("corpo-elementale", "Elemental Body", "Corpo elementale", "Immune to sneak attacks, critical hits and your energy type.")],
           elementi=[{"id": "aria", "energia": "elettricita", "movimento": "volare 12 esagoni (media)"},
                     {"id": "terra", "energia": "acido", "movimento": "scavare 6 esagoni"},
                     {"id": "fuoco", "energia": "fuoco", "movimento": "+6 esagoni di velocità"},
                     {"id": "acqua", "energia": "freddo", "movimento": "nuotare 12 esagoni"}]),
    stirpe("fatata", "Fey", "Fatata", "conoscenze-natura",
           ["entangle", "hideous laughter", "deep slumber", "poison", "tree stride", "mislead", "phase door", "irresistible dance", "shapechange"],
           ["schivare", "iniziativa-migliorata", "riflessi-fulminei", "mobilita", "tiro-ravvicinato", "tiro-preciso", "incantesimi-rapidi", AF + "conoscenze-natura"],
           "+2 to the DC of compulsion spells.",
           [("tocco-ridente", "Laughing Touch", "Tocco ridente", "A melee touch makes a creature laugh for 1 round: only move actions. 3 + Cha modifier times per day."),
            ("andatura-nel-bosco", "Woodland Stride", "Andatura nel bosco", "Move through natural undergrowth at normal speed and without damage."),
            ("sguardo-fugace", "Fleeting Glance", "Sguardo fugace", "Greater invisibility for sorcerer level rounds per day."),
            ("magia-fatata", "Fey Magic", "Magia fatata", "Reroll caster level checks to overcome spell resistance."),
            ("anima-fatata", "Soul of the Fey", "Anima fatata", "Immune to poison, DR 10/cold iron, animals will not attack you, shadow walk 1/day.")]),
    stirpe("infernale", "Infernal", "Infernale", "diplomazia",
           ["protection from good", "scorching ray", "suggestion", "charm monster", "dominate person", "planar binding (devils and fiendish creatures only)", "greater teleport", "power word stun", "meteor swarm"],
           ["combattere-alla-cieca", "maestria-in-combattimento", "ingannevole", "estendere-incantesimi", "disarmare-migliorato", "volonta-di-ferro", AF + "conoscenze-piani", "incantesimi-penetranti"],
           "+2 to the DC of charm spells.",
           [("tocco-corruttore", "Corrupting Touch", "Tocco corruttore", "A melee touch makes the target shaken for half sorcerer level rounds, 3 + Cha modifier times per day."),
            ("resistenze-infernali", "Infernal Resistances", "Resistenze infernali", "Resist fire 5 and +2 on saves against poison (10 and +4 at 9th)."),
            ("fuoco-infernale", "Hellfire", "Fuoco infernale", "2-hex burst of 1d6 fire per level, Reflex half; good creatures are shaken. 1/day (more at 17th and 20th)."),
            ("ali-oscure", "On Dark Wings", "Ali oscure", "Fly 12 hexes (average)."),
            ("potere-dell-abisso-infernale", "Power of the Pit", "Potere dell'abisso infernale", "Immune to fire and poison, resist acid and cold 10, see in magical darkness 12 hexes.")]),
    stirpe("non-morta", "Undead", "Non morta", "conoscenze-religioni",
           ["chill touch", "false life", "vampiric touch", "animate dead", "waves of fatigue", "undeath to death", "finger of death", "horrid wilting", "energy drain"],
           ["incantare-in-combattimento", "duro-a-morire", "resistenza-fisica", "volonta-di-ferro", AF + "conoscenze-religioni", "incantesimi-focalizzati", "incantesimi-immobili", "robustezza"],
           "Some undead are affected by your mind-affecting spells.",
           [("tocco-del-sepolcro", "Grave Touch", "Tocco del sepolcro", "A melee touch makes a living creature shaken for half sorcerer level rounds, 3 + Cha modifier times per day."),
            ("dono-della-morte", "Death's Gift", "Dono della morte", "Resist cold 5 and DR 5/- against nonlethal damage (10 at 9th)."),
            ("stretta-dei-morti", "Grasp of the Dead", "Stretta dei morti", "4-hex burst of skeletal arms: 1d6 per level, Reflex half; failures cannot move for 1 round. 1/day (more at 17th and 20th)."),
            ("forma-incorporea", "Incorporeal Form", "Forma incorporea", "Become incorporeal for 1 round per level, 1/day."),
            ("uno-di-noi", "One of Us", "Uno di noi", "Immune to cold, nonlethal damage, paralysis and sleep; DR 5/-; mindless undead ignore you.")]),
]

# ---------------------------------------------------------------- scuole arcane
def scuola(i, en, it, poteri, opposta=True):
    return {"id": i, "nome": n(en, it), "fonte": CORE, "specialista": opposta, "poteri": poteri}


INT = "3 + Int modifier times per day"
SCUOLE = [
    scuola("abiurazione", "Abjuration", "Abiurazione", [
        pot("resistenza", "Resistance", "Resistenza", 1, "Resist 5 to one energy type (10 at 11th, immunity at 20th)."),
        pot("barriera-protettiva", "Protective Ward", "Barriera protettiva", 1, f"A 2-hex field grants allies +1 deflection AC (+1 every 5 levels) for Int modifier rounds, {INT}."),
        pot("assorbire-energia", "Energy Absorption", "Assorbire energia", 6, "Absorb up to 3 x wizard level energy damage per day.")]),
    scuola("evocazione", "Conjuration", "Evocazione", [
        pot("fascino-dell-evocatore", "Summoner's Charm", "Fascino dell'evocatore", 1, "Summoning spells last half wizard level more rounds."),
        pot("dardo-acido", "Acid Dart", "Dardo acido", 1, f"Ranged touch within 6 hexes: 1d6 acid + 1 per two levels, ignores spell resistance, {INT}."),
        pot("passi-dimensionali", "Dimensional Steps", "Passi dimensionali", 8, "Teleport up to 6 hexes per wizard level per day, in 1-hex steps.")]),
    scuola("divinazione", "Divination", "Divinazione", [
        pot("preavvertito", "Forewarned", "Preavvertito", 1, "Always act in the surprise round; + half wizard level on initiative."),
        pot("fortuna-del-divinatore", "Diviner's Fortune", "Fortuna del divinatore", 1, f"A touch grants an insight bonus on attacks, checks and saves equal to half wizard level for 1 round, {INT}."),
        pot("adepto-della-scrutazione", "Scrying Adept", "Adepto della scrutazione", 8, "Always aware of magical observation; scrying works better.")]),
    scuola("ammaliamento", "Enchantment", "Ammaliamento", [
        pot("sorriso-incantatore", "Enchanting Smile", "Sorriso incantatore", 1, "+2 on Bluff, Diplomacy and Intimidate (+1 every 5 levels)."),
        pot("tocco-frastornante", "Dazing Touch", "Tocco frastornante", 1, f"A melee touch dazes a creature with fewer HD than your level for 1 round, {INT}."),
        pot("aura-di-disperazione", "Aura of Despair", "Aura di disperazione", 8, "A 6-hex aura gives enemies -2 on ability checks, attacks, damage, saves and skills, for wizard level rounds per day.")]),
    scuola("invocazione", "Evocation", "Invocazione", [
        pot("incantesimi-intensi", "Intense Spells", "Incantesimi intensi", 1, "Damaging evocation spells deal + half wizard level damage."),
        pot("dardo-di-forza", "Force Missile", "Dardo di forza", 1, f"A missile that always hits for 1d4 + intense spells bonus, {INT}."),
        pot("muro-elementale", "Elemental Wall", "Muro elementale", 8, "A wall of acid, cold, electricity or fire, as wall of fire, for wizard level rounds per day.")]),
    scuola("illusione", "Illusion", "Illusione", [
        pot("illusioni-estese", "Extended Illusions", "Illusioni estese", 1, "Concentration illusions last half wizard level rounds longer."),
        pot("raggio-accecante", "Blinding Ray", "Raggio accecante", 1, f"Ranged touch blinds for 1 round (dazzled if more HD), {INT}."),
        pot("campo-di-invisibilita", "Invisibility Field", "Campo di invisibilità", 8, "Swift action: greater invisibility for wizard level rounds per day.")]),
    scuola("necromanzia", "Necromancy", "Necromanzia", [
        pot("potere-sui-non-morti", "Power over Undead", "Potere sui non morti", 1, "Gain Command Undead or Turn Undead, channeling 3 + Int modifier times per day."),
        pot("tocco-del-sepolcro", "Grave Touch", "Tocco del sepolcro", 1, f"A touch makes a living creature shaken for half wizard level rounds, {INT}."),
        pot("vista-della-vita", "Life Sight", "Vista della vita", 8, "Blindsight 2 hexes for living and undead creatures, for wizard level rounds per day (longer range at 12th and every 4 levels).")]),
    scuola("trasmutazione", "Transmutation", "Trasmutazione", [
        pot("potenziamento-fisico", "Physical Enhancement", "Potenziamento fisico", 1, "+1 to one physical ability score (+1 every 5 levels)."),
        pot("pugno-telecinetico", "Telekinetic Fist", "Pugno telecinetico", 1, f"Ranged touch within 6 hexes: 1d4 bludgeoning + 1 per two levels, {INT}."),
        pot("cambiare-forma", "Change Shape", "Cambiare forma", 8, "Beast shape II or elemental body I (III or II at 12th) for wizard level rounds per day.")]),
    scuola("universalista", "Universalist", "Universalista", [
        pot("mano-dell-apprendista", "Hand of the Apprentice", "Mano dell'apprendista", 1, f"Throw a melee weapon up to 6 hexes using Int for the attack roll; it returns, {INT}."),
        pot("padronanza-della-metamagia", "Metamagic Mastery", "Padronanza della metamagia", 8, "Apply a known metamagic feat without using a higher slot, 1/day (+1 every 2 levels beyond 8th).")], opposta=False),
]

# ---------------------------------------------------------------- poteri d'ira
def ira(i, en, it, testo, livello=None, richiede=None):
    p = {"id": i, "nome": n(en, it), "fonte": CORE, "testo": testo}
    if livello:
        p["livelloMinimo"] = livello
    if richiede:
        p["richiede"] = richiede
    return p


POTERI_IRA = [
    ira("furia-animale", "Animal Fury", "Furia animale", "Bite attack while raging: 1d4 (1d3 if Small) + half Str modifier."),
    ira("mente-lucida", "Clear Mind", "Mente lucida", "Once per rage, reroll a failed Will save.", 8),
    ira("ira-impavida", "Fearless Rage", "Ira impavida", "Immune to shaken and frightened while raging.", 12),
    ira("posizione-di-guardia", "Guarded Stance", "Posizione di guardia", "+1 dodge AC against melee (+1 every 6 levels) for Con modifier rounds."),
    ira("riduzione-del-danno-aumentata", "Increased Damage Reduction", "Riduzione del danno aumentata", "DR +1/- while raging; can be taken up to three times.", 8),
    ira("tempra-interiore", "Internal Fortitude", "Tempra interiore", "Immune to sickened and nauseated while raging.", 8),
    ira("sguardo-intimidatorio", "Intimidating Glare", "Sguardo intimidatorio", "Move action: Intimidate an adjacent foe; success leaves it shaken for 1d4 rounds or more."),
    ira("respingere", "Knockback", "Respingere", "Once per round, a bull rush in place of a melee attack; success also deals Str modifier damage."),
    ira("visione-crepuscolare", "Low-Light Vision", "Visione crepuscolare", "Low-light vision while raging."),
    ira("colpo-possente", "Mighty Swing", "Colpo possente", "Once per rage, a critical threat confirms automatically.", 12),
    ira("momento-di-lucidita", "Moment of Clarity", "Momento di lucidità", "Once per rage, swift action: no rage bonuses or penalties for 1 round."),
    ira("visione-notturna", "Night Vision", "Visione notturna", "Darkvision 12 hexes while raging.", richiede="visione-crepuscolare (potere o tratto razziale)"),
    ira("nessuna-via-di-fuga", "No Escape", "Nessuna via di fuga", "Once per rage, when an adjacent foe withdraws, move up to double speed to stay adjacent."),
    ira("colpo-potente", "Powerful Blow", "Colpo potente", "Once per rage, +1 damage on one hit (+1 every 4 levels)."),
    ira("riflessi-rapidi", "Quick Reflexes", "Riflessi rapidi", "One extra attack of opportunity per round while raging."),
    ira("scalatore-furioso", "Raging Climber", "Scalatore furioso", "Add barbarian level on Climb checks while raging."),
    ira("saltatore-furioso", "Raging Leaper", "Saltatore furioso", "Add barbarian level on jump checks while raging."),
    ira("nuotatore-furioso", "Raging Swimmer", "Nuotatore furioso", "Add barbarian level on Swim checks while raging."),
    ira("vigore-rinnovato", "Renewed Vigor", "Vigore rinnovato", "Once per day while raging, heal 1d8 + Con modifier (+1d8 every 4 levels beyond 4th, max 5d8).", 4),
    ira("schivata-rotolante", "Rolling Dodge", "Schivata rotolante", "+1 dodge AC against ranged attacks (+1 every 6 levels) for Con modifier rounds."),
    ira("ira-ridestata", "Roused Anger", "Ira ridestata", "Can rage while fatigued; exhausted afterwards."),
    ira("fiuto", "Scent", "Fiuto", "Scent while raging."),
    ira("impeto-di-forza", "Strength Surge", "Impeto di forza", "Once per rage, add barbarian level to one Str check, combat maneuver check or CMD."),
    ira("superstizione", "Superstition", "Superstizione", "+2 morale on saves against spells and supernatural abilities (+1 every 4 levels); cannot accept spells while raging."),
    ira("precisione-a-sorpresa", "Surprise Accuracy", "Precisione a sorpresa", "Once per rage, +1 morale on one attack roll (+1 every 4 levels)."),
    ira("piede-rapido", "Swift Foot", "Piede rapido", "+1 hex of speed while raging; can be taken up to three times."),
    ira("ululato-terrificante", "Terrifying Howl", "Ululato terrificante", "Shaken foes within 6 hexes must save (Will DC 10 + half level + Str modifier) or be panicked for 1d4+1 rounds.", 8, "sguardo-intimidatorio"),
    ira("colpo-inaspettato", "Unexpected Strike", "Colpo inaspettato", "Once per rage, an attack of opportunity against a foe that moves into a threatened hex.", 8),
]

# ---------------------------------------------------------------- talenti del ladro
def tl(i, en, it, testo, avanzato=False, richiede=None, furtivo=False, talento=None, **extra):
    t = {"id": i, "nome": n(en, it), "fonte": CORE, "avanzato": avanzato, "testo": testo}
    if richiede:
        t["richiede"] = richiede
    if furtivo:
        t["modificaAttaccoFurtivo"] = True
    if talento:
        t["talento"] = talento
    t.update(extra)
    return t


TALENTI_LADRO = [
    tl("attacco-sanguinante", "Bleeding Attack", "Attacco sanguinante", "Sneak attacks also cause bleed equal to the sneak attack dice.", furtivo=True),
    tl("trucco-da-combattimento", "Combat Trick", "Trucco da combattimento", "Gain a bonus combat feat.", talento="combattimento-a-scelta"),
    tl("furtivita-rapida", "Fast Stealth", "Furtività rapida", "Move at full speed with Stealth without penalty."),
    tl("ladro-accurato", "Finesse Rogue", "Ladro accurato", "Gain Weapon Finesse as a bonus feat.", talento="arma-accurata"),
    tl("camminare-sui-cornicioni", "Ledge Walker", "Camminare sui cornicioni", "Move at full speed on narrow surfaces with Acrobatics and stay ready to defend."),
    tl("magia-maggiore", "Major Magic", "Magia maggiore", "Cast one 1st-level sorcerer/wizard spell twice per day (caster level = rogue level).", richiede={"car": {"int": 11}, "talenti": ["magia-minore"]}),
    tl("magia-minore", "Minor Magic", "Magia minore", "Cast one 0-level sorcerer/wizard spell three times per day.", richiede={"car": {"int": 10}}),
    tl("disattivazione-rapida", "Quick Disable", "Disattivazione rapida", "Disable Device takes half the normal time."),
    tl("tenacia", "Resiliency", "Tenacia", "Once per day, when brought below 0 hp, gain temporary hp equal to rogue level for 1 minute."),
    tl("strisciare-del-ladro", "Rogue Crawl", "Strisciare del ladro", "While prone, crawl at half speed and take a 1-hex step."),
    tl("reazioni-lente", "Slow Reactions", "Reazioni lente", "Foes hit by a sneak attack cannot make attacks of opportunity for 1 round.", furtivo=True),
    tl("rialzarsi", "Stand Up", "Rialzarsi", "Stand up from prone as a free action."),
    tl("attacco-a-sorpresa", "Surprise Attack", "Attacco a sorpresa", "During the surprise round, foes are always flat-footed against you."),
    tl("scorgere-trappole", "Trap Spotter", "Scorgere trappole", "Within 2 hexes of a trap, an automatic Perception check to notice it."),
    tl("addestramento-nelle-armi", "Weapon Training", "Addestramento nelle armi", "Gain Weapon Focus as a bonus feat.", talento="arma-focalizzata"),
    tl("colpo-invalidante", "Crippling Strike", "Colpo invalidante", "Sneak attacks also deal 2 Str damage.", avanzato=True),
    tl("rotolare-in-difesa", "Defensive Roll", "Rotolare in difesa", "Once per day, a Reflex save (DC = damage) halves a blow that would drop you to 0 hp or less.", avanzato=True),
    tl("attacco-dissolvente", "Dispelling Attack", "Attacco dissolvente", "A sneak attack also dispels the target's lowest-level active spell.", avanzato=True, richiede={"talenti": ["magia-maggiore"]}, furtivo=True),
    tl("eludere-migliorato", "Improved Evasion", "Eludere migliorato", "Half damage even on a failed Reflex save against area effects.", avanzato=True),
    tl("opportunista", "Opportunist", "Opportunista", "Once per round, an attack of opportunity against a foe just hit in melee by someone else.", avanzato=True),
    tl("padronanza-delle-abilita", "Skill Mastery", "Padronanza delle abilità", "Choose 3 + Int modifier skills: you can always take 10 on them.", avanzato=True, ripetibile=True),
    tl("mente-sfuggente", "Slippery Mind", "Mente sfuggente", "After failing a save against enchantment, one more save the next round.", avanzato=True),
    tl("talento", "Feat", "Talento", "Gain any feat you qualify for.", avanzato=True, talento="a-scelta", ripetibile=True),
]

# ---------------------------------------------------------------- compagni animali
TAB_COMPAGNO = [
    # liv, DV, BAB, Tem, Rif, Vol, abilità, talenti, arm. nat., For/Des, trucchi, speciale
    (1, 2, 1, 3, 3, 0, 2, 1, 0, 0, 1, ["legame", "condividere-incantesimi"]), (2, 3, 2, 3, 3, 1, 3, 2, 0, 0, 1, []),
    (3, 3, 2, 3, 3, 1, 3, 2, 2, 1, 2, ["eludere"]), (4, 4, 3, 4, 4, 1, 4, 2, 2, 1, 2, ["aumento-caratteristica"]),
    (5, 5, 3, 4, 4, 1, 5, 3, 2, 1, 2, []), (6, 6, 4, 5, 5, 2, 6, 3, 4, 2, 3, ["devozione"]),
    (7, 6, 4, 5, 5, 2, 6, 3, 4, 2, 3, []), (8, 7, 5, 5, 5, 2, 7, 4, 4, 2, 3, []),
    (9, 8, 6, 6, 6, 2, 8, 4, 6, 3, 4, ["aumento-caratteristica", "multiattacco"]), (10, 9, 6, 6, 6, 3, 9, 5, 6, 3, 4, []),
    (11, 9, 6, 6, 6, 3, 9, 5, 6, 3, 4, []), (12, 10, 7, 7, 7, 3, 10, 5, 8, 4, 5, []),
    (13, 11, 8, 7, 7, 3, 11, 6, 8, 4, 5, []), (14, 12, 9, 8, 8, 4, 12, 6, 8, 4, 5, ["aumento-caratteristica"]),
    (15, 12, 9, 8, 8, 4, 12, 6, 10, 5, 6, ["eludere-migliorato"]), (16, 13, 9, 8, 8, 4, 13, 7, 10, 5, 6, []),
    (17, 14, 10, 9, 9, 4, 14, 7, 10, 5, 6, []), (18, 15, 11, 9, 9, 5, 15, 8, 12, 6, 7, []),
    (19, 15, 11, 9, 9, 5, 15, 8, 12, 6, 7, []), (20, 16, 12, 10, 10, 5, 16, 8, 12, 6, 7, ["aumento-caratteristica"]),
]
TABELLA_COMPAGNO = [dict(zip(["livello", "dadiVita", "bab", "tempra", "riflessi", "volonta", "abilita", "talenti",
                               "armaturaNaturale", "forDes", "trucchiBonus", "speciale"], r)) for r in TAB_COMPAGNO]


def compagno(i, en, it, taglia, vel, an, attacchi, car, speciali, avanz_liv, avanz):
    return {"id": i, "nome": n(en, it), "fonte": CORE, "taglia": taglia, "velocita": vel, "armaturaNaturale": an,
            "attacchi": attacchi, "caratteristiche": dict(zip(["for", "des", "cos", "int", "sag", "car"], car)),
            "qualitaSpeciali": speciali, "avanzamento": {"livello": avanz_liv, **avanz}}


A = lambda nome, danno, **k: {"nome": nome, "danno": danno, **k}
VC, FI = "visione-crepuscolare", "fiuto"
COMPAGNI = [
    compagno("scimmia", "Ape", "Scimmia", "media", {"terra": 6, "scalare": 6}, 1, [A("morso", "1d4"), A("artiglio", "1d4", numero=2)], [13, 17, 10, 2, 12, 7], [VC, FI], 4,
             {"taglia": "grande", "armaturaNaturale": 2, "attacchi": [A("morso", "1d6"), A("artiglio", "1d6", numero=2)], "caratteristiche": {"for": 8, "des": -2, "cos": 4}}),
    compagno("tasso", "Badger (Wolverine)", "Tasso (ghiottone)", "piccola", {"terra": 6, "scavare": 2, "scalare": 2}, 2, [A("morso", "1d4"), A("artiglio", "1d3", numero=2)], [10, 17, 15, 2, 12, 10], ["ira 6 round al giorno", VC, FI], 4,
             {"taglia": "media", "attacchi": [A("morso", "1d6"), A("artiglio", "1d4", numero=2)], "caratteristiche": {"for": 4, "des": -2, "cos": 2}}),
    compagno("orso", "Bear", "Orso", "piccola", {"terra": 8}, 2, [A("morso", "1d4"), A("artiglio", "1d3", numero=2)], [15, 15, 13, 2, 12, 6], [VC, FI], 4,
             {"taglia": "media", "attacchi": [A("morso", "1d6"), A("artiglio", "1d4", numero=2)], "caratteristiche": {"for": 4, "des": -2, "cos": 2}}),
    compagno("uccello", "Bird (eagle, hawk, owl)", "Uccello (aquila, falco, gufo)", "piccola", {"terra": 2, "volare": 16}, 1, [A("morso", "1d4"), A("artiglio", "1d4", numero=2)], [10, 15, 12, 2, 14, 6], [VC], 4,
             {"caratteristiche": {"for": 2, "cos": 2}}),
    compagno("cinghiale", "Boar", "Cinghiale", "piccola", {"terra": 8}, 6, [A("incornata", "1d6")], [13, 12, 15, 2, 13, 4], [VC, FI], 4,
             {"taglia": "media", "attacchi": [A("incornata", "1d8")], "caratteristiche": {"for": 4, "des": -2, "cos": 2}, "qualitaSpeciali": ["ferocia"]}),
    compagno("cammello", "Camel", "Cammello", "grande", {"terra": 10}, 1, [A("morso", "1d4"), A("sputo", "nauseato 1d4 round", tipo="contatto-a-distanza", gittata=2)], [18, 16, 14, 2, 11, 4], [VC, FI], 4,
             {"caratteristiche": {"for": 2, "cos": 2}}),
    compagno("grande-felino", "Big cat (lion, tiger)", "Grande felino (leone, tigre)", "media", {"terra": 8}, 1, [A("morso", "1d6"), A("artiglio", "1d4", numero=2)], [13, 17, 13, 2, 15, 10], ["sbranare 1d4", VC, FI], 7,
             {"taglia": "grande", "armaturaNaturale": 2, "attacchi": [A("morso", "1d8"), A("artiglio", "1d6", numero=2)], "caratteristiche": {"for": 8, "des": -2, "cos": 4}, "qualitaSpeciali": ["afferrare", "assalto", "sbranare 1d6"]}),
    compagno("piccolo-felino", "Small cat (cheetah, leopard)", "Piccolo felino (ghepardo, leopardo)", "piccola", {"terra": 10}, 1, [A("morso", "1d4", speciale="sbilanciare"), A("artiglio", "1d2", numero=2)], [12, 21, 13, 2, 12, 6], [VC, FI], 4,
             {"taglia": "media", "attacchi": [A("morso", "1d6", speciale="sbilanciare"), A("artiglio", "1d3", numero=2)], "caratteristiche": {"for": 4, "des": -2, "cos": 2}, "qualitaSpeciali": ["scatto"]}),
    compagno("coccodrillo", "Crocodile (alligator)", "Coccodrillo (alligatore)", "piccola", {"terra": 4, "nuotare": 6}, 4, [A("morso", "1d6")], [15, 14, 15, 1, 12, 2], ["trattenere il respiro", VC], 4,
             {"taglia": "media", "attacchi": [A("morso", "1d8"), A("colpo-di-coda", "1d12")], "caratteristiche": {"for": 4, "des": -2, "cos": 2}, "qualitaSpeciali": ["rotolamento-mortale", "afferrare", "scatto"]}),
    compagno("dinosauro", "Dinosaur (deinonychus, velociraptor)", "Dinosauro (deinonico, velociraptor)", "piccola", {"terra": 12}, 1, [A("artiglio-posteriore", "1d6", numero=2), A("morso", "1d4")], [11, 17, 17, 2, 12, 14], [VC, FI], 7,
             {"taglia": "media", "armaturaNaturale": 2, "attacchi": [A("artiglio-posteriore", "1d8", numero=2), A("morso", "1d6"), A("artiglio", "1d4", numero=2)], "caratteristiche": {"for": 4, "des": -2, "cos": 2}, "qualitaSpeciali": ["assalto"]}),
    compagno("cane", "Dog", "Cane", "piccola", {"terra": 8}, 2, [A("morso", "1d4")], [13, 17, 15, 2, 12, 6], [VC, FI], 4,
             {"taglia": "media", "attacchi": [A("morso", "1d6")], "caratteristiche": {"for": 4, "des": -2, "cos": 2}}),
    compagno("cavallo", "Horse", "Cavallo", "grande", {"terra": 10}, 4, [A("morso", "1d4"), A("zoccolo", "1d6", numero=2, secondario=True)], [16, 13, 15, 2, 12, 6], [VC, FI], 4,
             {"caratteristiche": {"for": 2, "cos": 2}, "qualitaSpeciali": ["addestrato-al-combattimento"]}),
    compagno("pony", "Pony", "Pony", "media", {"terra": 8}, 2, [A("zoccolo", "1d3", numero=2)], [13, 13, 12, 2, 11, 4], [VC, FI], 4,
             {"caratteristiche": {"for": 2, "cos": 2}, "qualitaSpeciali": ["addestrato-al-combattimento"]}),
    compagno("squalo", "Shark", "Squalo", "piccola", {"nuotare": 12}, 4, [A("morso", "1d4")], [13, 15, 15, 1, 12, 2], [VC, FI], 4,
             {"taglia": "media", "attacchi": [A("morso", "1d6")], "caratteristiche": {"for": 4, "des": -2, "cos": 2}, "qualitaSpeciali": ["percezione-cieca"]}),
    compagno("serpente-costrittore", "Snake, constrictor", "Serpente costrittore", "media", {"terra": 4, "scalare": 4, "nuotare": 4}, 2, [A("morso", "1d3")], [15, 17, 13, 1, 12, 2], ["afferrare", VC, FI], 4,
             {"taglia": "grande", "armaturaNaturale": 1, "attacchi": [A("morso", "1d4")], "caratteristiche": {"for": 8, "des": -2, "cos": 4}, "qualitaSpeciali": ["stritolare 1d4"]}),
    compagno("vipera", "Snake, viper", "Vipera", "piccola", {"terra": 4, "scalare": 4, "nuotare": 4}, 2, [A("morso", "1d3", speciale="veleno")], [8, 17, 11, 1, 12, 2], ["veleno: 1 Cos per round per 6 round, CD basata sulla Costituzione", VC, FI], 4,
             {"taglia": "media", "attacchi": [A("morso", "1d4", speciale="veleno")], "caratteristiche": {"for": 4, "des": -2, "cos": 2}}),
    compagno("lupo", "Wolf", "Lupo", "media", {"terra": 10}, 2, [A("morso", "1d6", speciale="sbilanciare")], [13, 15, 15, 2, 12, 6], [VC, FI], 7,
             {"taglia": "grande", "armaturaNaturale": 2, "attacchi": [A("morso", "1d8", speciale="sbilanciare")], "caratteristiche": {"for": 8, "des": -2, "cos": 4}}),
]
COMPAGNI_RANGER = ["tasso", "uccello", "cammello", "piccolo-felino", "cane", "cavallo", "pony", "serpente-costrittore", "vipera", "lupo"]

# ---------------------------------------------------------------- famigli
FAMIGLI = [
    {"id": i, "nome": n(en, it), "fonte": CORE, "bonus": testo, "effetti": eff}
    for i, en, it, testo, eff in [
        ("pipistrello", "Bat", "Pipistrello", "Master gains +3 on Fly checks.", [{"tipo": "modificatore", "a": "volare", "valore": 3}]),
        ("gatto", "Cat", "Gatto", "Master gains +3 on Stealth checks.", [{"tipo": "modificatore", "a": "furtivita", "valore": 3}]),
        ("falco", "Hawk", "Falco", "Master gains +3 on sight-based Perception checks in bright light.", [{"tipo": "modificatore", "a": "percezione", "valore": 3, "quando": "luce-intensa-vista"}]),
        ("lucertola", "Lizard", "Lucertola", "Master gains +3 on Climb checks.", [{"tipo": "modificatore", "a": "scalare", "valore": 3}]),
        ("scimmietta", "Monkey", "Scimmietta", "Master gains +3 on Acrobatics checks.", [{"tipo": "modificatore", "a": "acrobazia", "valore": 3}]),
        ("gufo", "Owl", "Gufo", "Master gains +3 on sight-based Perception checks in shadows or darkness.", [{"tipo": "modificatore", "a": "percezione", "valore": 3, "quando": "ombra-o-buio-vista"}]),
        ("ratto", "Rat", "Ratto", "Master gains +2 on Fortitude saves.", [{"tipo": "modificatore", "a": "tempra", "valore": 2}]),
        ("corvo", "Raven", "Corvo", "Master gains +3 on Appraise checks; the raven speaks one language.", [{"tipo": "modificatore", "a": "valutare", "valore": 3}]),
        ("rospo", "Toad", "Rospo", "Master gains +3 hit points.", [{"tipo": "regola", "id": "pf-extra", "valore": 3}]),
        ("vipera", "Viper", "Vipera", "Master gains +3 on Bluff checks.", [{"tipo": "modificatore", "a": "raggirare", "valore": 3}]),
        ("donnola", "Weasel", "Donnola", "Master gains +2 on Reflex saves.", [{"tipo": "modificatore", "a": "riflessi", "valore": 2}]),
    ]
]
TABELLA_FAMIGLIO = [
    {"livelliPadrone": [1, 2], "armaturaNaturale": 1, "int": 6, "speciale": ["allerta", "eludere-migliorato", "condividere-incantesimi", "legame-empatico"]},
    {"livelliPadrone": [3, 4], "armaturaNaturale": 2, "int": 7, "speciale": ["consegnare-incantesimi-a-contatto"]},
    {"livelliPadrone": [5, 6], "armaturaNaturale": 3, "int": 8, "speciale": ["parlare-con-il-padrone"]},
    {"livelliPadrone": [7, 8], "armaturaNaturale": 4, "int": 9, "speciale": ["parlare-con-animali-della-sua-specie"]},
    {"livelliPadrone": [9, 10], "armaturaNaturale": 5, "int": 10, "speciale": []},
    {"livelliPadrone": [11, 12], "armaturaNaturale": 6, "int": 11, "speciale": ["resistenza-agli-incantesimi (livello del padrone + 5)"]},
    {"livelliPadrone": [13, 14], "armaturaNaturale": 7, "int": 12, "speciale": ["scrutare-sul-famiglio (1/giorno)"]},
    {"livelliPadrone": [15, 16], "armaturaNaturale": 8, "int": 13, "speciale": []},
    {"livelliPadrone": [17, 18], "armaturaNaturale": 9, "int": 14, "speciale": []},
    {"livelliPadrone": [19, 20], "armaturaNaturale": 10, "int": 15, "speciale": []},
]

if __name__ == "__main__":
    salva("domini.json", {"domini": DOMINI, "dominiDruido": DOMINI_DRUIDO,
                          "nota": "Gli incantesimi rimandano agli id di incantesimi.json; limite = restrizione del dominio"})
    salva("stirpi.json", STIRPI)
    salva("scuole-arcane.json", SCUOLE)
    salva("poteri-ira.json", POTERI_IRA)
    salva("talenti-ladro.json", TALENTI_LADRO)
    salva("compagni-animali.json", {"tabella": TABELLA_COMPAGNO, "compagni": COMPAGNI, "compagniRanger": COMPAGNI_RANGER,
                                    "nota": "Il ratto crudele, tra i compagni del ranger, ha le statistiche nel Bestiario: arriva con il database mostri"})
    salva("famigli.json", {"tabella": TABELLA_FAMIGLIO, "famigli": FAMIGLI})
    print(f"opzioni: {len(DOMINI)} domini, {len(STIRPI)} stirpi, {len(SCUOLE)} scuole, {len(POTERI_IRA)} poteri d'ira, "
          f"{len(TALENTI_LADRO)} talenti del ladro, {len(COMPAGNI)} compagni, {len(FAMIGLI)} famigli")
