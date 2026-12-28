# Tranche 2 — Geographical Society of Uzbekistan vols. 54 (2018) & 58 (2020)

Date: 2026-12-26. Status: **complete volumes NOT obtained; partial (truncated) Wayback captures obtained**, sufficient to read the 2018 article in full (pp. 42–54) and most of the 2020 article (pp. 73–81; printed pp. 74 and 78 absent from the capture's text streams).

## 1. Download attempts and exact failures

Direct origin `uz.uzbgeo.uz` / `uzbgeo.uz` is unreachable from this egress (not a paywall):

- `curl -I -L` with browser UA/headers to `https://uz.uzbgeo.uz/f/uzgzh_54_zhild.pdf` and `.../uzgzh_58-zhild.pdf`: `curl: (52) Empty reply from server` after proxy `HTTP/1.1 200 Connection Established`.
- Verbose curl to `http://uz.uzbgeo.uz/f/uzgzh_54_zhild.pdf`, `https://uzbgeo.uz/`, `https://uz.uzbgeo.uz/`, `http://uzbgeo.uz/`, `https://uzbgeo.uz/f/uzgzh_54_zhild.pdf`, `http://uzbgeo.uz/f/uzgzh_58-zhild.pdf`, `https://uz.uzbgeo.uz/ahborot-va-nashrlar`: all empty reply (curl 52), including site roots. TLS via egress proxy completes, then empty reply on GET. Control `https://example.com` returned 200, so general egress works.
- `https://www.uzbgeo.uz/f/uzgzh_54_zhild.pdf`: Cloudflare `HTTP/1.1 530`.
- `wget` to vol. 54: proxy connected, then "No data received. Giving up."
- `curl --http1.1 --tlsv1.2` to `https://uz.uzbgeo.uz/`: still curl 52.
- Text fetch of the vol. 54 PDF URL failed upstream without a source HTTP status (not retried).

### Wayback Machine route (partial captures)

Wayback CDX succeeded:

- Vol. 54 exact URL capture `20250517145909`, status 200, application/pdf, digest `VXLDKDB3DPRW4PNIKJP5DSKH2UMAE3ZY`.
- Vol. 58 exact-URL CDX query returned empty, but wildcard `uz.uzbgeo.uz/f/*` revealed capture `20250517164409` for `https://uz.uzbgeo.uz/f/uzgzh_58-zhild.pdf`, digest `QPJTZCG44CNNNDWKTSH4RENIKZNYDBZ3`.
- Older 2024-02-24 captures under `uzbgeo.uz/f/*` exist for both, truncated at 1 MiB.

Downloaded via Wayback raw (`id_`) URLs into `sources/` (see `sources/source_checksums.csv`):

| File | Bytes | SHA-256 |
|---|---|---|
| `sources/uzgzh_54_zhild_2018.pdf` | 5,242,880 | `ca0850498bb79d58d5eb49dbdd950132f34a23103e4aed19a2274c58bef40e50` |
| `sources/uzgzh_58-zhild_2020.pdf` | 5,242,880 | `2a37b79480dcd29d45c8a04fb9f08bf088bae78c325410dba4466974836cbf68` |

**Both files are truncated captures, not complete volumes.** Each is exactly 5 MiB because the Wayback/Common Crawl capture itself was truncated:

- Vol. 54 capture headers: `x-archive-orig-content-length: 5242880`, `x-archive-orig-x-crawler-content-length: 8677692`, etag `"67a113ba-84693c"` (0x84693c = 8,677,692), `warning: 299 wayback content truncated by "length"`, last-modified 2025-02-03. **True origin size 8,677,692 bytes**; 242 pages; no EOF/trailer/xref in the partial file.
- Vol. 58 capture headers: orig content-length 5,242,880, crawler content-length **30,049,651**, etag `"67a113c0-1ca8573"`, same truncation warning. **True origin size 30,049,651 bytes**; 374 pages; ABBYY PDF Transformer+ (created 2020-12-14).
- A range request beyond 5,242,880 on the Wayback vol. 54 capture returned 404; the remainder is not in Wayback.

### Alternative lawful routes tried

- Exact-title Russian searches for both articles: no direct full-text copies found.
- `site:cyberleninka.ru` for Fedorko ethnic geography of Uzbekistan: **no CyberLeninka version of either article** (the CyberLeninka item is the separate 2020 Perm article, record C). Found only a Fedorko 2021 transport-geography article and unrelated items.
- `site:scienceweb.uz "54-жилд"` / `"58-жилд"`: no results. ScienceWeb hosts vol. 53 (2018), so other volumes circulate there, but not 54/58 in the search index.
- Other volumes found via search (context only, not downloaded): vol. 50 (2017) and vol. 56 (2019) on riverbp.net / staff.tiiame.uz, vol. 59 (2021) on academia.edu, vol. 69 (2026) on Zenodo. Journal ISSN 0135-9614 consistent.
- Bibliographic lead not yet fetched: Fedorko & Kurbanov (compilers), «"Известия Географического общества Узбекистана". Хронологический, систематический и алфавитный указатель статей (1–55 тома, 1955–2019 гг.)», Tashkent 2019, 248 pp., reportedly at `http://www.ecoross.ru/files/books2019/Katalog_UzGO_2019.pdf` — could independently confirm the 2018 article's pages.
- **Record E located** (tranche 1 had it as not found): Fedorko (2021), "Change in the Ethnic Structure of Population and Settlement of the Main Ethnos in the Republic of Uzbekistan in the Post-Soviet Period", DOI `10.7251/HER2125093F`, PDF at `https://doisrpska.nub.rs/index.php/herald/article/download/7203/6995`. Serbian/English version overlapping the 2020 vol. 58 article: 1989 census vs 2019 State Statistics Committee data, ten largest groups, regional level. Not yet downloaded.
- Minority Rights Group country page cites "official estimates updated in 2017" with national ethnic counts (Uzbeks 26.9m/83.8%, Tajiks 1,544,700/4.8%, Kazakhs 803,400/2.5%, Russians 750,000/2.3%, Karakalpaks 708,800/2.2%, Kyrgyz 274,400/0.9%, Tatars 195,000/0.6%, Turkmens 192,000/0.6%, Koreans 176,900/0.6%, Ukrainians 70,700/0.2%, total 32.1m) — consistent with the 2018 article's Table 1 national row; shows the 2017 Goskomstat national table circulated publicly, but not district-level.

### Text extraction caveats

- Vol. 54: PyMuPDF extracts printed/PDF pages 1–182 (pp. 183–242 in truncated tail). Cyrillic is font-encoding-shifted (U+0238–U+0279 decode by +0x1D6). Extracted lines are **clipped at the right edge / fragments interleaved**; page rendering gives near-blank pages. Quotes below are brief verifiable fragments; bracketed completions are reconstruction, not verbatim.
- Vol. 58: PyMuPDF reports 0 pages (catalog in truncated tail). Custom FlateDecode stream parser + ABBYY 2-byte Cyrillic decoding recovered 246 distinct printed pages of 374. For the Fedorko article, printed pp. **73, 75, 76, 77, 79, 80, 81** are present; **74 and 78 are absent** from the capture's text streams. Text is otherwise clean.

## 2. (a) Fedorko & Kurbanov 2018 — bibliographic details

- Journal: «Ўзбекистон География жамияти ахбороти» / «Известия Географического общества Узбекистана», **54-жилд / 54-том, Тошкент–2018, 242 бет./с., ISSN 0135-9614**.
- Section: «Иқтисодий ва ижтимоий география» / «Экономическая и социальная география».
- Article: **Федорко В.Н., Курбанов Ш.Б. «ЭТНОГЕОГРАФИЧЕСКОЕ РАЙОНИРОВАНИЕ УЗБЕКИСТАНА», pp. 42–54** (starts p. 42; next article, Maksakova on global migration, begins p. 54; map Fig. 1 on p. 53).
- Author footnote p. 42 (reconstructed from clipped extraction): Федорко Виктор Николаевич — учитель географии школы №233 г. Ташкента, доктор философии (PhD) по географическим наукам; Курбанов Шухрат Бекметович — и.о. доцента кафедры экономической и социальной [географии…], доктор философии (PhD) по географическим наукам. Kurbanov's institution line is clipped in the extraction — not invented here.
- Trilingual abstracts/keywords (Russian, Uzbek, English). English title: "Ethnogeographic regionalization of Uzbekistan". English abstract, verbatim fragment: "The authors of the article for the first time developed a scheme of ethnogeographic regionalization of Uzbekistan based on the study of statistical data on the national composition of the population of the republic."
- Scheme: **6 ethnogeographic okrugs** (Ташкентский, Ферганский, Мирзачуль-Нуратинский, Зарафшанский, Южный, Северо-Западный) and **32 ethnogeographic districts**; Tables 1–7; Fig. 1 «Карта этногеографического районирования…» p. 53, "Карта составлена авторами". Ethnic categories: узбеки, таджики, казахи, русские, каракалпаки, киргизы, туркмены + «другие/прочие». Table 1 national row: Uzbeks 83.8%, Tajiks 4.8%, Kazakhs 2.5%, Russians 2.3%, Karakalpaks 2.1%, Kyrgyz 0.85%, Turkmens 0.6%, others 2.9% — consistent with 1 Jan 2017 official estimates. (Note: this 6-okrug/32-district scheme is **not** the 4-province/6-district/32-area scheme of the 2020 Perm article, record C.)

## 3. (b) Fedorko 2020 — bibliographic details

- Journal: «Ўзбекистон География жамияти ахбороти. 58-жилд. Илмий журнал. – Тошкент, 2020. – 374 б.» / «Известия Географического общества Узбекистана. Том 58. Научный журнал. – Ташкент, 2020. – 374 с.», ISSN 0135-9614. Editorial pages print website `www.uzgeo.uz` and email `uzgeo.jam@mail.ru` (note: differs from the uzbgeo.uz host).
- Contents (printed p. 371): «Федорко В.Н. Трансформация этнического состава населения и территориальной структуры основных национальностей Узбекистана в 1989–2019 годах … **73**»; next article (Nazarov M.I.) starts p. **82**. Article is therefore **pp. 73–81**.
- Article p. 73: section Economic and Social Geography; author **Федорко В.Н.***; trilingual abstracts. English title: "Transformation of the ethnic composition of the population and the territorial structure of the main nationalities of Uzbekistan in 1989-2019".
- Author footnote p. 73, verbatim (clean extraction): «Федорко Виктор Николаевич – учитель географии высшей категории общеобразовательной школы №233 г.Ташкента, доктор философии (PhD) по географическим наукам. E-mail: [author contact address published in the footnote; not reproduced here]» (published author contact — a lawful route to request the underlying dataset).
- English abstract, verbatim fragment: comparative analysis of national composition in 1989 "(according to the results of the last All-Union population census)" and 2019 "(according to the State Statistics Committee of the Republic of Uzbekistan)"; ten largest ethnic groups grouped by absolute/relative change; geography at the level of 12 regions, Karakalpakstan, Tashkent.
- Table 1, p. 75: «Этнический состав населения Республики Узбекистан в 1989 и 2019 гг.» Columns: «Начало 1989 г. (данные Всесоюзной переписи населения)» and «1.01.2019 г. (данные Госкомстата РУз)». E.g. Uzbeks 14,142.5k / 71.39% → 27,989.1k / 84.16%; Russians 1,653.5k / 8.35% → 731.5k / 2.20%; Tajiks 933.6k / 4.71% → 1,596.1k / 4.80%; Kazakhs 808.2k / 4.08% → 808.7k / 2.43%. Note under table: «Таблица составлена автором».
- Table 2, p. 77: «Изменения в территориальной структуре расселения основных этносов Узбекистана в период 1989–2019 гг.» by region (Republic of Karakalpakstan, oblasts, Tashkent city), 1989 vs 2019 shares for Uzbeks, Karakalpaks, Russians, Tajiks, Kazakhs, Kyrgyz, Turkmens, Tatars, Koreans, Ukrainians. Source note, verbatim: «Таблица составлена автором по данным Всесоюзной переписи населения 1989 г. и материалам Государственного комитета по статистике Республики Узбекистана на 1.01.2019 г.»
- Table 3, p. 80: «Коэффициент корреляции между распределением основных этносов Узбекистана по регионам республики и региональной структурой населения страны в целом (по состоянию на 1989 и 2019 гг.)»; note «Таблица рассчитана автором».
- Bibliography begins p. 81 («Использованная литература»): 1. Ата-Мирзаев О., Гентшке В., Муртазаева Р. Узбекистан многонациональный… Ташкент: Янги аср авлоди, 2011. 252 с. 2. Всесоюзная перепись населения 1989 года. Национальный состав населения по республикам СССР [Электронный ресурс] demoscope.ru (дата обращения: 5.10.2020). 3. Максакова Л.П. Миграция населения Республики Узбекистан. Ташкент: Эльдинур, 2000. 116 с. 4. Манаков А.Г. Основные тренды в трансформации этнического пространства Центрально-Азиатского макрорегиона с 1897 по 2017 г. // Региональные исследования. 2020. №1. С. 53–64. 5. Манаков А.Г., Хохрин А.Г. Трансформация этнического пространства Казахстана и Средней Азии между переписями населения 1970 и 1989 гг. // Псковский регионологический журнал. 2020. №2(42). С. 55–70. 6. Пантюшов И.В., Федорко В.Н. Некоторые итоги работы экспедиции Пензенского областного отделения РГО… (continues beyond the extractable text).

## 4. (c) Every reference to the underlying district-level ethnic dataset (as of 1 Jan 2017)

### In the 2018 article (vol. 54, pp. 42–54, fully present in capture)

1. **Main source statement, p. 43** (clipped extraction; bracketed text is reconstruction):
   > «Основная часть. Исходными фактическими материала[ми]… этногеографического районирования Узбекиста[на], ввиду того, что посл[едняя перепись] населения республи[ки] проводилась в 1989 году, могут [служить данные текущего] статистического учёта населения. В связи с [этим…] которого представлены в настоящей статье, [использованы материалы Государственного] комитета Республики Узбекистан по статистике о национальн[ом составе населения] областей, Республики Каракалпакстан, город[ов и сельских районов…] областного подчинения **по состоянию на 1 ян[варя 2017 г.] [1] и Портала отк[рытых] данных Республики Узбекистан [2]**.»
   Meaning: source = State Committee of the Republic of Uzbekistan on Statistics (Goskomstat) materials on national composition by oblasts, Republic of Karakalpakstan, cities and rural districts / cities of regional subordination as of 1 Jan 2017, plus the Open Data Portal of the Republic of Uzbekistan. (Caution: in-text [1]/[2] placement vs bibliography order may be reversed, or extraction order misleading.)
2. **Bibliography, p. 54** — the complete reference list is only two items (clipped):
   > «Использованная литература: 1. https://data.gov.uz (Портал открытых [данных Республики Узбекистан…]) 2. Материалы Государственного комитета п[о статистике Республики Узбекистана…].»
   **No dataset title, identifier, table number, URL path, access date, or supplementary material is given.** This absence is itself a finding.
3. **Table source notes**, repeated under Tables 1–7, e.g. p. 46 verbatim: «Таблица составлена на основе материалов Госкомстата РУз на 1.01.2017 г.» Similar notes on pp. 44, 47, 48, 49, 51, 52 (some clipped to «Таблица составлена на основе материалов Госк…»).
4. **Table titles carrying the date**: Table 4 (p. 48) «Сведения об этногеографических районах Мирзачуль-Нуратинского округа (на 1.01.[2017 г.])»; Table 5 (p. 49) Zarafshan okrug «(на 1.01.20[17 г.])»; Table 6 (p. 51) «Сведения об этногеографических районах Южного округа (на 1.01.2017 г.)»; Table 7 (p. 52) North-Western okrug «(на 1.01.201[7 г.])». Tables 1–3 titles are clipped in extraction.
5. **Coverage principle, p. 43**: administrative-statistical principle; official data on national structure exist only for first-order units (oblasts, Republic of Karakalpakstan, [Tashkent]) and second-order units (rural districts and cities of regional subordination) — fragments: «территориальных единиц лишь первого (области, Республик[а Каракалпакстан…]) и второго (сельские районы и города областн[ого подчинения…])». This confirms district-level (second-order) granularity of the underlying table.
6. No footnote other than the author-affiliation footnote (p. 42) was found in the article extraction; no supplementary-material statement found. (Search limits: clipped extraction, but pp. 42–54 all present.)

### In the 2020 article (vol. 58, pp. 73–81; pp. 74, 78 missing from capture)

- **No reference to the 1 Jan 2017 district-level dataset was found** in the extractable pages (73, 75, 76, 77, 79, 80, 81): full-text search of those pages for `2017`, `data.gov`, and «открыт» returned no hits. The article instead uses **1.01.2019 Goskomstat materials at regional (first-order) level only**: abstract «2019 годах (по данным Государственного комитета по статистике Республики Узбекистан)»; Table 1 column «1.01.2019 г. (данные Госкомстата РУз)»; Table 2 note «…материалам Государственного комитета по статистике Республики Узбекистана на 1.01.2019 г.» District-level wording in the extractable text is incidental (e.g. Тамдынский, Учкудукский, Канимехский районы named in prose, p. 76/79), not a dataset citation.
- Caveat: because printed pp. 74 and 78 are absent from the partial capture, absence of a 2017-dataset reference in the 2020 article cannot be exhaustively confirmed from this capture alone. The bibliography (p. 81, items 1–6 above) contains no Goskomstat/data.gov.uz entry among the extractable items.

## 5. Leads for the parent

- The 2017 dataset is cited only as: Goskomstat RU materials on national composition by oblasts / Karakalpakstan / cities / rural districts as of 1.01.2017, and `https://data.gov.uz` (Open Data Portal of the Republic of Uzbekistan) — **no deeper identifier, title, or URL path in the article**. Next checks: archived data.gov.uz / data.egov.uz ethnic dataset (tranche 1 identifier 2-001-1779); author contact via the e-mail address published in the article footnote (not reproduced here).
- Origin site may work from an Uzbek IP / Sobir's browser: retry direct download of both PDFs there. Expected complete sizes: vol. 54 = **8,677,692 bytes**, vol. 58 = **30,049,651 bytes**; verify size/EOF before replacing the partial captures in `sources/`.
- Do not reconstruct district counts from the zoning map (standing rule).
- `literature/literature_master.csv` and `PROJECT_PROGRESS.md` were not edited, per instructions.
