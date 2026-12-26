# DRAFT — permission request to Demoscope Weekly editors (NOT SENT)

Status: draft only, for Sobir Shukurov's approval. **Nothing has been sent.**
Sobir approves the final text and sends it himself (or explicitly authorises
sending). Until written permission is received, all raw and derived
Demoscope tables stay local and unpublished (see `DATA_SOURCES.md`,
tranche 9: no reuse licence documented).

Recipient: the editors of «Демоскоп Weekly» (Demoscope Weekly).
Address: demoscope@demoscope.ru — verified 2026-12-26 from demoscope.ru
itself (appendix-page footer, captured in tranche 9; also the editorial
address given on https://www.demoscope.ru/weekly/2021/0909/anons.php).
Editor-in-chief is named as Nikita Mkrtchyan in the current issue checked
in tranche 9, but his patronymic was not verified, so the draft uses a
generic editorial salutation — personalise only after confirming the full
name and form of address from demoscope.ru. Re-confirm the address on the
site immediately before sending.

Send the Russian version; the English version is a faithful equivalent for
Sobir's review (or if the editors prefer English). Fill in the bracketed
contact details before sending. Do not attach data files to the first
email; offer a sample derived table on request.

---

## Russian version (to send)

Тема: Запрос разрешения на перепубликацию производных таблиц национального
состава населения Узбекской ССР (переписи 1926–1989 гг.) в некоммерческом
академическом проекте EthnoAtlas UZ

Уважаемая редакция «Демоскопа Weekly»!

Я — Собир Шукуров, исследователь, руководитель независимого личного
академического проекта EthnoAtlas UZ — исторической этнодемографической
атласной платформы по Узбекистану (принципиально 1926–2026 гг.). Проект не
является институциональным, не предполагает институционального одобрения и
не преследует коммерческих целей. В нём публикуются только агрегированные,
законно доступные статистические данные с полным указанием источников,
знаменателей, дат и территориальных определений. Репозиторий проекта:
https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ

При подготовке проекта я использовал таблицы национального состава
населения из исторического архива переписей «Демоскопа Weekly»
(demoscope.ru). Насколько мне удалось установить, условия повторного
использования материалов архива на сайте не опубликованы, поэтому до
получения вашего письменного разрешения я не публикую ни исходные, ни
производные таблицы: все материалы хранятся только локально и используются
для внутренней проверки. Настоящим письмом прошу разрешения на описанное
ниже использование.

### Какие именно данные

Только таблицы по Узбекской ССР, а именно:

1. Республиканские таблицы национального состава населения по переписям
   1926, 1939, 1959, 1970, 1979 и 1989 годов (численности по всем
   опубликованным в таблицах этническим категориям, в исходных
   классификациях каждой переписи, включая остаточные категории вида
   «прочие» / «национальность не указана», где они опубликованы).
2. Таблица национального состава районов, городов и крупных сёл союзных
   республик по переписи 1939 года (файл ussr_nac_39_ra.xls) — только в
   части Узбекской ССР: областные итоги и единицы районного/городского
   уровня, в объёме опубликованных в файле отобранных национальностей и
   остаточной категории.
3. Иных таблиц «Демоскопа» (по другим республикам, по иным темам, текстов
   статей и иллюстраций) запрос не касается.

### Какое использование запрашивается

1. Публикация производных агрегированных таблиц на сайте EthnoAtlas UZ:
   численности и доли (проценты от опубликованного итога соответствующей
   территории и переписи) по стране в целом, а для 1939 года — также по
   областям и районам/городам, в виде таблиц, графиков и, при наличии
   проверенной геометрии границ, карт.
2. Предоставление тех же производных данных для скачивания в формате CSV
   с документацией (источник, дата переписи, территория, классификация,
   знаменатель).
3. Преобразования, которые проект при этом выполняет и открыто
   документирует:
   - расчёт долей от опубликованных итогов;
   - гармонизация этнических категорий между переписями через явно
     опубликованную таблицу соответствия (crosswalk), при этом исходные
     категории и названия каждой переписи сохраняются и показываются;
     категории, не поддающиеся надёжному сопоставлению, помечаются как
     несопоставимые, а не объединяются молча;
   - расчёт производных показателей разнообразия (например, индекс
     фракционализации, эффективное число групп, коэффициенты локализации)
     по опубликованным численностям;
   - перевод названий категорий и территорий на английский и узбекский
     языки для интерфейса сайта, с сохранением исходных русских названий
     в документации данных.
   Проект не интерполирует отсутствующие данные, не оценивает численности
   для территорий или групп, по которым данные не опубликованы, и не
   публикует индивидуальных или домохозяйственных данных (таковых в
   таблицах нет).
4. Использование в некоммерческих академических публикациях проекта
   (статьи, доклады) в виде таблиц и рисунков с тем же указанием источника.

### Предлагаемое указание источника

На каждой странице, таблице, рисунке и в документации каждого CSV-файла,
содержащих эти данные, проект будет приводить, например:

> Источник: таблицы национального состава населения Узбекской ССР по
> переписям 1926–1989 гг., опубликованные в историческом архиве переписей
> «Демоскоп Weekly» (https://www.demoscope.ru), использованы с разрешения
> редакции. Производные расчёты (доли, гармонизация категорий, индексы) —
> EthnoAtlas UZ. [Для таблицы 1939 года по районам дополнительно:
> первоисточник — РГАЭ, фонд 1562, опись 336, как указано в «Демоскопе
> Weekly».]

Если редакция предпочтёт иную формулировку, ссылку на конкретные страницы
архива или дополнительное указание первоисточников переписей (архивных или
официальных публикаций), проект с готовностью примет предложенный вариант
— прошу сообщить правильную форму цитирования для каждой таблицы.

### Вопросы к редакции

1. Возможно ли такое использование и на каких условиях (срок, территория,
   обязательные формулировки, предварительное согласование макетов и т. п.)?
2. Допустимо ли распространение производного CSV-набора данных для
   скачивания, и если да — вправе ли проект разрешать его дальнейшее
   некоммерческое повторное использование третьими лицами с указанием
   источника (например, на условиях CC BY 4.0), или разрешение должно
   ограничиваться только публикацией на сайте проекта без права
   сублицензирования?
3. Предполагается ли плата за такое использование? Проект является личным
   некоммерческим и не располагает бюджетом на лицензионные платежи,
   поэтому, если плата обязательна, прошу сообщить её размер — в этом
   случае, к сожалению, публикацию таблиц, вероятно, придётся отложить и
   ограничиться цитированием отдельных цифр в обычном научном порядке.
4. Если права на перепубликацию этих таблиц принадлежат не редакции, а
   иному правообладателю (например, Институту демографии НИУ ВШЭ или
   архиву), буду признателен за подсказку, к кому следует обратиться.
5. Есть ли у редакции замечания по корректности самих таблиц (известные
   опечатки, расхождения итогов с опубликованной численностью наличного
   населения и т. п.), которые проекту следует учесть и отметить?

Разумеется, я полностью пойму, если разрешение дать невозможно; в таком
случае таблицы останутся неопубликованными, а проект будет ссылаться на
«Демоскоп Weekly» только в обычном порядке научного цитирования отдельных
опубликованных цифр. По запросу могу прислать пример производной таблицы
и макета страницы, чтобы было видно, как данные и ссылка на источник будут
выглядеть.

Заранее благодарю редакцию за многолетнюю работу по сохранению и публикации
исторических переписных таблиц, без которых такой проект был бы невозможен.

С уважением,
Собир Шукуров
[контактные данные — добавить перед отправкой: e-mail, город, при желании
аффилиация с оговоркой, что проект независимый и не институциональный]

---

## English version (equivalent; for review or if the editors prefer English)

Subject: Request for permission to republish derived tables of the ethnic
composition of the Uzbek SSR (1926–1989 censuses) in the non-commercial
academic project EthnoAtlas UZ

Dear Editors of Demoscope Weekly,

I am Sobir Shukurov, a researcher and the principal researcher of
EthnoAtlas UZ, an independent personal academic project: a historical
ethnodemographic atlas platform for Uzbekistan (principally 1926–2026).
The project is not institutional, implies no institutional endorsement, and
has no commercial purpose. It publishes only aggregated, legally accessible
statistics with full citation of sources, denominators, dates and
territorial definitions. Project repository:
https://github.com/Sobirbe/Ochiq-EthnoAtlas-UZ

In preparing the project I have used the ethnic-composition tables from
the Demoscope Weekly historical census archive (demoscope.ru). As far as I
have been able to establish, the site does not publish terms for reuse of
the archive materials, so pending your written permission I am publishing
neither the source tables nor any tables derived from them: all material
is held locally and used only for internal verification. I am writing to
request permission for the use described below.

### Exactly which data

Only the tables for the Uzbek SSR, namely:

1. The republic-level ethnic-composition tables from the 1926, 1939, 1959,
   1970, 1979 and 1989 censuses (counts for every ethnic category published
   in those tables, in each census's original classification, including
   residual categories such as "other" / "nationality not stated" where
   published).
2. The table of the ethnic composition of districts, cities and large
   villages of the union republics from the 1939 census (file
   ussr_nac_39_ra.xls) — only the Uzbek SSR part: oblast totals and
   district/city-level units, limited to the selected nationalities and
   residual category as published in the file.
3. This request does not concern any other Demoscope material (tables for
   other republics, other topics, article texts or illustrations).

### Use requested

1. Publication of derived aggregate tables on the EthnoAtlas UZ website:
   counts and shares (percentages of the published total for the relevant
   territory and census) nationally and, for 1939, also by oblast and
   district/city, as tables, charts and, where verified boundary geometry
   exists, maps.
2. The same derived data offered for download as CSV with documentation
   (source, census date, territory, classification, denominator).
3. Transformations the project performs and documents openly:
   - calculation of shares from the published totals;
   - harmonisation of ethnic categories across censuses through an
     explicitly published crosswalk, with each census's original categories
     and labels preserved and shown; categories that cannot be matched
     reliably are marked non-comparable rather than silently merged;
   - derived diversity indicators (for example a fractionalization index,
     effective number of groups, location quotients) computed from the
     published counts;
   - translation of category and territory names into English and Uzbek for
     the website interface, with the original Russian labels retained in
     the data documentation.
   The project does not interpolate missing data, does not estimate counts
   for territories or groups for which none were published, and publishes
   no individual or household data (the tables contain none).
4. Use in the project's non-commercial academic publications (articles,
   presentations) as tables and figures with the same source citation.

### Proposed attribution

Every page, table, figure and CSV documentation file containing these data
will carry, for example:

> Source: ethnic-composition tables for the Uzbek SSR from the 1926–1989
> censuses, published in the Demoscope Weekly historical census archive
> (https://www.demoscope.ru), used with the editors' permission. Derived
> calculations (shares, category harmonisation, indices): EthnoAtlas UZ.
> [For the 1939 district table, additionally: original source — Russian
> State Archive of the Economy (RGAE), fond 1562, opis 336, as cited by
> Demoscope Weekly.]

If the editors prefer different wording, links to the specific archive
pages, or additional credit to the original census sources (archival or
official publications), the project will gladly adopt the proposed form —
please advise the correct citation for each table.

### Questions for the editors

1. Is such use possible, and on what conditions (term, territory, required
   wording, prior approval of page layouts, etc.)?
2. May the derived CSV dataset be offered for download, and if so, may the
   project allow further non-commercial reuse by third parties with
   attribution (for example under CC BY 4.0), or must permission be limited
   to publication on the project website with no right to sublicense?
3. Is a fee charged for such use? The project is personal and
   non-commercial and has no budget for licence fees, so if a fee is
   mandatory please state the amount — in that case publication of the
   tables would unfortunately probably have to be postponed, and the
   project would limit itself to citing individual figures in the ordinary
   scholarly manner.
4. If the right to permit republication of these tables belongs not to the
   editors but to another rights holder (for example the HSE Vishnevsky
   Institute of Demography or an archive), I would be grateful for guidance
   on whom to approach.
5. Are there known issues with the tables themselves (misprints,
   discrepancies between table totals and published present-population
   totals, etc.) that the project should take into account and note?

I fully understand, of course, if permission cannot be given; in that case
the tables will remain unpublished and the project will cite Demoscope
Weekly only in the ordinary scholarly manner for individual published
figures. On request I can send a sample derived table and page layout
showing how the data and source citation would appear.

Thank you in advance for the editors' many years of work preserving and
publishing the historical census tables, without which a project like this
would not be possible.

Kind regards,
Sobir Shukurov
[contact details — add before sending: email, city, and if desired
affiliation with the caveat that the project is independent and
non-institutional]

---

## Notes for Sobir (not part of the email)

- **Not sent.** Sending is an external action and needs your explicit
  go-ahead naming the final text and address.
- Current website skeleton shows only a small set of cited 1926/1939
  national shares (no counts, no bulk tables) and is **not deployed**; the
  draft therefore truthfully says bulk tables are unpublished. If the site
  is deployed before permission arrives, that sentence must be revisited —
  see the pre-deploy gate in `docs/deployment_github_pages.md`.
- The district-level part is additionally gated by the project's own
  disclosure review (tranche 8: leaf units and selected/residual only, no
  subunit publication) regardless of Demoscope's answer.
- If permission is granted, record its exact scope/conditions in
  `DATA_SOURCES.md` before publishing anything; if refused or unanswered,
  raw + derived stay local.
