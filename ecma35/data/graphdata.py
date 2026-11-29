#!/usr/bin/env python3
# -*- mode: python; coding: utf-8 -*-
# By HarJIT in 2019/2020/2021/2023/2024/2025/2026.

# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import sys, os, urllib.parse, json, collections, shutil

__all__ = [
    "codepoint_coverages", "gsets", "g94bytes", "g96bytes", "g94nbytes", "g96nbytes", "sumps",
    "lhses", "rhses", "c0graphics", "gsetflags"
]

# Although we could just use (x in gsets[foo][2]) to test whether a codepoint is covered by a
# given set, it is almost certainly faster to look it up in a set than having to sequentially 
# search a list every time, especially if we're doing it for a large number of codepoints 
# (e.g. the entire original URO in multibyte.guobiao).
cachedirectory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "covcache")
if (os.environ.get("ECMA35LIBDECACHE", "") == "1") and os.path.exists(cachedirectory):
    shutil.rmtree(cachedirectory)
    os.makedirs(cachedirectory)
class CoveragesOnDemand(dict):
    def __getitem__(self, label):
        if super().__contains__(label):
            return super().__getitem__(label)
        path = os.path.join(cachedirectory, urllib.parse.quote(label, "") + ".json")
        if not os.path.exists(path):
            my_coverage = set()
            kind, xbcs, codepoints = gsets[label]
            for codeset in codepoints:
                if isinstance(codeset, tuple):
                    if len(codeset) != 1:
                        continue
                    codeset = codeset[0]
                if isinstance(codeset, (list, tuple)): # i.e. STILL tuple (was double wrapped)
                    raise ValueError(codepoints)
                if codeset is not None:
                    my_coverage |= {codeset}
            f = open(path, "w")
            f.write(json.dumps(sorted(my_coverage)))
            f.close()
        else:
            f = open(path, "r")
            my_coverage = set(json.load(f))
            f.close()
        self[label] = my_coverage
        return my_coverage
codepoint_coverages = CoveragesOnDemand()

# Allows deliberate duplicates to be differentiated from other duplicates.
# For a normal `tuple`, the `is` and `is not` operators tend to behave the same as `==` and `!=`.
# Merely subclassing it with no other changes prevents this behaviour.
class TupleWithReferenceIdentity(tuple): pass

# Note: since gsets specifies length as second member, no more need for "94n" distinct from "94".
# Necessary since a set could have a length of, say, 3 (take the EUC-TW G2 set).
# Also, the individual characters may be:
#  - None, meaning reserved encoding space.
#  - An integer, giving an equivalent UCS codepoint.
#  - A tuple of integers, giving an equivalent UCS codepoint sequence.
# Negative integers may also be used, denoting a combining character which requires translocation
#   to after the next base character.
class GrumblingDict(dict):
    def __init__(self, name, initial = None):
        super().__init__(initial or {})
        self._name = name
    def __setitem__(self, key, value):
        if key in self:
            print(f"{key!r} already in dictionary {self._name!r}", file=sys.stderr)
        if isinstance(value, tuple) and not isinstance(value, TupleWithReferenceIdentity):
            value = TupleWithReferenceIdentity(value)
        super().__setitem__(key, value)
gsets = GrumblingDict("gsets")
gsets["nil"] = (94, 1, (None,)*94)
gsets["Unknown"] = gsets["nil"]
gsetflags = collections.defaultdict(set)

c0graphics = GrumblingDict("c0graphics")
lhses = GrumblingDict("lhses")
rhses = GrumblingDict("rhses")
defgsets = GrumblingDict("defgsets")
chcpdocs = GrumblingDict("chcpdocs")
ebcdicdbcs = GrumblingDict("ebcdicdocs")

# Note: has to be imported after gsets &co are defined
from ecma35.data.multibyte import korea, japan, guobiao, traditional, tcvn
from ecma35.data.singlebyte import ecma6, extlatin, c0substs, dingbats, quoocs_ngwx, ccitt, cyrillic, semitic, greek, indic, otherscript, splitebcdic, pseudographics, kana, fragment, userdefined, operators

for _i in rhses:
    chcpdocs.setdefault(_i, "plainextascii")

chcpdocs["1200"] = chcpdocs["1201"] = "utf-16be"
chcpdocs["1202"] = chcpdocs["1203"] = "utf-16le"
chcpdocs["1204"] = chcpdocs["1205"] = "utf-16"
chcpdocs["1208"] = chcpdocs["1209"] = "utf-8"
chcpdocs["1210"] = chcpdocs["1211"] = "utf-ebcdic"
chcpdocs["1212"] = chcpdocs["1213"] = "scsu"
chcpdocs["1232"] = chcpdocs["1233"] = "utf-32be"
chcpdocs["1234"] = chcpdocs["1235"] = "utf-32le"
chcpdocs["1236"] = chcpdocs["1237"] = "utf-32"
chcpdocs["1392"] = chcpdocs["5488"] = "gbk"

g94bytes = {tuple(b"@"): ("ir002", # Preferred version
                          ("ir002/tilde",), # Private versions
                          ("ir002",)), # Original followed by any registered revisions, each of which must be superset of the previous
            tuple(b"A"): ("ir004", ("ir004/dec", "ir004/sterling"), ("ir004",)),
            tuple(b"B"): ("ir006",
                          ("ir006/overline", "ir006/brvbar", "ir006/pli", "ir006/florin",
                           "ir006/smartquotes", "ir006/ocr-b", "ir006/ibm-hp-alternatives",
                           "ir006/ibm-hp-diacritics", "ir006/ibm-hp-ascii-tilde",
                           "ir006/pli/unicameral", "ir006/1963", "ir006/smart-quotes-up-arrow",
                           "ir006/angle-brackets-for-braces", "ir006/smartquotes-hybrid"),
                          ("ir006",)),
            tuple(b"C"): ("ir008-1", ("ir008-1/dec",), ("ir008-1",)),
            tuple(b"D"): "ir008-2",
            tuple(b"E"): ("ir009-1", ("ir009-1/dec",), ("ir009-1",)),
            tuple(b"F"): "ir009-2",
            tuple(b"G"): ("ir010", ("ir010/ibm",), ("ir010",)),
            # Note: some pre-standardised variants of ISO-2022-JP / JIS_Encoding, as well as OKI
            #   dot-matrix / line printers, interpret "H" in a nonstandard way
            #   (as "ir014" or "ir006").
            tuple(b"H"): ("ir011", ("ir011/dec",), ("ir011",)),
            tuple(b"I"): ("ir013", ("ir013/ibm", "ir013/mac", "ir013/win", "ir013/euro",
                                    "ir013/ibm/strict", "ir013/ibm/alternate", "ir013/ibm/sjis",
                                    "ir013/hiragana"),
                                   ("ir013",)),
            tuple(b"J"): ("ir014", ("ir014/tilde",), ("ir014",)),
            tuple(b"K"): ("ir021", ("ir021/acute", "ir021/ibm38xx", "ir021/ibm-wp"), ("ir021",)),
            tuple(b"L"): "ir016",
            tuple(b"M"): "ir039",
            tuple(b"N"): "ir037",
            tuple(b"O"): ("ir038/ext", ("ir038/ext",), ("ir038",)),
            tuple(b"P"): ("ir053/ext", ("ir053/ext",), ("ir053",)),
            tuple(b"Q"): "ir054", # Note: VTx/XTerm/compatibles interpret this as ir121, bizarrely.
            tuple(b"R"): ("ir025", ("ir025/ibmbelgian", "ir025/ibmbelgianwp", "ir025/ibmbelgian38xx"), ("ir025",)),
            tuple(b"S"): "ir055",
            tuple(b"T"): "ir057",
            tuple(b"U"): "ir027",
            tuple(b"V"): "ir047",
            tuple(b"W"): "ir049",
            tuple(b"X"): "ir031",
            tuple(b"Y"): ("ir015", ("ir015/ets", "ir015/notsign", "ir015/ibmdcf"), ("ir015",)),
            tuple(b"Z"): "ir017",
            tuple(b"["): "ir018",
            tuple(b"\\"): "ir019",
            tuple(b"]"): "ir050",
            tuple(b"^"): ("ir051", ("ir051/dec",), ("ir051",)),
            tuple(b"_"): "ir059",
            tuple(b"`"): ("ir060", ("ir060/dec", "ir060/dk", "ir060/ibm"), ("ir060",)),
            tuple(b"a"): "ir061",
            tuple(b"b"): "ir070",
            tuple(b"c"): "ir071",
            tuple(b"d"): ("ir173", # Preferred version
                          (), # Private versions
                          ("ir072", "ir173")), # Original followed by any registered revisions, each of which must be superset of the previous
            tuple(b"e"): "ir068",
            tuple(b"f"): ("ir069", ("ir069/ibmmaghreb", "ir069/ibm38xx", "ir069/ibmdcf"), ("ir069",)),
            tuple(b"g"): ("ir084", ("ir084/dec",), ("ir084",)),
            tuple(b"h"): "ir085",
            tuple(b"i"): "ir086",
            tuple(b"j"): "ir088",
            tuple(b"k"): ("ir089", ("ir089/marc",), ("ir089",)),
            tuple(b"l"): ("ir090/ets",
                          ("ir090/ets", "ir090/ets-alpha", "ir090/afii"),
                          ("ir090",)),
            tuple(b"m"): "ir091",
            tuple(b"n"): "ir092",
            tuple(b"o"): ("ir093/ext", ("ir093/ext",), ("ir093",)),
            tuple(b"p"): ("ir094", ("ir094/ibm",), ("ir094",)),
            tuple(b"q"): ("ir095", ("ir095/double",), ("ir095",)),
            tuple(b"r"): "ir096",
            tuple(b"s"): ("ir098/extended", ("ir098/extended",), ("ir098",)),
            tuple(b"t"): "ir099",
            tuple(b"u"): ("ir102", ("ir102/ibm", "ir102/strict"), ("ir102",)),
            tuple(b"v"): "ir103",
            tuple(b"w"): "ir121",
            tuple(b"x"): "ir122",
            tuple(b"y"): "ir137",
            tuple(b"z"): "ir141",
            tuple(b"{"): "ir146",
            tuple(b"|"): "ir128",
            tuple(b"}"): "ir147",
            tuple(b"!@"): "ir150",
            tuple(b"!A"): "ir151",
            tuple(b"!B"): ("ir170", ("ir170/dec", "ir170/ets", "ir170/ibm"), ("ir170",)),
            tuple(b"!C"): "ir207",
            tuple(b"!D"): "ir230",
            tuple(b"!E"): ("ir231/full", ("ir231/marc", "ir231/full"), ("ir231",)),
            tuple(b"!F"): "ir232",
            #
            # "0":
            #     VTx/XTerm/compatible: "decgraphics"
            #     ARIB: fixed-width "aribkana/hiragana"
            # "1":
            #     VTx/MSTerm: "ir006"
            #     ARIB: fixed-width "aribkana/katakana"
            # "2":
            #     VTx/MSTerm: "decgraphics"
            #     MARC: "ir219/marc"
            #     ARIB: "ir071"
            # "3":
            #     MARC: "ir089/marc"
            #     ARIB and ITU-T.101-B: "ir137"
            # "4":
            #     VTx/XTerm/compatible: "alt646/decdutch"
            #     MARC: "ir224/marc"
            #     ARIB: "aribmosaic-c"
            # "5":
            #     VTx/XTerm/compatible: "ir008-1/dec"
            #     ARIB: nonspacing "Mosaic D" pseudographics
            # "6":
            #     VTx/XTerm/compatible: "ir009-1/dec"
            #     ARIB: proportional-width "ir014"
            # "7":
            #     VTx/XTerm/compatible: "ir011/dec"
            #     ARIB: proportional-width "aribkana/hiragana"
            #
            tuple(b"8"): "aribkana/katakana", # Thus ARIB STD B24 Volume 1
            tuple(b"9"): "ir121", # Thus VTx and compatibles
            tuple(b":"): "user-defined/94",
            tuple(b";"): "alt646/freedos-armenian",
            #tuple(b"<"): preferred supplementary set (set via DECAUPSS; default Latin-1 or DEC MCS)
            tuple(b"="): "alt646/decswiss", # Thus VTx and compatibles
            tuple(b">"): "dectechnical", # Thus VTx and compatibles
            tuple(b"?"): "aribkana/hiragana",
            tuple(b"!0"): "alt646/freedos-turkic",
            tuple(b"!1"): "ibmsymbol",
            tuple(b"!2"): ("alt646/ibm-minus10",
                           ("alt646/ibm-minus3", "alt646/ibm-minus41", "alt646/ibm-minus6",
                            "alt646/ibm-minus7", "alt646/ibm-minus8"),
                           ("alt646/ibm-minus10",)),
            tuple(b"!3"): "ir213",
            tuple(b"!4"): "ir217",
            tuple(b"!5"): "ir218",
            tuple(b"!6"): "ir223",
            tuple(b"!7"): "ibmhebrew7",
            tuple(b"!8"): "digits-only",
            tuple(b"!9"): "ibm-e13b",
            tuple(b"!:"): ("ir219", ("ir219/marc",), ("ir219",)), # Note: MARC itself uses b"2"
            tuple(b"!;"): "ir220",
            tuple(b"!<"): "webdings_g0",
            tuple(b"!="): "wingdings1_g0",
            tuple(b"!>"): "wingdings2_g0",
            tuple(b"!?"): "wingdings3_g0",
            tuple(b"\"0"): "iscii/devanagari",
            tuple(b"\"1"): "nbytehangul",
            tuple(b"\"2"): "alt646/hplegal",
            tuple(b"\"3"): "pclinedrawing",
            tuple(b"\"4"): "ir138/dec", # Thus VTx and compatibles
            tuple(b"\"5"): "hplinedrawing",
            tuple(b"\"6"): "hproman",
            tuple(b"\"7"): "ibm-troff",
            tuple(b"\"8"): "stop-symbol",
            tuple(b"\"9"): "adobe-standard",
            tuple(b"\":"): ("alt646/ibmarabic", ("alt646/ibmarabic/tiny",), ("alt646/ibmarabic",)),
            tuple(b"\";"): ("ir166/1986", (), ("ir166/minimal", "ir166/1986")),
            tuple(b"\"<"): "aribmosaic-c",
            tuple(b"\"="): ("alt646/galaksija/extended",
                            (),
                            ("alt646/galaksija", "alt646/galaksija/extended")),
            tuple(b"\">"): "decgreek7", # Thus VTx and compatibles
            tuple(b"\"?"): "decgreek8", # Thus VTx and compatibles
            tuple(b"#0"): ("alt646/ksroman", ("alt646/ksroman/tilde",), ("alt646/ksroman",)),
            tuple(b"#1"): "alt646/etsfrench",
            tuple(b"#2"): "alt646/etsiberian",
            tuple(b"#3"): "alt646/etsestonian",
            tuple(b"#4"): "alt646/etsbaltic",
            tuple(b"#5"): ("alt646/etsgajica", ("alt646/etsgajica/dollar",), ("alt646/etsgajica",)),
            tuple(b"#6"): "alt646/etsczechoslovak",
            tuple(b"#7"): "alt646/etspolish",
            tuple(b"#8"): "alt646/etsromanian",
            tuple(b"#9"): "alt646/etsturkish",
            tuple(b"#:"): "sbank2gpageE",
            tuple(b"#;"): "sbank2gpageF",
            tuple(b"#<"): "sbank2gpageG",
            tuple(b"#="): "sbank2gpageO",
            tuple(b"#>"): "sbank2gpageP",
            tuple(b"#?"): "sbank2gpageQ",
            tuple(b"$0"): "decgraphicsold",
            tuple(b"$1"): "alt646/decswiss", # Note: DEC itself uses b"="
            tuple(b"$2"): "alt646/decdutch", # Note: DEC itself uses b"4"
            tuple(b"$3"): "marlett",
            tuple(b"$4"): "zdings_g0",
            tuple(b"$5"): "zdings_g1",
            tuple(b"$6"): "symbolgl",
            tuple(b"$7"): "symbolgr",
            tuple(b"$8"): "alt646/maltese",
            tuple(b"$9"): ("alt646/icelandic/alt",
                           ("alt646/icelandic/ibm", "alt646/icelandic"),
                           ("alt646/icelandic/alt",)),
            tuple(b"$:"): ("alt646/polish", 
                           ("alt646/polish/ibm", "alt646/polish", "alt646/polish/complete-uppercase"), 
                           ("alt646/polish/zloty",)),
            tuple(b"$;"): ("ir224", ("ir224/marc",), ("ir224",)), # Note: MARC itself uses b"4"
            tuple(b"$<"): "ir222",
            tuple(b"$="): "ir221",
            tuple(b"$?"): "armscii",
            tuple(b"%0"): "decturkish8", # Thus VTx and compatible
            tuple(b"%1"): "marc-superscript",
            tuple(b"%2"): "alt646/decturkish", # Thus VTx and compatibles
            # %3 collides with VTx "SCS NRCS" (so far as I know, nobody knows what this means)
            tuple(b"%4"): ("alt646/ibmquebec", ("alt646/ibmquebec/wp",), ("alt646/ibmquebec",)),
            tuple(b"%5"): "decmultinational", # Thus VTx and compatibles
            tuple(b"%6"): "ir084/dec", # Thus VTx and compatibles
            tuple(b"%7"): "alt646/ibmportugal",
            tuple(b"%8"): "alt646/ibmturkish",
            tuple(b"%9"): "alt646/ibm38xx",
            tuple(b"%:"): ("alt646/ibmusedwithgreek", 
                           (), 
                           ("alt646/ibmusedwithgreek/small", "alt646/ibmusedwithgreek")),
            tuple(b"%;"): ("alt646/ibmusedwithcyrillic",
                           ("alt646/ibmusedwithcyrillic/small",),
                           ("alt646/ibmusedwithcyrillic",)),
            tuple(b"%<"): "alt646/ibmdcfbelgium",
            tuple(b"%="): ("hebrew7", ("hebrew7/ets",), ("hebrew7",)), # Thus VTx and compatibles
            tuple(b"%>"): ("alt646/ibmdcf", ("alt646/ibmdcf/braces", "alt646/ibmdcf/degreesign"), ("alt646/ibmdcf",)),
            tuple(b"%?"): "alt646/ibmisrael",
            tuple(b"&0"): ("alt646/ibmjapan", ("alt646/ibmjapan/noyen", "alt646/ibmjapan/swapyen", "alt646/ibmjapan/tiny"), ("alt646/ibmjapan",)),
            tuple(b"&1"): ("alt646/ibmkorea", ("alt646/ibmkorea/small",), ("alt646/ibmkorea",)),
            tuple(b"&2"): ("alt646/ibmlcs/big", ("alt646/ibmlcs/big",), ("alt646/ibmlcs",)),
            tuple(b"&3"): "alt646/ibmschsmall",
            tuple(b"&4"): "ir051/dec", # Thus VTx and compatibles
            tuple(b"&5"): "shortkoi", # Thus VTx and compatibles
            tuple(b"&6"): ("alt646/ibmspanish", ("alt646/ibmspanish/38xx", "alt646/ibmspanish/peseta"), ("alt646/ibmspanish",)),
            tuple(b"&7"): ("alt646/ibmuk", ("alt646/ibmuk/dcf", "alt646/ibmuk/wp"), ("alt646/ibmuk",)),
            tuple(b"&8"): ("alt646/ibmusa", ("alt646/ibmusa/asciinohatsqb", "alt646/ibmusa/asciinosqb", "alt646/ibmusa/hat", "alt646/ibmusa/tiny"), ("alt646/ibmusa",)),
            tuple(b"&9"): "marc-subscript",
            tuple(b"&:"): "alt646/ibmbritish",
            tuple(b"&;"): ("alt646/ibmbrazil", ("alt646/ibmbrazil/38xx",), ("alt646/ibmbrazil",)),
            tuple(b"&<"): ("alt646/ibmdanish/euro", ("alt646/ibmdanish/euro",), ("alt646/ibmdanish",)),
            tuple(b"&="): ("alt646/ibmswedish/euro", 
                           ("alt646/ibmswedish/euro",), 
                           ("alt646/ibmswedish",)),
            tuple(b"&>"): "alt646/ibmbarcode",
            tuple(b"&?"): ("decgraphics/composite", 
                           ("decgraphics/modified", "decgraphics/composite"), 
                           ("decgraphics",)),
            tuple(b"'0"): "ibmextras/zh-hant",
            tuple(b"'1"): "enyay",
            tuple(b"'2"): "alt646/ict1900",
            tuple(b"'3"): "ir152/94",
            tuple(b"'4"): "ir155/94",
            tuple(b"'5"): ("ir234/94",
                           ("ir164/ibm/94",),
                           ("ir164/94", "ir138/94", "ir198/94", "ir234/94")),
            tuple(b"'6"): "ir208/94",
            tuple(b"'7"): "alt646/newpolish",
            tuple(b"'8"): "alt646/ibmafrikaans",
            tuple(b"'9"): ("alt646/ibmczech", ("alt646/ibmczech/small",), ("alt646/ibmczech",)),
            tuple(b"':"): "alt646/ibmslovak",
            tuple(b"';"): "alt646/ibmdutch",
            tuple(b"'<"): "alt646/ibmhongkong",
            tuple(b"'="): ("alt646/ibmromanian",
                           ("alt646/ibmromanian/small",),
                           ("alt646/ibmromanian",)),
            tuple(b"'>"): "square-brackets",
            tuple(b"'?"): "squared-and-cubed",
            tuple(b",0"): "half-and-trema",
            tuple(b",1"): "alt646/ibm-3270-denmark-norway",
            tuple(b",2"): "alt646/ibm-3270-german",
            tuple(b",3"): "alt646/ibm-3270-spanish",
            tuple(b",4"): "alt646/ibm-3270-sweden-finland",
            tuple(b",5"): "alt646/ibm-brazil-wp",
            tuple(b",6"): "alt646/ibm-canada-english-wp",
            tuple(b",7"): "alt646/ibm-greece-wp",
            tuple(b",8"): "alt646/ibm-iceland-wp",
            tuple(b",9"): ("alt646/ibm-japan-wp",
                           ("alt646/ibm-japan-wp/small",),
                           ("alt646/ibm-japan-wp",)),
            tuple(b",:"): "alt646/ibm-latin-america-wp",
            tuple(b",;"): "alt646/ibm-portugal-wp",
            tuple(b",<"): "alt646/ibm-spain-wp",
            tuple(b",="): "alt646/ibm-sweden-finland-wp",
            tuple(b",>"): "alt646/ibm-swiss-french-wp",
            tuple(b",?"): "alt646/ibm-swiss-german-wp",
            tuple(b"!\"0"): "alt646/ibm-switzerland-wp",
            tuple(b"!\"1"): "alt646/ibm-turkish-wp",
            tuple(b"!\"2"): "alt646/ibm-uk-wp",
            tuple(b"!\"3"): ("alt646/ibm-usa-wp", (), ("alt646/ibm-usa-wp/small", "alt646/ibm-usa-wp")),
            tuple(b"!\"4"): ("alt646/ibm-usa-accounting",
                             ("alt646/ibm-usa-accounting/a", "alt646/ibm-usa-accounting/b"),
                             ("alt646/ibm-usa-accounting",)),
            tuple(b"!\"5"): "alt646/ibm-usa-alternative",
            tuple(b"!\"6"): "ibm5080-technical",
            tuple(b"!\"7"): "ibm3800-linedrawing",
            tuple(b"!\"8"): ("ir227/94", ("ir126/euro/alt/94",), ("ir126/94", "ir126/euro/94", "ir227/94")),
            tuple(b"!\"9"): "ir127/94",
            tuple(b"!\":"): "ir181/94",
            tuple(b"!\";"): "abicomp/94",
            tuple(b"!\"<"): "ibmlao/94",
            tuple(b"!\"="): "ibmarabic/94",
            tuple(b"!\">"): ("ibmaix-arabic/isoextended/94",
                             ("ibmaix-arabic/isoextended/94",),
                             ("ibmaix-arabic/base/94",)),
            tuple(b"!\"?"): ("ibmpc-arabic/base/94",
                             ("ibmpc-arabic/small/94", "ibmpc-arabic/tiny/94",
                              "ibmpc-arabic/alternate/94", "ibmpc-arabic/smaller/94"),
                             ("ibmpc-arabic/base/94",)),
            tuple(b"!#0"): "alt646/knuth",
            tuple(b"!#1"): ("alt646/storm/extended", (), ("alt646/storm", "alt646/storm/extended")),
            tuple(b"!#2"): "ps-extension-gl",
            tuple(b"!#3"): "tex-symbols-gl/94",
            tuple(b"!#4"): "tex-greek-gl/94",
            tuple(b"!#5"): "tex-extended-cyrillic-gl",
            tuple(b"!#6"): "tex-7bit-cyrillic-gl",
            tuple(b"!#7"): "etsgreek",
            tuple(b"!#8"): "etscyrillic/serbian",
            tuple(b"!#9"): "etscyrillic/bulgarian",
            tuple(b"!#:"): "etscyrillic/ukrainian",
            tuple(b"!#;"): "etsarabic-g0",
            tuple(b"!#<"): "etsarabic-g2",
            tuple(b"!#="): "etsgreek-g2",
            tuple(b"!#>"): "alt646/vni",
            tuple(b"!#?"): "vni",
            tuple(b"!$0"): "sptiberian",
            tuple(b"!$1"): "spionic",
            tuple(b"!$2"): ("spachmim/ext", ("spachmim/ext",), ("spachmim",)),
            tuple(b"!$3"): "spcaesarea",
            tuple(b"!$4"): "spatlantis",
            tuple(b"!$5"): "spedessa",
            tuple(b"!$6"): "bee",
            tuple(b"!$7"): "tex-ipa-gl/94",
            tuple(b"!$8"): "bookshelf-3",
            tuple(b"!$9"): "bookshelf-1-gl",
            tuple(b"!$:"): "bookshelf-2-gl",
            tuple(b"!$;"): "bookshelf-7-gl",
            tuple(b"!$<"): "georgian-academy/94",
            tuple(b"!$="): "x11-lao",
            tuple(b"!$>"): "hershey-astrological",
            tuple(b"!$?"): "hershey-cyrillic",
            tuple(b"!%0"): "hershey-cyrillic-alternate",
            tuple(b"!%1"): ("hershey-greek", ("hershey-greek/smartquotes",), ("hershey-greek",)),
            tuple(b"!%2"): ("hershey-greek-alternate", ("hershey-greek-alternate/disunified-semicolon",), ("hershey-greek-alternate",)),
            tuple(b"!%3"): "hershey-list-markers",
            tuple(b"!%4"): ("hershey-mathematical/uppercase", ("hershey-mathematical/lowercase",), ("hershey-mathematical/uppercase",)),
            tuple(b"!%5"): "hershey-meteorological",
            tuple(b"!%6"): "hershey-musical",
            tuple(b"!%7"): "hershey-symbolic",
            tuple(b"~"): "nil"}

g96bytes = {tuple(b"@"): "ir111",
            tuple(b"A"): ("ir100", ("ir100/1985", "ir100/abnt"), ("ir100",)),
            tuple(b"B"): ("ir101", ("ir101/overring",), ("ir101",)),
            tuple(b"C"): "ir109",
            tuple(b"D"): "ir110",
            tuple(b"E"): "ir123",
            tuple(b"F"): ("ir126/euro", ("ir126/euro", "ir126/euro/alt"), ("ir126",)),
            tuple(b"G"): "ir127",
            tuple(b"H"): "ir138",
            tuple(b"I"): "ir139",
            tuple(b"J"): ("ir142+ir156", ("ir142+ir156",), ("ir142",)),
            tuple(b"K"): "ir143",
            tuple(b"L"): ("ir144", ("ir144/ukraine",), ("ir144",)),
            tuple(b"M"): ("ir148", ("ir148/azeri",), ("ir148",)),
            tuple(b"N"): "ir152",
            tuple(b"O"): "ir153",
            tuple(b"P"): "ir154",
            tuple(b"Q"): "ir155",
            tuple(b"R"): ("ir142+ir156", ("ir142+ir156",), ("ir156",)),
            tuple(b"S"): ("ir164", ("ir164/ibm",), ("ir164",)),
            tuple(b"T"): ("ir166", ("ir166/ibm", "ir166/ibm/euro"), ("ir166",)),
            tuple(b"U"): "ir167",
            tuple(b"V"): "ir157",
            # "W" exceptionally reserved for the ITU-T.101-B "Picture Description Instructions" set
            tuple(b"X"): "ir158",
            tuple(b"Y"): "ir179",
            tuple(b"Z"): "ir180",
            tuple(b"["): "ir181",
            tuple(b"\\"): "ir182",
            tuple(b"]"): "ir197",
            tuple(b"^"): "ir198",
            tuple(b"_"): "ir199",
            tuple(b"`"): "ir200",
            tuple(b"a"): "ir201",
            tuple(b"b"): "ir203",
            tuple(b"c"): "ir204",
            tuple(b"d"): "ir205",
            tuple(b"e"): "ir206",
            tuple(b"f"): "ir226",
            tuple(b"g"): "ir208",
            tuple(b"h"): "ir209",
            tuple(b"i"): "ir227",
            tuple(b"j"): "ir234",
            # "8": ITU-T.101-B "Display Control" set
            # "9": ITU-T.101-B "MVI" set (TODO what does "MVI" stand for?)
            tuple(b":"): ("user-defined/96", ("user-defined/96/web",), ("user-defined/96",)),
            tuple(b"!0"): "rfc1345-ir111", # Not even a private IRR: no practical compatibility.
            tuple(b"!1"): "t101c-mosaic1",
            tuple(b"!2"): "abicomp",
            tuple(b"!3"): ("ibmvietnamese/euro", ("ibmvietnamese/euro",), ("ibmvietnamese",)),
            tuple(b"!4"): "ibmlao",
            tuple(b"!5"): ("ibmestonian/euro", ("ibmestonian/euro",), ("ibmestonian",)),
            tuple(b"!6"): "lithuanian8",
            tuple(b"!7"): ("ibmarabic/euro", ("ibmarabic/euro",), ("ibmarabic",)),
            tuple(b"!8"): "ibmurdu",
            tuple(b"!9"): ("ibmaix-arabic/isoextended",
                           ("ibmaix-arabic/isoextended",),
                           ("ibmaix-arabic/base",)),
            tuple(b"!<"): ("ibmpc-arabic/base",
                           ("ibmpc-arabic/small", "ibmpc-arabic/tiny", "ibmpc-arabic/alternate", "ibmpc-arabic/smaller"),
                           ("ibmpc-arabic/base",)),
            tuple(b"!="): "ps-extension-gr",
            tuple(b"!>"): "ir072/ets",
            tuple(b"!?"): "etscyrillic-g2",
            tuple(b"\"0"): "tex-supplementary-phonetic",
            tuple(b"\"1"): "nbytehangul/ext",
            tuple(b"\"?"): "decgreek8/nbsp",
            tuple(b"%0"): "decturkish8/nbsp",
            tuple(b"$7"): ("symbolgr/euro/numsp",
                           ("symbolgr/numsp",),
                           ("symbolgr/euro", "symbolgr/euro/numsp")),
            tuple(b"'0"): "ibmextras/zh-hans",
            tuple(b"!#3"): "tex-symbols-gl/96",
            tuple(b"!#4"): "tex-greek-gl/96",
            tuple(b"!$7"): "tex-ipa-gl/96",
            tuple(b"!$<"): "georgian-academy/96",
            tuple(b"~"): "nil"}

g94nbytes = {tuple(b"@"): ("ir042/nec", ("ir042/ibm", "ir042/nec", "ir042/1990pivot", "ir042/adobe"), ("ir042",)),
             tuple(b"A"): ("ir058/2022", # Preferred version
                           # Private versions
                           ("ir058/hant", "ir058/2000", "ir058/2005", "ir058/2022", "ir058/full",
                            "ir058/mac", "ir058/utc", "ir058/1986", "ir058/hant-strict",
                            "ir058/hant-utc", "ir058/ibm", "ir058/macraw", "ir058/macsemiraw",
                            "ir058/ms", "ir058/hant-full", "ir058/sun"),
                           ("ir058",)), # Original followed by any registered revisions
             tuple(b"B"): ("ir168/web",
                           ("ir168/web", "ir168/mac", "ir168/macps", "ir168/mackt6", "ir168/utc",
                            "ir168/osf", "ir168/osfa", "ir168/osfm", "ir168/ibm",
                            "ir168/docomo", "ir168/kddisym", "ir168/sbank", "ir168/kddipict",
                            "ir087/fujitsu", "ir168/arib", "ir168/mac-raw", "ir168/macps-raw",
                            "ir168/later-disunifications", "ir168/ms/euc",
                            "ir168/hp", "ir168/hp/ms", "ir168/sun", "ir168/sun/sjis"),
                           ("ir087", "ir168")),
             tuple(b"C"): ("ir149/unihan", ("ir149/altutc", "ir149/1998", "ir149/2002", "ir149/mac", "ir149/ibm", "ir149/mac-unicode2_1", "ir149/mac-unicode3_2", "ir149/unihan", "ir149/irgn2298feedback-etc", "ir149/hp", "ir149/sun"), ("ir149",)),
             tuple(b"D"): ("ir159",
                           ("ir159/va", "ir159/osf", "ir159/osfa", "ir159/osfm", "ir159/ibm",
                            "ir159/icueuc", "ir159/later-disunifications", "ir159/ms",
                            "ir159/hp", "ir159/hp/jisroman", "ir159/hp/ms", "ir159/sun"),
                           ("ir159",)),
             tuple(b"E"): ("ir165", ("ir165/swapg", "ir165/ext", "gb6345", "gb8565", "gb8565-oldwrongunihan", "gb15564"), ("ir165",)), # n.b. KS X 1002 seems to unilaterally usurp this one?
             tuple(b"F"): "ir169",
             tuple(b"G"): ("ir171/full",
                           ("ir171/full", "ir171/ms", "ir171/utc", "ir171/utcbig5", "ir171/mac", "ir171/govtw", "ir171/ibm", "ir171/ibm950", "ir171/ibm1373", "ir171/web", "ir171/1984moz", "ir171/icu", "ir171/icu-2014", "ir171/yasuoka", "ir171/hkscs2016", "ir171/x11", "ir171/ms/cns", "ir171/hp", "ir171/hp/big5"),
                           ("ir171",)),
             tuple(b"H"): ("ir172/full",
                           ("ir172/full", "ir172/big5", None, None, None, "ir172/unihan", "ir172/hkscs2016", "ir172/x11", "ir172/ms", "ir172/hp"),
                           ("ir172",)),
             tuple(b"I"): ("ir183/full",
                           ("ir183/1988", "ir183/1988plus", "ir183/govtw/old", "ir183/full", "ir183/utc", "ir183/icu", "ir183/icu-2014", "ir183/yasuoka", "ir183/unihan", "ir183/govtw", "ir183/x11", "ir183/hp"),
                           ("ir183",)),
             tuple(b"J"): ("ir184", ("ir184/govtw/old", "ir184/icu", "ir184/icu-2014", "ir184/yasuoka", "ir184/unihan", "ir184/govtw", "ir184/hp"), ("ir184",)),
             tuple(b"K"): ("ir185", ("ir185/govtw/old", "ir185/icu", "ir185/icu-2014", "ir185/yasuoka", "ir185/unihan", "ir185/govtw"), ("ir185",)),
             tuple(b"L"): ("ir186", ("ir186/govtw/old", "ir186/icu", "ir186/icu-2014", "ir186/yasuoka", "ir186/unihan", "ir186/govtw"), ("ir186",)),
             tuple(b"M"): ("ir187", ("ir187/govtw/old", "ir187/icu", "ir187/icu-2014", "ir187/yasuoka", "ir187/unihan", "ir187/govtw"), ("ir187",)),
             tuple(b"N"): ("ir202/full", ("ir202/2003", "ir202/2011", "ir202/full"), ("ir202",)),
             tuple(b"O"): "ir228",
             tuple(b"P"): "ir229",
             tuple(b"Q"): ("ir233", ("ir233/later-disunifications",), ("ir233",)),
             tuple(b":"): "user-defined/6204",
             tuple(b"!0"): "gb12052",
             # Traditional Chinese off doing its own thing, as you do... no standard escapes here.
             tuple(b"!1"): ("cns-eucg2", ("cns-eucg2/icu/2014/full", "cns-eucg2/ms", "cns-eucg2/mac", "cns-eucg2/govtw/old", "cns-eucg2/icu/old", "cns-eucg2/ibm/full", "cns-eucg2/yasuoka", "cns-eucg2/icu/2014/noplane1", "cns-eucg2/ibm/noplane1", "cns-eucg2/unihan", "cns-eucg2/lax-matching", "cns-eucg2/govtw", "cns-eucg2/semi-lax-matching", "cns-eucg2/hp", "cns-eucg2/sun"), ("cns-eucg2",)),
             tuple(b"!2"): ("big5exts/eten/hkscs/updated", ("big5exts/eten/ibm", "big5exts/eten/web", "big5exts/eten/hkscs/gccs/ext", "big5exts/eten/hkscs/1999/updated", "big5exts/eten/hkscs/2001/updated", "big5exts/eten/hkscs/2001/sakura", "big5exts/eten/hkscs/sakura", "big5exts/eten/hkscs/hp", "big5exts/eten/hkscs/sun"), ("big5exts/ms", "big5exts/eten/2003", "big5exts/eten", "big5exts/eten/hkscs/gccs", "big5exts/eten/hkscs/1999", "big5exts/eten/hkscs/2001", "big5exts/eten/hkscs/2004", "big5exts/eten/hkscs", "big5exts/eten/hkscs/updated")),
             tuple(b"!3"): ("big5exts/utc/ms", (), ("big5exts/utc", "big5exts/utc/ms")),
             # Shift_JIS extensions for IBM/Windows/HTML5 and for cellular emoji
             tuple(b"!4"): ("sjisext/ibm/pua", ("sjisext/ibm/old", "sjisext/ibm/sun"), ("sjisext/ibm", "sjisext/ibm/pua")),
             tuple(b"!5"): "sjisext/docomo",
             tuple(b"!6"): ("sjisext/kddi/pict", ("sjisext/kddi/sym",), ("sjisext/kddi/pict",)),
             tuple(b"!7"): "sjisext/sbank",
             # GB 7589/13131 and GB 7590/13132. Insofar as I can support them.
             tuple(b"!8"): ("gb13131", ("gb7589/gb13131-draft-homologue", "gb13131/draft", "gb7589", "gb13131"), ("gb13131/draft",)),
             tuple(b"!9"): ("gb13132", ("gb7590/gb13132-draft-homologue", "gb13132/draft", "gb7590", "gb13132"), ("gb13132/draft",)),
             tuple(b"!:"): ("mac-elex-extras", 
                            ("mac-elex-extras", "mac-elex-extras/unicode4_0", "mac-elex-extras/unicode2_1", "mac-elex-extras/adobe", "mac-elex-extras/nishiki-teki"),
                            ("mac-elex-extras/unicode3_2",)),
             tuple(b"!;"): "2011kpsextras",
             tuple(b"!<"): "big5exts/big5e",
             tuple(b"!="): "ksx1002",
             tuple(b"!>"): "ksx1027_1",
             tuple(b"!?"): "ksx1027_2",
             tuple(b"\"0"): ("big5exts/eten/chinasea/aton/old", ("big5exts/eten/chinasea/aton", "big5exts/eten/chinasea/core", "big5exts/eten/chinasea/gothic", "big5exts/eten/chinasea/mincho", "big5exts/eten/chinasea/script", "big5exts/eten/chinasea/fangsong"), ("big5exts/eten/chinasea/aton/old",)),
             tuple(b"\"1"): ("oldibmkorea", ("oldibmkorea/withcorppua",), ("oldibmkorea/excavated", "oldibmkorea")),
             tuple(b"\"2"): ("gb16500/ext", ("the-old-other-gb7", "gb16500"), ("gb16500/strict", "gb16500/ext")),
             tuple(b"\"3"): "big5exts/dynalab",
             tuple(b"\"4"): "big5exts/monotype",
             tuple(b"\"5"): "big5exts/eten/plus",
             tuple(b"\"6"): "big5additional/plus",
             tuple(b"\"7"): "big5additional/ibm",
             tuple(b"\"8"): ("sj11239", ("sj11239/babelstonehan",), ("sj11239",)),
             tuple(b"\"9"): ("japan-plane-3", (), ("japan-plane-3",)),
             tuple(b"\":"): ("tcvn5773/extended", (), ("tcvn5773", "tcvn5773/extended")),
             tuple(b"\";"): ("tcvn5773/extended", (), ("tcvn6056", "tcvn5773/extended")),
             tuple(b"\"<"): ("vhn01-row-minus-19", (), ("vhn01-row-minus-19",)),
             tuple(b"\"="): ("vhn02/extended", (), ("vhn02", "vhn02/extended")),
             tuple(b"\">"): ("vhn03", (), ("vhn03",)),
             tuple(b"\"?"): ("ibm-euctw-extension-plane", (), ("ibm-euctw-extension-plane",)),
             tuple(b"#0"): ("csic8", ("csic8/govtw/old", "csic8/govtw"), ("csic8",)),
             tuple(b"#1"): ("csic9", ("csic9/govtw/old", "csic9/govtw"), ("csic9",)),
             tuple(b"#2"): ("csic10", ("csic10/govtw/old",), ("csic10",)),
             tuple(b"#3"): ("csic11", ("csic11/govtw/old", "csic11/govtw"), ("csic11",)),
             tuple(b"#4"): ("csic12", ("csic12/govtw/old", "csic12/govtw"), ("csic12",)),
             tuple(b"#5"): ("csic13-2007",
                            ("csic13-2007/govtw/old", "csic13-2007/govtw"),
                            ("csic13-2007",)),
             tuple(b"#6"): ("csic14-2007",
                            ("csic14-2007/govtw/old", "csic14-2007/govtw"),
                            ("csic14-2007",)),
             tuple(b"#7"): ("csic15",
                            ("csic15/govtw/old", "csic15/icu", "csic15/icu-2014", None,
                             "csic15/unihan", "csic15/govtw"),
                            ("csic15",)),
             tuple(b"#9"): ("csic17", (), ("csic17",)),
             tuple(b"#;"): ("csic19", (), ("csic19",)),
             tuple(b"%0"): ("unihan-singapore-characters", (), ("unihan-singapore-characters",)),
             tuple(b"%1"): ("pseudo-tcvn6056", (), ("pseudo-tcvn6056",)),
             tuple(b"%2"): ("the-new-other-gb7/ext", (), ("the-new-other-gb7", "the-new-other-gb7/ext")),
             tuple(b"%3"): "japan-plane-4",
             tuple(b"%4"): "japan-plane-5",
             tuple(b"%5"): "japan-plane-6",
             tuple(b"%6"): ("tch-teletext-1", ("tch-teletext-1/hp", "tch-teletext-1/ms"), ("tch-teletext-1",)),
             tuple(b"%7"): ("tch-teletext-2", ("tch-teletext-2/hp", "tch-teletext-2/ms"), ("tch-teletext-2",)),
             tuple(b"~"): "nil"}

g96nbytes = {tuple(b"!0"):("gbk-nonuro-extras/2022", ("gbk-nonuro-extras/web", "gbk-nonuro-extras/full", "gbk-nonuro-extras/2022"), ("gbk-nonuro-extras",)),
             tuple(b"!1"): ("cccii", ("cccii/koha", "cccii/eacc/hk", "cccii", "cccii/eacc",), ("cccii/eacc/loc",)),
             tuple(b"~"): "nil"}

sumps = {"94": g94bytes, "96": g96bytes, "94n": g94nbytes, "96n": g96nbytes}

# https://stratadoc.stratus.com/vos/19.3.1/r212-00/ch2r212-00g.html
initial_gsets = ("ir006", "ir100", "ir168/web", "ir013", "ir149/unihan", "ir058/2022", "ir171/full", "ir172", "user-defined/6204", "nil", "nil", "nil", "nil", "nil", "nil", "nil")
initial_is_96 = (0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
workingsets = ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10", "G11", "G12", "G13", "G14", "G15")
assert len(initial_gsets) == len(initial_is_96) == len(workingsets)

