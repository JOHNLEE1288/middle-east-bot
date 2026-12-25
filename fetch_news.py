import requests, feedparser, json, re
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup

def clean_text(s): return BeautifulSoup(s or "", "html.parser").get_text(" ", strip=True)

def get_real_date(entry):
    if hasattr(entry, 'published_parsed') and entry.published_parsed:
        try:
            dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc) + timedelta(hours=8)
            return dt.strftime("%Y-%m-%d")
        except: pass
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")

FEEDS = [
    # 沙特官方定向源
    {"url": "https://news.google.com/rss/search?q=site:mof.gov.sa+OR+%22Saudi+Ministry+of+Finance%22+budget+OR+tax&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:mc.gov.sa+OR+%22Saudi+Ministry+of+Commerce%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:moenergy.gov.sa+OR+%22Saudi+Ministry+of+Energy%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:mot.gov.sa+OR+%22Saudi+Ministry+of+Transport%22+OR+logistics&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:hrsd.gov.sa+OR+site:qiwa.sa+OR+%22Saudi+Ministry+of+Human+Resources%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:zatca.gov.sa+OR+%22Saudi+ZATCA%22+tax+OR+customs&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:stats.gov.sa+OR+%22Saudi+GAStat%22+economy&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:mep.gov.sa+OR+%22Saudi+Ministry+of+Economy%22+OR+%22Vision+2030%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:pif.gov.sa+OR+%22Saudi+PIF%22+investment&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:misa.gov.sa+OR+site:modon.gov.sa+OR+site:spark.sa&hl=en-US&gl=US&ceid=US:en", "lang": "en"},

    # 阿尔及利亚与北非
    {"url": "https://news.google.com/rss/search?q=Algeria+investment+OR+economy+OR+infrastructure+OR+energy&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Algeria+OR+Algerian+OR+Algiers+business+OR+project+OR+tender&hl=en-US&gl=US&ceid=US:en", "lang": "en"},

    # 叙利亚基础源
    {"url": "https://sana.sy/en/investment/feed/", "lang": "en"},
    {"url": "https://sana.sy/en/economy/feed/", "lang": "en"},
    {"url": "https://sana.sy/en/business/feed/", "lang": "en"},
    {"url": "https://sana.sy/en/?feed=rss2", "lang": "en"},
    {"url": "https://syriadirect.org/feed/", "lang": "en"},
    {"url": "https://www.syriareport.net/feed/", "lang": "en"},
    {"url": "https://english.enabbaladi.net/feed/", "lang": "en"},
    {"url": "https://www.levant24.com/feed/", "lang": "en"},
    {"url": "https://npasyria.com/en/feed/", "lang": "en"},

    # 顶级商业大报
    {"url": "https://www.arabnews.com/rss.xml", "lang": "en"},
    {"url": "https://www.zawya.com/en/rss", "lang": "en"},
    {"url": "https://www.argaam.com/en/rss", "lang": "en"},
    {"url": "https://www.agbi.com/feed/", "lang": "en"},
    {"url": "https://enterprise.news/rss", "lang": "en"},
    {"url": "https://www.arabianbusiness.com/rss", "lang": "en"},
    {"url": "https://www.ameinfo.com/rss", "lang": "en"},
    {"url": "http://tradearabia.com/rss/news.xml", "lang": "en"},

    # 海湾综合
    {"url": "https://gulfnews.com/rss", "lang": "en"},
    {"url": "https://www.khaleejtimes.com/rss", "lang": "en"},
    {"url": "https://www.thenationalnews.com/rss", "lang": "en"},
    {"url": "https://saudigazette.com.sa/rss", "lang": "en"},

    # 中国视角
    {"url": "https://www.chinadaily.com.cn/rss/mideast_rss.xml", "lang": "en"},

    # 创投/垂直
    {"url": "https://www.wamda.com/feed", "lang": "en"},
    {"url": "https://www.menabytes.com/feed/", "lang": "en"},
    {"url": "https://www.fwdstart.me/feed", "lang": "en"},
    {"url": "https://www.constructionweekonline.com/rss", "lang": "en"},
    {"url": "https://www.utilities-me.com/rss", "lang": "en"},
    {"url": "https://coingeek.com/feed/", "lang": "en"},
    {"url": "https://www.logisticsmiddleeast.com/rss", "lang": "en"},

    # 阿语核心
    {"url": "https://www.alriyadh.com/rss", "lang": "ar"},
    {"url": "https://www.okaz.com.sa/rss", "lang": "ar"},
    {"url": "https://www.alegt.com/rss", "lang": "ar"},
    {"url": "https://aawsat.com/feed", "lang": "ar"},
    {"url": "https://www.alarabiya.net/feed/rss/ar", "lang": "ar"},
    {"url": "https://www.skynewsarabia.com/rss", "lang": "ar"},
    {"url": "https://www.aljazeera.net/rss", "lang": "ar"},
    {"url": "https://arabic.cnn.com/rss", "lang": "ar"},

    # 谷歌兜底
    {"url": "https://news.google.com/rss/search?q=Saudi+Arabia+OR+UAE+OR+Qatar+investment+OR+supply+chain+OR+logistics+-war+-missile&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Middle+East+business+OR+finance+OR+startup+funding&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:zawya.com+projects+OR+tender+OR+contract&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:meed.com+project+OR+contract&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Middle+East+investment+OR+business+site:reuters.com+OR+site:bloomberg.com+OR+site:cnbc.com&hl=en-US&gl=US&ceid=US:en", "lang": "en"},

    # 约旦与 JIEC
    {"url": "https://news.google.com/rss/search?q=Jordan+investment+OR+industrial+estate+OR+JIEC+OR+ASEZA&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Jordan+business+OR+economy+OR+trade+OR+project+OR+tender&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:jiec.com+investment+OR+industrial+estate+OR+incentive&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:petra.gov.jo+JIEC+OR+%22industrial+estate%22+OR+investment&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:jordantimes.com+JIEC+OR+%22industrial+estate%22+OR+investment&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=%22Jordan+Industrial+Estates%22+OR+JIEC+investment+OR+factory+OR+plant&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Jordan+OR+Amman+OR+Zarqa+OR+Irbid+OR+Aqaba+business+OR+factory+OR+manufacturing&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Jordan+investment+law+OR+tax+incentive+OR+free+zone+OR+QIZ&hl=en-US&gl=US&ceid=US:en", "lang": "en"},

    # 叙利亚增强定向源（v1.7.0）
    {"url": "https://news.google.com/rss/search?q=site:sana.sy+investment+OR+economy+OR+business+OR+industrial&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:syriareport.net+investment+OR+economy+OR+trade+OR+industry&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=site:english.enabbaladi.net+economy+OR+investment+OR+reconstruction+OR+industry&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Syria+reconstruction+OR+investment+OR+industrial+OR+energy+OR+electricity+OR+port+OR+railway+OR+airport+OR+free+zone+-airstrike+-missile+-killed+-troops&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Damascus+OR+Aleppo+OR+Homs+OR+Latakia+OR+Tartous+OR+Deir+ez-Zor+investment+OR+factory+OR+tender+OR+project+OR+%22industrial+city%22+-airstrike+-missile&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Syria+%22Sheikh+Najjar%22+OR+Hassiya+OR+Adra+OR+%22industrial+city%22+OR+%22free+zone%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Syria+%22investment+law%22+OR+tariff+OR+customs+OR+solar+OR+%22power+plant%22+OR+cement+OR+phosphate+OR+textile+OR+pharmaceutical+OR+housing&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Syria+China+OR+Chinese+investment+OR+contract+OR+cooperation+OR+BRI+-airstrike+-missile&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Syria+%22Damascus+International+Fair%22+OR+expo+OR+forum+OR+delegation+OR+%22trade+delegation%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Syria+%22power+grid%22+OR+electricity+OR+%22gas+pipeline%22+OR+refinery+OR+port+OR+%22Tartous+port%22+OR+%22Latakia+port%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
    {"url": "https://news.google.com/rss/search?q=Syria+sukuk+OR+%22public+ownership%22+OR+privatization+OR+PPP+OR+%22investment+guarantee%22&hl=en-US&gl=US&ceid=US:en", "lang": "en"},
]

BUSINESS_KEYWORDS = [
    # 北非
    "algeria", "algerian", "algiers", "north africa", "maghreb",
    # 约旦/JIEC
    "jordan", "jordanian", "amman", "zarqa", "irbid", "karak", "tafileh", "tafila", "mafraq", "madaba", "salt", "aqaba", "ma'an",
    "jiec", "jordan industrial estates", "jordan industrial estate", "industrial estate", "industrial city", "industrial park", "industrial zone",
    "aseza", "aqaba special economic zone", "aqaba development", "development zone", "free zone", "qiz",
    "al hassan", "al-hassan", "al hussein bin abdullah", "al-hussein", "muwaqar", "mwaqar", "al-mwaqqar",
    "jordan investment", "jordan investment law", "investment incentive", "tax incentive", "customs exemption",
    "jordan chamber", "amman chamber", "jordanian businessmen", "jordan export", "jordan import",
    "jordan manufacturing", "jordan factory", "jordan plant", "jordan project", "jordan tender",
    "jordan phosphate", "jordan potash", "jordan fertilizer", "jordan pharmaceutical", "jordan textile",
    "jordan automotive", "jordan ev", "jordan logistics", "jordan warehouse", "jordan cold chain",
    "jordan startup", "jordan fintech", "jordan digital", "jordan e-commerce",
    # 叙利亚/重建
    "syria", "syrian", "damascus", "aleppo", "homs", "latakia", "tartous", "tartus", "deir ez-zor", "raqqa", "idlib", "daraa", "suwayda", "hasakah", "qamishli",
    "sheikh najjar", "hassiya", "hasya", "adra", "bab al-hawa", "liramun", "shkayif",
    "syrian investment authority", "sia", "invest in syria", "syria investment law", "law 114", "investment law 114",
    "reconstruction", "post-war reconstruction", "economic recovery", "recovery and reconstruction",
    "reconstruction trust fund", "start fund", "syria recovery", "multi-donor trust fund",
    "factory rehabilitation", "plant rehabilitation", "production line", "industrial city", "industrial zone",
    "free trade zone", "special economic zone", "public ownership", "100% foreign ownership",
    "sukuk", "islamic bond", "privatization", "ppp", "bot", "boo", "epc",
    "sanctions relief", "export control", "trade normalization", "banking channel",
    "syrian pound", "central bank of syria", "cbs", "syria gdp", "syria inflation", "syria trade",
    "syria telecom", "syrian petroleum", "syria cement", "syria steel", "syria phosphate", "syria textile", "syria pharmaceutical",
    "syria electricity", "syria water", "syria transport", "syria railway", "tartus port", "latakia port",
    "damascus financial center", "baramkeh", "syria diaspora", "syrian businessmen", "syria chamber", "syria export", "syria import",
    "syria startup", "syria fintech", "syria digital", "syria e-commerce", "syria logistics", "syria warehouse",
    "solar", "power plant", "power grid", "electricity", "gas pipeline", "refinery", "housing", "real estate",
    "damascus international fair", "trade delegation", "expo", "forum",
    # 中东超级项目/主权基金
    "spark", "modon", "neom", "red sea", "qiddiya", "diriyah", "roshn", "mise", "giga", "riyadh air", "vision 2030", "saudi green initiative", "misa", "pif", "aramco", "sabic", "adnoc", "mubadala", "masdar", "nupco", "stc", "mobily", "zain", "salic", "maaden",
    # 政务合规税务招投标
    "nitaqat", "qiwa", "zatca", "iktva", "saber", "sfda", "gosi", "etimad", "saudization", "emiratisation", "local content", "rhq", "mohre", "ded", "dmcc", "adgm", "difc", "jafza", "saif zone", "saudi custom", "uae custom", "rera", "sama", "cma", "sabb", "tadawul",
    # 政策法规
    "polic", "regulat", "law", "legislat", "legal", "compli", "reform", "decree", "licens", "permit", "fdi", "owner", "tax", "tariff", "vat", "custom", "duty", "incentiv", "subsid", "exempt", "levy", "visa", "iqama", "labor law", "residency", "privatiz", "anti-dumping", "arbitrat", "intellectu", "copyright", "trademark", "data protect", "privacy", "antitrust", "bankrupt", "dispute",
    # 中企出海
    "china", "chinese", "sino", "beijing", "belt and road", "bri", "mou", "memorandum", "merg", "subsidi", "branch", "factor setup", "assembly line", "procurement", "bid", "sourc", "joint venture", "jv", "greenfield", "brownfield", "offtake", "equity", "acquir", "takeover", "partner", "consortium", "spv", "localiz", "tech transfer",
    # 基础商业
    "invest", "trad", "econom", "business", "project", "market", "financ", "suppli", "logistic", "agre", "deal", "ipo", "expans", "launch", "facilit", "factor", "bank", "fund", "tender", "contract", "award", "epc", "ppp", "mega", "infrastructur", "construct", "road", "highway", "bridge", "railway", "metro", "airport", "port", "hous", "real estate", "contractor", "build", "civil engineer", "design", "consult", "architectur", "master plan", "urban plan", "smart city", "utilit", "power grid", "water grid", "transmi", "distribut", "substat",
    # 市场/科技
    "demand", "consum", "import", "export", "shortag", "growth", "boom", "trend", "shift", "transform", "diversif", "distributor", "agent", "supplier", "vendor", "data center", "cloud comput", "metavers", "gam", "esport", "web3", "blockchai", "crypto", "fintech", "digital", "e-commerce", "marketplace", "retail", "platform", "amazon", "noon", "deliver", "fulfill", "payment", "warehous", "storag", "cold chain", "last mile", "ai", "artificial intelligence", "machine learn", "cybersecur", "saas", "paas", "iaas", "iot", "smart home", "edtech", "healthtech", "agritech", "proptech",
    # 落地成本
    "land", "lease", "industrial zone", "free zone", "sez", "rent", "cost", "expen", "inflat", "wage", "overhead", "labor cost", "energy cost", "tariff", "operat", "capit", "break-even", "roi", "feasibil",
    # 风险/合规
    "trade war", "embargo", "barrier", "currenc", "fx", "exchang", "devalu", "interest rate", "cpi", "gdp", "sovereign", "credit rat", "default", "volatil", "geopolit", "political", "complian", "aml", "anti-money launder", "kyc", "fraud", "corrupt", "bribe",
    # 活动展会
    "delegat", "visit", "summit", "forum", "confer", "meet", "bilateral", "diplomat", "mission", "expo", "exhibit", "trade show", "gitex", "leap", "big 5", "cityscape", "adipiec", "gulfood", "intersec", "saudia build", "saudi expo", "cop28", "cop29",
    # 垂直行业
    "machin", "equipment", "excavator", "crane", "bulldozer", "spare part", "heavi", "energ", "oil", "gas", "renew", "wind", "hydrogen", "nuclear", "power plant", "electr", "grid", "solar", "desalinat", "green hydrogen", "blue hydrogen", "wind farm", "pv", "concentrat", "battery", "storag", "bess", "ccus", "carbon captur", "carbon credit", "esg", "sustainabil", "product", "assembl", "industri", "manufactur", "pharmaceut", "medic", "healthcar", "hospital", "clinic", "min", "mineral", "gold", "copper", "phosphat", "iron", "ore", "quarry", "metal", "aluminum", "steel", "petrochem", "fertiliz", "cement", "glass", "ceramic", "automot", "ev", "electric vehicl", "auto part", "textil", "food process", "agricultur", "agri", "poultry", "livestoc", "aquacultur"
]

# 修复：移出 strike / sanction / conflict / war，避免误杀商业新闻
WAR_KEYWORDS = [
    r"\bmissile", r"\bairstrike", r"\bkilled", r"\battack", r"\bmilitary", r"\btroop", r"\bidf", r"\bhouthi", r"\bbomb", r"\bweapon", r"\bterror",
    r"\bdrone", r"\bmilitant", r"\brebel", r"\bcasualt", r"\bceasefire", r"\bhostag", r"\barmy", r"\bnavy", r"\bair force", r"\bretaliat",
    r"\brefugee", r"\bgeopolitical tension", r"\binvasion", r"\bartillery", r"\bwarplane", r"\bfighter jet", r"\bwounded", r"\bdead", r"\bviolence", r"\bclash", r"\bunrest", r"\briot", r"\binsurgency", r"\bcoup", r"\bassassination", r"\bblockade", r"\bsiege"
]

HARD_WAR_KEYWORDS = [
    r"\bmissile", r"\bairstrike", r"\bkilled", r"\btroop", r"\bidf", r"\bhouthi", r"\bbomb", r"\bterror", r"\bdrone", r"\bmilitant", r"\bcasualt", r"\bhostag", r"\bwounded", r"\bdead", r"\bartillery", r"\bwarplane", r"\bfighter jet", r"\bassassination", r"\bblockade", r"\bsiege"
]

bus_pattern = re.compile(r'(' + '|'.join(BUSINESS_KEYWORDS) + r')', re.IGNORECASE)
war_pattern = re.compile(r'(' + '|'.join(WAR_KEYWORDS) + r')', re.IGNORECASE)
hard_war_pattern = re.compile(r'(' + '|'.join(HARD_WAR_KEYWORDS) + r')', re.IGNORECASE)

SYRIA_KEYS = ["syria", "syrian", "damascus", "aleppo", "homs", "latakia", "tartous", "tartus", "deir ez-zor", "raqqa", "idlib", "daraa", "suwayda", "hasakah", "qamishli", "sheikh najjar", "hassiya", "adra", "sana.sy", "syriareport"]

def fetch_jiec_news():
    out = []
    urls = [
        "https://www.jiec.com/en/news/",
        "https://www.jiec.com/ar/news/"
    ]
    for url in urls:
        try:
            resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(resp.content, "html.parser")
            for a in soup.find_all("a", href=True):
                title = clean_text(a.get_text(" ", strip=True))
                href = a["href"]
                if not title or len(title) < 12: continue
                low_href = href.lower()
                if any(bad in low_href for bad in ["#", "javascript:", "facebook", "twitter", "linkedin", "youtube", "instagram"]): continue
                if not (("/news/" in low_href) or ("news-details" in low_href) or ("article" in low_href) or ("media" in low_href)): continue
                if href.startswith("/"):
                    href = "https://www.jiec.com" + href
                elif not href.startswith("http"):
                    continue
                if hard_war_pattern.search(title): continue
                out.append({
                    "title": title, "summary": "", "url": href,
                    "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                    "lang": "ar" if "/ar/" in url else "en"
                })
        except Exception: pass
    return out

news_list = []
for feed_info in FEEDS:
    url = feed_info["url"]
    lang = feed_info["lang"]
    try:
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        feed = feedparser.parse(resp.content)
        for e in feed.entries[:50]:
            title = clean_text(e.get("title", ""))
            link = e.get("link", "")
            summary = clean_text(e.get("summary", ""))
            if not title or len(title) < 5: continue
            text_to_check = title + " " + summary
            low_text = text_to_check.lower()
            is_syria = any(k in low_text for k in SYRIA_KEYS) or ("sana.sy" in (link or "").lower()) or ("syriareport" in (link or "").lower())
            if is_syria:
                # 叙利亚：仅硬军事伤亡/恐袭过滤；商业/重建关键词命中即保留
                if hard_war_pattern.search(text_to_check): continue
                if not bus_pattern.search(text_to_check): continue
            else:
                if war_pattern.search(text_to_check): continue
                if not bus_pattern.search(text_to_check): continue
            news_list.append({
                "title": title, "summary": summary[:600],
                "url": link, "date": get_real_date(e), "lang": lang
            })
    except Exception:
        pass

jiec_items = fetch_jiec_news()
if jiec_items:
    news_list.extend(jiec_items)

seen = set()
final_news = []
for n in news_list:
    if n["url"] not in seen:
        seen.add(n["url"])
        final_news.append(n)

with open("news.json", "w", encoding="utf-8") as f:
    json.dump(final_news, f, ensure_ascii=False, indent=2)
print(f"抓取成功：{len(final_news)} 条商业新闻")
