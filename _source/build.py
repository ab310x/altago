"""Build the ALTAGO production website. Run with python3 -B _source/build.py."""

import json
import shutil
from datetime import date
from html import escape
from pathlib import Path

from posts import POSTS
from services import SERVICES

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITE_URL = "https://www.altago.jp"
NAV = [
    ("services", "事業内容"),
    ("strengths", "得意領域"),
    ("tech", "技術・体制"),
    ("blog", "技術ブログ"),
    ("works", "開発実績"),
    ("company", "会社概要"),
    ("contact", "お問い合わせ"),
]
SERVICE_BY_SLUG = {service["slug"]: service for service in SERVICES}
EMAIL = "info@altago.jp"

WORKS = [
    "各種受託開発案件多数",
    "新聞社の紙面ビューアーのバックエンド開発",
    "テレビの視聴者参加型システムの設計・実装・運用",
    "各種大規模負荷分散システムの設計・実装・運用",
]

GENERATED_SLUGS = []


def page_url(slug):
    return f"{SITE_URL}/" if slug == "index" else f"{SITE_URL}/{slug}.html"


def brand(prefix=""):
    home_href = prefix if prefix else "./"
    return f"""<a class="brand" href="{home_href}" aria-label="株式会社ALTAGO ホーム">
  <img src="{prefix}logo-sm.jpg" alt="" width="34" height="34">
  <span>ALTAGO</span>
</a>"""


def navigation(current="", include_privacy=False, prefix=""):
    links = []
    for slug, label in NAV:
        attributes = ' aria-current="page"' if current == slug else ""
        if current in SERVICE_BY_SLUG and slug == "services":
            attributes = ' aria-current="location"'
        if current.startswith("blog/") and slug == "blog":
            attributes = ' aria-current="location"'
        if slug == "contact":
            attributes += ' class="nav-contact"'
        link = f'<a href="{prefix}{slug}.html"{attributes}>{label}</a>'
        if slug == "strengths":
            link = f"<!-- {link} -->"
        links.append(link)
    if include_privacy:
        attributes = ' aria-current="page"' if current == "privacy" else ""
        links.append(f'<a href="{prefix}privacy.html"{attributes}>プライバシーポリシー</a>')
    return "".join(links)


def home_json_ld():
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE_URL}/#organization",
                "name": "株式会社ALTAGO",
                "alternateName": ["ALTAGO", "ALTAGO INC.", "株式会社アルタゴ", "アルタゴ"],
                "url": f"{SITE_URL}/",
                "logo": {
                    "@type": "ImageObject",
                    "url": f"{SITE_URL}/logo1.jpg",
                    "width": 1254,
                    "height": 1254,
                },
                "image": f"{SITE_URL}/og-image.png",
                "email": EMAIL,
                "description": (
                    "ソフトウェア受託開発、コンテキスト設計を軸にしたAI導入支援、低コストな大規模GCP運用、"
                    "エッジAI連携のカメラVMS、バースト負荷に耐える大規模負荷分散システム、アジャイル開発・設計レビュー・負荷試験を手がけるエンジニアリング会社。"
                ),
                "contactPoint": {
                    "@type": "ContactPoint",
                    "contactType": "customer support",
                    "email": EMAIL,
                    "availableLanguage": "ja",
                },
                "knowsAbout": [
                    "ソフトウェア受託開発",
                    "AI導入支援",
                    "コンテキストエンジニアリング",
                    "LLM-Wiki",
                    "ナレッジグラフ",
                    "MCP",
                    "Google Cloud",
                    "Pub/Sub",
                    "Cloud Run",
                    "BigQuery",
                    "カメラVMS",
                    "エッジAI",
                    "大規模負荷分散システム",
                    "バーストトラフィック",
                    "設計レビュー",
                    "負荷試験",
                    "アジャイル開発",
                    "Rust",
                    "Fastly",
                ],
                "hasOfferCatalog": {
                    "@type": "OfferCatalog",
                    "name": "事業内容",
                    "itemListElement": [
                        {
                            "@type": "Offer",
                            "itemOffered": {
                                "@type": "Service",
                                "name": service["title"],
                                "description": service["summary"],
                                "url": page_url(service["slug"]),
                            },
                        }
                        for service in SERVICES
                    ],
                },
            },
            {
                "@type": "Person",
                "@id": f"{SITE_URL}/#abe",
                "name": "阿部 哲士",
                "jobTitle": "代表取締役",
                "worksFor": {"@id": f"{SITE_URL}/#organization"},
                "hasCredential": {
                    "@type": "EducationalOccupationalCredential",
                    "credentialCategory": "degree",
                    "name": "博士（工学）",
                },
                "description": (
                    "博士（工学）。2001年よりCDN事業を手がけるスタートアップに参画し、"
                    "コンテンツの高速・安定配信に不可欠なGSLB DNSや独自キャッシュサーバー、"
                    "大規模広告配信システムの開発・運用に従事。あわせてネットワーク部門の立ち上げを推進し、"
                    "技術とインフラの両面から事業拡大を支える。その後、放送・新聞・映像・AI領域を中心に、"
                    "大規模負荷分散やバックエンドの設計・開発から本番運用まで一貫して手がける。"
                ),
            },
            {
                "@type": "Person",
                "@id": f"{SITE_URL}/#nakagawa",
                "name": "中川 奏子",
                "jobTitle": "代表取締役",
                "worksFor": {"@id": f"{SITE_URL}/#organization"},
                "description": (
                    "IT系スタートアップ企業をはじめ複数の業界・企業にて様々な業務の経験を重ね、"
                    "なかでも経理・財務・総務および業務フローの標準化・仕組み化を推進。"
                    "現場の課題を汲み取り、形にするヒアリング力と既存業務への無理のない適応を強みとしている。"
                    "株式会社ALTAGOでは、バックオフィス統括のほか、徹底したユーザー目線でのUI/UXデザイン監修や"
                    "新規サービス企画を手がけ、技術と使いやすさを繋ぐプロダクト開発を担う。"
                ),
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "url": f"{SITE_URL}/",
                "name": "株式会社ALTAGO",
                "inLanguage": "ja",
                "publisher": {"@id": f"{SITE_URL}/#organization"},
            },
        ],
    }
    return '  <script type="application/ld+json">\n' + json.dumps(graph, ensure_ascii=False, indent=2) + "\n  </script>\n"


def write_page(slug, title, description, body, extra_head="", og_type="website"):
    GENERATED_SLUGS.append(slug)
    prefix = "../" * slug.count("/")
    doc_title = f"{title} | 株式会社ALTAGO" if slug != "index" else title
    canonical = page_url(slug)
    html = f"""<!doctype html>
<!-- Generated by _source/build.py. -->
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta name="description" content="{escape(description)}">
  <meta name="theme-color" content="#0c2b21">
  <title>{escape(doc_title)}</title>
  <link rel="canonical" href="{canonical}">
  <meta property="og:title" content="{escape(doc_title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="株式会社ALTAGO">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:image" content="{SITE_URL}/og-image.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{prefix}favicon.ico" sizes="16x16 32x32 48x48">
  <link rel="icon" href="{prefix}icon-192.png" type="image/png" sizes="192x192">
  <link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">
  <link rel="stylesheet" href="{prefix}styles.css">
{extra_head}</head>
<body>
  <a class="skip" href="#main">本文へ移動</a>
  <header class="site-header">
    <div class="shell header-inner">
      {brand(prefix)}
      <nav class="header-nav" aria-label="メインナビゲーション">{navigation(slug, prefix=prefix)}</nav>
    </div>
  </header>
  <main id="main" tabindex="-1">
{body}
  </main>
  <footer class="site-footer">
    <div class="shell footer-inner">
      {brand(prefix)}
      <nav aria-label="フッターナビゲーション">{navigation(slug, include_privacy=True, prefix=prefix)}</nav>
      <small>© ALTAGO INC.</small>
    </div>
  </footer>
</body>
</html>
"""
    out = ROOT / f"{slug}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    if DIST.exists():
        dist_out = DIST / f"{slug}.html"
        dist_out.parent.mkdir(parents=True, exist_ok=True)
        dist_out.write_text(html, encoding="utf-8")


def card(service, prefix=""):
    return f"""<a class="service-card" href="{prefix}{service["slug"]}.html">
  <p class="service-label" lang="en">{escape(service["label"])}</p>
  <h3>{escape(service["title"])}</h3>
  <p>{escape(service["summary"])}</p>
  <span class="card-arrow" aria-hidden="true">↗</span>
</a>"""


def service_grid(services, prefix=""):
    return '<div class="service-grid">' + "\n".join(card(s, prefix=prefix) for s in services) + "</div>"


def breadcrumb(title, service=False, parent_link=None, prefix=""):
    home_href = prefix if prefix else "./"
    if parent_link:
        href, label = parent_link
        parent = f'<li><a href="{prefix}{href}">{escape(label)}</a></li>'
    elif service:
        parent = f'<li><a href="{prefix}services.html">事業内容</a></li>'
    else:
        parent = ""
    return f"""<nav class="shell breadcrumb" aria-label="パンくずリスト">
  <ol><li><a href="{home_href}">ホーム</a></li>{parent}<li aria-current="page">{escape(title)}</li></ol>
</nav>"""


def intro(title, lead, lead_html=None):
    return breadcrumb(title) + f"""<section class="shell page-intro">
  <h1>{escape(title)}</h1><p>{lead_html if lead_html is not None else escape(lead)}</p>
</section>"""


def contact_band(title="技術的なご相談", prefix=""):
    return f"""<section class="shell section">
  <div class="contact-band">
    <div><h2>{escape(title)}</h2>
    <p>新規システムの設計から、古いシステムの置き換え、AIの業務導入、負荷試験や本番運用まで。課題整理の段階からエンジニアが直接対応します。</p></div>
    <a class="button button-bright" href="{prefix}contact.html">お問い合わせ</a>
  </div>
</section>"""


def work_list():
    entries = "\n".join(f'<li class="work-card">{escape(title)}</li>' for title in WORKS)
    return f'<ul class="work-grid" role="list">\n{entries}\n</ul>'


def internal_case(study):
    entries = "\n".join(f"<li>{escape(example)}</li>" for example in study["examples"])
    return f"""<section class="shell case-study">
  <div class="scenarios">
    <h2>{escape(study["title"])}</h2>
    <p>{escape(study["lead"])}</p>
    <ul>{entries}</ul>
  </div>
</section>"""


def flow_panel(title, steps, note):
    rows = "\n".join(f"<li><strong>{escape(label)}</strong><span>{escape(detail)}</span></li>"
                     for label, detail in steps)
    return f"""<figure class="flow">
  <h2>{escape(title)}</h2>
  <ol>{rows}</ol>
  <figcaption>{escape(note)}</figcaption>
</figure>"""


def home():
    title = "株式会社ALTAGO｜設計・実装から本番運用まで"
    lead = "受託開発、AI導入支援、GCP運用、カメラVMS、大規模負荷分散、アジャイル開発・設計レビュー・負荷試験。株式会社ALTAGOはCDN・大規模配信基盤の知見をもとに、設計・実装から本番運用まで一貫して担うエンジニアリング会社です。"
    write_page("index", title, lead, f"""
<section class="hero">
  <div class="hero-copy">
    <p class="hero-company">株式会社ALTAGO</p>
    <h1>設計から、<br>本番運用まで。</h1>
    <p class="hero-lead">Webシステムの開発、コンテキスト設計を軸にしたAI導入、低コストな大規模GCP運用、カメラVMS、アクセス集中に耐える負荷分散まで。25年のネットワーク・大規模配信の経験をもとに、つくったエンジニア自身が本番運用まで支えます。</p>
    <div class="actions">
      <a class="button button-bright" href="services.html">事業内容を見る <span aria-hidden="true">↗</span></a>
      <a class="hero-link" href="works.html">開発実績を見る</a>
    </div>
  </div>
  <img class="hero-image" src="hero-art.webp" alt="" width="1440" height="960" fetchpriority="high">
</section>
<section class="section shell" aria-labelledby="home-services">
  <div class="section-heading">
    <h2 id="home-services">事業内容</h2>
    <p>新規システムの設計から、古くなった基盤の置き換え、AIの業務組み込み、止まれない本番環境の負荷・コスト改善まで一貫して対応します。</p>
  </div>
  {service_grid(SERVICES)}
  <section class="scenarios strength-teaser" aria-labelledby="home-strengths">
    <div>
      <h2 id="home-strengths">得意領域</h2>
      <p>落ちない前提で、つくらない。数十秒でアクセスが集中する場面や止まれない本番環境に向けて、受付・保存・集計・配信を分けて設計し、負荷試験と復旧手順まで整えます。</p>
    </div>
    <!-- <a class="text-link" href="strengths.html">得意領域と設計方針を見る <span aria-hidden="true">↗</span></a> -->
  </section>
</section>
<section class="work-section" aria-labelledby="home-works">
  <div class="section shell">
    <div class="section-heading">
      <h2 id="home-works">開発実績</h2>
      <a class="text-link" href="works.html">実績一覧へ <span aria-hidden="true">↗</span></a>
    </div>
    {work_list()}
  </div>
</section>
<section class="section shell" aria-labelledby="home-blog">
  <div class="section-heading">
    <h2 id="home-blog">技術ブログ</h2>
    <a class="text-link" href="blog.html">記事一覧へ <span aria-hidden="true">↗</span></a>
  </div>
  <div class="blog-list">
    {"".join(blog_card(post) for post in POSTS[:3])}
  </div>
</section>
{contact_band()}
""", extra_head=home_json_ld())


def service_page(service):
    title = service["title"]
    lead = service["lead"]
    heading = {
        "development": "ソフトウェア<wbr>受託開発",
        "distributed": "大規模負荷分散<br>システム",
        "support": "アジャイル開発・<br>設計レビュー・負荷試験",
    }.get(service["slug"], escape(title))
    scenarios = "".join(f"<li>{escape(scenario)}</li>" for scenario in service["scenarios"])
    approach = "".join(f"<div><h3>{escape(h)}</h3><p>{escape(detail)}</p></div>"
                       for h, detail in service["approach"])
    related = [SERVICE_BY_SLUG[slug] for slug in service["related"]]
    study = service.get("case_study")
    study_section = internal_case(study) if study else ""
    write_page(service["slug"], title, service["summary"], f"""
{breadcrumb(title, service=True)}
<div class="shell service-hero">
  <div class="page-intro">
    <p class="service-label" lang="en">{escape(service["label"])}</p>
    <h1>{heading}</h1>
    <p>{escape(lead)}</p>
    <a class="button button-dark" href="contact.html">この分野について相談する</a>
  </div>
  {flow_panel("構成例", service["flow"], service["flow_note"])}
</div>
{study_section}
<div class="shell detail-grid">
  <section class="scenarios">
    <h2>よくあるご相談</h2>
    <ul>{scenarios}</ul>
  </section>
  <section class="approach">
    <h2>技術設計の考え方</h2>
    <div>{approach}</div>
  </section>
</div>
<section class="shell section related">
  <div class="section-heading">
    <h2>関連サービス</h2>
    <a class="text-link" href="services.html">事業一覧へ <span aria-hidden="true">↗</span></a>
  </div>
  {service_grid(related)}
</section>
""")


def strengths_page():
    title = "得意領域"
    lead = "販売開始、応募締切、テレビ番組の視聴者参加など、数十秒のうちに秒間数万件以上へ跳ね上がるアクセス集中（バースト負荷）や、高い負荷が続くシステムを得意としています。サーバーを増やすだけでは捌けない負荷に対し、受付・保存・集計・配信を分けて設計し、負荷試験と本番当日の運用まで一貫して担います。"
    steps = [
        ("受信", "CDNエッジで受け止め、認証・アクセス制御・締切を判定"),
        ("保存", "受理イベントをPub/Sub等のキューとログへ即時保存"),
        ("集計", "二重計上を防ぎ、途中停止しても再計算できる構成で集計"),
        ("配信", "インメモリ集計と別系統の参照APIで結果を即時に配信"),
    ]
    note = "落ちない前提でつくらず、障害時は保存済みのイベントログを再処理して同じ結果を復元できる構成を採ります。"
    write_page("strengths", title, lead, f"""
{breadcrumb(title)}
<div class="shell service-hero">
  <div class="page-intro">
    <h1>{title}</h1>
    <p>{lead}</p>
    <a class="button button-dark" href="distributed.html">大規模負荷分散の事業内容を見る</a>
  </div>
  {flow_panel("リアルタイム集計の構成例", steps, note)}
</div>
<div class="shell detail-grid">
  <section class="scenarios approach">
    <h2>設計・運用方針</h2>
    <div>
      <div><h3>戻せることを、先に決める</h3><p>本番は必ず想定を外れます。受け付けたイベントは集計前にログへ残し、処理が止まっても再生して同じ結果へ戻せる構造と復旧手順を本番前に通します。</p></div>
      <div><h3>つくった人が、運用する</h3><p>設計と実装を担当したエンジニア自身が本番運用に入り、引き継ぎの隙間をなくします。進行に合わせて受付の開始、締切、集計確定を判断します。</p></div>
      <div><h3>測ってから、決める</h3><p>机上の見積もりだけで構成を決めず、想定ピークの数倍の負荷を実環境へ流します。性能の限界、壊れ方、復旧にかかる時間まで実測してから構成を確定します。</p></div>
    </div>
  </section>
  <section class="approach">
    <h2>リアルタイム集計・参加型システム</h2>
    <div>
      <div><h3>受け切る</h3><p>事前に配っておく情報、負荷時に後回しにできる処理、絶対に落とせないデータを最初に切り分けます。CDNと非同期のメッセージ基盤で受付口を軽く保ち、後ろの処理が遅れても受付が止まらない構成にします。</p></div>
      <div><h3>落とさず数える</h3><p>受け付けたイベントは集計前にログとキューへ保存します。同じイベントが再送されても二重計上しない仕組みと加算型の集計設計により、途中でサーバーが止まっても記録から同じ結果を再現できます。</p></div>
      <div><h3>その場で返す</h3><p>集計値はメモリ上に保持し、結果を見るためのAPIを書き込み経路から完全に分けます。投票や応募が集中している最中でも、結果表示や管理画面が重くならない構成にします。</p></div>
      <div><h3>進行に合わせて運用する</h3><p>投票、クイズの正誤判定、ポイント配分、応募・抽選などの進行に合わせ、受付の開始・締切・集計確定の条件と手順を事前にリハーサルして本番に臨みます。</p></div>
    </div>
  </section>
</div>
<section class="shell section approach strengths-faq" aria-labelledby="strengths-questions">
  <div class="section-heading"><h2 id="strengths-questions">よくある質問</h2></div>
  <div>
    <div><h3>サーバーを増やすだけではアクセス集中に対応できないのですか？</h3><p>数十秒でピークに達するアクセス集中ではサーバーの自動増設が間に合わず、データベースの負荷集中や接続数上限で止まってしまいます。受付・保存・集計・参照の分離と、やり直せる集計設計を最初から組み込む必要があります。</p></div>
    <div><h3>設計レビューや負荷試験だけでも依頼できますか？</h3><p>はい。既存システムの設計レビューや、想定ピークを超える負荷試験のみのご依頼にも対応します。性能の限界や壊れ方、復旧手順まで実測してご報告します。</p></div>
    <div><h3>本番当日の運用も依頼できますか？</h3><p>はい。設計・実装を担当した本人が本番運用に入り、監視や原因の切り分けから受付の開始、締切、集計結果の確定まで進行に合わせて対応します。</p></div>
    <div><h3>既存の開発チームと一緒に開発してもらえますか？</h3><p>はい。受託開発に加え、アジャイル開発として御社のチームと共に開発を進め、バックエンド、インフラ、AI領域の設計・実装・運用を直接支援します。</p></div>
  </div>
</section>
{contact_band()}
""")


def tech_page():
    title = "技術・開発体制"
    lead = "ALTAGOが本番システムで扱っている技術スタック、品質とセキュリティを守る検証の仕組み、ご契約形態と開発の進め方をまとめています。"
    steps = [
        ("調査・整理", "既存環境・負荷の傾向・運用条件・守るべきデータを把握"),
        ("設計・検証", "方式の比較や実機・試作での検証でリスクを先に解消"),
        ("実装・試験", "実装と並行して新旧比較・負荷試験・精度評価を実施"),
        ("運用・更新", "手順書の整備と当日運用、AIや負荷の変化に合わせ更新"),
    ]
    note = "ご状況やフェーズに応じ、受託開発、アジャイル開発による共同開発、スポットの設計レビューや負荷試験など、柔軟な体制でご支援します。"
    stacks = [
        (
            "バックエンド・フロントエンド",
            "Rust / Scala / Java / Python / TypeScript / C・C++ / React / Next.js / iOS・Android",
            "高負荷に強い集計基盤やAPI開発、古いJVM基盤からのRust置き換え、Web管理画面・スマートフォンアプリ開発まで一貫対応します。",
        ),
        (
            "クラウド・分散・データ基盤",
            "Google Cloud（Pub/Sub / Cloud Run / BigQuery）/ Fastly / Terraform / PostgreSQL（Patroni・HAProxy・keepalived）/ Redis / NATS / etcd / Elasticsearch",
            "急なアクセス集中への強さと平常時のコスト最適化を両立するクラウド構成や、障害時に自動切り替えできるオンプレミス・ハイブリッド基盤をコード管理で構築します。",
        ),
        (
            "AI・コンテキスト・エッジ画像認識",
            "LLM・AIエージェント / LLM-Wiki・ナレッジグラフ / MCP / PyTorch / ONNX・INT8量子化 / YOLOX・CRNN・軽量CNN / NVIDIA DeepStream / AXIS ACAP（ARTPEC・DLPU）",
            "社内コンテキストの収集・構造化から業務ツール連携、SoC搭載カメラや小型サーバーで動く軽量モデルの学習・軽量化まで実運用ベースで手がけます。",
        ),
        (
            "映像・ネットワーク・セキュリティ",
            "MediaMTX（RTSP・RTMP・WebRTC WHEP・LL-HLS）/ VPN・閉域網 / mTLS・PKI・CRL / JWT・JWKS / OIDC / BGP・GSLB DNS / nftables / Prometheus・Grafana・DCGM",
            "多台数カメラの低遅延配信と二重化録画、クライアント証明書による相互認証（mTLS）や鍵の定期入れ替え、GPUを含む監視体制まで本番品質で設計します。",
        ),
    ]
    stack_cards = "\n".join(
        f"""<article class="stack-card">
  <h3>{escape(name)}</h3>
  <p class="stack-tags">{escape(tags)}</p>
  <p>{escape(desc)}</p>
</article>"""
        for name, tags, desc in stacks
    )
    write_page("tech", title, lead, f"""
{breadcrumb(title)}
<div class="shell service-hero">
  <div class="page-intro">
    <h1>{title}</h1>
    <p>{lead}</p>
    <a class="button button-dark" href="support.html">アジャイル開発・設計レビューを見る</a>
  </div>
  {flow_panel("開発・支援の進め方", steps, note)}
</div>
<section class="shell section" aria-labelledby="tech-stack">
  <div class="section-heading">
    <h2 id="tech-stack">対応技術スタック</h2>
    <p>案件の要件・運用条件・コストに合わせて選定し、本番環境で実運用している技術領域です。</p>
  </div>
  <div class="stack-grid">
    {stack_cards}
  </div>
</section>
<div class="shell detail-grid">
  <section class="scenarios approach">
    <h2>ご契約・支援形態</h2>
    <div>
      <div><h3>受託開発（請負）</h3><p>要件整理から設計・実装・負荷試験・移行・保守まで一貫して対応します。</p></div>
      <div><h3>アジャイル開発（チーム共同開発）</h3><p>アジャイル開発として御社のチームと共に開発を進め、バックエンド・インフラ・AIの設計や実装をご支援します。</p></div>
      <div><h3>設計レビュー・負荷試験（スポット）</h3><p>既存システムのボトルネック調査、負荷試験、移行計画や構成のセカンドオピニオンに対応します。</p></div>
      <div><h3>本番運用・継続改善</h3><p>イベント当日の進行に合わせた運用や、GCP・VMSの監視・費用最適化、AI基盤の継続更新まで伴走します。</p></div>
    </div>
  </section>
  <section class="approach">
    <h2>品質とセキュリティを守る取り組み</h2>
    <div>
      <div><h3>新旧システムの自動比較による安全な置き換え</h3><p>古いシステムからの移行では、新旧のAPIへ同じリクエストを流して結果の差分を自動で検証し、仕様の取りこぼしを防ぎます。</p></div>
      <div><h3>実測ベースの負荷試験と手順書（Runbook）整備</h3><p>想定ピークの数倍の負荷で限界と壊れ方を計測し、締切制御・機能制限・復旧手順を本番前に通しておきます。</p></div>
      <div><h3>VPN・証明書認証・鍵更新まで含めたセキュリティ設計</h3><p>閉域網接続、クライアント証明書による相互認証（mTLS）と失効管理、認証鍵の無停止入れ替え、最小限のアクセス権限を標準的に組み込みます。</p></div>
      <div><h3>共通の評価データによるAI・モデル精度の継続検証</h3><p>生成AIの業務基盤でもカメラ画像認識モデルでも、共通のテストデータで精度を測りながら、新しいAIや現場データの追加に合わせて安全に更新します。</p></div>
    </div>
  </section>
</div>
{contact_band()}
""")


def blog_card(post):
    tags = "".join(f"<li>{escape(tag)}</li>" for tag in post["tags"])
    return f"""<a class="blog-card" href="blog/{post["slug"]}.html">
  <p class="post-meta"><span>{escape(post["date"])}</span><span>{escape(post["category"])}</span></p>
  <h3>{escape(post["title"])}</h3>
  <p>{escape(post["summary"])}</p>
  <ul class="post-tags" aria-label="タグ">{tags}</ul>
  <span class="card-arrow" aria-hidden="true">↗</span>
</a>"""


def blog_pages():
    lead = "本番システムの設計や運用、障害復旧、AI・クラウド基盤など、ALTAGOのエンジニアが実務で培った知見を記事として発信しています。"
    cards = "\n".join(blog_card(post) for post in POSTS)
    write_page("blog", "技術ブログ", lead, intro("技術ブログ", lead) + f"""
<section class="shell section listing" aria-labelledby="blog-list-heading">
  <h2 id="blog-list-heading" class="sr-only">記事一覧</h2>
  <div class="blog-list">
    {cards}
  </div>
</section>
{contact_band()}
""")

    for post in POSTS:
        prefix = "../"
        tags = "".join(f"<li>{escape(tag)}</li>" for tag in post["tags"])
        blocks = []
        for sec in post["sections"]:
            parts = [f"<h2>{escape(sec['heading'])}</h2>"]
            for p in sec.get("paragraphs", []):
                parts.append(f"<p>{escape(p)}</p>")
            if sec.get("bullets"):
                items = "".join(f"<li>{escape(item)}</li>" for item in sec["bullets"])
                parts.append(f"<ul>{items}</ul>")
            for p in sec.get("paragraphs_after", []):
                parts.append(f"<p>{escape(p)}</p>")
            if sec.get("code"):
                caption = f"<figcaption>{escape(sec['code_title'])}</figcaption>" if sec.get("code_title") else ""
                parts.append(f'<figure class="code-figure">{caption}<pre><code>{escape(sec["code"])}</code></pre></figure>')
            blocks.append('<section class="article-section">\n' + "\n".join(parts) + "\n</section>")

        related = [SERVICE_BY_SLUG[s] for s in post["related_services"]]
        write_page(f"blog/{post['slug']}", post["title"], post["summary"], f"""
{breadcrumb(post["title"], parent_link=("blog.html", "技術ブログ"), prefix=prefix)}
<div class="shell service-hero blog-post-hero">
  <div class="page-intro">
    <p class="post-meta"><span>{escape(post["date"])}</span><span>{escape(post["category"])}</span></p>
    <h1>{escape(post["title"])}</h1>
    <p>{escape(post["lead"])}</p>
    <ul class="post-tags" aria-label="タグ">{tags}</ul>
  </div>
  {flow_panel(post["flow_title"], post["flow"], post["flow_note"])}
</div>
<div class="shell article-wrap">
  <article class="article-body">
    {"".join(blocks)}
    <p class="blog-back"><a class="text-link" href="../blog.html">← 技術ブログ一覧へ戻る</a></p>
  </article>
</div>
<section class="shell section related">
  <div class="section-heading">
    <h2>関連サービス</h2>
    <a class="text-link" href="../services.html">事業一覧へ <span aria-hidden="true">↗</span></a>
  </div>
  {service_grid(related, prefix=prefix)}
</section>
{contact_band(prefix=prefix)}
""", og_type="article")


def privacy_page():
    title = "プライバシーポリシー"
    lead = "株式会社ALTAGO（以下「当社」）は、お問い合わせや業務のご相談を通じてお預かりする個人情報を適切に取り扱い、保護します。"
    write_page("privacy", title, lead, intro(title, lead) + f"""
<section class="shell section approach privacy-body" aria-labelledby="privacy-sections">
  <h2 id="privacy-sections" class="sr-only">個人情報の取り扱い</h2>
  <div>
    <div><h3>1. 個人情報の取得と利用目的</h3><p>当社は、お問い合わせや業務のご相談に際して取得した氏名、会社名、メールアドレス、ご相談内容等の個人情報を、以下の目的の範囲内で利用します。お問い合わせへの回答・連絡、見積り・契約手続きおよび業務遂行上の連絡、システム運用・保守対応およびサービス品質の改善。</p></div>
    <div><h3>2. 第三者提供の制限</h3><p>当社は、法令に基づく場合または人の生命・身体・財産の保護のために必要がある場合を除き、ご本人の同意なく個人情報を第三者へ提供しません。</p></div>
    <div><h3>3. 安全管理措置</h3><p>当社は、お預かりした個人情報の漏えい、滅失または毀損を防止するため、アクセス制御、最小権限による権限管理、通信経路の暗号化その他適切な安全管理措置を講じます。</p></div>
    <div><h3>4. 業務委託先の監督</h3><p>利用目的の達成に必要な範囲内で個人情報の取り扱いを外部へ委託する場合は、適切な管理水準を満たす委託先を選定し、必要な監督を行います。</p></div>
    <div><h3>5. 開示・訂正・利用停止等のご請求</h3><p>ご本人から自己の個人情報の開示、訂正、追加、削除、利用停止等のご請求があった場合は、ご本人確認の上、法令の定めに従い速やかに対応します。</p></div>
    <div><h3>6. お問い合わせ窓口</h3><p>個人情報の取り扱いに関するお問い合わせは、株式会社ALTAGO 個人情報保護窓口（<a href="mailto:{EMAIL}">{EMAIL}</a>）までご連絡ください。</p></div>
    <div><h3>7. 本ポリシーの改定</h3><p>当社は、法令の改正や業務内容の変更に応じて本ポリシーを改定することがあります。改定後の内容は本ウェブサイト上に掲載した時点から効力を生じます。</p></div>
  </div>
</section>
""")


def overview_pages():
    lead = "ソフトウェア受託開発、AI導入支援、GCP運用、カメラVMS、大規模負荷分散、アジャイル開発・設計レビュー・負荷試験の6領域を中心に、設計・実装から本番運用まで一貫して担います。"
    write_page("services", "事業内容", lead, intro("事業内容", lead) + f"""
<section class="shell section listing" aria-labelledby="service-list">
  <h2 id="service-list" class="sr-only">サービス一覧</h2>
  {service_grid(SERVICES)}
</section>
{contact_band()}
""")
    lead = "守秘義務のため個別の案件名や詳細仕様は非公開としています。バックエンド開発、新聞・放送向け基盤、大規模負荷分散を中心に、設計・実装から本番運用まで手がけています。"
    lead_html = "守秘義務のため個別の案件名や詳細仕様は非公開としています。<br>バックエンド開発、新聞・放送向け基盤、大規模負荷分散を中心に、<br>設計・実装から本番運用まで手がけています。"
    write_page("works", "開発実績", lead, intro("開発実績", lead, lead_html=lead_html) + f"""
<section class="shell section listing" aria-labelledby="work-list">
  <h2 id="work-list" class="sr-only">事例一覧</h2>
  {work_list()}
</section>
{contact_band()}
""")
    lead = "株式会社ALTAGOは、関わる案件を絞り、一つひとつに技術で深く入るエンジニアリング会社です。CDN・ネットワーク基盤や大規模配信で培った設計力をもとに、設計・実装から本番運用まで一貫して向き合います。"
    write_page("company", "会社概要", lead, intro("会社概要", lead) + f"""
<section class="shell detail-grid company-grid">
  <div class="mission">
    <h2>ミッション</h2>
    <p>技術と人の可能性をつなぎ、<br>より良い選択肢を社会に増やす。</p>
  </div>
  <div>
    <h2>会社情報</h2>
    <dl class="company-table">
      <div><dt>会社名</dt><dd>株式会社ALTAGO（アルタゴ）</dd></div>
      <div><dt>所在地</dt><dd>東京都新宿区二十騎町2-23 ランピオンイゴー306</dd></div>
      <div><dt>代表取締役</dt><dd>阿部 哲士<br>中川 奏子</dd></div>
      <div><dt>資本金</dt><dd>500万円</dd></div>
      <div><dt>事業内容</dt><dd>ソフトウェア受託開発、AI導入支援、GCP運用、カメラVMS、大規模負荷分散システム、アジャイル開発支援、スマートフォンアプリ開発</dd></div>
    </dl>
    <section class="company-bio">
      <h2>代表略歴</h2>
      <h3>阿部 哲士</h3>
      <p>博士（工学）。2001年よりCDN事業を手がけるスタートアップに参画し、コンテンツの高速・安定配信に不可欠なGSLB DNSや独自キャッシュサーバー、大規模広告配信システムの開発・運用に従事。あわせてネットワーク部門の立ち上げを推進し、技術とインフラの両面から事業拡大を支えました。</p>
      <p>その後、放送・新聞・映像・AI領域を中心に、大規模負荷分散やバックエンドの設計・開発から本番運用まで一貫して手がけています。</p>
      <h3>中川 奏子</h3>
      <p>IT系スタートアップ企業をはじめ複数の業界・企業にて様々な業務の経験を重ね、なかでも経理・財務・総務および業務フローの標準化・仕組み化を推進。現場の課題を汲み取り、形にするヒアリング力と既存業務への無理のない適応を強みとしています。</p>
      <p>株式会社ALTAGOでは、バックオフィス統括のほか、徹底したユーザー目線でのUI/UXデザイン監修や新規サービス企画を手がけ、技術と使いやすさを繋ぐプロダクト開発を担っております。</p>
    </section>
  </div>
</section>
{contact_band()}
""")
    lead = "新規開発の設計から、既存システムの置き換えや原因調査、AIの業務組み込み、負荷試験・設計レビュー、アジャイル開発として御社チームと共に進める共同開発まで。検討段階からエンジニアが直接ご相談を承ります。"
    write_page("contact", "お問い合わせ", lead, intro("お問い合わせ", lead) + f"""
<section class="shell detail-grid contact-grid">
  <div class="mission">
    <h2>お問い合わせ</h2>
    <a class="email-link" href="mailto:{EMAIL}">{EMAIL}</a>
    <a class="button button-bright" href="mailto:{EMAIL}?subject=ALTAGO%E3%81%B8%E3%81%AE%E3%81%94%E7%9B%B8%E8%AB%87">メールアプリを開く <span aria-hidden="true">↗</span></a>
    <p class="privacy-note">お送りいただいた情報は、<a href="privacy.html">プライバシーポリシー</a>に基づき適切に管理します。</p>
  </div>
  <div class="scenarios">
    <h2>ご相談時にお聞きしたいこと</h2>
    <p>現時点で把握されている範囲で構いません。次の内容をお知らせいただけるとスムーズです。</p>
    <ul>
      <li>解決したい技術課題や、開発・刷新・AI化を検討しているシステムや業務の概要</li>
      <li>想定する規模感（トラフィック量、データ量、カメラ台数・拠点数、連携先の既存環境など）</li>
      <li>ご希望のご支援形態（受託開発、アジャイル開発による共同開発、設計レビュー・負荷試験、AI導入・運用支援）と時期</li>
    </ul>
  </div>
</section>
""")


def write_metadata_and_sync_dist():
    today = date.today().isoformat()
    url_entries = "\n".join(
        f"  <url>\n    <loc>{page_url(slug)}</loc>\n    <lastmod>{today}</lastmod>\n  </url>"
        for slug in GENERATED_SLUGS
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{url_entries}\n"
        "</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    service_lines = "\n".join(
        f"- [{s['title']}]({page_url(s['slug'])}): {s['summary']}"
        for s in SERVICES
    )
    work_lines = "\n".join(f"- {w}" for w in WORKS)
    post_lines = "\n".join(
        f"- [{p['title']}]({page_url('blog/' + p['slug'])}): {p['summary']}"
        for p in POSTS
    )
    llms = f"""# 株式会社ALTAGO（アルタゴ / ALTAGO INC.）

> ソフトウェア受託開発、コンテキスト設計を軸にしたAI導入支援、Pub/Sub・Cloud Run・BigQueryを用いた低コストな大規模GCP運用、エッジAI連携のカメラVMS、バースト負荷に耐える大規模負荷分散システム、アジャイル開発・設計レビュー・負荷試験を手がけるエンジニアリング会社。

- Webサイト: {SITE_URL}/
- 問い合わせ: {EMAIL}

## 会社概要

- 会社名: 株式会社ALTAGO（アルタゴ）
- 所在地: 東京都新宿区二十騎町2-23 ランピオンイゴー306
- 代表取締役: 阿部 哲士、中川 奏子
- 資本金: 500万円
- ミッション: 技術と人の可能性をつなぎ、より良い選択肢を社会に増やす。
- 代表略歴:
  - 阿部 哲士｜博士（工学）。2001年よりCDN事業を手がけるスタートアップに参画し、コンテンツの高速・安定配信に不可欠なGSLB DNSや独自キャッシュサーバー、大規模広告配信システムの開発・運用に従事。あわせてネットワーク部門の立ち上げを推進し、技術とインフラの両面から事業拡大を支える。その後、放送・新聞・映像・AI領域を中心に、大規模負荷分散やバックエンドの設計・開発から本番運用まで一貫して手がける。
  - 中川 奏子｜IT系スタートアップ企業をはじめ複数の業界・企業にて様々な業務の経験を重ね、なかでも経理・財務・総務および業務フローの標準化・仕組み化を推進。現場の課題を汲み取り、形にするヒアリング力と既存業務への無理のない適応を強みとしている。株式会社ALTAGOでは、バックオフィス統括のほか、徹底したユーザー目線でのUI/UXデザイン監修や新規サービス企画を手がけ、技術と使いやすさを繋ぐプロダクト開発を担う。

## 事業内容

{service_lines}

## 得意領域・技術体制

- [得意領域]({page_url("strengths")}): 秒間数万リクエスト以上へ跳ね上がるバースト負荷や継続的な高負荷に対し、CDNエッジ・非同期キュー・先行書き込みログ・冪等な加算集計・参照API分離を設計し、負荷試験と本番当日の運用まで一貫して担う。
- [技術・開発体制]({page_url("tech")}): Rust / Scala / Python / TypeScript、Google Cloud（Pub/Sub / Cloud Run / BigQuery）、Fastly、Terraform、MediaMTX・DeepStream・AXIS ACAP・INT8量子化、LLM-Wiki・ナレッジグラフ・MCP、VPN・mTLS・PKI/CRL・JWKS運用。シャドウ比較によるパリティ検証、実測負荷試験とRunbook整備、固定評価セットによる継続検証を実践。

## 技術ブログ

{post_lines}

## 開発実績

守秘義務のため個別の案件名や詳細仕様は非公開。

{work_lines}

## 自社稼働中のAI自動化事例

- オンラインミーティングの議事録から仕様変更やタスクを抽出し、自動でプルリクエストを作成する開発フロー
- 契約・稼働コンテキストをもとにした請求書の自動発行
- 請求書・領収書の経理システムへの自動入力
- 自動交通費精算
"""
    (ROOT / "llms.txt").write_text(llms, encoding="utf-8")

    if DIST.exists():
        for name in ("styles.css", "hero-art.webp", "sitemap.xml", "llms.txt"):
            src = ROOT / name
            if src.exists():
                shutil.copy2(src, DIST / name)


if __name__ == "__main__":
    home()
    overview_pages()
    strengths_page()
    tech_page()
    blog_pages()
    privacy_page()
    for service in SERVICES:
        service_page(service)
    write_metadata_and_sync_dist()
