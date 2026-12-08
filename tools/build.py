"""Saytni yig'adi.

    python tools/build.py

Chiqadi: index.html, ishlar/<slug>/index.html (o'zbekcha) va en/... (inglizcha), 404.html, sitemap.xml.
Matn shu faylda; uslub tools/uslub.css, skript tools/skript.js (ikkalasi sahifa ichiga qo'yiladi);
rasm o'lchamlari tools/rasmlar.json da (tools/rasm.py yozadi).

G'oya: «chizmadan jonli ekranga». Har ish skrinshoti avval ko'k qalam chizmasi bo'lib turadi va skroll
bilan haqiqiy ekranga aylanadi — egasi nima qilishini sahifaning o'zi ko'rsatadi.
"""
import base64
import hashlib
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RASM = json.load(open(os.path.join(ROOT, "tools", "rasmlar.json"), encoding="utf-8"))
CSS = open(os.path.join(ROOT, "tools", "uslub.css"), encoding="utf-8").read()
JS = open(os.path.join(ROOT, "tools", "skript.js"), encoding="utf-8").read()


_VER, _LQ = {}, {}


def ver(url):
    """Statik fayl manziliga mazmun xeshi: media 1 yil «immutable» keshlansa ham yangilanishi yetib boradi."""
    if url not in _VER:
        with open(os.path.join(ROOT, url.lstrip("/")), "rb") as f:
            _VER[url] = f"{url}?v={hashlib.md5(f.read()).hexdigest()[:8]}"
    return _VER[url]


def lqip(url):
    """Rasm/video posterining 16 px «xira nusxasi» (data URI) — asl fayl kelguncha joy bo'sh turmaydi."""
    if url not in _LQ:
        import io
        from PIL import Image
        im = Image.open(os.path.join(ROOT, url.lstrip("/"))).convert("RGB")
        im = im.resize((16, max(2, round(16 * im.height / im.width))), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "WEBP", quality=30)
        _LQ[url] = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
    return _LQ[url]


for _f in ("/unbounded.woff2", "/onest.woff2"):
    CSS = CSS.replace(f'url("{_f}")', f'url("{ver(_f)}")')

JS_XESH = "sha256-" + base64.b64encode(hashlib.sha256(JS.encode("utf-8")).digest()).decode()
# Birinchi chizishdan oldin: ochilish sahnasi sessiyada bir marta to'liq o'ynaydi, keyin — qisqa kirish (html.qayta).
BOSH_JS = 'try{sessionStorage.getItem("ochildi")?document.documentElement.classList.add("qayta"):sessionStorage.setItem("ochildi","1")}catch(e){}'
BOSH_XESH = "sha256-" + base64.b64encode(hashlib.sha256(BOSH_JS.encode("utf-8")).digest()).decode()
SAYT = "https://linverno-tm.github.io"
TG = "https://t.me/m_tojiddinov7"
GITHUB = "https://github.com/linverno-tm"
MANBA = "https://github.com/linverno-tm/linverno-tm.github.io"

TG_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M21.4 4.2 2.9 11.3c-1.3.5-1.2 1.2-.2 1.5l4.7 1.5 1.8 5.6c.2.6.1.9.8.9.5 0 .7-.2 1-.5l2.3-2.2 4.8 3.5c.9.5 1.5.2 1.7-.8l3.1-14.8c.3-1.3-.5-1.9-1.5-1.8ZM8.6 14l9.3-5.9c.5-.3.9-.1.5.2l-7.9 7.2-.3 3.4L8.6 14Z"/></svg>'
TASHQI = '<svg class="tashqi" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3h8v8M13 3 3 13" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'

# --------------------------------------------------------------------------------------------
# Umumiy matn
# --------------------------------------------------------------------------------------------
U = {
    "uz": {
        "title": "Muhammadabdulloh Tojiddinov — sayt, CRM, bot va video",
        "desc": "Biznes uchun sayt, CRM, Telegram bot va video yasayman: chizmadan ishga tushirishgacha o‘zim. Hamkor CRM muallifi.",
        "skip": "Asosiy qismga o‘tish",
        "ishlar": "Ishlar", "aloqa": "Aloqa",
        "til": "English", "til_qisqa": "EN", "til_kod": "en",
        "h1": "Sayt, CRM, bot va video yasayman.",
        "kirish": "Muhammadabdulloh Tojiddinov. Chizmasidan serverga chiqarishgacha hammasini o‘zim qilaman.",
        "tg": "Telegram’da yozish",
        "korish": "Ishlarni ko‘rish",
        "jonli": "ishlab turibdi",
        "ishlar_h": "Tanlangan ishlar",
        "ishlar_p": "Har biri chizma bo‘lib boshlangan. Hozir ishlab turibdi.",
        "myn": ("Muammo", "Yechim", "Natija"),
        "batafsil": "Batafsil",
        "jarayon_h": "Qanday ishlayman",
        "jarayon_p": "Boshidan oxirigacha bir kishi javob beradi.",
        "qadamlar": [
            ("Chizma", "Biznesingizni so‘rab, ekranlarni chizaman."),
            ("Kod", "Dizayndan serverga, hammasini o‘zim yozaman."),
            ("Sinov", "Telefon, planshet va kompyuterda tekshiraman."),
            ("Ishga tushirish", "Domen, hosting, bot ulangan holda topshiraman."),
        ],
        "video_h": "Video",
        "video_p": "Reklama kadrlari va saytlar uchun jonli fon.",
        "kliplar": ("Veo bilan yaratilgan reklama kadri, Shuxrat o‘g‘li sayti uchun.", "Chelakdan oqayotgan shpaklyovka: PROMIX sayti uchun kinemagraf."),
        "yana_h": "Yana",
        "aloqa_h": "Loyihangiz bormi?",
        "aloqa_p": "Telegram’da qisqacha yozing: biznesingiz nima qiladi va nimani tezlashtirmoqchisiz.",
        "manba": "Sayt manbasi",
        "orqaga": "Barcha ishlar",
        "keyingi": "Keyingi loyiha",
        "meta": ("Davr", "Rol", "Texnologiyalar", "Holat"),
        "rol": "Muallif: dizayn va dasturlash",
        "konsept": "Konsept",
        "pauza": "Videoni to‘xtatish", "davom": "Videoni davom ettirish",
        "oy": ["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentabr", "Oktabr", "Noyabr", "Dekabr"],
        "hozir": "hozir",
        "nusxa": "Nusxa olish", "nusxa_ok": "Nusxa olindi", "nusxa_xato": "Qo‘lda nusxa oling",
        "yoq_t": "Sahifa topilmadi", "yoq_p": "Havola eskirgan yoki xato yozilgan. Ishlardan birini oching yoki bosh sahifaga qayting.", "bosh_sahifa": "Bosh sahifa",
        "menyu": "Asosiy menyu", "havolalar": "Havolalar",
        "uch_d": "3D’da aylantirish", "solish": "Chizma va tayyor ekranni solishtirish", "model": "Model", "mualliflar": "3D modellar mualliflari",
    },
    "en": {
        "title": "Muhammadabdulloh Tojiddinov — websites, CRM, bots, video",
        "desc": "I build websites, CRMs, Telegram bots and video for businesses, from the first sketch to launch. Author of Hamkor CRM.",
        "skip": "Skip to content",
        "ishlar": "Work", "aloqa": "Contact",
        "til": "O‘zbekcha", "til_qisqa": "UZ", "til_kod": "uz",
        "h1": "I build websites, CRMs, bots and video.",
        "kirish": "Muhammadabdulloh Tojiddinov. From the first sketch to the live server, I do it all myself.",
        "tg": "Message on Telegram",
        "korish": "See the work",
        "jonli": "live",
        "ishlar_h": "Selected work",
        "ishlar_p": "Each one started as a sketch. Each one is running now.",
        "myn": ("Problem", "Solution", "Result"),
        "batafsil": "Details",
        "jarayon_h": "How I work",
        "jarayon_p": "One person answers for all of it, from start to finish.",
        "qadamlar": [
            ("Sketch", "I ask about your business and draw the screens."),
            ("Code", "Design to server, I write all of it."),
            ("Testing", "Checked on phone, tablet and desktop."),
            ("Launch", "Handed over with domain, hosting and bot connected."),
        ],
        "video_h": "Video",
        "video_p": "Ad shots and living backgrounds for websites.",
        "kliplar": ("An ad shot made with Veo for the Shuxrat o‘g‘li site.", "Filler pouring from a bucket: a cinemagraph for the PROMIX site."),
        "yana_h": "More",
        "aloqa_h": "Have a project?",
        "aloqa_p": "Send a few lines on Telegram: what your business does and what you want to speed up.",
        "manba": "Site source",
        "orqaga": "All work",
        "keyingi": "Next project",
        "meta": ("Period", "Role", "Stack", "Status"),
        "rol": "Author: design and development",
        "konsept": "Concept",
        "pauza": "Pause video", "davom": "Play video",
        "oy": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "hozir": "present",
        "nusxa": "Copy", "nusxa_ok": "Copied", "nusxa_xato": "Copy it manually",
        "yoq_t": "Page not found", "yoq_p": "The link is outdated or mistyped. Open one of the projects or go back home.", "bosh_sahifa": "Home",
        "menyu": "Main", "havolalar": "Links",
        "uch_d": "Turn it in 3D", "solish": "Compare the sketch with the finished screen", "model": "Model", "mualliflar": "3D model authors",
    },
}

# --------------------------------------------------------------------------------------------
# Loyihalar
# vizual (bosh sahifa va loyiha boshi): kom — kompyuter ekrani, uzun — kom uzun sahifa (ramkada skroll),
#   chizma — ko'k chizma qatlami, tel — telefon ekrani, tellar — faqat telefonlar.
# bosh=True — bosh sahifadagi tanlangan ishlar. qisqa — muammo, yechim, natija (har biri 1 qator).
# Bloklar: ("h", matn) | ("p", matn) | ("ul", [..]) | ("rasm", nom, izoh) | ("tel", [(nom, izoh)])
#          | ("butun", nom, izoh) | ("video", izoh)
# --------------------------------------------------------------------------------------------
LOYIHALAR = [
    {"slug": "hamkor-crm", "boshi": (2026, 9), "oxiri": None, "bosh": True,
     "vizual": {"kom": "crm-bosh", "chizma": "chizma-crm", "tel": "mobil-bosh", "manzil": "hamkorcrm.uz"},
     "stack": "Next.js, TypeScript, PostgreSQL 16, Tauri v2",
     "havola": ("https://hamkorcrm.uz/", "hamkorcrm.uz"),
     "uz": {"nom": "Hamkor CRM", "tur": "Savdo va nasiya tizimi",
            "lid": "To‘rt filialli savdo tarmog‘i uchun 1C o‘rnini bosgan muddatli to‘lov savdo tizimi.",
            "qisqa": ("To‘rt do‘kon to‘rtta alohida 1C bazasida ishlardi va bir-birini ko‘rmasdi.",
                      "Bitta baza: savdo, nasiya, kassa, ombor va hisobot; internetsiz ham ishlaydi, mijozga mobil ilova.",
                      "Bir oyda 244 sahifa; to‘rt filial bitta tizimda ishlayapti."),
            "holat": "Ishlatilmoqda",
            "alt": "Hamkor CRM bosh sahifasi: kassalar, nasiya qarzi va oylik foyda grafigi; summalar yopilgan",
            "tel_alt": "Hamkor mijozlar ilovasi, bosh sahifa; summalar yopilgan",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Tarmoqdagi to‘rtta do‘kon to‘rtta alohida 1C bazasida ishlardi va ular bir-birini ko‘rmasdi. Bir do‘konda qora ro‘yxatga tushgan mijoz boshqasida yana nasiyaga tovar olishi mumkin edi, umumiy hisobot uchun esa ma’lumotni to‘rt joydan yig‘ish kerak edi."),
                ("h", "Yechim"),
                ("p", "Hamma do‘kon uchun bitta baza va bitta tizim: savdo, nasiya shartnomalari, to‘lov grafigi, kassa, ombor, ish haqi va hisobotlar. Tizim 1C bilan ikki tomonlama sinxronlanadi, shuning uchun o‘tish davrida ikkalasi yonma-yon ishladi."),
                ("rasm", "crm-mijozlar", "Mijozlar ro‘yxati: ishonch bahosi, shartnomalar va muddati o‘tgan qarz."),
                ("ul", ["Internet uzilsa ham ishlaydi: kompyuterdagi shifrlangan nusxa bilan oynalar ochilaveradi, amallar navbatga yoziladi va aloqa tiklanganda yuboriladi.",
                        "Xodimlar Windows dasturida ishlaydi (Tauri v2): chek so‘ramasdan chop etiladi, dastur o‘zi yangilanadi.",
                        "Har bir yangilanish ishga chiqishidan oldin vaqtinchalik PostgreSQL bazada savdo, shartnoma, to‘lov va hisobot ssenariylari bilan tekshiriladi.",
                        "Mijozlar o‘z shartnomasi va to‘lovlarini alohida mobil ilovada ko‘radi; ilova shu bazaga ulangan."]),
                ("rasm", "crm-qarz", "Muddati o‘tgan qarzlar kechikish kunlari bo‘yicha, undiruvchi uchun qo‘ng‘iroq natijasi bilan."),
                ("rasm", "crm-kassa", "Kassalardagi qoldiq filiallar va to‘lov turlari kesimida."),
                ("h", "Natija"),
                ("p", "25-sentabrdan 26-oktabrgacha 1 421 ta commit va 244 ta sahifa. Platforma meniki, shuning uchun uni boshqa savdo tarmog‘iga ham moslab bera olaman."),
            ],
            "izoh": "Skrinshotlar demo bazadan olingan; summalar, ismlar va filial nomlari yopilgan."},
     "en": {"nom": "Hamkor CRM", "tur": "Sales and installment system",
            "lid": "An installment-sales system that replaced 1C for a four-branch retail chain.",
            "qisqa": ("Four stores ran on four separate 1C databases that couldn’t see each other.",
                      "One database for sales, installments, cash, stock and reports; works offline, with a customer app.",
                      "244 pages in one month; all four branches now run on one system."),
            "holat": "In use",
            "alt": "Hamkor CRM home screen: cash, installment debt and a monthly profit chart; amounts hidden",
            "tel_alt": "Hamkor customer app, home screen; amounts hidden",
            "bloklar": [
                ("h", "The problem"),
                ("p", "The chain’s four stores ran on four separate 1C databases that couldn’t see each other. A customer blacklisted in one store could get new credit in the next, and any combined report meant collecting data from four places."),
                ("h", "What I built"),
                ("p", "One database and one system for every store: sales, installment contracts, payment schedules, cash, warehouse, payroll and reports. It syncs with 1C both ways, so the two ran side by side during the switch."),
                ("rasm", "crm-mijozlar", "Customer list: trust score, contracts and overdue debt."),
                ("ul", ["It works without internet: an encrypted local copy keeps every window usable, actions queue up and are sent when the connection returns.",
                        "Staff use a Windows app built with Tauri v2: receipts print silently and the app updates itself.",
                        "Before a release goes live, sales, contract, payment and report scenarios run against a throw-away PostgreSQL database.",
                        "Customers see their contracts and payments in a separate mobile app connected to the same database."]),
                ("rasm", "crm-qarz", "Overdue debt grouped by days late, with the collector’s call result."),
                ("rasm", "crm-kassa", "Cash balances by branch and payment type."),
                ("h", "Result"),
                ("p", "1,421 commits and 244 pages between 25 September and 26 October. I own the platform, so I can adapt it to another retail chain."),
            ],
            "izoh": "Screenshots come from a demo database; amounts, names and branch names are hidden."}},

    {"slug": "hamkor-savdo", "boshi": (2026, 8), "oxiri": None, "bosh": True,
     "vizual": {"kom": "uzun-savdo", "uzun": True, "chizma": "chizma-savdo", "tel": "savdo-tel", "manzil": "hamkorsavdo.uz"},
     "stack": "Next.js 16, React 19, TypeScript, Tailwind CSS v4, three.js, PHP",
     "havola": ("https://hamkorsavdo.uz/", "hamkorsavdo.uz"),
     "uz": {"nom": "Hamkor Savdo", "tur": "Sayt, CRM’dan katalog va 3D",
            "lid": "To‘rt filialli savdo tarmog‘ining sayti: katalog har kecha CRM’dan yangilanadi, tovarlar 3D’da aylanadi.",
            "qisqa": ("Saytda tovarlar yo‘q edi: katalog CRM’da, sayt alohida yashardi.",
                      "Katalog har kuni 03:00 da CRM’dan olinadi; o‘z three.js yadrosi bilan 3D vitrina va yetkazish sahnasi.",
                      "8-dekabr holatiga 2 542 tovar, 4 bo‘lim, 26 sahifa; 177 commit."),
            "holat": "Ishlab turibdi",
            "alt": "Hamkor Savdo sayti, bosh sahifa",
            "tel_alt": "Hamkor Savdo sayti telefonda",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Kompaniyani, to‘rt filialni va do‘konda bor tovarlarni bitta saytda ko‘rsatish. Shart: sekin mobil internetda ham tez ochilsin, katalogni esa hech kim qo‘lda to‘ldirmasin."),
                ("h", "Katalog CRM’dan"),
                ("p", "Tovarlar Hamkor CRM’dan har kuni soat 03:00 da olinadi. 8-dekabr holatiga 2 542 ta: texnika 1 710, tilla 541, mebel 232, skuter 59. Narx yozilmaydi: kartada «Narxini bilish» va qo‘ng‘iroq. Qidiruv sinonimlarni tushunadi, filial bo‘yicha saralash bor."),
                ("rasm", "savdo-katalog", "Katalog: bo‘limlar va filiallar, 2 542 tovar, 08.12.2026 holati."),
                ("h", "3D"),
                ("p", "Modellar uchun o‘z three.js yadrom: model-viewer skroll paytida 2 soniyagacha qotirgani uchun undan voz kechdim. Muhit yorug‘ligi (PMREM) yo‘q, chunki Windows’da 1,2–1,5 soniya qotiradi; modellar meshopt bilan 5,2 MB dan 2,4 MB ga siqilgan va bittadan, ekranga yaqinlashganda yuklanadi."),
                ("vitrina", "Saytdagi 3D vitrinaning to‘rtta modeli. Sichqoncha yoki barmoq bilan aylantiring."),
                ("ul", ["Yetkazish sahnasi: do‘konda quti yuklanadi, pasport va karta tasdiqlanadi, mashina uyga yetib boradi. Mashina GLB’siz, koddan yasalgan; sahna ko‘rinmasa chizish to‘xtaydi.",
                        "Ranglar, shriftlar va logotip brendbukdan; logotip rasmdan vektorga o‘tkazilgan. Matn kontrasti hamma joyda kamida 4.5:1.",
                        "Har push’da lint va testlar o‘tsa, GitHub Actions saytni o‘zi chiqaradi."]),
                ("butun", "uzun-savdo", "Bosh sahifa to‘liq, 08.12.2026; ramka ichida aylantirib ko‘ring."),
                ("h", "Yonidagi ishlar"),
                ("p", "Narx kuzatuvi: raqobatchilarning Telegram guruhlaridagi e’lonlaridan narxlar ajratib olinadi, har bir do‘konga kunlik PDF faqat yangi va o‘zgargan narxlar bilan boradi."),
                ("rasm", "buklet", "Yevrobuklet, A4, uch buklama; bosmaga tayyor vektor fayl."),
            ]},
     "en": {"nom": "Hamkor Savdo", "tur": "Website, CRM catalog and 3D",
            "lid": "The site of a four-branch retail chain: the catalog refreshes from the CRM every night, products turn in 3D.",
            "qisqa": ("The site had no products: the catalog lived in the CRM, the site lived apart.",
                      "The catalog is pulled from the CRM daily at 03:00; an own three.js core runs the 3D showroom and a delivery scene.",
                      "2,542 products in 4 sections as of 8 December, 26 pages, 177 commits."),
            "holat": "Live",
            "alt": "Hamkor Savdo website, home page",
            "tel_alt": "Hamkor Savdo website on a phone",
            "bloklar": [
                ("h", "The problem"),
                ("p", "Show the company, its four branches and the goods actually in stock on one site. Constraints: fast on slow mobile connections, and nobody fills in the catalog by hand."),
                ("h", "Catalog from the CRM"),
                ("p", "Products are pulled from Hamkor CRM every day at 03:00. As of 8 December there are 2,542: appliances 1,710, gold 541, furniture 232, scooters 59. Prices are not shown: each card has “Ask the price” and a call button. Search understands synonyms, and you can filter by branch."),
                ("rasm", "savdo-katalog", "Catalog with sections and branches: 2,542 products as of 08.12.2026."),
                ("h", "3D"),
                ("p", "An own three.js core for the models: model-viewer froze scrolling for up to 2 seconds, so I dropped it. There is no environment lighting (PMREM), because it blocks Windows for 1.2–1.5 seconds; models are meshopt-compressed from 5.2 MB to 2.4 MB and load one at a time as they come near the screen."),
                ("vitrina", "Four models from the site’s 3D showroom. Drag with the mouse or a finger."),
                ("ul", ["A delivery scene: a box is loaded at the store, the passport and card are approved, the truck reaches the house. The truck is built in code without a GLB, and drawing stops when the scene is off screen.",
                        "Colours, fonts and the logo come from the brand book; the logo was traced to vector. Every text pair has at least 4.5:1 contrast.",
                        "When lint and tests pass on a push, GitHub Actions publishes the site."]),
                ("butun", "uzun-savdo", "The full home page on 08.12.2026; scroll inside the frame."),
                ("h", "Alongside"),
                ("p", "Price watching: prices are pulled from competitors’ posts in Telegram groups, and each store gets a daily PDF with only the new and changed prices."),
                ("rasm", "buklet", "Tri-fold A4 booklet, print-ready vector file."),
            ]}},

    {"slug": "oltinkol", "boshi": (2026, 10), "oxiri": None, "bosh": True,
     "vizual": {"kom": "charm-kom", "chizma": "chizma-charm", "tel": "charm-tel", "manzil": "linverno-tm.github.io/oltinkol-zona"},
     "stack": "HTML, CSS, JavaScript, Cloudflare Workers, D1",
     "havola": ("https://linverno-tm.github.io/oltinkol-zona/", "linverno-tm.github.io/oltinkol-zona"),
     "uz": {"nom": "Andijon Charm-Poyabzal Markazi", "tur": "Sayt, admin panel va Telegram bot",
            "lid": "Oltinko‘l tumanidagi charm-poyabzal zonasi uchun sayt, admin panel va arizalar boti.",
            "qisqa": ("Zonadagi do‘konlarni sotish va investor topish kerak edi.",
                      "Uch tilli sayt: teridan poyabzalgacha hikoya, zonaning 3D xaritasi; arizalar direksiya botiga karta bo‘lib tushadi.",
                      "14 bo‘lim, o‘zbek, rus va ingliz tilida; har arizani kim qabul qilgani ko‘rinib turadi."),
            "holat": "Ishlab turibdi",
            "alt": "Andijon Charm-Poyabzal Markazi sayti, bosh sahifa",
            "tel_alt": "Andijon Charm-Poyabzal Markazi sayti telefonda",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Zonadagi do‘konlarni sotish, poyabzal va charm ishlab chiqaruvchilarni hamda investorlarni jalb qilish."),
                ("h", "Yechim"),
                ("p", "Do‘konlar, kredit shartlari, imtiyozlar, investorlar va rezidentlar uchun sahifalar. Arizalar, do‘konlar va foydalanuvchilarni boshqarish uchun admin panel."),
                ("ul", ["Teridan poyabzalgacha hikoya va zonaning 3D xaritasi: og‘ir 3D qism faqat foydalanuvchi harakatidan keyin yuklanadi.",
                        "Sayt va mijozlar botidan kelgan ariza direksiya guruhiga karta bo‘lib tushadi: qabul qilindi, qo‘ng‘iroq qilindi, yopildi.",
                        "Instagram izohlari va xabarlari ham botga keladi, har kuni 20:00 da kunlik hisobot."]),
                ("butun", "uzun-charm", "Bosh sahifa to‘liq; ramka ichida aylantirib ko‘ring."),
                ("h", "Natija"),
                ("p", "14 ta bo‘lim, o‘zbek, rus va ingliz tilida; arizalar yo‘qolmaydi, kim qachon javob bergani kartada yozilib boradi."),
            ]},
     "en": {"nom": "Andijan Leather & Footwear Centre", "tur": "Website, admin panel and Telegram bot",
            "lid": "A site, admin panel and lead bot for a leather and footwear zone in Oltinko‘l district.",
            "qisqa": ("The zone needed to sell its shops and find investors.",
                      "A three-language site: the leather-to-shoe story and a 3D zone map; every lead lands in the board’s bot as a card.",
                      "14 sections in Uzbek, Russian and English; each lead shows who picked it up."),
            "holat": "Live",
            "alt": "Andijan Leather & Footwear Centre website, home page",
            "tel_alt": "Andijan Leather & Footwear Centre website on a phone",
            "bloklar": [
                ("h", "The problem"),
                ("p", "Sell the zone’s shops and attract footwear and leather makers and investors."),
                ("h", "What I built"),
                ("p", "Pages for shops, credit terms, incentives, investors and residents, plus an admin panel for applications, shops and users."),
                ("ul", ["The leather-to-shoe story and a 3D map of the zone: the heavy 3D part loads only after the visitor interacts.",
                        "Leads from the site and the customer bot arrive in the board’s group as cards: accepted, called, closed.",
                        "Instagram comments and messages come to the bot too, with a daily report at 20:00."]),
                ("butun", "uzun-charm", "The full home page; scroll inside the frame."),
                ("h", "Result"),
                ("p", "14 sections in Uzbek, Russian and English; no lead gets lost, and each card records who answered and when."),
            ]}},

    {"slug": "promix", "boshi": (2026, 10), "oxiri": (2026, 10), "konsept": True,
     "vizual": {"kom": "promix-kom", "chizma": "chizma-promix", "tel": "promix-tel", "manzil": "linverno-tm.github.io/promix-uz"},
     "stack": "Python, Jinja2, HTML, CSS, JavaScript, ffmpeg",
     "havola": ("https://linverno-tm.github.io/promix-uz/", "linverno-tm.github.io/promix-uz"),
     "uz": {"nom": "PROMIX", "tur": "Pardoz materiallari sayti",
            "lid": "Rossiyalik pardoz materiallari ishlab chiqaruvchisi uchun o‘zbekcha sayt namunasi.",
            "qisqa": ("Ishlab chiqaruvchining O‘zbekiston uchun o‘zbekcha sayti yo‘q edi.",
                      "Texnik tavsiflardan 30 mahsulotli katalog; chelakdan oqayotgan shpaklyovka kinemagrafi.",
                      "O‘zbek va rus tilida tayyor namuna; ochiq chiqarish ishlab chiqaruvchi roziligi bilan."),
            "alt": "PROMIX sayti, bosh sahifa",
            "tel_alt": "PROMIX sayti telefonda",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Pardoz materiallarini O‘zbekistondagi ustalar va do‘konlarga o‘z tilida tanishtirish: nima, qayerga, qancha sarflanadi."),
                ("h", "Yechim"),
                ("p", "Sayt Python va Jinja2 shablonlaridan yig‘iladi. 30 ta mahsulot ma’lumoti (sarf, qurish vaqti, qadoq) ishlab chiqaruvchining texnik tavsifidan olingan."),
                ("ul", ["Bosh qismdagi jonli fon: chelakdan oqayotgan shpaklyovka kinemagrafi, ffmpeg bilan siqilgan.",
                        "Harakatni kamaytirish so‘ralgan yoki trafik tejash rejimida video yuklanmaydi, oddiy surat turadi.",
                        "O‘zbek va rus tilida."]),
                ("video2", "PROMIX sayti uchun kinemagraf."),
                ("h", "Natija"),
                ("p", "Namuna sifatida tayyor. Savdo belgisi va qadoq suratlari ishlab chiqaruvchiniki, shuning uchun ochiq chiqarish ularning roziligi bilan."),
            ]},
     "en": {"nom": "PROMIX", "tur": "Finishing materials website",
            "lid": "A concept Uzbek-language site for a Russian maker of finishing materials.",
            "qisqa": ("The maker had no Uzbek-language site for Uzbekistan.",
                      "A 30-product catalog built from the spec sheets; a cinemagraph of filler pouring from a bucket.",
                      "A finished concept in Uzbek and Russian; going public needs the maker’s consent."),
            "alt": "PROMIX website, home page",
            "tel_alt": "PROMIX website on a phone",
            "bloklar": [
                ("h", "The problem"),
                ("p", "Introduce the finishing materials to builders and shops in Uzbekistan in their own language: what each product is, where it goes and how much you need."),
                ("h", "What I built"),
                ("p", "The site is generated from Python and Jinja2 templates. Data for 30 products (coverage, drying time, packaging) comes from the maker’s spec sheets."),
                ("ul", ["The living header background is a cinemagraph of filler pouring from a bucket, compressed with ffmpeg.",
                        "With reduced motion or data saver on, the video is not loaded and a still image is shown.",
                        "Uzbek and Russian."]),
                ("video2", "A cinemagraph for the PROMIX site."),
                ("h", "Result"),
                ("p", "Ready as a concept. The trademark and pack photos belong to the maker, so going public needs their consent."),
            ]}},

    {"slug": "mini-ges", "boshi": (2026, 10), "oxiri": None, "bosh": True,
     "vizual": {"kom": "uzun-ges", "uzun": True, "chizma": "chizma-ges", "tel": "ges-tel", "manzil": "linverno-tm.github.io/mini-ges-site"},
     "stack": "HTML, CSS, JavaScript, GitHub Actions",
     "havola": ("https://linverno-tm.github.io/mini-ges-site/", "linverno-tm.github.io/mini-ges-site"),
     "uz": {"nom": "MINI GES", "tur": "Sayt",
            "lid": "Kichik gidroelektrostansiyalar va ularni qurish xizmati uchun sayt.",
            "qisqa": ("Ulug‘nor (600 kVt) va Baliqchi (1 000 kVt) GES’larini tanitib, qurish xizmatini sotish kerak edi.",
                      "Freymvorksiz sayt: kanal videosi, ishlash sxemasi va 3D turbina; harakat CSS’da, JavaScript 16 KB.",
                      "Uch tilda; har o‘zgarishni CI tekshirib, o‘zi chiqaradi."),
            "alt": "MINI GES sayti, bosh sahifa",
            "tel_alt": "MINI GES sayti telefonda",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Ulug‘nor GES (600 kVt, ishlab turibdi) va Baliqchi GES (1 000 kVt) ni tanishtirish va mini-GES qurish xizmatini sotish."),
                ("h", "Yechim"),
                ("p", "Freymvorksiz statik sayt, g‘oyasi: sahifa — kanal. Suv turbinadan o‘tib tokka aylanadi: haqiqiy kanal videosi, ishlash sxemasi, 3D turbina (Sketchfab, CC BY) va ikki obyekt."),
                ("ul", ["Soha yangiliklari sahifa ochilganda emas, sayt yig‘ilayotganda yoziladi: begona saytga so‘rov ketmaydi.",
                        "Har bir o‘zgarishni CI tekshiradi va GitHub Pages’ga o‘zi chiqaradi.",
                        "Animatsiya kutubxonasi olib tashlangan: harakat CSS’da, telefonda sarlavha darhol ko‘rinadi.",
                        "O‘zbek, rus va ingliz tilida."]),
                ("butun", "uzun-ges", "Bosh sahifa to‘liq; ramka ichida aylantirib ko‘ring."),
                ("h", "Natija"),
                ("p", "Uch tilli sayt; yangilash uchun faqat o‘zgarishni yuborish kifoya, qolganini CI qiladi."),
            ]},
     "en": {"nom": "MINI GES", "tur": "Website",
            "lid": "A site for small hydro-power plants and the service of building them.",
            "qisqa": ("Present the Ulug‘nor (600 kW) and Baliqchi (1,000 kW) plants and sell the build service.",
                      "A framework-free site: canal video, a how-it-works diagram and a 3D turbine; motion in CSS, 16 KB of JavaScript.",
                      "Three languages; CI checks and publishes every change."),
            "alt": "MINI GES website, home page",
            "tel_alt": "MINI GES website on a phone",
            "bloklar": [
                ("h", "The problem"),
                ("p", "Present Ulug‘nor GES (600 kW, running) and Baliqchi GES (1,000 kW), and sell the service of building small hydro plants."),
                ("h", "What I built"),
                ("p", "A static site without a framework, built on one idea: the page is a canal. Water passes the turbine and becomes power: real canal video, a how-it-works diagram, a 3D turbine (Sketchfab, CC BY) and the two plants."),
                ("ul", ["Industry news is written in at build time, not fetched when the page opens, so no request goes to a third-party site.",
                        "CI checks every change and publishes it to GitHub Pages.",
                        "The animation library is gone: motion is CSS, and the headline shows at once on phones.",
                        "Uzbek, Russian and English."]),
                ("butun", "uzun-ges", "The full home page; scroll inside the frame."),
                ("h", "Result"),
                ("p", "A three-language site; an update is just a push, CI does the rest."),
            ]}},

    {"slug": "qogoz-bino", "boshi": (2026, 10), "oxiri": None, "bosh": True,
     "vizual": {"kom": "qsayt-kom", "chizma": "chizma-qsayt", "tel": "qogoz-bosh", "manzil": "qogozbinotv.uz"},
     "stack": "Python, aiogram 3, Telethon, three.js, GSAP, HTML, CSS",
     "havola": ("https://qogozbinotv.uz/", "qogozbinotv.uz"),
     "uz": {"nom": "Qog‘oz Bino", "tur": "Sayt, Telegram bot va mini app",
            "lid": "Do‘stimning @QogozBinoTVbot boti uchun o‘z bot, posterli mini app va har kino uchun sahifali sayt.",
            "qisqa": ("Bot Manybot’ga bog‘liq edi, seriallarni ko‘rib tanlash uchun katalog ham, qidiruvda chiqadigan sayt ham yo‘q edi.",
                      "O‘z bot (aiogram 3), posterli mini app va botning katalogidan har soat yig‘iladigan sayt: 3D poster halqasi va kinozal.",
                      "Sayt 8-dekabrda ishga tushdi: birinchi yig‘ishda taxminan 10 300 fayl; mini app bot menyusidan ochiladi."),
            "alt": "Qog‘oz Bino sayti, bosh sahifa: posterlar fazoda",
            "tel_alt": "Qog‘oz Bino mini app: yangi qismlar",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Botda serial ko‘p, lekin u Manybot konstruktorida ishlardi, ularni ko‘rib tanlash uchun katalog yo‘q edi, qidiruv tizimlari esa botni umuman ko‘rmasdi."),
                ("h", "Bot va mini app"),
                ("p", "Manybot o‘rniga o‘z bot: menyu daraxti, video ombor kanaldan nusxa sifatida yuboriladi, har serialga muqova. Katalogni botning o‘zidan yig‘adigan skript va shu katalog bilan ishlaydigan mini app."),
                ("tel", [("qogoz-bosh", "Mini app: yangi qismlar va haftaning eng ko‘p ko‘rilganlari."), ("qogoz-serial", "Mini app: serial sahifasi.")]),
                ("ul", ["Kirill va lotinda jonli qidiruv, bo‘lim va janr bo‘yicha saralash.",
                        "Serial tanlansa, kartani va qismlarni botning o‘zi beradi.",
                        "Har qism kamida 480p; vertikal va sifatsiz videolar olinmaydi."]),
                ("h", "Sayt"),
                ("p", "qogozbinotv.uz Python generatorida botning katalogidan har soat qayta yig‘iladi: har kino va serial uchun o‘z sahifasi, ro‘yxatlarda 48 tadan. Birinchi commit 7-dekabrda, ishga tushirish 8-dekabrda."),
                ("ul", ["Bosh sahifada botdagi 24 ta poster fazoda sochilgan; skroll bilan 3D halqaga yig‘iladi va sichqonchaga qarab egiladi.",
                        "Kinozal: three.js’da 3D kinoteatr yo‘lagi; kino sahifasida poster 3D’da qiyshayadi.",
                        "Kuchsiz qurilma yoki kam harakat so‘ralsa yengil rejim: three.js umuman yuklanmaydi, o‘rniga poster qatori."]),
                ("butun", "uzun-qsayt", "Sayt bosh sahifasi to‘liq, 08.12.2026; ramka ichida aylantirib ko‘ring."),
                ("h", "Natija"),
                ("p", "Mini app BotFather’dagi menyu tugmasi orqali ochiladi, bot o‘z serverida ishlaydi, sayt esa kinolarni qidiruvdan botga olib keladi."),
            ]},
     "en": {"nom": "Qog‘oz Bino", "tur": "Website, Telegram bot and mini app",
            "lid": "For my friend’s @QogozBinoTVbot: an own bot, a poster mini app and a site with a page for every film.",
            "qisqa": ("The bot depended on Manybot, had no catalog to browse and no site that search engines could find.",
                      "An own bot (aiogram 3), a poster mini app and a site rebuilt hourly from the bot’s catalog: a 3D poster ring and a cinema hall.",
                      "The site went live on 8 December: about 10,300 files on the first build; the mini app opens from the bot menu."),
            "alt": "Qog‘oz Bino website, home page: posters floating in space",
            "tel_alt": "Qog‘oz Bino mini app: new episodes",
            "bloklar": [
                ("h", "The problem"),
                ("p", "The bot had plenty of series, but it ran on the Manybot builder, had no catalog to browse, and search engines could not see it at all."),
                ("h", "Bot and mini app"),
                ("p", "An own bot in place of Manybot: a menu tree, videos sent as copies from a storage channel, a cover for every series. A script builds the catalog from the bot itself, and a mini app runs on that catalog."),
                ("tel", [("qogoz-bosh", "Mini app: new episodes and the week’s most watched."), ("qogoz-serial", "Mini app: a series page.")]),
                ("ul", ["Live search in Cyrillic and Latin, filters by section and genre.",
                        "Picking a series hands over to the bot, which sends the card and episodes.",
                        "Every episode is at least 480p; vertical and low-quality videos are rejected."]),
                ("h", "Website"),
                ("p", "qogozbinotv.uz is rebuilt every hour by a Python generator from the bot’s catalog: a page for every film and series, 48 per list page. First commit on 7 December, live on 8 December."),
                ("ul", ["The home page scatters 24 of the bot’s posters in space; scrolling gathers them into a 3D ring that leans toward the mouse.",
                        "The cinema hall is a three.js corridor; on a film page the poster tilts in 3D.",
                        "On a weak device or with reduced motion there is a light mode: three.js is not loaded at all, a row of posters takes its place."]),
                ("butun", "uzun-qsayt", "The full home page on 08.12.2026; scroll inside the frame."),
                ("h", "Result"),
                ("p", "The mini app opens from the bot’s menu button in BotFather, the bot runs on its own server, and the site brings people from search to the bot."),
            ]}},

    {"slug": "hamkor-crm-figma", "boshi": (2026, 12), "oxiri": (2026, 12), "bosh": True,
     "vizual": {"figma": True},
     "stack": "Figma, Figma Plugin API, JavaScript",
     "uz": {"nom": "Hamkor CRM Figma’da", "tur": "Dizayn tizimi va ekranlar xaritasi",
            "lid": "Hamkor CRM’ning 335 ta sahifasi Figma’da uch o‘lchamda: kompyuter, planshet va telefon.",
            "qisqa": ("CRM tez o‘sdi: 335 sahifa koddagina bor edi, dizaynni ko‘rib muhokama qilish uchun yagona joy yo‘q edi.",
                      "Sahifalar ro‘yxatidan Figma’da chizadigan generator: CRM ranglari va komponentlari, demo ma’lumot.",
                      "4-dekabrda 1 005 ta freym: 335 sahifa × 1440, 768 va 360 px, 15 bo‘limga ajratilgan."),
            "holat": "Tayyor",
            "alt": "Hamkor CRM Figma fayli xaritasi: 15 bo‘lim, 335 sahifa, uch o‘lcham",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "26-oktabrda 244 ta, 4-dekabrda 335 ta sahifaga yetgan CRM’ni bir qarashda ko‘rish: qaysi bo‘limda nechta oyna, telefonda va planshetda ular qanday turadi."),
                ("h", "Yechim"),
                ("p", "Skrinshotdan voz kechdim: Figma’da chizilgan freym tahrirlanadi, rasm esa yo‘q. CRM marshrutlaridan sahifalar ro‘yxati olindi va Figma ichida ishlaydigan generator har sahifani CRM komponentlari va ranglaridan (#4A6378, #DFD01F, Roboto) yasadi."),
                ("figma", "Har nuqta bitta sahifa. Bo‘limlar CRM menyusidagi tartibda, uch ustun — uch o‘lcham."),
                ("ul", ["Sahifa turi bo‘yicha andozalar: jadval 180, forma 68, chop etish 30, tafsilot 16, bo‘lim boshi 6, boshqa 35.",
                        "Ma’lumot demo bazadan; haqiqiy mijoz yoki summa yo‘q.",
                        "Generator Figma faylining o‘zida saqlangan: CRM’ga sahifa qo‘shilsa, qayta ishga tushiriladi."]),
                ("h", "Natija"),
                ("p", "4-dekabr 2026: 1 005 freym, 15 bo‘lim. Eng kattasi Tashkilot (98 sahifa) va Boshqaruv (78)."),
            ]},
     "en": {"nom": "Hamkor CRM in Figma", "tur": "Design system and screen map",
            "lid": "All 335 pages of Hamkor CRM in Figma at three sizes: desktop, tablet and phone.",
            "qisqa": ("The CRM grew fast: 335 pages existed only in code, with no single place to look at the design.",
                      "A generator that draws every page in Figma from the page list, with the CRM’s colours and components and demo data.",
                      "1,005 frames on 4 December: 335 pages × 1440, 768 and 360 px, in 15 sections."),
            "holat": "Done",
            "alt": "Map of the Hamkor CRM Figma file: 15 sections, 335 pages, three sizes",
            "bloklar": [
                ("h", "The problem"),
                ("p", "See at a glance a CRM that went from 244 pages on 26 October to 335 on 4 December: how many screens each section has, and how they sit on a phone and a tablet."),
                ("h", "What I built"),
                ("p", "I dropped screenshots: a frame drawn in Figma can be edited, a picture can’t. The page list came from the CRM routes, and a generator running inside Figma built each page from the CRM’s components and colours (#4A6378, #DFD01F, Roboto)."),
                ("figma", "Each dot is one page. Sections follow the CRM menu; the three columns are the three sizes."),
                ("ul", ["Templates by page type: table 180, form 68, print 30, detail 16, section hub 6, other 35.",
                        "Data comes from a demo database; no real customers or amounts.",
                        "The generator is stored inside the Figma file, so it can be rerun when the CRM gets a new page."]),
                ("h", "Result"),
                ("p", "4 December 2026: 1,005 frames in 15 sections. The largest are Organisation (98 pages) and Management (78)."),
            ]}},

    {"slug": "auditlar", "boshi": (2026, 11), "oxiri": (2026, 12), "bosh": True,
     "vizual": {"grafik": "audit-texnomart"},
     "stack": "Python, Telethon, pandas, matplotlib, openpyxl",
     "uz": {"nom": "Raqobat auditlari", "tur": "Ma’lumot tahlili va hisobotlar",
            "lid": "Hamkor Savdo uchun uchta raqobatchi tarmoq, uchta o‘z do‘koni va 83 ta sayt bo‘yicha tekshiriladigan hisobotlar.",
            "qisqa": ("Raqobatchilar qanday aksiya qilishi va qancha ustama olishi taxmin bilan aytilardi.",
                      "Ochiq Telegram kanallar, Instagram va saytlardan 93 kunlik ma’lumot yig‘ilib, Excel baza va PDF hisobotga aylanadi.",
                      "6 audit (28.08–28.11.2026) va 2 sayt tadqiqoti; har raqam yonida: fakt, hisob yoki taxmin."),
            "holat": "Topshirilgan",
            "alt": "TEXNOMART qisqa aksiyalari kalendari: 93 kunda 32 aksiya, mexanika bo‘yicha",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Hamkor Savdo raqobatchilari ISHONCH, IDEA va TEXNOMART nima va qachon taklif qilishini, muddatli to‘lovga qancha ustama qo‘yishini raqam bilan bilish, so‘ng o‘z do‘konlarini xuddi shu usulda tekshirish."),
                ("h", "Yechim"),
                ("p", "Bir xil davr (28.08–28.11.2026, 93 kun) va bir xil usul. Postlar ochiq Telegram kanallardan Telethon bilan olinadi, aksiyalar kodlanadi (K01, K02…), narx va oylik to‘lovdan ustama hisoblanadi. Har raqam [F] fakt, [T] hisob yoki [X] taxmin deb belgilanadi."),
                ("rasm", "audit-texnomart", "TEXNOMART: 93 kunning birortasi ham aksiyasiz emas, 32 qisqa aksiya. Manba: kanalning 358 posti."),
                ("ul", ["Har audit: Excel baza (13–16 varaq), HTML va PDF hisobot, 10–21 grafik.",
                        "IDEA: 36 oylik muddatli to‘lov narxdan 46% qimmat; ISHONCH: 31 qisqa aksiyaning 17 tasi «0-0-12».",
                        "O‘z do‘konlari (Andijon, Shahrixon, Asaka) bo‘yicha raqamlar ichki, shuning uchun bu yerda yo‘q."]),
                ("rasm", "audit-idea", "IDEA va ISHONCH bir xil davr va bir xil usulda."),
                ("h", "Sayt tadqiqotlari"),
                ("p", "7–8-dekabrda hamkorsavdo.uz uchun ikki tadqiqot: 39 sayt (O‘zbekiston, zargarlik va xalqaro do‘konlar) va dizayn, animatsiya va 3D bo‘yicha 44 sayt. Har birida 26 g‘oya, saytlar havolasi va og‘irligi bilan; bir qismi shu kuniyoq saytga chiqdi."),
                ("h", "Natija"),
                ("p", "Aksiya va ustama haqidagi qarorlar endi manbasi ko‘rsatilgan raqamlarga tayanadi."),
            ]},
     "en": {"nom": "Competitor audits", "tur": "Data analysis and reports",
            "lid": "Checkable reports for Hamkor Savdo on three rival chains, three of its own stores and 83 websites.",
            "qisqa": ("How rivals ran promotions and how much they marked up installments was a matter of guesswork.",
                      "93 days of data from public Telegram channels, Instagram and websites, turned into an Excel base and a PDF report.",
                      "6 audits (28.08–28.11.2026) and 2 website studies; every number is marked as fact, calculation or estimate."),
            "holat": "Delivered",
            "alt": "TEXNOMART short promotions calendar: 32 promotions in 93 days, by mechanic",
            "bloklar": [
                ("h", "The problem"),
                ("p", "Know in numbers what Hamkor Savdo’s rivals ISHONCH, IDEA and TEXNOMART offer and when, and how much they add for installments, then check its own stores the same way."),
                ("h", "What I built"),
                ("p", "One period (28.08–28.11.2026, 93 days) and one method. Posts come from public Telegram channels via Telethon, promotions get codes (K01, K02…), and the markup is calculated from the price and the monthly payment. Every number is marked [F] fact, [T] calculated or [X] estimate."),
                ("rasm", "audit-texnomart", "TEXNOMART: not one of the 93 days without a promotion, 32 short promotions. Source: 358 channel posts."),
                ("ul", ["Each audit: an Excel base (13–16 sheets), an HTML and a PDF report, 10–21 charts.",
                        "IDEA: a 36-month installment costs 46% more than the price; ISHONCH: 17 of 31 short promotions were “0-0-12”.",
                        "Figures on the client’s own stores (Andijan, Shahrixon, Asaka) are internal, so they are not shown here."]),
                ("rasm", "audit-idea", "IDEA and ISHONCH over the same period, by the same method."),
                ("h", "Website studies"),
                ("p", "On 7–8 December, two studies for hamkorsavdo.uz: 39 sites (Uzbek, jewellery and international stores) and 44 sites on design, animation and 3D. Each has 26 ideas with links and page weight; some went live on the site the same day."),
                ("h", "Result"),
                ("p", "Decisions on promotions and markups now rest on numbers with a named source."),
            ]}},

    {"slug": "mijozlar-ilovasi", "boshi": (2026, 10), "oxiri": None,
     "vizual": {"tellar": ["mobil-bosh", "mobil-katalog", "mobil-tolovlar"]},
     "stack": "Flutter, Dart, Riverpod",
     "uz": {"nom": "Hamkor mijozlar ilovasi", "tur": "Mobil ilova, Android va iPhone",
            "lid": "Muddatli to‘lov bilan xarid qilgan mijozlar uchun telefon ilovasi.",
            "holat": "Do‘konlarga chiqarishga tayyorlanmoqda",
            "alt": "Hamkor mijozlar ilovasi: bosh sahifa, katalog va to‘lovlar tarixi",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Shartnomasi, keyingi to‘lovi yoki qolgan qarzini bilish uchun mijoz do‘konga borishi yoki qo‘ng‘iroq qilishi kerak edi. Do‘konda esa eslatma va aksiyalarni mijozga to‘g‘ridan-to‘g‘ri yetkazish yo‘li yo‘q edi."),
                ("h", "Yechim"),
                ("p", "Ilova Hamkor CRM’ning mijoz API’siga ulanadi. Kirish telefon raqami va SMS kod bilan; token telefonning xavfsiz xotirasida (iOS Keychain, Android Keystore) saqlanadi."),
                ("tel", [("mobil-bosh", "Bosh sahifa. Summalarni ilovaning o‘zi yashiradi."), ("mobil-katalog", "Katalog: narx oylik to‘lov bilan."), ("mobil-tolovlar", "To‘lovlar tarixi oylar bo‘yicha.")]),
                ("ul", ["Har bo‘lim to‘rt qatlamda: model, ma’lumot, holat va ekran. Ekran API’ga to‘g‘ridan-to‘g‘ri murojaat qilmaydi.",
                        "Testlar internetsiz ishlaydi: server o‘rniga namuna javoblar beriladi.",
                        "Birinchi versiya Expo (React Native) da yozilgan edi; 7-oktabrda ekranlar va API o‘zgarmagan holda Flutter’ga ko‘chirildi.",
                        "O‘zbek (kirill va lotin) va rus tilida, yorug‘ va qorong‘i mavzu."]),
                ("h", "Natija"),
                ("p", "Android, iPhone va web uchun bitta kod. Ilova hozir do‘konlarga chiqarishga tayyorlanmoqda."),
            ],
            "izoh": "Demo mijoz; ism va summalar yopilgan."},
     "en": {"nom": "Hamkor customer app", "tur": "Mobile app, Android and iPhone",
            "lid": "A phone app for customers who bought on installments.",
            "holat": "Being prepared for the stores",
            "alt": "Hamkor customer app: home, catalog and payment history",
            "bloklar": [
                ("h", "The problem"),
                ("p", "To check their contract, next payment or remaining debt, customers had to visit the store or call. The store had no direct way to send them reminders and offers."),
                ("h", "What I built"),
                ("p", "The app talks to Hamkor CRM’s customer API. Sign-in is a phone number and an SMS code; the token lives in the phone’s secure storage (iOS Keychain, Android Keystore)."),
                ("tel", [("mobil-bosh", "Home. The app hides amounts itself."), ("mobil-katalog", "Catalog priced by monthly payment."), ("mobil-tolovlar", "Payment history by month.")]),
                ("ul", ["Each feature has four layers: model, data, state and screen. Screens never call the API directly.",
                        "Tests run offline against sample responses instead of a server.",
                        "The first version was written in Expo (React Native); on 7 October it moved to Flutter with the same screens and API.",
                        "Uzbek (Cyrillic and Latin) and Russian, light and dark themes."]),
                ("h", "Result"),
                ("p", "One codebase for Android, iPhone and web. The app is now being prepared for the stores."),
            ],
            "izoh": "Demo customer; name and amounts are hidden."}},

    {"slug": "kino-tv", "boshi": (2026, 10), "oxiri": (2026, 10),
     "vizual": {"tellar": ["kino-bosh", "kino-serial"]},
     "stack": "Python, aiogram 3, SQLite, Cloudflare Pages",
     "havola": ("https://t.me/linvkino_bot", "@linvkino_bot"),
     "uz": {"nom": "KINO TV", "tur": "Telegram bot va mini app",
            "lid": "Seriallar va kinolar uchun Telegram bot va mini app.",
            "alt": "KINO TV mini app: bosh sahifa va serial sahifasi",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Ko‘p qismli serialni Telegram’da ko‘rish noqulay: kerakli qismni topish qiyin, qayerda to‘xtaganingiz esdan chiqadi. Admin uchun esa har bir yangi qism qo‘l ishi edi."),
                ("h", "Yechim"),
                ("p", "Admin yopiq ombor kanalga video joylaydi, bot postni o‘zi o‘qib katalogga yozadi va kod beradi. Video foydalanuvchiga nusxa sifatida yuboriladi, shuning uchun hajm chegarasi yo‘q."),
                ("tel", [("kino-bosh", "Mini app bosh sahifasi."), ("kino-serial", "Serial sahifasi va qismlar.")]),
                ("ul", ["Mini app yig‘ishsiz HTML, CSS va JavaScript; Cloudflare Pages’da turadi, katalog chekkada 60 soniya keshlanadi.",
                        "Qaysi qismda to‘xtaganingizni eslab qoladi va keyingisidan davom ettiradi; saqlanganlar ro‘yxati bor.",
                        "Bot va mini app bitta API’dan foydalanadi."]),
                ("h", "Natija"),
                ("p", "Katalogda 158 ta serial va 543 ta kino, 8 ta bo‘lim."),
            ]},
     "en": {"nom": "KINO TV", "tur": "Telegram bot and mini app",
            "lid": "A Telegram bot and mini app for series and films.",
            "alt": "KINO TV mini app: home and a series page",
            "bloklar": [
                ("h", "The problem"),
                ("p", "Watching a long series in Telegram is awkward: the right episode is hard to find and you lose where you stopped. For the admin, every new episode was manual work."),
                ("h", "What I built"),
                ("p", "The admin posts a video to a private storage channel; the bot reads the post, adds it to the catalog and assigns a code. Videos are sent to users as copies, so there is no size limit."),
                ("tel", [("kino-bosh", "Mini app home."), ("kino-serial", "Series page with episodes.")]),
                ("ul", ["The mini app is plain HTML, CSS and JavaScript on Cloudflare Pages, with the catalog cached at the edge for 60 seconds.",
                        "It remembers where you stopped and continues from the next episode; there is a saved list.",
                        "The bot and the mini app share one API."]),
                ("h", "Result"),
                ("p", "158 series and 543 films in 8 sections."),
            ]}},

    {"slug": "shuxrat-ogli", "boshi": (2026, 10), "oxiri": (2026, 10), "konsept": True,
     "vizual": {"kom": "uzun-shuxrat", "uzun": True, "manzil": "linverno-tm.github.io/shuxrat-ogli-v2"},
     "stack": "HTML, CSS, JavaScript, SVG, Veo",
     "havola": ("https://linverno-tm.github.io/shuxrat-ogli-v2/", "linverno-tm.github.io/shuxrat-ogli-v2"),
     "uz": {"nom": "Shuxrat o‘g‘li", "tur": "Brend sayti",
            "lid": "«Baraka hamkor parranda» XK markasi uchun uch tilli brend sayti.",
            "alt": "Shuxrat o‘g‘li sayti, bosh sahifa",
            "bloklar": [
                ("h", "Vazifa"),
                ("p", "Mahsulotlarni ko‘rsatish, ulgurji xaridorni ariza qoldirishga olib kelish va qayerdan sotib olish mumkinligini aniq aytish."),
                ("h", "Yechim"),
                ("p", "SVG logo animatsiyasi, mahsulotlar va assortiment jadvali, ulgurji buyurtma arizasi va xarita. Matn bitta faylda yoziladi, ruscha va inglizcha sahifalar skript bilan yasaladi."),
                ("video", "Bosh qismdagi jonli video Veo bilan yaratilgan."),
                ("butun", "uzun-shuxrat", "Bosh sahifa to‘liq; ramka ichida aylantirib ko‘ring."),
                ("h", "Natija"),
                ("p", "Namuna sifatida topshirilgan. Mijozdan keladigan ma’lumot joylari maxsus ko‘rish rejimida belgilangan; soxta sharh yoki raqam qo‘yilmagan."),
            ]},
     "en": {"nom": "Shuxrat o‘g‘li", "tur": "Brand website",
            "lid": "A three-language brand site for the “Baraka hamkor parranda” poultry brand.",
            "alt": "Shuxrat o‘g‘li website, home page",
            "bloklar": [
                ("h", "The problem"),
                ("p", "Show the products, bring wholesale buyers to the order form and say clearly where to buy."),
                ("h", "What I built"),
                ("p", "An SVG logo animation, products and a range table, a wholesale order form and a map. The text is written in one file; the Russian and English pages are generated by a script."),
                ("video", "The live video in the header was made with Veo."),
                ("butun", "uzun-shuxrat", "The full home page; scroll inside the frame."),
                ("h", "Result"),
                ("p", "Delivered as a concept. Places waiting for the client’s data are marked in a review mode; no fake reviews or numbers were added."),
            ]}},
]

BOSHQA = [
    {"sana": (2026, 9), "url": "https://github.com/linverno-tm/accounting-report",
     "uz": ("Kameral hisobot", "Hisob-faktura va kassa cheklaridan soliq tekshiruvi uchun hisobotni o‘zi yig‘adi."),
     "en": ("Tax audit report", "Builds the tax-audit report from invoices and cash receipts.")},
    {"sana": (2026, 2), "url": "https://github.com/linverno-tm/chatforge",
     "uz": ("ChatForge", "Flutter’da messenjer: shaxsiy yozishmalar va push-xabarnoma."),
     "en": ("ChatForge", "A Flutter messenger: one-to-one chats and push notifications.")},
    {"sana": (2026, 2), "url": "https://github.com/linverno-tm/bulk-sms",
     "uz": ("Ommaviy SMS", "Excel yoki CSV ro‘yxatdan SMS yuboradigan Android ilova."),
     "en": ("Bulk SMS", "An Android app that sends SMS from an Excel or CSV list.")},
    {"sana": (2026, 1), "url": "https://github.com/linverno-tm/task-manager",
     "uz": ("Vazifalar ilovasi", "Internetsiz ishlaydi, aloqa tiklanganda o‘zi sinxronlanadi."),
     "en": ("Task manager", "Works offline and syncs on its own when the connection returns.")},
]

# Jarayon rasmlari: ko'k qalam chiziqlari (pathLength=1 — chizilish animatsiyasi uchun)
QADAM_SVG = [
    '<rect x="6" y="8" width="108" height="76" rx="4"/><path d="M6 22h108"/><rect x="16" y="32" width="52" height="20" rx="2"/><path d="M16 62h40M16 70h28"/><rect x="78" y="32" width="26" height="42" rx="2"/>',
    '<path d="M38 26 18 46l20 20M82 26l20 20-20 20M68 18 52 74"/>',
    '<rect x="6" y="14" width="66" height="46" rx="3"/><path d="M28 72h22M39 60v12"/><rect x="62" y="30" width="34" height="48" rx="3"/><rect x="98" y="40" width="18" height="36" rx="3"/>',
    '<rect x="6" y="16" width="108" height="62" rx="4"/><path d="M6 30h108"/><circle cx="18" cy="23" r="2.5"/><path d="M40 54l12 12 26-28"/>',
]


def e(s):
    return html.escape(s, quote=True)


FIGMA = json.load(open(os.path.join(ROOT, "tools", "figma.json"), encoding="utf-8"))
FIGMA_NOM = {
    "uz": {"desktop": "Ish stoli", "tashkilot": "Tashkilot", "ish-haqqi": "Ish haqi", "otchetlar": "Hisobotlar",
           "malumotlar": "Ma’lumotlar", "boshlangich": "Boshlang‘ich", "call-center": "Qo‘ng‘iroq markazi",
           "marketing": "Marketing", "top-tovarlar": "TOP tovarlar", "undiruv": "Undiruv", "integratsiya": "Integratsiyalar",
           "vnebalans": "Balansdan tashqari", "boshqaruv": "Boshqaruv", "chop": "Chop etish", "tizim": "Kirish va tizim"},
    "en": {"desktop": "Desktop", "tashkilot": "Organisation", "ish-haqqi": "Payroll", "otchetlar": "Reports",
           "malumotlar": "Data", "boshlangich": "Initial data", "call-center": "Call centre",
           "marketing": "Marketing", "top-tovarlar": "Top products", "undiruv": "Collections", "integratsiya": "Integrations",
           "vnebalans": "Off-balance", "boshqaruv": "Management", "chop": "Printing", "tizim": "Sign-in and system"},
}
FIGMA_TUR = {"uz": (("j", "jadval"), ("f", "forma"), ("c", "chop etish"), ("x", "boshqa")),
             "en": (("j", "table"), ("f", "form"), ("c", "print"), ("x", "other"))}


def figma_svg(til, alt):
    """Hamkor CRM Figma fayli xaritasi: har nuqta — bitta sahifa (tools/figma.json, generator ro'yxatidan)."""
    Q, S, X = "#2442d0", "#16191e", "#9aa1ab"
    L, step, per, row = 150, 11, 40, 11
    out, y = [], 58
    # tepada uch o'lcham: 1440 / 768 / 360
    out.append(f'<g fill="none" stroke="{Q}" stroke-width="1.2"><rect x="{L}" y="8" width="64" height="40" rx="3"/>'
               f'<rect x="{L + 80}" y="12" width="27" height="36" rx="3"/><rect x="{L + 122}" y="22" width="13" height="26" rx="3"/></g>'
               f'<g font-size="10" fill="{Q}"><text x="{L + 32}" y="31" text-anchor="middle">1440</text>'
               f'<text x="{L + 93}" y="33" text-anchor="middle">768</text><text x="{L + 152}" y="40">360</text>'
               f'<text x="{L + 190}" y="33" fill="{S}" font-size="12" font-weight="600">× 335 = 1 005</text></g>')
    for g in FIGMA:
        n = len(g["t"])
        out.append(f'<text x="{L - 12}" y="{y + 8}" text-anchor="end" font-size="11" fill="{S}">{e(FIGMA_NOM[til][g["k"]])} '
                   f'<tspan fill="{X}">{n}</tspan></text>')
        for i, ch in enumerate(g["t"]):
            x, yy = L + (i % per) * step, y + (i // per) * row
            if ch == "j":
                out.append(f'<rect x="{x}" y="{yy}" width="8" height="8" rx="1.5" fill="{Q}"/>')
            elif ch == "f":
                out.append(f'<rect x="{x}" y="{yy}" width="8" height="8" rx="1.5" fill="{S}"/>')
            elif ch == "c":
                out.append(f'<rect x="{x + .6}" y="{yy + .6}" width="6.8" height="6.8" rx="1.5" fill="none" stroke="{Q}" stroke-width="1.2"/>')
            else:
                out.append(f'<rect x="{x}" y="{yy}" width="8" height="8" rx="1.5" fill="{X}"/>')
        y += ((n - 1) // per + 1) * row + 7
    y += 8
    lx = L
    for k, nom in FIGMA_TUR[til]:
        f = {"j": f'fill="{Q}"', "f": f'fill="{S}"', "c": f'fill="none" stroke="{Q}" stroke-width="1.2"', "x": f'fill="{X}"'}[k]
        out.append(f'<rect x="{lx}" y="{y}" width="8" height="8" rx="1.5" {f}/><text x="{lx + 13}" y="{y + 8}" font-size="11" fill="{S}">{e(nom)}</text>')
        lx += 13 + len(nom) * 6.2 + 18
    h = y + 16
    return (f'<svg class="figma-xarita" viewBox="0 0 {L + per * step + 8} {h}" role="img" aria-label="{e(alt)}">'
            + "".join(out) + "</svg>")


VITRINA = [
    ("muzlatgich", {"uz": "Muzlatgich", "en": "Fridge"}, "French Door Refrigerator", "Smokahontas",
     "https://sketchfab.com/3d-models/french-door-refrigerator-stainless-ebe62ed6dd9b446a9c9b7d7d6a8086e7", "CC BY 4.0"),
    ("kir-mashina", {"uz": "Kir mashina", "en": "Washer"}, "Washing Machine Samsung WF7602S8C", "Gnel-Mkrtchyan-1982",
     "https://sketchfab.com/3d-models/washing-machine-samsung-wf7602s8c-65ac032a09144e6298fb154d768c86a1", "CC BY 4.0"),
    ("divan", {"uz": "Divan", "en": "Sofa"}, "Sofa 03", "Fran Calvente", "https://polyhaven.com/a/sofa_03", "CC0"),
    ("skuter", {"uz": "Skuter", "en": "Scooter"}, "Moto Vespa", "mohamed ouartassi",
     "https://sketchfab.com/3d-models/moto-vespa-f1c7cacdbc954b48a4062a4734617afb", "CC BY 4.0"),
]


def vitrina(til, izoh):
    u = U[til]
    tug = "".join(f'<button type="button" data-model="{m}" data-poster="{ver(f"/3d/{m}.webp")}" aria-pressed="{"true" if i == 0 else "false"}">{e(n[til])}</button>'
                  for i, (m, n, *_r) in enumerate(VITRINA))
    mual = "; ".join(f'<a href="{url}">{e(t)}</a> — {e(a)}, {lic}' for _m, _n, t, a, url, lic in VITRINA)
    return (f'<figure class="keng vitrina" data-3d="{ver("/js/sahna3d.js")}">'
            f'<div class="vitrina__sahna"><img class="vitrina__poster" src="{ver("/3d/muzlatgich.webp")}" alt="" width="640" height="640" loading="lazy" decoding="async">'
            f'<button class="vitrina__tugma" type="button" hidden>{e(u["uch_d"])}</button></div>'
            f'<div class="vitrina__tanlov" role="group" aria-label="{e(u["model"])}" hidden>{tug}</div>'
            f'<figcaption>{e(izoh)}<span class="vitrina__muallif">{e(u["mualliflar"])}: {mual}.</span></figcaption></figure>')


def picture(name, alt, sizes, lazy=True, high=False, cls=""):
    m = RASM[name]
    ws = sorted(m["widths"])
    def srcset(ext):
        return ", ".join(f"{ver(f'/img/{name}-{w}.{ext}')} {w}w" for w in ws)
    w0, h0 = ws[-1], round(m["h"] * ws[-1] / m["w"])
    attrs = f'width="{w0}" height="{h0}" alt="{e(alt)}"'
    attrs += ' loading="lazy" decoding="async"' if lazy else ""
    attrs += ' fetchpriority="high"' if high else ""
    attrs += f' class="{(cls + " lq").strip()}" style="background-image: url({lqip(f'/img/{name}-{ws[0]}.webp')})"'
    return (f'<picture><source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{srcset("webp")}" sizes="{sizes}">'
            f'<img src="{ver(f"/img/{name}-{ws[0]}.webp")}" {attrs}></picture>')


def chizma(name, lazy=True):
    """Ko'k chizma qatlami: faqat bezak, skroll bilan yo'qoladi (CSS)."""
    if not name or name not in RASM:
        return ""
    m = RASM[name]
    return (f'<img class="chizma" src="{ver(f'/img/{name}.webp')}" alt="" width="{m["w"]}" height="{m["h"]}"{' loading="lazy"' if lazy else ''} decoding="async">'
            '<span class="skaner" aria-hidden="true"></span>')


def sana(til, ym):
    return f"{U[til]['oy'][ym[1] - 1]} {ym[0]}"


def davr(til, p):
    b = sana(til, p["boshi"])
    if p["oxiri"] is None:
        return f"{b} – {U[til]['hozir']}"
    return b if p["oxiri"] == p["boshi"] else f"{b} – {sana(til, p['oxiri'])}"


def yol(til, slug=None):
    b = "/" if til == "uz" else "/en/"
    return b if slug is None else f"{b}ishlar/{slug}/"


IZ = ('<svg class="iz" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
      '<rect x="0.5" y="0.5" width="99" height="99" rx="2" pathLength="1" vector-effect="non-scaling-stroke"/></svg>')


def kod_parcha():
    """«Kod» bosqichi uchun haqiqiy kod: shu saytning 3D yadrosidan (tools/3d/sahna.js) bitta funksiya."""
    src = open(os.path.join(ROOT, "tools", "3d", "sahna.js"), encoding="utf-8").read()
    m = re.search(r"^function qism\(.*?^}", src, re.S | re.M)
    qator = []
    for q in m.group(0).splitlines():
        t = e(q)
        if q.strip().startswith("//"):
            t = f'<i>{t}</i>'
        else:
            t = re.sub(r"\b(function|const|new|return)\b", r"<b>\1</b>", t)
        qator.append(t)
    return "\n".join(qator)


def jarayon_ekran(til):
    """Qanday ishlayman: chapda qotib turgan ekran — chizma → kod → sinov → ishga tushgan (skroll bilan almashadi)."""
    crm = LOYIHALAR[0]
    olcham = ('<svg class="j-olcham" viewBox="0 0 160 100" preserveAspectRatio="none" aria-hidden="true">'
              '<rect x="2" y="2" width="156" height="96" rx="3"/><rect x="58" y="8" width="44" height="88" rx="3"/>'
              '<rect x="70" y="30" width="20" height="62" rx="3"/></svg>'
              '<span class="j-yorliq j-y1">1440</span><span class="j-yorliq j-y2">768</span><span class="j-yorliq j-y3">360</span>')
    return f"""<div class="jarayon__ekran" aria-hidden="true" data-q="0">
      <div class="oyna"><div class="oyna__bar"><i></i><i></i><i></i><span>hamkorcrm.uz</span></div>
        <div class="oyna__ekran j-qatlamlar">
          <div class="j-q j-q0"><img src="{ver('/img/chizma-crm.webp')}" alt="" width="1200" height="750" loading="lazy" decoding="async"></div>
          <div class="j-q j-q1"><pre><code>{kod_parcha()}</code></pre><span class="j-kursor"></span></div>
          <div class="j-q j-q2">{picture("crm-bosh", "", "(min-width: 960px) 600px, 1px")}{olcham}</div>
          <div class="j-q j-q3">{picture("crm-bosh", "", "(min-width: 960px) 600px, 1px")}<p class="j-jonli"><span class="nuqta"></span>hamkorcrm.uz, {e(U[til]['jonli'])}</p></div>
        </div></div>
    </div>"""


def soz_qator(matn):
    """Sarlavha so'zlari: har biri o'z «tirqishi» ichida (ochilishda chiziq ostidan ko'tariladi)."""
    return " ".join(f'<span class="q"><span class="so" style="--i:{i}">{e(w)}</span></span>' for i, w in enumerate(matn.split()))


def oyna(nom, alt, manzil, sizes, uzun=False, chz=None, lazy=True, high=False, vt=None):
    """Brauzer oynasi ichidagi kompyuter ekrani."""
    st = f' style="view-transition-name: {vt}"' if vt else ""
    sl = ""
    if uzun:  # ramka (16:10) ichida sahifa oxirigacha siljish, rasm balandligiga nisbatan
        m = RASM[nom]
        sl = f' style="--siljish: -{(1 - (10 / 16) / (m["h"] / m["w"])) * 100:.1f}%"'
    return (f'<div class="oyna{" oyna--uzun" if uzun else ""}"{st}>'
            f'<div class="oyna__bar" aria-hidden="true"><i></i><i></i><i></i><span>{e(manzil)}</span></div>'
            f'<div class="oyna__ekran"{sl}>{picture(nom, alt, sizes, lazy, high)}{chizma(chz, lazy) if chz else ""}</div></div>')


def tel(nom, alt, sizes, lazy=True, chz=None, cls="", high=False):
    return f'<div class="tel {cls}"><div class="tel__ekran">{picture(nom, alt, sizes, lazy, high)}{chizma(chz, lazy) if chz else ""}</div></div>'


def vizual(p, til, lazy=True, high=False, chizmali=True, vt=True):
    """Loyihaning asosiy kompozitsiyasi: kompyuter + telefon yoki telefonlar."""
    v, t = p["vizual"], p[til]
    vtn = f"kadr-{p['slug']}" if vt else None
    st = f' style="view-transition-name: {vtn}"' if vtn else ""
    if v.get("figma"):
        return f'<div class="kompozitsiya kompozitsiya--varaq"{st}><div class="varaq">{figma_svg(til, t["alt"])}</div></div>'
    if v.get("grafik"):
        return (f'<div class="kompozitsiya kompozitsiya--varaq"{st}><div class="varaq varaq--rasm">'
                f'{picture(v["grafik"], t["alt"], "(min-width: 1200px) 760px, (min-width: 960px) 62vw, 92vw", lazy, high)}</div></div>')
    if "tellar" in v:
        ichki = "".join(tel(n, t["alt"] if i == 0 else t.get("tel_alt", ""), "(min-width: 960px) 260px, 42vw", lazy,
                            v.get("chizma") if (chizmali and i == 0) else None, high=high and i == 0)
                        for i, n in enumerate(v["tellar"]))
        st = f' style="view-transition-name: {vtn}"' if vtn else ""
        return f'<div class="kompozitsiya kompozitsiya--tellar n{len(v["tellar"])}"{st}>{ichki}</div>'
    k = oyna(v["kom"], t["alt"], v.get("manzil", ""), "(min-width: 1200px) 760px, (min-width: 960px) 62vw, 92vw",
             v.get("uzun"), v.get("chizma") if chizmali else None, lazy, high, vtn)
    tl = tel(v["tel"], t.get("tel_alt", ""), "(min-width: 960px) 200px, 30vw", True, cls="tel--yon") if v.get("tel") else ""
    return f'<div class="kompozitsiya">{k}{tl}</div>'


def sahifa(til, title, desc, url_yol, boshqa_yol, body, preload_img=None):
    u = U[til]
    ld = ""
    if url_yol in ("/", "/en/"):
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Person", "name": "Muhammadabdulloh Tojiddinov",
            "url": SAYT + url_yol, "jobTitle": "Software developer", "sameAs": [TG, GITHUB]}, ensure_ascii=False) + "</script>\n"
    alt_uz = url_yol if til == "uz" else boshqa_yol
    alt_en = url_yol if til == "en" else boshqa_yol
    return f"""<!doctype html>
<html lang="{til}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data: blob:; connect-src 'self' blob:; media-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'wasm-unsafe-eval' '{JS_XESH}' '{BOSH_XESH}'; font-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#eceeea">
<link rel="canonical" href="{SAYT}{url_yol}">
<link rel="alternate" hreflang="uz" href="{SAYT}{alt_uz}">
<link rel="alternate" hreflang="en" href="{SAYT}{alt_en}">
<link rel="alternate" hreflang="x-default" href="{SAYT}{alt_uz}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SAYT}{url_yol}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SAYT}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="{ver('/unbounded.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{ver('/onest.woff2')}" as="font" type="font/woff2" crossorigin>
<script>{BOSH_JS}</script>
<style>{CSS}</style>
{ld}</head>
<body>
<a class="skip" href="#asosiy">{e(u['skip'])}</a>
<div class="progress" aria-hidden="true"></div>
<header class="tepa"><div class="wrap">
  <a class="nom" href="{yol(til)}"><span class="belgi" aria-hidden="true">MT</span><span class="nom__matn">Muhammadabdulloh<span class="familiya"> Tojiddinov</span></span></a>
  <nav aria-label="{e(u['menyu'])}">
    <a href="{yol(til)}#ishlar">{e(u['ishlar'])}</a>
    <a href="{yol(til)}#aloqa">{e(u['aloqa'])}</a>
    <a href="{boshqa_yol}" hreflang="{u['til_kod']}" lang="{u['til_kod']}" aria-label="{u['til_qisqa']}, {e(u['til'])}">{u['til_qisqa']}</a>
  </nav>
</div></header>
<main id="asosiy">
{body}
</main>
<footer class="pastki"><div class="wrap"><span>© 2026 Muhammadabdulloh Tojiddinov</span>
<nav aria-label="{e(u['havolalar'])}"><a href="{TG}">Telegram</a><a href="{GITHUB}">GitHub</a><a href="{MANBA}">{e(u['manba'])}</a></nav></div></footer>
<script>{JS}</script>
</body>
</html>
"""


def ish_karta(til, p, i):
    """Bosh sahifadagi bitta ish: kompozitsiya + muammo/yechim/natija."""
    u, t = U[til], p[til]
    tur = t["tur"] + (f", {u['konsept'].lower()}" if p.get("konsept") else "")  # konsept — halol belgi
    myn = "".join(f"<div><dt>{e(n)}</dt><dd>{e(m)}</dd></div>" for n, m in zip(u["myn"], t["qisqa"]))
    havola = ""
    if p.get("havola"):
        havola = f'<a class="tashqi-havola" href="{p["havola"][0]}">{e(p["havola"][1])}{TASHQI}</a>'
    return f"""<article class="ish{' ish--teskari' if i % 2 else ''}" aria-labelledby="ish-{p['slug']}">
  <a class="ish__vizual" href="{yol(til, p['slug'])}" tabindex="-1" aria-hidden="true">{vizual(p, til)}</a>
  <div class="ish__matn">
    <p class="ish__tur"><span>{p['boshi'][0]}</span>{e(tur)}</p>
    <h3 id="ish-{p['slug']}"><a href="{yol(til, p['slug'])}">{e(t['nom'])}</a></h3>
    <dl class="myn">{myn}</dl>
    <p class="ish__havolalar"><a class="btn btn--chiziq" href="{yol(til, p['slug'])}">{e(u['batafsil'])}<span class="sr"> — {e(t['nom'])}</span></a>{havola}</p>
  </div>
</article>"""


def yana_kartalar(til, slugs):
    out = []
    for p in LOYIHALAR:
        if p["slug"] not in slugs:
            continue
        t = p[til]
        v = p["vizual"]
        if v.get("figma"):
            ich, cls = figma_svg(til, t["alt"]), "yana__rasm yana__rasm--varaq"
        else:
            n = v["tellar"][0] if "tellar" in v else v.get("grafik") or v["kom"]
            cls = "yana__rasm yana__rasm--tel" if "tellar" in v else "yana__rasm"
            ich = picture(n, t["alt"], "(min-width: 960px) 360px, 80vw")
        out.append(f'<li><a href="{yol(til, p["slug"])}"><div class="{cls}">{ich}</div>'
                   f'<span class="yana__nom">{e(t["nom"])}</span><span class="yana__tur">{e(t["tur"])}, {p["boshi"][0]}</span></a></li>')
    return "".join(out)


def bosh(til):
    u = U[til]
    TARTIB = ["hamkor-crm", "hamkor-savdo", "qogoz-bino", "hamkor-crm-figma", "oltinkol", "auditlar", "mini-ges"]
    tanlangan = sorted((p for p in LOYIHALAR if p.get("bosh")), key=lambda p: TARTIB.index(p["slug"]))
    ishlar = "\n".join(ish_karta(til, p, i) for i, p in enumerate(tanlangan))
    qadamlar = "".join(
        f'<li><svg viewBox="0 0 120 92" aria-hidden="true">{re.sub(r"<(path|rect|circle) ", r'<\1 pathLength="1" ', s)}</svg><h3>{e(n)}</h3><p>{e(m)}</p></li>'
        for (n, m), s in zip(u["qadamlar"], QADAM_SVG))
    qatorlar = []
    for b in BOSHQA:
        nom, izoh = b[til]
        qatorlar.append(f'<li><span class="sana">{e(sana(til, b["sana"]))}</span><a href="{b["url"]}">{e(nom)}</a><span>{e(izoh)}</span></li>')
    crm = LOYIHALAR[0]
    k1, k2 = u["kliplar"]
    body = f"""<section class="kirish" aria-labelledby="h1">
  <div class="wrap">
    <h1 id="h1" aria-label="{e(u['h1'])}"><span aria-hidden="true">{soz_qator(u['h1'])}</span></h1>
    <div class="kirish__past">
      <p>{e(u['kirish'])}</p>
      <div class="amallar"><a class="btn" href="{TG}">{TG_ICON}{e(u['tg'])}</a><a class="btn btn--chiziq" href="#ishlar">{e(u['korish'])}</a></div>
    </div>
  </div>
  <div class="wrap stol" data-3d="{ver('/js/sahna3d.js')}">
    <div class="stol__olcham stol__olcham--x" aria-hidden="true"><span>1440</span></div>
    {oyna("crm-bosh", crm[til]["alt"], "hamkorcrm.uz", "(min-width: 1200px) 860px, 88vw", chz="chizma-crm", lazy=False, high=True).replace('<div class="oyna">', '<div class="oyna">' + IZ, 1)}
    <div class="stol__tel">
      <div class="stol__olcham stol__olcham--y" aria-hidden="true"><span>844</span></div>
      {tel("mobil-bosh", crm[til]["tel_alt"], "(min-width: 960px) 220px, 34vw", lazy=False, chz="chizma-mobil", cls="tel--stol").replace('<div class="tel tel--stol">', '<div class="tel tel--stol">' + IZ, 1)}
    </div>
    <p class="stol__belgi"><span class="nuqta" aria-hidden="true"></span>hamkorcrm.uz, {e(u['jonli'])}</p>
    <button class="stol__tugma" type="button" hidden>{e(u['uch_d'])}</button>
  </div>
</section>
<section class="bolim ishlar" id="ishlar" aria-labelledby="ishlar-h">
  <div class="wrap bolim__bosh"><h2 id="ishlar-h">{e(u['ishlar_h'])}</h2><p>{e(u['ishlar_p'])}</p></div>
  <div class="wrap ishlar__royxat">
{ishlar}
  </div>
</section>
<section class="bolim jarayon" aria-labelledby="jarayon-h">
  <div class="wrap bolim__bosh"><h2 id="jarayon-h">{e(u['jarayon_h'])}</h2><p>{e(u['jarayon_p'])}</p></div>
  <div class="wrap jarayon__ich">{jarayon_ekran(til)}<ol class="qadamlar">{qadamlar}</ol></div>
</section>
<section class="bolim video" aria-labelledby="video-h">
  <div class="wrap bolim__bosh"><h2 id="video-h">{e(u['video_h'])}</h2><p>{e(u['video_p'])}</p></div>
  <div class="wrap kliplar">
    {klip(til, "/media/veo-tovuq.mp4", "/img/veo-kadr-800.webp", k1)}
    {klip(til, "/media/promix-oqim.mp4", "/img/promix-kadr-800.webp", k2)}
  </div>
</section>
<section class="bolim yana" aria-labelledby="yana-h">
  <div class="wrap bolim__bosh"><h2 id="yana-h">{e(u['yana_h'])}</h2></div>
  <div class="wrap">
    <ul class="yana__kartalar">{yana_kartalar(til, ("mijozlar-ilovasi", "promix", "kino-tv", "shuxrat-ogli"))}</ul>
    <ul class="royxat">{''.join(qatorlar)}</ul>
  </div>
</section>
{aloqa(til)}"""
    boshqa_til = "en" if til == "uz" else "uz"
    return sahifa(til, u["title"], u["desc"], yol(til), yol(boshqa_til), body)


def aloqa(til):
    u = U[til]
    return f"""<section class="bolim aloqa" id="aloqa" aria-labelledby="aloqa-h">
  <div class="wrap">
    <h2 id="aloqa-h">{e(u['aloqa_h'])}</h2>
    <p>{e(u['aloqa_p'])}</p>
    <div class="aloqa__qator"><a class="dastak" href="{TG}">@m_tojiddinov7</a>
    <button class="nusxa" type="button" data-nusxa="@m_tojiddinov7" data-ok="{e(u['nusxa_ok'])}" data-xato="{e(u['nusxa_xato'])}" aria-describedby="nusxa-holat">{e(u['nusxa'])}</button>
    <span id="nusxa-holat" class="sr" role="status"></span></div>
    <div class="amallar"><a class="btn btn--katta" href="{TG}">{TG_ICON}{e(u['tg'])}</a></div>
  </div>
</section>"""


def klip(til, src, poster, izoh):
    u = U[til]
    webm = src.rsplit(".", 1)[0] + ".webm"
    av1 = f' data-av1="{ver(webm)}"' if os.path.exists(os.path.join(ROOT, webm.lstrip("/"))) else ""
    return (f'<figure class="klip"><div class="klip__ramka"><video muted loop playsinline preload="none" poster="{ver(poster)}" width="960" height="540" '
            f'style="background-image: url({lqip(poster)})" data-src="{ver(src)}"{av1} aria-label="{e(izoh)}"></video>'
            f'<button class="pauza" type="button" hidden data-pauza="{e(u["pauza"])}" data-davom="{e(u["davom"])}" aria-label="{e(u["davom"])}"></button></div>'
            f'<figcaption>{e(izoh)}</figcaption></figure>')


def blok(til, b):
    k = b[0]
    if k == "h":
        return f"<h2>{e(b[1])}</h2>"
    if k == "p":
        return f"<p>{e(b[1])}</p>"
    if k == "ul":
        return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in b[1]) + "</ul>"
    if k == "rasm":
        return (f'<figure class="keng"><div class="ramka">{picture(b[1], b[2], "(min-width: 1200px) 1120px, 100vw")}</div>'
                f"<figcaption>{e(b[2])}</figcaption></figure>")
    if k == "tel":
        ich = "".join(f'<figure>{tel(n, c, "(min-width: 760px) 240px, 45vw")}<figcaption>{e(c)}</figcaption></figure>' for n, c in b[1])
        return f'<div class="telefonlar keng">{ich}</div>'
    if k == "butun":
        return (f'<figure class="keng"><div class="ramka sahifa-butun" tabindex="0" role="region" aria-label="{e(b[2])}">'
                f'{picture(b[1], b[2], "(min-width: 1200px) 1100px, 100vw")}</div><figcaption>{e(b[2])}</figcaption></figure>')
    if k == "vitrina":
        return vitrina(til, b[1])
    if k == "figma":
        return f'<figure class="keng"><div class="ramka varaq">{figma_svg(til, b[1])}</div><figcaption>{e(b[1])}</figcaption></figure>'
    if k == "video":
        return klip(til, "/media/veo-tovuq.mp4", "/img/veo-kadr-800.webp", b[1]).replace('class="klip"', 'class="klip keng"', 1)
    if k == "video2":
        return klip(til, "/media/promix-oqim.mp4", "/img/promix-kadr-800.webp", b[1]).replace('class="klip"', 'class="klip keng"', 1)
    raise ValueError(k)


def bosh_kadr(p, til):
    """Loyiha boshidagi ekran: chizmasi bo'lsa — tutqich bilan «chizma ↔ jonli ekran» solishtirish (Yamama usuli)."""
    v = p["vizual"]
    if not (v.get("kom") and v.get("chizma")):
        return vizual(p, til, lazy=False, high=True, chizmali=False)
    h = vizual(p, til, lazy=False, high=True, chizmali=True)
    h = h.replace('<img class="chizma" ', '<img class="chizma" fetchpriority="low" ', 1).replace(' loading="lazy" decoding="async"><span class="skaner"', ' decoding="async"><span class="skaner"', 1)
    tut = (f'<input class="solish__tutqich" type="range" min="0" max="100" value="50" step="1" '
           f'aria-label="{e(U[til]["solish"])}">')
    h = h.replace('<span class="skaner" aria-hidden="true"></span>', '<span class="skaner" aria-hidden="true"></span>' + tut, 1)
    return h.replace('class="kompozitsiya"', 'class="kompozitsiya solish"', 1)


def loyiha(til, i):
    u, p = U[til], LOYIHALAR[i]
    t = p[til]
    nxt = LOYIHALAR[(i + 1) % len(LOYIHALAR)]
    m1, m2, m3, m4 = u["meta"]
    holat = u["konsept"] if p.get("konsept") else t.get("holat")
    meta = (f"<div><dt>{m1}</dt><dd>{e(davr(til, p))}</dd></div>"
            f"<div><dt>{m2}</dt><dd>{e(u['rol'])}</dd></div>"
            f"<div><dt>{m3}</dt><dd>{e(p['stack'])}</dd></div>")
    if holat or p.get("havola"):
        h = e(holat) if holat else ""
        if p.get("havola"):
            h += ("<br>" if h else "") + f'<a href="{p["havola"][0]}">{e(p["havola"][1])}</a>'
        meta += f"<div><dt>{m4}</dt><dd>{h}</dd></div>"
    qism, ustun = [], []
    for b in t["bloklar"]:
        if b[0] in ("h", "p", "ul"):
            ustun.append(blok(til, b))
        else:
            if ustun:
                qism.append(f'<div class="ustun">{"".join(ustun)}</div>'); ustun = []
            qism.append(blok(til, b))
    if t.get("izoh"):
        ustun.append(f'<p class="izoh">{e(t["izoh"])}</p>')
    if ustun:
        qism.append(f'<div class="ustun">{"".join(ustun)}</div>')
    nt = nxt[til]
    body = f"""<article>
<header class="wrap loyiha-bosh">
  <a class="orqaga" href="{yol(til)}#ishlar">{e(u['orqaga'])}</a>
  <h1>{e(t['nom'])}</h1><p class="lid">{e(t['lid'])}</p>
  <dl class="meta">{meta}</dl>
</header>
<div class="wrap bosh-kadr">{bosh_kadr(p, til)}</div>
<div class="wrap maqola">{''.join(qism)}</div>
<nav class="wrap keyingi" aria-label="{e(u['keyingi'])}"><p class="keyingi__yorliq">{e(u['keyingi'])}</p>
  <a href="{yol(til, nxt['slug'])}"><div><h2>{e(nt['nom'])}</h2><p>{e(nt['tur'])}</p></div>{vizual(nxt, til, chizmali=False)}</a>
</nav>
</article>"""
    boshqa_til = "en" if til == "uz" else "uz"
    return sahifa(til, f"{t['nom']} — Muhammadabdulloh Tojiddinov", t["lid"], yol(til, p["slug"]), yol(boshqa_til, p["slug"]), body)


def yoz(rel, matn):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p) or ROOT, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(matn)
    return p


def yoq():
    u = U["uz"]
    body = f"""<section class="wrap yoq" aria-labelledby="h1">
  <div class="yoq-kod" aria-hidden="true">404</div>
  <h1 id="h1">{e(u['yoq_t'])}</h1><p>{e(u['yoq_p'])}</p>
  <div class="amallar"><a class="btn" href="/">{e(u['bosh_sahifa'])}</a><a class="btn btn--chiziq" href="/en/" lang="en">English</a></div>
</section>
<section class="bolim yana" aria-label="{e(u['ishlar_h'])}"><div class="wrap">
  <ul class="yana__kartalar">{yana_kartalar("uz", ("hamkor-crm", "hamkor-savdo", "oltinkol"))}</ul></div></section>"""
    h = sahifa("uz", u["yoq_t"] + " — Muhammadabdulloh Tojiddinov", u["yoq_p"], "/404.html", "/en/", body)
    return h.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"', 1)


if __name__ == "__main__":
    fayllar = []
    for til in ("uz", "en"):
        pre = "" if til == "uz" else "en/"
        fayllar.append(yoz(f"{pre}index.html", bosh(til)))
        for i, p in enumerate(LOYIHALAR):
            fayllar.append(yoz(f"{pre}ishlar/{p['slug']}/index.html", loyiha(til, i)))
    fayllar.append(yoz("404.html", yoq()))

    urls = [yol("uz")] + [yol("uz", p["slug"]) for p in LOYIHALAR]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u_ in urls:
        en = "/en" + u_
        for a, b in ((u_, en), (en, u_)):
            sm.append(f'  <url><loc>{SAYT}{a}</loc><xhtml:link rel="alternate" hreflang="{"en" if b == en else "uz"}" href="{SAYT}{b}"/></url>')
    sm.append("</urlset>")
    yoz("sitemap.xml", "\n".join(sm) + "\n")
    for f in fayllar:
        print(os.path.relpath(f, ROOT), os.path.getsize(f))
