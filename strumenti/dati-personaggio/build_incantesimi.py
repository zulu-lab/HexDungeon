"""Incantesimi, parte A: indice completo degli incantesimi del Core Rulebook, livelli 0-9, tutte le classi.
Liste per classe dal PRD ufficiale Paizo (legacy.aonprd.com, 17-12-2026). Le scuole vengono dalle liste del
mago/stregone, divise per scuola; per gli incantesimi divini e del bardo assenti da quelle liste sono indicate qui.
Statistiche complete ed effetti arrivano nella parte B, per gli incantesimi scelti per l'MVP."""
from build_base import salva, CORE
from incantesimi_util import slug


def L(testo):
    """Separa i nomi con ';' (alcuni nomi contengono virgole, come 'Restoration, Lesser')."""
    out = []
    for nome in [x.strip() for x in testo.split(";") if x.strip()]:
        if "Chaos/Evil/Good/Law" in nome:
            out += [nome.replace("Chaos/Evil/Good/Law", a) for a in ("Chaos", "Evil", "Good", "Law")]
        elif "Chaos/Evil" in nome:
            out += [nome.replace("Chaos/Evil", a) for a in ("Chaos", "Evil")]
        else:
            out.append(nome)
    return out


LISTE = {
    "bardo": {
        0: L("Dancing Lights; Daze; Detect Magic; Flare; Ghost Sound; Know Direction; Light; Lullaby; Mage Hand; Mending; Message; Open/Close; Prestidigitation; Read Magic; Resistance; Summon Instrument"),
        1: L("Alarm; Animate Rope; Cause Fear; Charm Person; Comprehend Languages; Confusion, Lesser; Cure Light Wounds; Detect Secret Doors; Disguise Self; Erase; Expeditious Retreat; Feather Fall; Grease; Hideous Laughter; Hypnotism; Identify; Magic Aura; Magic Mouth; Obscure Object; Remove Fear; Silent Image; Sleep; Summon Monster I; Undetectable Alignment; Unseen Servant; Ventriloquism"),
        2: L("Alter Self; Animal Messenger; Animal Trance; Blindness/Deafness; Blur; Calm Emotions; Cat's Grace; Cure Moderate Wounds; Darkness; Daze Monster; Delay Poison; Detect Thoughts; Eagle's Splendor; Enthrall; Fox's Cunning; Glitterdust; Heroism; Hold Person; Hypnotic Pattern; Invisibility; Locate Object; Minor Image; Mirror Image; Misdirection; Pyrotechnics; Rage; Scare; Shatter; Silence; Sound Burst; Suggestion; Summon Monster II; Summon Swarm; Tongues; Whispering Wind"),
        3: L("Blink; Charm Monster; Clairaudience/Clairvoyance; Confusion; Crushing Despair; Cure Serious Wounds; Daylight; Deep Slumber; Dispel Magic; Displacement; Fear; Gaseous Form; Geas, Lesser; Glibness; Good Hope; Haste; Illusory Script; Invisibility Sphere; Major Image; Phantom Steed; Remove Curse; Scrying; Sculpt Sound; Secret Page; See Invisibility; Sepia Snake Sigil; Slow; Speak with Animals; Summon Monster III; Tiny Hut"),
        4: L("Break Enchantment; Cure Critical Wounds; Detect Scrying; Dimension Door; Dominate Person; Freedom of Movement; Hallucinatory Terrain; Hold Monster; Invisibility, Greater; Legend Lore; Locate Creature; Modify Memory; Neutralize Poison; Rainbow Pattern; Repel Vermin; Secure Shelter; Shadow Conjuration; Shout; Speak with Plants; Summon Monster IV; Zone of Silence"),
        5: L("Cure Light Wounds, Mass; Dispel Magic, Greater; Dream; False Vision; Heroism, Greater; Mind Fog; Mirage Arcana; Mislead; Nightmare; Persistent Image; Seeming; Shadow Evocation; Shadow Walk; Song of Discord; Suggestion, Mass; Summon Monster V"),
        6: L("Analyze Dweomer; Animate Objects; Cat's Grace, Mass; Charm Monster, Mass; Cure Moderate Wounds, Mass; Eagle's Splendor, Mass; Eyebite; Find the Path; Fox's Cunning, Mass; Geas/Quest; Heroes' Feast; Irresistible Dance; Permanent Image; Programmed Image; Project Image; Scrying, Greater; Shout, Greater; Summon Monster VI; Sympathetic Vibration; Veil"),
    },
    "chierico": {
        0: L("Bleed; Create Water; Detect Magic; Detect Poison; Guidance; Light; Mending; Purify Food and Drink; Read Magic; Resistance; Stabilize; Virtue"),
        1: L("Bane; Bless; Bless Water; Cause Fear; Command; Comprehend Languages; Cure Light Wounds; Curse Water; Deathwatch; Detect Chaos/Evil/Good/Law; Detect Undead; Divine Favor; Doom; Endure Elements; Entropic Shield; Hide from Undead; Inflict Light Wounds; Magic Stone; Magic Weapon; Obscuring Mist; Protection from Chaos/Evil/Good/Law; Remove Fear; Sanctuary; Shield of Faith; Summon Monster I"),
        2: L("Aid; Align Weapon; Augury; Bear's Endurance; Bull's Strength; Calm Emotions; Consecrate; Cure Moderate Wounds; Darkness; Death Knell; Delay Poison; Desecrate; Eagle's Splendor; Enthrall; Find Traps; Gentle Repose; Hold Person; Inflict Moderate Wounds; Make Whole; Owl's Wisdom; Remove Paralysis; Resist Energy; Restoration, Lesser; Shatter; Shield Other; Silence; Sound Burst; Spiritual Weapon; Status; Summon Monster II; Undetectable Alignment; Zone of Truth"),
        3: L("Animate Dead; Bestow Curse; Blindness/Deafness; Contagion; Continual Flame; Create Food and Water; Cure Serious Wounds; Daylight; Deeper Darkness; Dispel Magic; Glyph of Warding; Helping Hand; Inflict Serious Wounds; Invisibility Purge; Locate Object; Magic Circle against Chaos/Evil/Good/Law; Magic Vestment; Meld into Stone; Obscure Object; Prayer; Protection from Energy; Remove Blindness/Deafness; Remove Curse; Remove Disease; Searing Light; Speak with Dead; Stone Shape; Summon Monster III; Water Breathing; Water Walk; Wind Wall"),
        4: L("Air Walk; Chaos Hammer; Control Water; Cure Critical Wounds; Death Ward; Dimensional Anchor; Discern Lies; Dismissal; Divination; Divine Power; Freedom of Movement; Giant Vermin; Holy Smite; Imbue with Spell Ability; Inflict Critical Wounds; Magic Weapon, Greater; Neutralize Poison; Order's Wrath; Planar Ally, Lesser; Poison; Repel Vermin; Restoration; Sending; Spell Immunity; Summon Monster IV; Tongues; Unholy Blight"),
        5: L("Atonement; Break Enchantment; Breath of Life; Command, Greater; Commune; Cure Light Wounds, Mass; Dispel Chaos/Evil/Good/Law; Disrupting Weapon; Flame Strike; Hallow; Inflict Light Wounds, Mass; Insect Plague; Mark of Justice; Plane Shift; Raise Dead; Righteous Might; Scrying; Slay Living; Spell Resistance; Summon Monster V; Symbol of Pain; Symbol of Sleep; True Seeing; Unhallow; Wall of Stone"),
        6: L("Animate Objects; Antilife Shell; Banishment; Bear's Endurance, Mass; Blade Barrier; Bull's Strength, Mass; Create Undead; Cure Moderate Wounds, Mass; Dispel Magic, Greater; Eagle's Splendor, Mass; Find the Path; Forbiddance; Geas/Quest; Glyph of Warding, Greater; Harm; Heal; Heroes' Feast; Inflict Moderate Wounds, Mass; Owl's Wisdom, Mass; Planar Ally; Summon Monster VI; Symbol of Fear; Symbol of Persuasion; Undeath to Death; Wind Walk; Word of Recall"),
        7: L("Blasphemy; Control Weather; Cure Serious Wounds, Mass; Destruction; Dictum; Ethereal Jaunt; Holy Word; Inflict Serious Wounds, Mass; Refuge; Regenerate; Repulsion; Restoration, Greater; Resurrection; Scrying, Greater; Summon Monster VII; Symbol of Stunning; Symbol of Weakness; Word of Chaos"),
        8: L("Antimagic Field; Cloak of Chaos; Create Greater Undead; Cure Critical Wounds, Mass; Dimensional Lock; Discern Location; Earthquake; Fire Storm; Holy Aura; Inflict Critical Wounds, Mass; Planar Ally, Greater; Shield of Law; Spell Immunity, Greater; Summon Monster VIII; Symbol of Death; Symbol of Insanity; Unholy Aura"),
        9: L("Astral Projection; Energy Drain; Etherealness; Gate; Heal, Mass; Implosion; Miracle; Soul Bind; Storm of Vengeance; Summon Monster IX; True Resurrection"),
    },
    "druido": {
        0: L("Create Water; Detect Magic; Detect Poison; Flare; Guidance; Know Direction; Light; Mending; Purify Food and Drink; Read Magic; Resistance; Stabilize; Virtue"),
        1: L("Calm Animals; Charm Animal; Cure Light Wounds; Detect Animals or Plants; Detect Snares and Pits; Endure Elements; Entangle; Faerie Fire; Goodberry; Hide from Animals; Jump; Longstrider; Magic Fang; Magic Stone; Obscuring Mist; Pass without Trace; Produce Flame; Shillelagh; Speak with Animals; Summon Nature's Ally I"),
        2: L("Animal Messenger; Animal Trance; Barkskin; Bear's Endurance; Bull's Strength; Cat's Grace; Chill Metal; Delay Poison; Fire Trap; Flame Blade; Flaming Sphere; Fog Cloud; Gust of Wind; Heat Metal; Hold Animal; Owl's Wisdom; Reduce Animal; Resist Energy; Restoration, Lesser; Soften Earth and Stone; Spider Climb; Summon Nature's Ally II; Summon Swarm; Tree Shape; Warp Wood; Wood Shape"),
        3: L("Call Lightning; Contagion; Cure Moderate Wounds; Daylight; Diminish Plants; Dominate Animal; Magic Fang, Greater; Meld into Stone; Neutralize Poison; Plant Growth; Poison; Protection from Energy; Quench; Remove Disease; Sleet Storm; Snare; Speak with Plants; Spike Growth; Stone Shape; Summon Nature's Ally III; Water Breathing; Wind Wall"),
        4: L("Air Walk; Antiplant Shell; Blight; Command Plants; Control Water; Cure Serious Wounds; Dispel Magic; Flame Strike; Freedom of Movement; Giant Vermin; Ice Storm; Reincarnate; Repel Vermin; Rusting Grasp; Scrying; Spike Stones; Summon Nature's Ally IV"),
        5: L("Animal Growth; Atonement; Awaken; Baleful Polymorph; Call Lightning Storm; Commune with Nature; Control Winds; Cure Critical Wounds; Death Ward; Hallow; Insect Plague; Stoneskin; Summon Nature's Ally V; Transmute Mud to Rock; Transmute Rock to Mud; Tree Stride; Unhallow; Wall of Fire; Wall of Thorns"),
        6: L("Antilife Shell; Bear's Endurance, Mass; Bull's Strength, Mass; Cat's Grace, Mass; Cure Light Wounds, Mass; Dispel Magic, Greater; Find the Path; Fire Seeds; Ironwood; Liveoak; Move Earth; Owl's Wisdom, Mass; Repel Wood; Spellstaff; Stone Tell; Summon Nature's Ally VI; Transport via Plants; Wall of Stone"),
        # La pagina letta è troncata all'inizio del 7° livello: i primi cinque nomi vengono dal Core Rulebook.
        7: L("Animate Plants; Changestaff; Control Weather; Creeping Doom; Cure Moderate Wounds, Mass; Fire Storm; Heal; Scrying, Greater; Summon Nature's Ally VII; Sunbeam; Transmute Metal to Wood; True Seeing; Wind Walk"),
        8: L("Animal Shapes; Control Plants; Cure Serious Wounds, Mass; Earthquake; Finger of Death; Repel Metal or Stone; Reverse Gravity; Summon Nature's Ally VIII; Sunburst; Whirlwind; Word of Recall"),
        9: L("Antipathy; Cure Critical Wounds, Mass; Elemental Swarm; Foresight; Regenerate; Shambler; Shapechange; Storm of Vengeance; Summon Nature's Ally IX; Sympathy"),
    },
    "paladino": {
        1: L("Bless; Bless Water; Bless Weapon; Create Water; Cure Light Wounds; Detect Poison; Detect Undead; Divine Favor; Endure Elements; Magic Weapon; Protection from Chaos/Evil; Read Magic; Resistance; Restoration, Lesser; Virtue"),
        2: L("Bull's Strength; Delay Poison; Eagle's Splendor; Owl's Wisdom; Remove Paralysis; Resist Energy; Shield Other; Undetectable Alignment; Zone of Truth"),
        3: L("Cure Moderate Wounds; Daylight; Discern Lies; Dispel Magic; Heal Mount; Magic Circle against Chaos/Evil; Magic Weapon, Greater; Prayer; Remove Blindness/Deafness; Remove Curse"),
        4: L("Break Enchantment; Cure Serious Wounds; Death Ward; Dispel Chaos; Dispel Evil; Holy Sword; Mark of Justice; Neutralize Poison; Restoration"),
    },
    "ranger": {
        1: L("Alarm; Animal Messenger; Calm Animals; Charm Animal; Delay Poison; Detect Animals or Plants; Detect Poison; Detect Snares and Pits; Endure Elements; Entangle; Hide from Animals; Jump; Longstrider; Magic Fang; Pass without Trace; Read Magic; Resist Energy; Speak with Animals; Summon Nature's Ally I"),
        2: L("Barkskin; Bear's Endurance; Cat's Grace; Cure Light Wounds; Hold Animal; Owl's Wisdom; Protection from Energy; Snare; Speak with Plants; Spike Growth; Summon Nature's Ally II; Wind Wall"),
        3: L("Command Plants; Cure Moderate Wounds; Darkvision; Diminish Plants; Magic Fang, Greater; Neutralize Poison; Plant Growth; Reduce Animal; Remove Disease; Repel Vermin; Summon Nature's Ally III; Tree Shape; Water Walk"),
        4: L("Animal Growth; Commune with Nature; Cure Serious Wounds; Freedom of Movement; Nondetection; Summon Nature's Ally IV; Tree Stride"),
    },
}

# Mago/stregone: livello -> scuola -> nomi
MAGO = {
    0: {"abiurazione": "Resistance", "evocazione": "Acid Splash", "divinazione": "Detect Magic; Detect Poison; Read Magic",
        "ammaliamento": "Daze", "invocazione": "Dancing Lights; Flare; Light; Ray of Frost", "illusione": "Ghost Sound",
        "necromanzia": "Bleed; Disrupt Undead; Touch of Fatigue", "trasmutazione": "Mage Hand; Mending; Message; Open/Close",
        "universale": "Arcane Mark; Prestidigitation"},
    1: {"abiurazione": "Alarm; Endure Elements; Hold Portal; Protection from Chaos/Evil/Good/Law; Shield",
        "evocazione": "Grease; Mage Armor; Mount; Obscuring Mist; Summon Monster I; Unseen Servant",
        "divinazione": "Comprehend Languages; Detect Secret Doors; Detect Undead; Identify; True Strike",
        "ammaliamento": "Charm Person; Hypnotism; Sleep",
        "invocazione": "Burning Hands; Floating Disk; Magic Missile; Shocking Grasp",
        "illusione": "Color Spray; Disguise Self; Magic Aura; Silent Image; Ventriloquism",
        "necromanzia": "Cause Fear; Chill Touch; Ray of Enfeeblement",
        "trasmutazione": "Animate Rope; Enlarge Person; Erase; Expeditious Retreat; Feather Fall; Jump; Magic Weapon; Reduce Person"},
    2: {"abiurazione": "Arcane Lock; Obscure Object; Protection from Arrows; Resist Energy",
        "evocazione": "Acid Arrow; Fog Cloud; Glitterdust; Summon Monster II; Summon Swarm; Web",
        "divinazione": "Detect Thoughts; Locate Object; See Invisibility",
        "ammaliamento": "Daze Monster; Hideous Laughter; Touch of Idiocy",
        "invocazione": "Continual Flame; Darkness; Flaming Sphere; Gust of Wind; Scorching Ray; Shatter",
        "illusione": "Blur; Hypnotic Pattern; Invisibility; Magic Mouth; Minor Image; Mirror Image; Misdirection; Phantom Trap",
        "necromanzia": "Blindness/Deafness; Command Undead; False Life; Ghoul Touch; Scare; Spectral Hand",
        "trasmutazione": "Alter Self; Bear's Endurance; Bull's Strength; Cat's Grace; Darkvision; Eagle's Splendor; Fox's Cunning; Knock; Levitate; Make Whole; Owl's Wisdom; Pyrotechnics; Rope Trick; Spider Climb; Whispering Wind"},
    3: {"abiurazione": "Dispel Magic; Explosive Runes; Magic Circle against Chaos/Evil/Good/Law; Nondetection; Protection from Energy",
        "evocazione": "Phantom Steed; Sepia Snake Sigil; Sleet Storm; Stinking Cloud; Summon Monster III",
        "divinazione": "Arcane Sight; Clairaudience/Clairvoyance; Tongues",
        "ammaliamento": "Deep Slumber; Heroism; Hold Person; Rage; Suggestion",
        "invocazione": "Daylight; Fireball; Lightning Bolt; Tiny Hut; Wind Wall",
        "illusione": "Displacement; Illusory Script; Invisibility Sphere; Major Image",
        "necromanzia": "Gentle Repose; Halt Undead; Ray of Exhaustion; Vampiric Touch",
        "trasmutazione": "Beast Shape I; Blink; Flame Arrow; Fly; Gaseous Form; Haste; Keen Edge; Magic Weapon, Greater; Secret Page; Shrink Item; Slow; Water Breathing"},
    4: {"abiurazione": "Dimensional Anchor; Fire Trap; Globe of Invulnerability, Lesser; Remove Curse; Stoneskin",
        "evocazione": "Black Tentacles; Dimension Door; Minor Creation; Secure Shelter; Solid Fog; Summon Monster IV",
        "divinazione": "Arcane Eye; Detect Scrying; Locate Creature; Scrying",
        "ammaliamento": "Charm Monster; Confusion; Crushing Despair; Geas, Lesser",
        "invocazione": "Fire Shield; Ice Storm; Resilient Sphere; Shout; Wall of Fire; Wall of Ice",
        "illusione": "Hallucinatory Terrain; Illusory Wall; Invisibility, Greater; Phantasmal Killer; Rainbow Pattern; Shadow Conjuration",
        "necromanzia": "Animate Dead; Bestow Curse; Contagion; Enervation; Fear",
        "trasmutazione": "Beast Shape II; Elemental Body I; Enlarge Person, Mass; Mnemonic Enhancer; Reduce Person, Mass; Stone Shape"},
    5: {"abiurazione": "Break Enchantment; Dismissal; Mage's Private Sanctum",
        "evocazione": "Cloudkill; Mage's Faithful Hound; Major Creation; Planar Binding, Lesser; Secret Chest; Summon Monster V; Teleport; Wall of Stone",
        "divinazione": "Contact Other Plane; Prying Eyes; Telepathic Bond",
        "ammaliamento": "Dominate Person; Feeblemind; Hold Monster; Mind Fog; Symbol of Sleep",
        "invocazione": "Cone of Cold; Interposing Hand; Sending; Wall of Force",
        "illusione": "Dream; False Vision; Mirage Arcana; Nightmare; Persistent Image; Seeming; Shadow Evocation",
        "necromanzia": "Blight; Magic Jar; Symbol of Pain; Waves of Fatigue",
        "trasmutazione": "Animal Growth; Baleful Polymorph; Beast Shape III; Elemental Body II; Fabricate; Overland Flight; Passwall; Plant Shape I; Polymorph; Telekinesis; Transmute Mud to Rock; Transmute Rock to Mud",
        "universale": "Permanency"},
    6: {"abiurazione": "Antimagic Field; Dispel Magic, Greater; Globe of Invulnerability; Guards and Wards; Repulsion",
        "evocazione": "Acid Fog; Planar Binding; Summon Monster VI; Wall of Iron",
        "divinazione": "Analyze Dweomer; Legend Lore; True Seeing",
        "ammaliamento": "Geas/Quest; Heroism, Greater; Suggestion, Mass; Symbol of Persuasion",
        "invocazione": "Chain Lightning; Contingency; Forceful Hand; Freezing Sphere",
        "illusione": "Mislead; Permanent Image; Programmed Image; Shadow Walk; Veil",
        "necromanzia": "Circle of Death; Create Undead; Eyebite; Symbol of Fear; Undeath to Death",
        "trasmutazione": "Bear's Endurance, Mass; Beast Shape IV; Bull's Strength, Mass; Cat's Grace, Mass; Control Water; Disintegrate; Eagle's Splendor, Mass; Elemental Body III; Flesh to Stone; Form of the Dragon I; Fox's Cunning, Mass; Mage's Lucubration; Move Earth; Owl's Wisdom, Mass; Plant Shape II; Stone to Flesh; Transformation"},
    7: {"abiurazione": "Banishment; Sequester; Spell Turning",
        "evocazione": "Instant Summons; Mage's Magnificent Mansion; Phase Door; Plane Shift; Summon Monster VII; Teleport, Greater; Teleport Object",
        "divinazione": "Arcane Sight, Greater; Scrying, Greater; Vision",
        "ammaliamento": "Hold Person, Mass; Insanity; Power Word Blind; Symbol of Stunning",
        "invocazione": "Delayed Blast Fireball; Forcecage; Grasping Hand; Mage's Sword; Prismatic Spray",
        "illusione": "Invisibility, Mass; Project Image; Shadow Conjuration, Greater; Simulacrum",
        "necromanzia": "Control Undead; Finger of Death; Symbol of Weakness; Waves of Exhaustion",
        "trasmutazione": "Control Weather; Elemental Body IV; Ethereal Jaunt; Form of the Dragon II; Giant Form I; Plant Shape III; Polymorph, Greater; Reverse Gravity; Statue",
        "universale": "Limited Wish"},
    8: {"abiurazione": "Dimensional Lock; Mind Blank; Prismatic Wall; Protection from Spells",
        "evocazione": "Incendiary Cloud; Maze; Planar Binding, Greater; Summon Monster VIII; Trap the Soul",
        "divinazione": "Discern Location; Moment of Prescience; Prying Eyes, Greater",
        "ammaliamento": "Antipathy; Binding; Charm Monster, Mass; Demand; Irresistible Dance; Power Word Stun; Symbol of Insanity; Sympathy",
        "invocazione": "Clenched Fist; Polar Ray; Shout, Greater; Sunburst; Telekinetic Sphere",
        "illusione": "Scintillating Pattern; Screen; Shadow Evocation, Greater",
        "necromanzia": "Clone; Create Greater Undead; Horrid Wilting; Symbol of Death",
        "trasmutazione": "Form of the Dragon III; Giant Form II; Iron Body; Polymorph Any Object; Temporal Stasis"},
    9: {"abiurazione": "Freedom; Imprisonment; Mage's Disjunction; Prismatic Sphere",
        "evocazione": "Gate; Refuge; Summon Monster IX; Teleportation Circle",
        "divinazione": "Foresight",
        "ammaliamento": "Dominate Monster; Hold Monster, Mass; Power Word Kill",
        "invocazione": "Crushing Hand; Meteor Swarm",
        "illusione": "Shades; Weird",
        "necromanzia": "Astral Projection; Energy Drain; Soul Bind; Wail of the Banshee",
        "trasmutazione": "Etherealness; Shapechange; Time Stop",
        "universale": "Wish"},
}

# Scuole degli incantesimi che non compaiono nelle liste del mago/stregone
ALTRE_SCUOLE = {
    "abiurazione": "Remove Fear; Undetectable Alignment; Freedom of Movement; Repel Vermin; Entropic Shield; Hide from Undead; Sanctuary; Shield of Faith; Shield Other; Glyph of Warding; Spell Immunity; Atonement; Dispel Chaos/Evil/Good/Law; Spell Resistance; Antilife Shell; Forbiddance; Glyph of Warding, Greater; Cloak of Chaos; Holy Aura; Shield of Law; Spell Immunity, Greater; Unholy Aura; Hide from Animals; Antiplant Shell; Repel Metal or Stone",
    "evocazione": "Summon Instrument; Cure Light Wounds; Cure Moderate Wounds; Cure Serious Wounds; Cure Critical Wounds; Cure Light Wounds, Mass; Cure Moderate Wounds, Mass; Cure Serious Wounds, Mass; Cure Critical Wounds, Mass; Delay Poison; Neutralize Poison; Create Water; Stabilize; Remove Paralysis; Restoration, Lesser; Restoration; Restoration, Greater; Create Food and Water; Remove Blindness/Deafness; Remove Disease; Planar Ally, Lesser; Planar Ally; Planar Ally, Greater; Breath of Life; Insect Plague; Raise Dead; Heal; Heal, Mass; Heroes' Feast; Word of Recall; Regenerate; Resurrection; True Resurrection; Storm of Vengeance; Summon Nature's Ally I; Summon Nature's Ally II; Summon Nature's Ally III; Summon Nature's Ally IV; Summon Nature's Ally V; Summon Nature's Ally VI; Summon Nature's Ally VII; Summon Nature's Ally VIII; Summon Nature's Ally IX; Tree Stride; Wall of Thorns; Fire Seeds; Transport via Plants; Creeping Doom; Elemental Swarm; Shambler; Heal Mount",
    "divinazione": "Know Direction; Guidance; Detect Chaos/Evil/Good/Law; Augury; Find Traps; Status; Discern Lies; Divination; Commune; Find the Path; Speak with Animals; Speak with Plants; Detect Animals or Plants; Detect Snares and Pits; Commune with Nature; Stone Tell",
    "ammaliamento": "Lullaby; Animal Messenger; Animal Trance; Calm Emotions; Enthrall; Good Hope; Modify Memory; Song of Discord; Bane; Bless; Command; Command, Greater; Aid; Zone of Truth; Prayer; Calm Animals; Charm Animal; Hold Animal; Dominate Animal; Confusion, Lesser",
    "invocazione": "Sound Burst; Sympathetic Vibration; Divine Favor; Consecrate; Desecrate; Spiritual Weapon; Helping Hand; Invisibility Purge; Searing Light; Chaos Hammer; Divine Power; Holy Smite; Imbue with Spell Ability; Order's Wrath; Unholy Blight; Flame Strike; Hallow; Unhallow; Blade Barrier; Blasphemy; Dictum; Holy Word; Word of Chaos; Earthquake; Fire Storm; Implosion; Miracle; Faerie Fire; Produce Flame; Flame Blade; Call Lightning; Call Lightning Storm; Sunbeam; Whirlwind; Holy Sword; Deeper Darkness",
    "illusione": "Silence; Zone of Silence",
    "necromanzia": "Deathwatch; Doom; Inflict Light Wounds; Inflict Moderate Wounds; Inflict Serious Wounds; Inflict Critical Wounds; Inflict Light Wounds, Mass; Inflict Moderate Wounds, Mass; Inflict Serious Wounds, Mass; Inflict Critical Wounds, Mass; Death Knell; Speak with Dead; Death Ward; Poison; Mark of Justice; Slay Living; Harm; Destruction",
    "trasmutazione": "Glibness; Sculpt Sound; Purify Food and Drink; Virtue; Bless Water; Curse Water; Magic Stone; Align Weapon; Magic Vestment; Meld into Stone; Water Walk; Air Walk; Giant Vermin; Disrupting Weapon; Righteous Might; Animate Objects; Wind Walk; Entangle; Goodberry; Longstrider; Magic Fang; Magic Fang, Greater; Pass without Trace; Shillelagh; Barkskin; Chill Metal; Heat Metal; Reduce Animal; Soften Earth and Stone; Tree Shape; Warp Wood; Wood Shape; Diminish Plants; Plant Growth; Quench; Snare; Spike Growth; Command Plants; Reincarnate; Rusting Grasp; Spike Stones; Awaken; Control Winds; Ironwood; Liveoak; Repel Wood; Spellstaff; Animate Plants; Changestaff; Transmute Metal to Wood; Animal Shapes; Control Plants; Bless Weapon",
}

INCANTESIMI = {}


def aggiungi(nome, classe=None, livello=None, scuola=None):
    i = slug(nome)
    voce = INCANTESIMI.setdefault(i, {"id": i, "nome": {"en": nome, "it": None}, "scuola": None, "livelli": {}, "fonte": CORE})
    if scuola:
        voce["scuola"] = voce["scuola"] or scuola
    if classe:
        voce["livelli"][classe] = livello


for liv, scuole in MAGO.items():
    for scuola, nomi in scuole.items():
        for nome in L(nomi):
            aggiungi(nome, "mago", liv, scuola)
            aggiungi(nome, "stregone", liv)
for classe, livelli in LISTE.items():
    for liv, nomi in livelli.items():
        for nome in nomi:
            aggiungi(nome, classe, liv)
for scuola, nomi in ALTRE_SCUOLE.items():
    for nome in L(nomi):
        if slug(nome) in INCANTESIMI:
            aggiungi(nome, scuola=scuola)
        else:
            raise SystemExit(f"Scuola assegnata a un incantesimo che non è in nessuna lista: {nome}")

from build_incantesimi_mvp import DETTAGLI
for i, d in DETTAGLI.items():
    if i not in INCANTESIMI:
        raise SystemExit(f"Scheda per un incantesimo che non è nell'indice: {i}")
    INCANTESIMI[i].update(d)
for v in INCANTESIMI.values():
    v["scheda"] = "completa" if v["id"] in DETTAGLI else "indice"

ORDINE_CLASSI = ["bardo", "chierico", "druido", "paladino", "ranger", "stregone", "mago"]
for v in INCANTESIMI.values():
    v["livelli"] = {c: v["livelli"][c] for c in ORDINE_CLASSI if c in v["livelli"]}
ELENCO = sorted(INCANTESIMI.values(), key=lambda v: v["id"])

if __name__ == "__main__":
    salva("incantesimi.json", {
        "nota": "Indice del Core Rulebook con id dal nome inglese. scheda = completa per gli incantesimi dell'MVP (statistiche ed effetti verificati), indice per gli altri.",
        "incantesimi": ELENCO})
    per_livello = {}
    for v in ELENCO:
        m = min(v["livelli"].values())
        per_livello[m] = per_livello.get(m, 0) + 1
    print(f"incantesimi: {len(ELENCO)} (per livello minimo: {dict(sorted(per_livello.items()))})")
