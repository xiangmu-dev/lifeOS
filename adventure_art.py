"""Original pixel sprites for the adventure screen and the desktop companion."""
from itertools import groupby


def equipped(p):
    slots = p.get('equipment', {})
    return tuple(slots.get(key, '') for key in ('weapon', 'armor', 'charm'))


# Uppercase pixels keep metal, gemstones and fur independent of coat markings.
PET_PALETTE = {
    'K': '#272039', 'W': '#fffbe7', 'Y': '#ffdc74', 'O': '#e9873e',
    'B': '#9a4540', 'M': '#78f4d1', 'G': '#218e89', 'T': '#184e66',
    'I': '#93eaff', 'A': '#5695e7', 'V': '#524790', 'P': '#c1adff',
    'R': '#f76a59', 'S': '#ffac78',
}

# The companion's small sprites fit around its paws, shoulders and tail.
_WEAPONS = {
    'bronze_blade': (
        'KKK', 'KWYK', 'KYOYK', '.KOOYK', '..KOOYK', '...KOOYK.K',
        '....KOOKKYK', '.....KKMGK', '....KYKGKK', '.....KKKOBK', '........KK',
    ),
    'star_blade': (
        'KKK....Y', 'KWIK..YWY', 'KIWIK..Y', '.KAWIK', '..KAWIK.K',
        '...KAWIKYK', '....KAVOK', '....KKYIYK', '...KYKYOOK',
        '....KK.KKVK', '.........KYK',
    ),
    'tide_wand': (
        '..KKK', '.KIWWK', 'KIMGWAK', 'KWIAGAK', 'KAIWWAK', '.KAAKGK',
        '..KKKGYK', '.....KKGK', '.......KGK', '........KOK', '.........KYK',
    ),
}
_ARMOR = {
    'bronze_mail': (
        '..KKKKKKKK', '.KYOOYYOOYK', 'KYOOBYYBOOYK',
        'KBBYOMGOYBBK', '.KKOBYYBOKK', '...KKKKKK',
    ),
    'star_mail': (
        'K.KKKKKKKK.K', 'KKYIPYYPIYKK', 'KIAAVWWVAAIK',
        'KVVYIWWIYVVK', '.KKAVYYVAKK', '...KKKKKK',
    ),
    'cloud_cloak': (
        '..KKKKKKKK', '.KWIIWWIIWK', 'KWWWWYYWWWWK',
        'KIPIAOOAIPIK', '.KKVPIIPVKK', '...KKKKKK',
    ),
}
_CHARMS = {
    'bronze_bell': ('.KKK', '.KOK', 'KYWWK', 'KYYOK', 'KBKBK', '.KKK'),
    'star_bell': ('..K', '.KIK', 'KYWYK', 'KIWIK', '.KAK', '..K'),
    'lucky_fish': ('.KKK', 'KYRYK', '.KRK', 'KYSRK', 'KWKRK', '.KKK'),
}


def dress(stamp, equipment, y, step, side, asleep):
    """Draw under the head and cosmetic accessories, following each pose."""
    weapon, armor, charm = equipment
    if weapon in _WEAPONS:
        blade = _WEAPONS[weapon]
        if side:
            stamp(14, y - 16, *(row.ljust(12, '.')[::-1] for row in blade))
        else:
            stamp(0, y - 13, *blade)
    if armor in _ARMOR:
        stamp(10 if side else 8, y - (8 if side else 6), *_ARMOR[armor])
    if charm in _CHARMS:
        stamp(21 + (0, 1, 0, -1)[step], y - 7 + 2 * asleep, *_CHARMS[charm])


def _mirror(*rows):
    return tuple(half + half[::-1] for half in rows)


def _draw(canvas, sprite, palette, cx, cy, scale, tags):
    """Draw horizontal runs with flush edges, including at non-integer centers."""
    x0 = round(cx - scale * max(map(len, sprite)) / 2)
    top = round(cy - scale * len(sprite) / 2)
    items = []
    for row in sprite:
        left = x0
        for key, pixels in groupby(row):
            right = left + scale * len(list(pixels))
            if key != '.':
                items.append(canvas.create_rectangle(
                    left, top, right, top + scale, outline='', fill=palette[key], tags=tags))
            left = right
        top += scale
    return items


def draw_boss(canvas, boss_id, cx, cy, scale, tags=()):
    sprite, palette = _BOSSES[boss_id]
    return _draw(canvas, sprite, palette, cx, cy, scale, tags)


def draw_item(canvas, item_id, cx, cy, scale, tags=()):
    return _draw(canvas, _ITEMS[item_id], PET_PALETTE, cx, cy, scale, tags)


# Each half ends at the centerline. Mirrored silhouettes leave the transparent
# corners of the arena available for sparks and floating damage numbers.
_BOSSES = {
    'moss': (_mirror(
        '....kk.........',
        '...kysk..kk....',
        '.kkkyskkkysk...',
        '.kykyskkysk....',
        '.koyyssysk..kk.',
        '..kkossok.kkmlk',
        '....kkoskklmmgk',
        '...kkkosskmggmg',
        '..kmlgmookgglmm',
        '.klmmgmgmgmllmm',
        '.kmgkggkmmlmyyl',
        '..kkggkkgmgmsso',
        '..kmgkkdkkggsoo',
        '.klgkkddwykksoo',
        '.kmmgkdkywykoso',
        'klmgggkkddksyso',
        'kmgkmggkksyykkk',
        'kkggkgkgksoyskk',
        '.kmgkmgkgykgsoo',
        '.kgkkgmggkkgmmm',
        '.kksskgmgkgmlgg',
        '..kyskggkkgmgkg',
        '.ksooskdk.kgkkg',
        '.kysyysk...k.km',
        '.kkkkkkk.....kk',
    ), {
        'k': '#203240', 'g': '#287360', 'm': '#65b957', 'l': '#c8ed71',
        's': '#c48c52', 'o': '#825144', 'y': '#ffdc81', 'd': '#392d3e',
        'w': '#fffde6',
    }),
    'ember': (_mirror(
        '..........k....',
        '..k.......krk.k',
        '.krk......kokkr',
        '.krk....k.kyoor',
        'krork..krk.kyyo',
        'koyrk..kok.kwyw',
        'koyorkkyrkkrwyy',
        'krwyrokookrrkyo',
        '.kywyoorkrdkkor',
        'kkoyyorkkdkwwkk',
        'krrowyookdkkkby',
        '.kyroyyorkddyyo',
        '..koyowyorkrroo',
        '.krrowywyookryw',
        '..kooyoywyorkwy',
        '...kkkoyorkkbyy',
        '....korkkkrbkyw',
        '....kk..koyrkby',
        '.......koyrkkor',
        '......korkkkoyo',
        '......kk..koywy',
        '.........krorky',
        '.........kk..ko',
        '............krk',
        '............k.k',
    ), {
        'k': '#45243e', 'd': '#582652', 'b': '#992841', 'r': '#da3c43',
        'o': '#ff8236', 'y': '#ffd256', 'w': '#fff8c5',
    }),
    'tide': (_mirror(
        '............kkk',
        '.........kkkwww',
        '.......kkwwwiii',
        '......kwiiwwwaa',
        '.....kwwiiaaabb',
        '..i.kiwiiaabbba',
        '.iwikiiaabbbaai',
        '..i.kiaabbbaiiw',
        '...kiabbbaaiiwi',
        '...kabbaiipbbki',
        '..kiiaipbkddddk',
        '..kwipbdkwiiddd',
        '..kiipbdkiiiddd',
        '..kapbbdkdddddd',
        '...kwiiipbdkkbw',
        '...kkaaawiiwwii',
        '....kiakbaaggkb',
        '...kipkkkpak.kg',
        '...kirkkarwk.kg',
        '....kwkkark...k',
        '.....kkiak...ki',
        '....kkiakk..kiw',
        '....kwik..k.kik',
        '.....kk..kwk.k.',
        '..........k....',
    ), {
        'k': '#273458', 'd': '#1f2052', 'b': '#4745a0', 'a': '#407ce8',
        'i': '#56e2ed', 'w': '#e2ffff', 'p': '#ae89f8', 'g': '#337bbc',
        'r': '#e797ed',
    }),
    'moon': (_mirror(
        '...........kk..',
        '..p.......kpk..',
        '.pwp......kppkk',
        '..p.......kpwvk',
        '...kkkk....kvpk',
        '..kvppvkk...kk.',
        '.kpvvbbpvk.k..k',
        '.kvbbrbbvvkkpkv',
        'kpbrrrbbbkkrpkv',
        'kvrrrvbrbkrvrpv',
        'kvrvvvbrvkbbvvv',
        'kbvbbrvbkvvbvpp',
        'kbbrbbvkkbbvbvv',
        'kbbrrbbkkbkpkkb',
        'kbkkrrbbkdkwypk',
        'kk..krbkdkkyykd',
        'k...kkkbbkddddd',
        '.....k..kvvpwwp',
        '.......krvbkwwk',
        '......krrkvbkkv',
        '......kk.kvrppv',
        '.........kkvrrv',
        '.........kykbbv',
        '..........k.kkk',
    ), {
        'k': '#251932', 'v': '#7051b0', 'p': '#c296ff', 'w': '#fff2df',
        'b': '#412e6c', 'd': '#241e44', 'r': '#a93976', 'y': '#ffb848',
    }),
}
_ITEMS = {
    'bronze_blade': (
        '...........KKKK',
        '.....M....KWWYK',
        '....MWM..KWWYOK',
        '.....M..KWWYOBK',
        '.......KWYYOBK',
        '..KK..KWYYOBK',
        '..KYKKWYYOBK',
        '..KYYKYYOBK',
        '...KOMKOBK',
        '...KMWGKOK',
        '..KOKGKYYOK',
        '.KBOK.KKYYK',
        'KKOK....KKK',
        'KYK',
        'KKK',
    ),
    'star_blade': (
        '............KKKK',
        '......Y....KWWIK',
        '.....YWY..KWWIAK',
        '......Y..KWWIAVK',
        '........KWWIAVK',
        '..K....KWWIAVK',
        '..KYK.KWWIAVK',
        '..KYWKWWIAVK..I',
        '...KOYKIAVK..IWI',
        '...KKIWKYK....I',
        '..KVKIWWYOK',
        '.KVAKKKOYYK',
        'KOKK...KKYK',
        'KYIYK....KK',
        '.KYK',
        '..K',
    ),
    'bronze_mail': _mirror(
        '...KKK..', '..KYBOKK', '.KYYBBOO', 'KWWYOBBB', 'KYOYOYYO',
        'KOOKYWWW', 'KBBKOYOG', '.KKKBOGM', '...KOBOM', '...KKYOG',
        '...KOBYY', '..KKYOOB', '..KYBBOO', '..KKKKKK',
    ),
    'star_mail': _mirror(
        '...KKK..', 'K.KYVIKK', 'KKYIAAVA', 'KWWIAKKV', 'KYIAKPII',
        'KIVVKAVY', 'KVAKAVVY', '.KKKAYYW', '...KVAYW', '...KKVAY',
        '...KIVVA', '..KKIYKK', '..KYIVAA', '..KAVVVV', '..KKKKKK',
    ),
    'bronze_bell': _mirror(
        '.....KKK', '....KYYO', '..KKKYKK', '.KMMKOOK', '.KGMKKKY',
        '..KKKYYW', '...KYWYY', '..KYWYYO', '..KYYYOY', '..KYOOYO',
        '.KKOOBBB', '.KWWYYYY', '.KKKKKKK', '......KO', '.......K',
    ),
    'star_bell': _mirror(
        '......KK', '.....KYK', '.....KOK', '..Y...KY', '.YWYKKIA',
        '..YKIWWY', '...KWIIY', '...KAIYW', '..KAYYWW', '..KAVYYW',
        '.KVAIVAY', 'KYYIIVVY', '.KKKKKKK', '......KI', '......KK',
    ),
    'tide_wand': (
        '.........KKKK',
        '........KIWWIK',
        '.......KIMWWMAK',
        '......KKWMIIGAKK',
        '......KAWMGGAAIK',
        '...I..KIAIMAAIK',
        '..IWI..KAIWIIAK',
        '...I..KGGKAAKK',
        '.....KMIYOKK..M',
        '....KMGKKOK..MWM',
        '...KMGK..K....M',
        '..KMGK',
        '.KYOK',
        'KGYK',
        'KMK',
        '.K',
    ),
    'cloud_cloak': _mirror(
        '.....KKK', '...KKWII', '..KWWWWI', '.KWIWIII', '.KIIPAKY',
        '..KKVKGY', '..KIAAKK', '..KIAIVA', '.KWIAIVA', '.KIAIAAV',
        '.KAWIAIV', 'KWWIIAAI', 'KIIWWIIP', 'KAAIIIPV', '.KKAAKVV',
        '...KK.KK',
    ),
    'lucky_fish': (
        '.....KKKKK',
        '....KYOOOYK',
        '....KOKKKYK',
        '.....KKOKK',
        '......KYK...KK',
        '....KKKRRK.KYK',
        '...KYYSSSRKSRK',
        '..KWWYRRRYSRRK',
        '.KWKKWYSRRBBK',
        '.KSKKWYRRYRSRK',
        '.KYSYWWYYRKSRK',
        '..KKWWWWYK.KYK',
        '....KKYKK...KK',
        '.....KOK',
        '....KRYRK',
        '....K.K.K',
    ),
}
