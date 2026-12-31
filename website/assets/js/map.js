// EthnoAtlas UZ — advanced cartography + summary panel
// (progressive enhancement, zero dependencies). The
// server-rendered default view (2026 census, Uzbeks, population
// share, national summary panel) is complete without JavaScript.
// Indicators are shown only where data support them; urban/sex
// are national-only, historical is table-only and change has no
// comparable pair — those options are disabled with reasons.
// Sequential teal-navy shading encodes value only, never group
// identity; diverging scale only for location quotient near 1;
// counts are proportional circles, never dot density.
(function () {
  "use strict";
  var PALETTE = ["#E6F2F2", "#BFE0DE", "#7FBFBF", "#2E8B8B", "#006D77"];
  var STROKE = ["#9FC6C4", "#6FA8A6", "#3E7F7F", "#1F5F63", "#0B3D42"];

  var LANG = (document.documentElement.lang || "en").toLowerCase().replace("uz-latn", "uz");
  var STR = {
    en: {nsp: " (not separately published in 2026)",
      openProfile: ". Open region profile.",
      where: function (l) { return l + " as a share of each region’s population"; },
      shareM: "share of each territorial unit's population (%)",
      countM: "count of persons in each territorial unit",
      aralWater: "Aral Sea water", aralBed: "Exposed Aral bed",
      scrollTable: "Scrollable table: ", byUnit: " by territorial unit, ",
      rankedBy: ", ranked by ", rankShare: "share of the unit's population",
      rankCount: "count", unit: "Territorial unit", shareH: "Share (%)",
      countH: "Count (persons)", denomH: "Denominator (persons)",
      adaptiveNote: "Adaptive breaks for this group — colours are not comparable across groups or datasets; choose Fixed to compare.", fixedNote: "Fixed breaks — colours are comparable across groups and datasets.", shareRegion: "Share of each region's population", countRegion: "Count in each region", nationalTotal: "National total", of: function (a, b) { return a + " of " + b; }},
    uz: {nsp: " (2026-yilda alohida eʼlon qilinmagan)",
      openProfile: ". Hudud profilini oçiş.",
      where: function (l) { return l + " har bir hudud aholisidagi uluşi"; },
      shareM: "har bir hududiy birlik aholisidagi uluş (%)",
      countM: "har bir hududiy birlikdagi aholi soni",
      aralWater: "Orol dengizi suvi", aralBed: "Oçilgan Orol tubi",
      scrollTable: "Aylantiriladigan jadval: ",
      byUnit: " hududiy birliklar böyiça, ",
      rankedBy: ", tartiblangan: ", rankShare: "birlik aholisidagi uluş",
      rankCount: "son", unit: "Hududiy birlik", shareH: "Uluş (%)",
      countH: "Son (kişi)", denomH: "Maxraj (kişi)",
      adaptiveNote: "Uşbu guruh uçun moslaşuvçan çegaralar — ranglar guruhlar va maʼlumotlar töplamlari orasida taqqoslanmaydi; taqqoslaş uçun Qatʼiy rejimini tanlang.", fixedNote: "Belgilangan çegaralar — ranglar guruhlar va maʼlumotlar töplamlari orasida taqqoslanadi.", shareRegion: "Har bir hudud aholisidagi uluş", countRegion: "Har bir hududdagi son", nationalTotal: "Mamlakat böyiça jami", of: function (a, b) { return b + " dan " + a; }},
    "uz-cyrl": {nsp: " (2026-йилда алоҳида эълон қилинмаган)",
      openProfile: ". Ҳудуд профилини очиш.",
      where: function (l) { return l + " ҳар бир ҳудуд аҳолисидаги улуши"; },
      shareM: "ҳар бир ҳудудий бирлик аҳолисидаги улуш (%)",
      countM: "ҳар бир ҳудудий бирликдаги аҳоли сони",
      aralWater: "Орол денгизи суви", aralBed: "Очилган Орол туби",
      scrollTable: "Айлантириладиган жадвал: ",
      byUnit: " ҳудудий бирликлар бўйича, ",
      rankedBy: ", тартибланган: ", rankShare: "бирлик аҳолисидаги улуш",
      rankCount: "сон", unit: "Ҳудудий бирлик", shareH: "Улуш (%)",
      countH: "Сон (киши)", denomH: "Махраж (киши)",
      adaptiveNote: "Ушбу гуруҳ учун мослашувчан чегаралар — ранглар гуруҳлар ва маълумотлар тўпламлари орасида таққосланмайди; таққослаш учун Қатъий режимини танланг.", fixedNote: "Белгиланган чегаралар — ранглар гуруҳлар ва маълумотлар тўпламлари орасида таққосланади.", shareRegion: "Ҳар бир ҳудуд аҳолисидаги улуш", countRegion: "Ҳар бир ҳудуддаги сон", nationalTotal: "Мамлакат бўйича жами", of: function (a, b) { return b + " дан " + a; }},
    ru: {nsp: " (отдельно не опубликовано в 2026 году)",
      openProfile: ". Открыть профиль региона.",
      where: function (l) { return l + ": доля в населении каждого региона"; },
      shareM: "доля в населении каждой территориальной единицы (%)",
      countM: "численность населения в каждой территориальной единице",
      aralWater: "Вода Аральского моря",
      aralBed: "Обнажившееся дно Арала",
      scrollTable: "Прокручиваемая таблица: ",
      byUnit: " по территориальным единицам, ",
      rankedBy: ", ранжировано по: ",
      rankShare: "доле в населении единицы",
      rankCount: "численности", unit: "Территориальная единица",
      shareH: "Доля (%)", countH: "Численность (человек)",
      denomH: "Знаменатель (человек)",
      adaptiveNote: "Адаптивные границы для этой группы — цвета несопоставимы между группами и наборами данных; для сравнения выберите «Фиксированная».", fixedNote: "Фиксированные границы — цвета сопоставимы между группами и наборами данных.", shareRegion: "Доля в населении каждого региона", countRegion: "Численность в каждом регионе", nationalTotal: "Итого по стране", of: function (a, b) { return a + " из " + b; }},
    kaa: {nsp: " (2026-jılı ayrım járiyalanbaǵan)",
      openProfile: ". Aymaq profilin ashıw.",
      where: function (l) { return l + " hár bir aymaq xalqındaǵı úlesi"; },
      shareM: "hár bir aymaqlıq birlik xalqındaǵı úles (%)",
      countM: "hár bir aymaqlıq birliktegı xalıq sanı",
      aralWater: "Aral teńizi suwı", aralBed: "Ashılǵan Aral túbi",
      scrollTable: "Aylantırılatuǵın keste: ",
      byUnit: " aymaqlıq birlikler boyınsha, ",
      rankedBy: ", tártip: ", rankShare: "birlik xalqındaǵı úles",
      rankCount: "san", unit: "Aymaqlıq birlik", shareH: "Úles (%)",
      countH: "San (adam)", denomH: "Bóliwshi (adam)",
      adaptiveNote: "Bul topar ushın beyimlesiwshi shegaralar — reńler toparlar hám maǵlıwmatlar toplamları arasında salıstırılmaydı; salıstırıw ushın Turaqlı rejimin tańlań.", fixedNote: "Belgilengen shegaralar — reńler toparlar hám maǵlıwmatlar toplamları arasında salıstırıladı.", shareRegion: "Hár bir aymaq xalqındaǵı úles", countRegion: "Hár bir aymaqtaǵı san", nationalTotal: "Mámleket boyınsha jámi", of: function (a, b) { return b + " den " + a; }}
  };
  var T = STR[LANG] || STR.en;
  // Short in-place label only (dataset, denominator, reference
  // date); full source/licence/attribution in About (#sources),
  // linked from every page footer.
  var SOURCES = {
    nsc2026: "Source: NSC Census 2026 (final) · Share of each region's population · National total: " +
      "39,047,321 · 15 January 2026",
    egov2021: "Source: data.egov.uz 2021 administrative estimate " +
      "(not a census) · Share of each region's population · National total: 34,558,891 · " +
      "1 January 2021 (inferred; see notes)"
  };
  var SOURCES_I18N = {
    uz: {
      nsc2026: "Manba: Davlat statistika qömitasi, 2026-yilgi aholi röyxati (yakuniy) · Har bir hudud aholisidagi uluş · Mamlakat böyiça jami: 39 047 321 · 2026-yil 15-yanvar",
      egov2021: "Manba: data.egov.uz, 2021-yilgi maʼmuriy baho (aholi röyxati emas) · Har bir hudud aholisidagi uluş · Mamlakat böyiça jami: 34 558 891 · 2021-yil 1-yanvar (taxmin qilingan; izohlarni qarang)"},
    "uz-cyrl": {
      nsc2026: "Манба: Давлат статистика қўмитаси, 2026-йилги аҳоли рўйхати (якуний) · Ҳар бир ҳудуд аҳолисидаги улуш · Мамлакат бўйича жами: 39 047 321 · 2026-йил 15-январ",
      egov2021: "Манба: data.egov.uz, 2021-йилги маъмурий баҳо (аҳоли рўйхати эмас) · Ҳар бир ҳудуд аҳолисидаги улуш · Мамлакат бўйича жами: 34 558 891 · 2021-йил 1-январ (тахмин қилинган; изоҳларни қаранг)"},
    ru: {
      nsc2026: "Источник: Госкомстат, перепись населения 2026 года (окончательные итоги) · Доля в населении каждого региона · Итого по стране: 39 047 321 · 15 января 2026 года",
      egov2021: "Источник: data.egov.uz, административная оценка 2021 года (не перепись) · Доля в населении каждого региона · Итого по стране: 34 558 891 · 1 января 2021 года (выведено; см. примечания)"},
    kaa: {
      nsc2026: "Derek: Mámleketlik statistika komiteti, 2026-jılǵı xalıq sanawı (juwmaqlawshı) · Hár bir aymaq xalqındaǵı úles · Mámleket boyınsha jámi: 39 047 321 · 2026-jıl 15-yanvar",
      egov2021: "Derek: data.egov.uz, 2021-jılǵı administrativ bahalaw (xalıq sanawı emes) · Hár bir aymaq xalqındaǵı úles · Mámleket boyınsha jámi: 34 558 891 · 2021-jıl 1-yanvar (boljanǵan; eskertpelerdi qarań)"}
  };
  var ABOUT = {en: "About", uz: "Loyiha haqida",
               "uz-cyrl": "Лойиҳа ҳақида", ru: "О проекте",
               kaa: "Joybar haqqında"};
  function fmt(n) { return LANG === "en" ? n.toLocaleString("en-US") : n.toLocaleString("ru-RU"); }
  function share(v) {
    // Displayed percentages: one decimal; nonzero <0.05 reads
    // "<0.1", 0.0 is a true zero (owner instruction 2026-12-28).
    var t = v === 0 ? "0.0" : (v > 0 && v < 0.05 ? "<0.1"
      : v.toFixed(1));
    return LANG === "en" ? t : t.replace(".", ",");
  }
  function slug(name) {
    return name.toLowerCase().replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
  }
  // Indicator/panel/download strings, plain-language names
  // (3.0: no M-codes shown to readers).
  var STR2 = {
    en: {mode: {share: "Population share", count: "Population count",
        largest: "Largest ethnic group",
        second: "Second-largest ethnic group",
        fractionalisation: "Ethnic diversity",
        shannon: "Diversity index — Shannon",
        effective: "Effective number of groups",
        lq: "Relative concentration"},
      note: {share: "Share of each region's own population.",
        count: "Proportional circles at each region's label point; circle area encodes the count. Not a dot-density map: no settlement locations are shown.",
        largest: "Shading is the largest published group's share. “Other ethnic groups (aggregated)” is a residual of unpublished groups, never a single community.",
        second: "Shading is the second-largest published group's share. “Other ethnic groups (aggregated)” is a residual, never a single community.",
        fractionalisation: "Chance that two residents differ in ethnicity. Uses the published groups: 2026 (8 groups) gives minimum values, not comparable with 2021 (22 groups).",
        shannon: "Higher values mean more diversity. Uses the published groups: 2026 (8 groups) gives minimum values, not comparable with 2021 (22 groups).",
        effective: "How many equal-sized groups would give the same diversity. Uses the published groups: 2026 (8 groups) gives minimum values, not comparable with 2021 (22 groups).",
        lq: "Regional share divided by national share: above 1 means the group is more concentrated here than in the country."},
      classNote: {adaptive: "Colour bands are set automatically for this selection, so colours cannot be compared across selections; choose Fixed to compare.",
        fixed: "Fixed breaks — colours are comparable across groups and datasets for this indicator.",
        continuous: "Continuous gradient between the minimum and maximum of this selection — colours are not comparable across selections.",
        quantile: "Quantile breaks (equal numbers of regions per class) for this selection — colours are not comparable across selections.",
        equal: "Equal-interval breaks between the minimum and maximum of this selection — colours are not comparable across selections."},
      aggregated: "Other ethnic groups (aggregated)",
      population: "Population", referenceDate: "Reference date",
      selectedGroup: "Selected group", ofNational: "Share of the whole group living here",
      lqLabel: "Relative concentration", diversity: "Chance two residents differ in ethnicity",
      leading: "Leading published communities",
      urbanSex: "Urban share and sex ratio (national, 2026)",
      urban: "urban", womenPer100: "women per 100 men",
      urbanSexNA: "Not published by region; national 2026 values are on the Analysis page. The 2021 estimate has no urban/sex split.",
      historical: "Historical observations",
      historicalText: "National censuses 1926, 1939, 1959, 1970, 1979, 1989 (Trends page); 1939 districts and cities are a table only, on 1939 territories — no regional historical series is published here.",
      value: "Value", groupH: "Group",
      continuousLegend: "low to high", uzbekistan: "Uzbekistan",
      allRegions: "All regions", fullProfile: "Full profile",
      selectRegion: "Select a region on the map for its summary."},
    uz: {mode: {share: "Aholi uluşi", count: "Aholi soni",
        largest: "Eng katta etnik guruh",
        second: "Ikkinçi eng katta etnik guruh",
        fractionalisation: "Etnik xilma-xillik",
        shannon: "Xilma-xillik indeksi — Şennon",
        effective: "Guruhlarning effektiv soni",
        lq: "Nisbiy jamlanganlik"},
      note: {share: "Har bir hududning öz aholisidagi uluş.",
        count: "Har bir hudud yorliği nuqtasidagi mutanosib doiralar; doira maydoni sonni bildiradi. Bu nuqta-zichlik xaritasi emas: yaşaş joylari körsatilmaydi.",
        largest: "Soyalanış — eng katta eʼlon qilingan guruh uluşi. “Boşqa etnik guruhlar (jami)” eʼlon qilinmagan guruhlar qoldiği, heç qaçan bitta jamoa emas.",
        second: "Soyalanış — ikkinçi eng katta eʼlon qilingan guruh uluşi. “Boşqa etnik guruhlar (jami)” qoldiq, heç qaçan bitta jamoa emas.",
        fractionalisation: "Ikki kişi turli millatdan böliş ehtimoli. Eʼlon qilingan guruhlar asosida: 2026 (8 guruh) eng kam qiymatni beradi, 2021 (22 guruh) bilan taqqoslanmaydi.",
        shannon: "Qiymat qança yuqori bölsa, xilma-xillik şunça katta. Eʼlon qilingan guruhlar asosida: 2026 (8 guruh) eng kam qiymatni beradi, 2021 (22 guruh) bilan taqqoslanmaydi.",
        effective: "Şunday xilma-xillikni neçta teng guruh bergan bölardi. Eʼlon qilingan guruhlar asosida: 2026 (8 guruh) eng kam qiymatni beradi, 2021 (22 guruh) bilan taqqoslanmaydi.",
        lq: "Hududdagi uluş mamlakatdagi uluşga bölinadi: 1 dan yuqori bölsa, guruh bu yerda köproq jamlangan."},
      classNote: {adaptive: "Rang oraliqlari uşbu tanlov uçun avtomatik belgilanadi, şu bois ranglar tanlovlar orasida taqqoslanmaydi; taqqoslaş uçun Qatʼiy rejimini tanlang.",
        fixed: "Belgilangan çegaralar — ranglar uşbu körsatkiç böyiça guruhlar va maʼlumotlar töplamlari orasida taqqoslanadi.",
        continuous: "Uşbu tanlovning minimum va maksimumi orasidagi uzluksiz gradient — ranglar tanlovlar orasida taqqoslanmaydi.",
        quantile: "Uşbu tanlov uçun kvantil çegaralar (har sinfda teng hududlar) — ranglar tanlovlar orasida taqqoslanmaydi.",
        equal: "Uşbu tanlovning minimum va maksimumi orasidagi teng interval çegaralari — ranglar tanlovlar orasida taqqoslanmaydi."},
      aggregated: "Boşqa etnik guruhlar (jami)",
      population: "Aholi", referenceDate: "Hisob sanasi",
      selectedGroup: "Tanlangan guruh", ofNational: "Butun guruhning şu yerda yaşaydigan uluşi",
      lqLabel: "Nisbiy jamlanganlik", diversity: "Ikki kişi turli millatdan böliş ehtimoli",
      leading: "Yetakçi eʼlon qilingan jamoalar",
      urbanSex: "Şahar uluşi va jins nisbati (milliy, 2026)",
      urban: "şahar", womenPer100: "100 erkakka ayollar",
      urbanSexNA: "Hududlar böyiça eʼlon qilinmagan; milliy 2026 qiymatlari Tahlil sahifasida. 2021 bahosida şahar/jins bölinmasi yöq.",
      historical: "Tarixiy kuzatuvlar",
      historicalText: "Milliy aholi röyxatlari 1926, 1939, 1959, 1970, 1979, 1989 (Tendensiyalar sahifasi); 1939 tuman va şaharlari faqat jadval, 1939 hududlarida — hududiy tarixiy qator bu yerda eʼlon qilinmaydi.",
      value: "Qiymat", groupH: "Guruh",
      continuousLegend: "pastdan yuqoriga", uzbekistan: "Özbekiston",
      allRegions: "Barça hududlar", fullProfile: "Töliq profil",
      selectRegion: "Hudud xulosasini köriş uçun xaritada uni tanlang."},
    "uz-cyrl": {mode: {share: "Аҳоли улуши", count: "Аҳоли сони",
        largest: "Энг катта этник гуруҳ",
        second: "Иккинчи энг катта этник гуруҳ",
        fractionalisation: "Этник хилма-хиллик",
        shannon: "Хилма-хиллик индекси — Шеннон",
        effective: "Гуруҳларнинг эффектив сони",
        lq: "Нисбий жамланганлик"},
      note: {share: "Ҳар бир ҳудуднинг ўз аҳолисидаги улуш.",
        count: "Ҳар бир ҳудуд ёрлиғи нуқтасидаги мутаносиб доиралар; доира майдони сонни билдиради. Бу нуқта-зичлик харитаси эмас: яшаш жойлари кўрсатилмайди.",
        largest: "Сояланıш — энг катта эълон қилинган гуруҳ улуши. “Бошқа этник гуруҳлар (жами)” эълон қилинмаган гуруҳлар қолдиғи, ҳеч қачан битта жамоа эмас.",
        second: "Сояланıш — иккинчи энг катта эълон қилинган гуруҳ улуши. “Бошқа этник гуруҳлар (жами)” қолдиқ, ҳеч қачан битта жамоа эмас.",
        fractionalisation: "Икки киши турли миллатдан бўлиш эҳтимоли. Эълон қилинган гуруҳлар асосида: 2026 (8 гуруҳ) энг кам қийматни беради, 2021 (22 гуруҳ) билан таққосланмайди.",
        shannon: "Қиймат қанча юқори бўлса, хилма-хиллик шунча катта. Эълон қилинган гуруҳлар асосида: 2026 (8 гуруҳ) энг кам қийматни беради, 2021 (22 гуруҳ) билан таққосланмайди.",
        effective: "Шундай хилма-хилликни нечта тенг гуруҳ берган бўларди. Эълон қилинган гуруҳлар асосида: 2026 (8 гуруҳ) энг кам қийматни беради, 2021 (22 гуруҳ) билан таққосланмайди.",
        lq: "Ҳудуддаги улуш мамлакатдаги улушга бўлинади: 1 дан юқори бўлса, гуруҳ бу ерда кўпроқ жамланган."},
      classNote: {adaptive: "Ранг оралиқлари ушбу танлов учун автоматик белгиланади, шу боис ранглар танловлар орасида таққосланмайди; таққослаш учун Қатъий режимини танланг.",
        fixed: "Белгиланган чегаралар — ранглар ушбу кўрсаткич бўйича гуруҳлар ва маълумотлар тўпламлари орасида таққосланади.",
        continuous: "Ушбу танловнинг минимум ва максимуми орасидаги узлуксиз градиэнт — ранглар танловлар орасида таққосланмайди.",
        quantile: "Ушбу танлов учун квантил чегаралар (ҳар синфда тенг ҳудудлар) — ранглар танловлар орасида таққосланмайди.",
        equal: "Ушбу танловнинг минимум ва максимуми орасидаги тенг интервал чегаралари — ранглар танловлар орасида таққосланмайди."},
      aggregated: "Бошқа этник гуруҳлар (жами)",
      population: "Аҳоли", referenceDate: "Ҳисоб санаси",
      selectedGroup: "Танланган гуруҳ", ofNational: "Бутун гуруҳнинг шу ерда яшайдиган улуши",
      lqLabel: "Нисбий жамланганлик", diversity: "Икки киши турли миллатдан бўлиш эҳтимоли",
      leading: "Етакчи эълон қилинган жамоалар",
      urbanSex: "Шаҳар улуши ва жинс нисбати (миллий, 2026)",
      urban: "шаҳар", womenPer100: "100 эркакка аёллар",
      urbanSexNA: "Ҳудудлар бўйича эълон қилинмаган; миллий 2026 қийматлари Таҳлил саҳифасида. 2021 баҳосида шаҳар/жинс бўлинмаси йўқ.",
      historical: "Тарихий кузатувлар",
      historicalText: "Миллий аҳоли рўйхатлари 1926, 1939, 1959, 1970, 1979, 1989 (Тенденциялар саҳифаси); 1939 туман ва шаҳарлари фақат жадвал, 1939 ҳудудларида — ҳудудий тарихий қатор бу ерда эълон қилинмайди.",
      value: "Қиймат", groupH: "Гуруҳ",
      continuousLegend: "пастдан юқорига", uzbekistan: "Ўзбекистон",
      allRegions: "Барча ҳудудлар", fullProfile: "Тўлиқ профил",
      selectRegion: "Ҳудуд хулосасини кўриш учун харитада уни танланг."},
    ru: {mode: {share: "Доля населения", count: "Численность населения",
        largest: "Крупнейшая этническая группа",
        second: "Вторая по величине этническая группа",
        fractionalisation: "Этническое разнообразие",
        shannon: "Индекс разнообразия — Шеннон",
        effective: "Эффективное число групп",
        lq: "Относительная концентрация"},
      note: {share: "Доля в собственном населении каждого региона.",
        count: "Пропорциональные круги в точке подписи каждого региона; площадь круга кодирует численность. Это не карта точечной плотности: места поселений не показаны.",
        largest: "Заливка — доля крупнейшей опубликованной группы. «Другие этнические группы (агрегировано)» — остаток неопубликованных групп, никогда не одна община.",
        second: "Заливка — доля второй по величине опубликованной группы. «Другие этнические группы (агрегировано)» — остаток, никогда не одна община.",
        fractionalisation: "Вероятность, что два жителя разной национальности. По опубликованным группам: 2026 (8 групп) даёт минимальные значения, несопоставимые с 2021 (22 группы).",
        shannon: "Чем выше значение, тем больше разнообразие. По опубликованным группам: 2026 (8 групп) даёт минимальные значения, несопоставимые с 2021 (22 группы).",
        effective: "Сколько равных по размеру групп дали бы такое же разнообразие. По опубликованным группам: 2026 (8 групп) даёт минимальные значения, несопоставимые с 2021 (22 группы).",
        lq: "Доля в регионе, делённая на долю по стране: выше 1 — группа сосредоточена здесь сильнее."},
      classNote: {adaptive: "Цветовые интервалы задаются автоматически для этой выборки, поэтому цвета нельзя сравнивать между выборками; для сравнения выберите «Фиксированная».",
        fixed: "Фиксированные границы — цвета сопоставимы между группами и наборами данных для этого показателя.",
        continuous: "Непрерывный градиент между минимумом и максимумом этой выборки — цвета несопоставимы между выборками.",
        quantile: "Квантильные границы (равное число регионов в классе) для этой выборки — цвета несопоставимы между выборками.",
        equal: "Равноинтервальные границы между минимумом и максимумом этой выборки — цвета несопоставимы между выборками."},
      aggregated: "Другие этнические группы (агрегировано)",
      population: "Население", referenceDate: "Дата учёта",
      selectedGroup: "Выбранная группа", ofNational: "Доля всей группы, живущая здесь",
      lqLabel: "Относительная концентрация", diversity: "Вероятность, что два жителя разной национальности",
      leading: "Ведущие опубликованные общины",
      urbanSex: "Доля городского населения и соотношение полов (по стране, 2026)",
      urban: "городское", womenPer100: "женщин на 100 мужчин",
      urbanSexNA: "По регионам не опубликовано; национальные значения 2026 года — на странице «Анализ». В оценке 2021 года нет деления по городу/полу.",
      historical: "Исторические наблюдения",
      historicalText: "Национальные переписи 1926, 1939, 1959, 1970, 1979, 1989 (страница «Тенденции»); районы и города 1939 года — только таблица, на территориях 1939 года — региональный исторический ряд здесь не опубликован.",
      value: "Значение", groupH: "Группа",
      continuousLegend: "от низкого к высокому", uzbekistan: "Узбекистан",
      allRegions: "Все регионы", fullProfile: "Полный профиль",
      selectRegion: "Выберите регион на карте, чтобы увидеть его сводку."},
    kaa: {mode: {share: "Xalıq úlesi", count: "Xalıq sanı",
        largest: "Eń úlken etnikalıq topar",
        second: "Ekinshi eń úlken etnikalıq topar",
        fractionalisation: "Etnikalıq hár túrlilik",
        shannon: "Hár túrlilik indeksi — Shennon",
        effective: "Toparlardıń effektiv sanı",
        lq: "Salıstırmalı jıynalǵanlıq"},
      note: {share: "Hár bir aymaqtıń óz xalqındaǵı úles.",
        count: "Hár bir aymaq belgisi noqatındaǵı proporcional sheńberler; sheńber maydanı sandı bildiredi. Bul noqat-tıǵızlıq kartası emes: jasaw orınları kórsetilmeydi.",
        largest: "Reńlew — eń úlken járiyalanǵan topar úlesi. “Basqa etnikalıq toparlar (jámi)” járiyalanbaǵan toparlar qaldıǵı, hesh qashan bir jámáát emes.",
        second: "Reńlew — ekinshi eń úlken járiyalanǵan topar úlesi. “Basqa etnikalıq toparlar (jámi)” qaldıq, hesh qashan bir jámáát emes.",
        fractionalisation: "Eki adamnıń hár túrli millet bolıw itimalı. Járiyalanǵan toparlar tiykarında: 2026 (8 topar) eń kem mánisti beredi, 2021 (22 topar) menen salıstırılmaydı.",
        shannon: "Mánis qansha joqarı bolsa, hár túrlilik sonsha úlken. Járiyalanǵan toparlar tiykarında: 2026 (8 topar) eń kem mánisti beredi, 2021 (22 topar) menen salıstırılmaydı.",
        effective: "Usınday hár túrlilikti neshe teń topar bergen bolar edi. Járiyalanǵan toparlar tiykarında: 2026 (8 topar) eń kem mánisti beredi, 2021 (22 topar) menen salıstırılmaydı.",
        lq: "Aymaqtaǵı úles mámlekettegi úleske bólinedi: 1 den joqarı bolsa, topar bul jerde kóbirek jıynalǵan."},
      classNote: {adaptive: "Reń aralıqları usı tańlaw ushın avtomat belgilenedi, sonlıqtan reńler tańlawlar arasında salıstırılmaydı; salıstırıw ushın Turaqlı rejimin tańlań.",
        fixed: "Belgilengen shegaralar — reńler bul kórsetkish boyınsha toparlar hám maǵlıwmatlar toplamları arasında salıstırıladı.",
        continuous: "Bul tańlawdıń minimumı hám maksimumı arasındaǵı úzliksiz gradient — reńler tańlawlar arasında salıstırılmaydı.",
        quantile: "Bul tańlaw ushın kvantil shegaralar (hár klassta teń aymaqlar) — reńler tańlawlar arasında salıstırılmaydı.",
        equal: "Bul tańlawdıń minimumı hám maksimumı arasındaǵı teń interval shegaraları — reńler tańlawlar arasında salıstırılmaydı."},
      aggregated: "Basqa etnikalıq toparlar (jámi)",
      population: "Xalıq", referenceDate: "Esap sánesi",
      selectedGroup: "Tańlanǵan topar", ofNational: "Pútkil toparınıń usı jerde jasaytuǵın úlesi",
      lqLabel: "Salıstırmalı jıynalǵanlıq", diversity: "Eki adamnıń hár túrli millet bolıw itimalı",
      leading: "Jetekshi járiyalanǵan jámáátler",
      urbanSex: "Qala úlesi hám jınıs qatnası (milliy, 2026)",
      urban: "qala", womenPer100: "100 erkekke hayallar",
      urbanSexNA: "Aymaqlar boyınsha járiyalanbaǵan; milliy 2026 mánisleri Analiz betinde. 2021 bahalawında qala/jınıs bólinmesi joq.",
      historical: "Tariyxıy baqlawlar",
      historicalText: "Milliy xalıq sanawları 1926, 1939, 1959, 1970, 1979, 1989 (Tendenciyalar beti); 1939 rayonları hám qalaları tek keste, 1939 aymaqlarında — aymaqlıq tariyxıy qatar bul jerde járiyalanbaydı.",
      value: "Mánis", groupH: "Topar",
      continuousLegend: "tómennen joqarıǵa", uzbekistan: "Ózbekstan",
      allRegions: "Barlıq aymaqlar", fullProfile: "Tolıq profil",
      selectRegion: "Aymaq juwmaǵın kóriw ushın kartadan aymaqtı tańlań."}
  };
  var T2 = STR2[LANG] || STR2.en;
  var DIVERGING = ["#C98A3D", "#E8DCC0", "#E6F2F2", "#2E8B8B", "#102A43"];
  var FIXED_BREAKS = {share: [0.5, 2, 10, 50], count: [1000, 10000, 100000, 1000000],
    largest: [0.5, 2, 10, 50], second: [0.5, 2, 10, 50],
    fractionalisation: [0.1, 0.2, 0.3, 0.45], shannon: [0.25, 0.5, 0.75, 1],
    effective: [1.25, 1.5, 2, 2.5], lq: [0.5, 0.8, 1.25, 2]};
  var GROUP_MODES = {share: 1, count: 1, lq: 1};
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }
  function dec(v, d) { var t = v.toFixed(d); return LANG === "en" ? t : t.replace(".", ","); }
  function groupLabel(data, gid) {
    return gid === "eth_other" ? T2.aggregated : data.labels[gid];
  }
  function diversityOf(ds, region) {
    var shares = Object.keys(ds.groups).map(function (gid) {
      return ds.groups[gid][region][0] / ds.groups[gid][region][2];
    });
    var f = 1 - shares.reduce(function (a, x) { return a + x * x; }, 0);
    var h = -shares.reduce(function (a, x) {
      return x > 0 ? a + x * Math.log(x) : a; }, 0);
    return {f: f, h: h, eff: Math.exp(h), k: shares.length};
  }
  function rankedGroups(ds, region) {
    return Object.keys(ds.groups).map(function (gid) {
      return {gid: gid, count: ds.groups[gid][region][0],
              share: ds.groups[gid][region][1]};
    }).sort(function (a, b) { return b.count - a.count; });
  }
  function jenksBreaks(values, logScale) {
    var vals = values.map(function (v) {
      return logScale ? Math.log(Math.max(v, 1e-9)) : v;
    }).sort(function (a, b) { return a - b; });
    var n = vals.length;
    var uniq = vals.filter(function (v, i) {
      return i === 0 || v !== vals[i - 1]; }).length;
    var k = Math.min(5, uniq);
    if (k < 2) return [values[0], values[0], values[0], values[0]];
    function cost(i, j) {
      var m = 0, c = 0, t;
      for (t = i; t <= j; t++) m += vals[t];
      m /= (j - i + 1);
      for (t = i; t <= j; t++) c += (vals[t] - m) * (vals[t] - m);
      return c;
    }
    var dp = [], cut = [], a, j, kk, i;
    for (a = 0; a <= k; a++) {
      dp.push(new Array(n).fill(Infinity));
      cut.push(new Array(n).fill(0));
    }
    for (j = 0; j < n; j++) dp[1][j] = cost(0, j);
    for (kk = 2; kk <= k; kk++)
      for (j = kk - 1; j < n; j++)
        for (i = kk - 2; i < j; i++) {
          var v = dp[kk - 1][i] + cost(i + 1, j);
          if (v < dp[kk][j]) { dp[kk][j] = v; cut[kk][j] = i; }
        }
    var breaks = [], jj = n - 1;
    for (kk = k; kk > 1; kk--) {
      var ii = cut[kk][jj];
      breaks.push((vals[ii] + vals[ii + 1]) / 2);
      jj = ii;
    }
    breaks.sort(function (x, y) { return x - y; });
    while (breaks.length < 4) breaks.push(breaks[breaks.length - 1]);
    if (logScale) breaks = breaks.map(function (b) { return Math.exp(b); });
    return breaks;
  }
  function hexRgb(h) {
    return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16),
            parseInt(h.slice(5, 7), 16)];
  }
  function interpColour(stops, t) {
    t = Math.max(0, Math.min(1, t)) * (stops.length - 1);
    var i = Math.min(stops.length - 2, Math.floor(t)), f = t - i;
    var a = hexRgb(stops[i]), b = hexRgb(stops[i + 1]);
    return "rgb(" + a.map(function (v, j) {
      return Math.round(v + (b[j] - v) * f); }).join(",") + ")";
  }

  document.querySelectorAll(".map-block").forEach(function (block) {
    var uid = block.id.replace(/-block$/, "");
    var dataEl = document.getElementById(uid + "-data");
    if (!dataEl) return;
    var data = JSON.parse(dataEl.textContent);
    function el(suffix) { return document.getElementById(uid + "-" + suffix); }
    var dsSel = el("dataset"), grpSel = el("group"),
        measSel = el("measure"), classSel = el("classification"),
        classNote = el("class-note"), modeNote = el("mode-note"),
        caption = el("caption"), legend = el("legend"),
        tableBox = el("table"), sourceBox = el("source"),
        tooltip = el("tooltip"), panel = el("panel"),
        panelTitle = el("panel-title"), panelBody = el("panel-body"),
        panelProfile = el("panel-profile"),
        panelCompare = el("panel-compare"),
        panelClose = el("panel-close"),
        searchInput = el("region-search"),
        svg = el("svg"), figure = el("figure");
    var prefix = block.getAttribute("data-prefix") ||
      (location.pathname.indexOf("/atlas/") !== -1 ? "../" : "");
    var isMini = block.classList.contains("mini-map");
    var current = {}, currentValues = {}, selectedRegion = null;
    var view = null, homeView = null;
    if (svg && svg.getAttribute("viewBox")) {
      var vb = svg.getAttribute("viewBox").split(/\s+/).map(Number);
      homeView = {x: vb[0], y: vb[1], w: vb[2], h: vb[3]};
      view = {x: vb[0], y: vb[1], w: vb[2], h: vb[3]};
    }
    function regionLabel(r) {
      return data.region_labels ? data.region_labels[r] : r;
    }
    function regionSlug(r) {
      return data.region_slugs ? data.region_slugs[r] : slug(r);
    }
    function syncGroupOptions() {
      if (!grpSel) return;
      var available = data.datasets[dsSel.value].groups;
      Array.prototype.forEach.call(grpSel.options, function (opt) {
        var ok = Object.prototype.hasOwnProperty.call(available, opt.value);
        opt.disabled = !ok;
        // unpublished groups leave the menu; a selected one stays visible
        opt.hidden = !ok && !opt.selected;
        opt.textContent = data.labels[opt.value] + (ok ? "" : T.nsp);
      });
    }
    function sourceHtml(dsKey, mode) {
      var base = (SOURCES_I18N[LANG] || SOURCES)[dsKey];
      if (mode === "count") base = base.replace(T.shareRegion, T.countRegion);
      return "<p class=\"source\">" + base +
        " · <a href=\"" + prefix + "about/#sources\">" +
        (ABOUT[LANG] || ABOUT.en) + "</a></p>";
    }
    function compute(dsKey, gid, mode) {
      var ds = data.datasets[dsKey], values = {}, extra = {};
      data.regions.forEach(function (r) {
        var cell = ds.groups[gid] && ds.groups[gid][r];
        if (mode === "share") values[r] = cell[1];
        else if (mode === "count") values[r] = cell[0];
        else if (mode === "lq") {
          var natShare = 100 * ds.national[gid] / ds.denominator;
          values[r] = cell[1] / natShare;
        } else if (mode === "largest" || mode === "second") {
          var ranked = rankedGroups(ds, r);
          var pick = ranked[mode === "largest" ? 0 : 1];
          values[r] = pick.share; extra[r] = pick;
        } else {
          var d = diversityOf(ds, r);
          values[r] = mode === "fractionalisation" ? d.f
            : mode === "shannon" ? d.h : d.eff;
          extra[r] = d;
        }
      });
      return {ds: ds, values: values, extra: extra};
    }
    function fmtValue(mode, v) {
      if (mode === "share" || mode === "largest" || mode === "second")
        return share(v) + "%";
      if (mode === "count") return fmt(Math.round(v));
      if (mode === "lq" || mode === "effective") return dec(v, 2);
      return dec(v, 3);
    }
    // Breaks are number boundaries, never censored observations like "<0.1%".
    // Increase precision until adjacent thresholds are distinguishable.
    function legendEdges(mode, values) {
      var pct = mode === "share" || mode === "largest" || mode === "second";
      var digits = pct ? 1 : (mode === "lq" || mode === "effective" ? 2 : 3);
      while (digits < 9 && values.some(function (x, i) {
        return (x > 0 && Number(x.toFixed(digits)) === 0) ||
          (i && x !== values[i-1] && x.toFixed(digits) === values[i-1].toFixed(digits));
      })) digits++;
      return values.map(function (x) { return dec(x, digits) + (pct ? "%" : ""); });
    }
    function radius(v, max) { return max > 0 ? 30 * Math.sqrt(v / max) : 0; }
    function breaksFor(mode, classMode, values) {
      var vals = data.regions.map(function (r) { return values[r]; });
      var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals);
      if (classMode === "fixed") return FIXED_BREAKS[mode].slice();
      if (classMode === "equal")
        return [1, 2, 3, 4].map(function (i) {
          return lo + (hi - lo) * i / 5; });
      if (classMode === "quantile") {
        var sorted = vals.slice().sort(function (a, b) { return a - b; });
        return [1, 2, 3, 4].map(function (i) {
          var pos = i * (sorted.length - 1) / 5;
          var loI = Math.floor(pos), f = pos - loI;
          return sorted[loI] + f *
            ((sorted[loI + 1] || sorted[loI]) - sorted[loI]);
        });
      }
      return jenksBreaks(vals, mode === "count" || mode === "lq");
    }
    function render() {
      var dsKey = dsSel ? dsSel.value : data.default_dataset;
      var gid = grpSel ? grpSel.value : data.fixed_group;
      var mode = measSel.value;
      if (!T2.mode[mode]) mode = "share";
      // CSS lifts labels above the proportional circles in
      // count mode; select titles carry the full option text
      // when the single-row controls truncate it at phone width.
      if (block.setAttribute) block.setAttribute("data-mode", mode);
      [dsSel, grpSel, measSel, classSel].forEach(function (sel) {
        if (!sel || !sel.options || !sel.setAttribute) return;
        var opt = sel.options[sel.selectedIndex];
        if (opt && opt.textContent)
          sel.setAttribute("title", opt.textContent);
      });
      var classMode = classSel ? classSel.value : "adaptive";
      if (grpSel) grpSel.disabled = !GROUP_MODES[mode];
      var missing = GROUP_MODES[mode] && !data.datasets[dsKey].groups[gid];
      var notice = el("unavailable");
      if (notice) {
        notice.hidden = !missing;
        el("output").hidden = !!missing;
        el("advanced").hidden = !!missing;
        if (missing) {
          el("unavailable-label").textContent = data.labels[gid] + T.nsp;
          return;
        }
      }
      var got = compute(dsKey, gid, mode), ds = got.ds,
          values = got.values, extra = got.extra;
      currentValues = values;
      var vals = data.regions.map(function (r) { return values[r]; });
      var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals);
      var breaks = breaksFor(mode, classMode, values);
      var palette = mode === "lq" ? DIVERGING : PALETTE;
      var strokes = mode === "lq"
        ? ["#8A5A24", "#A68B4B", "#6FA8A6", "#1F5F63", "#0B3D42"] : STROKE;
      function cls(v) {
        return breaks.filter(function (b) { return v >= b; }).length;
      }
      function fillFor(v) {
        if (mode === "count") return "#EEF3F7";
        if (classMode === "continuous") {
          var t;
          if (mode === "lq") {
            t = (Math.log(Math.max(v, 1e-9)) - Math.log(Math.max(lo, 1e-9))) /
                Math.max(1e-9, Math.log(hi) - Math.log(Math.max(lo, 1e-9)));
          } else t = hi > lo ? (v - lo) / (hi - lo) : 0.5;
          return interpColour(palette, t);
        }
        return palette[cls(v)];
      }
      var label = groupLabel(data, gid);
      function shortGroup(g) {
        return data.labels[g].replace(/ \(.*\)$/, "");
      }
      data.regions.forEach(function (region) {
        var cell = ds.groups[gid] && ds.groups[gid][region];
        var denom = cell ? cell[2]
          : ds.groups[Object.keys(ds.groups)[0]][region][2];
        var text;
        if (mode === "largest" || mode === "second") {
          text = regionLabel(region) + ": " +
            groupLabel(data, extra[region].gid) + " " +
            share(extra[region].share) + "% (" +
            T.of(fmt(extra[region].count), fmt(denom)) + ") — " +
            ds.kind_label + T.openProfile;
        } else if (GROUP_MODES[mode]) {
          text = regionLabel(region) + ": " + label + " " +
            share(cell[1]) + "% (" + T.of(fmt(cell[0]), fmt(denom)) +
            ")" + (mode === "lq"
              ? " · " + T2.lqLabel + " " + dec(values[region], 2) : "") +
            " — " + ds.kind_label + T.openProfile;
        } else {
          text = regionLabel(region) + ": " + T2.mode[mode] + " " +
            fmtValue(mode, values[region]) + " (" + T.of(
              fmt(denom), fmt(ds.denominator)) + ") — " +
            ds.kind_label + T.openProfile;
        }
        current[region] = text;
        block.querySelectorAll(
          '.map-region[data-region="' + region + '"]'
        ).forEach(function (link) {
          link.setAttribute("aria-label", text);
          var t = link.querySelector("title");
          if (t) t.textContent = text;
          var shape = link.querySelector("path, .dot");
          if (shape) {
            shape.setAttribute("fill", fillFor(values[region]));
            shape.setAttribute("stroke", fillFor(values[region]));
          }
          if (link.classList && link.classList.toggle)
            link.classList.toggle("is-selected",
                                  region === selectedRegion);
        });
        block.querySelectorAll(
          '.map-value[data-region="' + region + '"]'
        ).forEach(function (t) {
          // group name only, so labels stay readable; the share
          // is the shading and is listed in the table below
          t.textContent = (mode === "largest" || mode === "second")
            ? shortGroup(extra[region].gid)
            : fmtValue(mode, values[region]);
        });
        block.querySelectorAll(
          '.prop-circle[data-region="' + region + '"]'
        ).forEach(function (c) {
          if (mode === "count") {
            c.removeAttribute("hidden");
            // inset circles are drawn smaller so they do not
            // swamp the enlarged eastern labels
            var scale = (c.classList && c.classList.contains &&
                         c.classList.contains("inset-circle"))
              ? 0.55 : 1;
            c.setAttribute("r",
              (scale * radius(values[region], hi)).toFixed(4));
          } else { c.setAttribute("hidden", ""); c.setAttribute("r", "0"); }
        });
        block.querySelectorAll(
          '[data-callout="' + region + '"]'
        ).forEach(function (n) {
          n.textContent = (mode === "largest" || mode === "second")
            ? groupLabel(data, extra[region].gid) + " " +
              fmtValue(mode, values[region])
            : fmtValue(mode, values[region]);
        });
      });
      caption.textContent = (isMini
        ? T.where(label) + " — "
        : (GROUP_MODES[mode] ? label + ", " : "") + T2.mode[mode] + ", ") +
        ds.kind_label;
      var status = el("status");
      if (status) status.textContent = caption.textContent;
      if (classNote) classNote.textContent = mode === "count"
        ? T2.note.count
        : (T2.classNote[classMode] || T.adaptiveNote);
      if (modeNote) modeNote.textContent =
        (isMini || mode === "count") ? "" : T2.note[mode];
      // legend with exact intervals and class counts
      var items = "";
      if (mode === "count") {
        [hi, hi / 4, hi / 16].forEach(function (v) {
          var r = radius(v, hi);
          items += "<li><span class=\"swatch circle-swatch\" style=\"width:" +
            (2 * r / 3).toFixed(0) + "px;height:" + (2 * r / 3).toFixed(0) +
            "px\"></span>" + fmt(Math.round(v)) + "</li>";
        });
      } else if (classMode === "continuous") {
        var ends = legendEdges(mode, [lo, hi]);
        items += "<li class=\"legend-gradient\"><span>" +
          ends[0] + "</span><span class=\"gradient-bar\" " +
          "style=\"background:linear-gradient(90deg," +
          palette.join(",") + ")\" aria-label=\"" +
          T2.continuousLegend + "\"></span><span>" +
          ends[1] + "</span></li>";
      } else {
        var edges, labels;
        if (classMode === "fixed" && mode === "share") {
          labels = ["<0.5%", "0.5–<2.0%", "2.0–<10.0%",
                    "10.0–<50.0%", "≥50.0%"];
        } else if (classMode === "fixed" && mode === "count") {
          labels = ["<1,000", "1,000–<10,000", "10,000–<100,000",
            "100,000–<1,000,000", "≥1,000,000"];
        } else {
          edges = [lo].concat(breaks, [hi]);
          var bounds = legendEdges(mode, edges);
          labels = [0, 1, 2, 3, 4].map(function (i) {
            return bounds[i] + "–" +
              (i === 4 ? "≤" : "<") + bounds[i + 1];
          });
          if (classMode === "fixed")
            labels = ["<" + fmtValue(mode, breaks[0])].concat(
              [0, 1, 2].map(function (i) {
                return fmtValue(mode, breaks[i]) + "–<" +
                  fmtValue(mode, breaks[i + 1]); }),
              ["≥" + fmtValue(mode, breaks[3])]);
        }
        if (LANG !== "en") labels = labels.map(function (t) {
          return t
            .replace(/(\d)\.(\d)/g, "$1,$2"); });
        var counts = [0, 0, 0, 0, 0];
        vals.forEach(function (v) { counts[cls(v)] += 1; });
        for (var i = 0; i < 5; i++) {
          if (edges && edges[i] === edges[i+1] && !counts[i]) continue;
          items += "<li><span class=\"swatch\" style=\"background:" +
            palette[i] + "\"></span>" + esc(labels[i]) +
            " (n=" + counts[i] + ")</li>";
        }
      }
      items += "<li class=\"legend-aral\"><span class=\"swatch " +
        "aral-water-swatch\"></span>" + T.aralWater + "</li>" +
        "<li class=\"legend-aral\"><span class=\"swatch " +
        "aral-bed-swatch\"></span>" + T.aralBed + "</li>";
      legend.innerHTML = items;
      applyToggles();
      var ranked = data.regions.slice().sort(function (a, b) {
        return values[b] - values[a]; });
      if (isMini) {
        tableBox.innerHTML = "<ol class=\"top-list\">" +
          ranked.slice(0, 5).map(function (region) {
            var cell = ds.groups[gid][region];
            return "<li><a href=\"" + prefix + "regions/" +
              regionSlug(region) + "/\">" + esc(regionLabel(region)) +
              "</a> — " + (mode === "share"
                ? share(cell[1]) + "% (" + fmt(cell[0]) + ")"
                : fmt(cell[0]) + " (" + share(cell[1]) + "%)") +
              "</li>";
          }).join("") + "</ol>";
        sourceBox.innerHTML = sourceHtml(dsKey, mode);
        return;
      }
      var showGroup = mode === "largest" || mode === "second";
      // phone reading of the map: ranked bars in place of tiny
      // on-map values
      var rankBox = el("rank");
      if (rankBox) rankBox.innerHTML = ranked.map(function (region) {
        var width = hi > 0 ? Math.max(1, 100 * values[region] / hi) : 0;
        return "<li><a href=\"" + prefix + "regions/" + regionSlug(region) +
          "/\"><span class=\"rank-name\">" + esc(regionLabel(region)) +
          "</span><span class=\"rank-value\">" +
          (showGroup ? esc(shortGroup(extra[region].gid)) + " " : "") +
          fmtValue(mode, values[region]) +
          "</span><span class=\"rank-bar\" style=\"width:" +
          width.toFixed(1) + "%\"></span></a></li>";
      }).join("");
      var rows = ranked.map(function (region) {
        var cell = ds.groups[gid] && ds.groups[gid][region];
        var denom = cell ? cell[2]
          : ds.groups[Object.keys(ds.groups)[0]][region][2];
        return "<tr data-region=\"" + esc(region) +
          "\" data-value=\"" + values[region] + "\"><th scope=\"row\">" +
          "<a href=\"" + prefix + "regions/" + regionSlug(region) +
          "/\">" + esc(regionLabel(region)) + "</a></th>" +
          (showGroup ? "<td>" +
            esc(groupLabel(data, extra[region].gid)) + "</td>" : "") +
          "<td class=\"num\">" + fmtValue(mode, values[region]) + "</td>" +
          "<td class=\"num\">" + fmt(denom) + "</td></tr>";
      }).join("");
      tableBox.innerHTML =
        "<div class=\"table-scroll\" tabindex=\"0\" role=\"region\" " +
        "aria-label=\"" + T.scrollTable + esc(caption.textContent) +
        "\"><table><caption>" + esc(caption.textContent) + T.rankedBy +
        T2.mode[mode] + "</caption><thead><tr><th scope=\"col\">" +
        T.unit + "</th>" +
        (showGroup ? "<th scope=\"col\">" + T2.groupH + "</th>" : "") +
        "<th scope=\"col\" class=\"num\">" + T2.value + "</th>" +
        "<th scope=\"col\" class=\"num\">" + T.denomH + "</th>" +
        "</tr></thead><tbody>" + rows + "</tbody></table></div>";
      sourceBox.innerHTML = sourceHtml(dsKey, mode);
      if (panel && !isMini) {
        if (selectedRegion) fillPanel(selectedRegion);
        else fillNational();
      }
    }
    function stateParams() {
      var params = new URLSearchParams();
      if (dsSel) params.set("dataset", dsSel.value);
      if (grpSel) params.set("group", grpSel.value);
      params.set("mode", measSel.value);
      if (classSel) params.set("classification", classSel.value);
      if (selectedRegion) params.set("region", regionSlug(selectedRegion));
      ["legend", "labels", "values"].forEach(function (k) {
        var t = el("toggle-" + k);
        if (t) params.set(k, t.checked ? "1" : "0");
      });
      return params;
    }
    function writeUrl() {
      try {
        if (el("atlas-link")) el("atlas-link").setAttribute("href", "atlas/?" + stateParams().toString());
        history.replaceState(null, "",
          location.pathname + "?" + stateParams().toString() +
          location.hash);
      } catch (e) { /* file:// or stub: sharing is optional */ }
    }
    function measures(f, h, eff, k) {
      return "<details class=\"measures\"><summary aria-label=\"F, H, k\">ⓘ</summary>" +
        "F " + dec(f, 3) + " · H " + dec(h, 3) + " · " + dec(eff, 2) +
        " (k=" + k + ")</details>";
    }
    function fillNational() {
      // Default panel (3.0): national summary, always visible.
      if (!panel) return;
      var dsKey = dsSel ? dsSel.value : data.default_dataset;
      var gid = grpSel ? grpSel.value : data.fixed_group;
      var ds = data.datasets[dsKey];
      var shares = Object.keys(ds.national).map(function (g) {
        return ds.national[g] / ds.denominator; });
      var f = 1 - shares.reduce(function (a, x) {
        return a + x * x; }, 0);
      var h = -shares.reduce(function (a, x) {
        return x > 0 ? a + x * Math.log(x) : a; }, 0);
      var leading = Object.keys(ds.national).map(function (g) {
        return {gid: g, count: ds.national[g],
                share: 100 * ds.national[g] / ds.denominator};
      }).sort(function (a, b) { return b.count - a.count; })
        .slice(0, 3);
      panel.hidden = false;
      if (panel.removeAttribute) panel.removeAttribute("data-region");
      panelTitle.textContent = T2.uzbekistan;
      var html = "<dl class=\"panel-facts\">" +
        "<div><dt>" + T2.population + "</dt><dd>" +
        fmt(ds.denominator) + "</dd></div>" +
        "<div><dt>" + T2.referenceDate + "</dt><dd>" +
        esc(ds.reference_date) + "</dd></div>";
      if (ds.national[gid] !== undefined) {
        html += "<div><dt>" + T2.selectedGroup + ": " +
          esc(groupLabel(data, gid)) + "</dt><dd>" +
          fmt(ds.national[gid]) + " (" +
          share(100 * ds.national[gid] / ds.denominator) +
          "%)</dd></div>";
      }
      html += "<div><dt>" + T2.diversity + "</dt><dd>" + share(100 * f) +
        "%" + measures(f, h, Math.exp(h), shares.length) +
        "</dd></div></dl>" +
        "<h4>" + T2.leading + "</h4><ol class=\"top-list\">" +
        leading.map(function (g) {
          return "<li>" + esc(groupLabel(data, g.gid)) + " — " +
            share(g.share) + "% (" + fmt(g.count) + ")</li>";
        }).join("") + "</ol>" +
        "<p class=\"panel-hint\">" + T2.selectRegion + "</p>";
      panelBody.innerHTML = html;
      if (panelClose) panelClose.hidden = true;
      if (panelProfile) {
        panelProfile.setAttribute("href", prefix + "regions/");
        panelProfile.textContent = T2.allRegions;
      }
      if (panelCompare) {
        panelCompare.setAttribute("href", prefix + "compare/?dataset=" + dsKey);
      }
    }
    function fillPanel(region) {
      if (!panel) return;
      var dsKey = dsSel ? dsSel.value : data.default_dataset;
      var gid = grpSel ? grpSel.value : data.fixed_group;
      var ds = data.datasets[dsKey];
      var cell = ds.groups[gid] && ds.groups[gid][region];
      var denom = cell ? cell[2]
        : ds.groups[Object.keys(ds.groups)[0]][region][2];
      var d = diversityOf(ds, region);
      var leading = rankedGroups(ds, region).slice(0, 3);
      panelTitle.textContent = regionLabel(region);
      var html = "<dl class=\"panel-facts\">" +
        "<div><dt>" + T2.population + "</dt><dd>" + fmt(denom) +
        "</dd></div>" +
        "<div><dt>" + T2.referenceDate + "</dt><dd>" +
        esc(ds.reference_date) + "</dd></div>";
      if (cell) {
        var natTotal = ds.national[gid];
        var lq = (cell[1]) / (100 * natTotal / ds.denominator);
        html += "<div><dt>" + T2.selectedGroup + ": " +
          esc(groupLabel(data, gid)) + "</dt><dd>" + fmt(cell[0]) +
          " (" + share(cell[1]) + "%)</dd></div>" +
          "<div><dt>" + T2.ofNational + "</dt><dd>" +
          share(100 * cell[0] / natTotal) + "%</dd></div>" +
          "<div><dt>" + T2.lqLabel + "</dt><dd>" + dec(lq, 2) +
          "</dd></div>";
      } else {
        html += "<div><dt>" + T2.selectedGroup + ": " +
          esc(data.labels[gid]) + "</dt><dd><span class=\"missing\">" +
          T.nsp.replace(/^ \(|\)$/g, "") + "</span></dd></div>";
      }
      html += "<div><dt>" + T2.diversity + "</dt><dd>" + share(100 * d.f) +
        "%" + measures(d.f, d.h, d.eff, d.k) + "</dd></div></dl>" +
        "<h4>" + T2.leading + "</h4><ol class=\"top-list\">" +
        leading.map(function (g) {
          return "<li>" + esc(groupLabel(data, g.gid)) + " — " +
            share(g.share) + "% (" + fmt(g.count) + ")</li>";
        }).join("") + "</ol>";
      var su = data.datasets.nsc2026.sex_urban &&
        data.datasets.nsc2026.sex_urban[gid];
      if (dsKey === "nsc2026" && su) {
        html += "<h4>" + T2.urbanSex + "</h4><p>" +
          esc(groupLabel(data, gid)) + ": " +
          share(100 * su[2] / su[3]) + "% " + T2.urban + " · " +
          dec(100 * su[1] / su[0], 1) + " " + T2.womenPer100 + "</p>";
      } else {
        html += "<h4>" + T2.urbanSex + "</h4><p>" + T2.urbanSexNA +
          "</p>";
      }
      html += "<h4>" + T2.historical + "</h4><p>" +
        T2.historicalText + " <a href=\"" + prefix +
        "districts-1939/\">1939</a> · <a href=\"" + prefix +
        "trends/\">1926–1989</a></p>";
      panelBody.innerHTML = html;
      panel.setAttribute("data-region", region);
      if (panelClose) panelClose.hidden = false;
      if (panelProfile) panelProfile.textContent = T2.fullProfile;
      var back = prefix + (location.pathname.indexOf("/atlas/") !== -1
        ? "atlas/" : "") + "?" + stateParams().toString() +
        "#" + uid + "-block";
      if (panelProfile) panelProfile.setAttribute("href",
        prefix + "regions/" + regionSlug(region) + "/?return=" +
        encodeURIComponent(back));
      if (panelCompare) panelCompare.setAttribute("href",
        prefix + "compare/?dataset=" + dsKey + "&regions=" +
        regionSlug(region));
    }
    function openPanel(region) {
      if (!panel) return;
      selectedRegion = region;
      panel.hidden = false;
      if (block.classList && block.classList.toggle)
        block.classList.toggle("panel-open", true);
      fillPanel(region);
      renderSelection();
      writeUrl();
    }
    function closePanel() {
      // Closing a region returns to the national summary; the
      // panel itself stays visible (3.0 layout).
      selectedRegion = null;
      if (block.classList && block.classList.toggle)
        block.classList.toggle("panel-open", false);
      fillNational();
      renderSelection();
      writeUrl();
    }
    function renderSelection() {
      block.querySelectorAll(".map-region").forEach(function (link) {
        if (link.classList && link.classList.toggle)
          link.classList.toggle("is-selected",
            link.getAttribute("data-region") === selectedRegion);
      });
    }
    function showTooltip(link, x, y) {
      var region = link.getAttribute("data-region");
      if (!current[region] || !tooltip) return;
      tooltip.textContent = current[region].replace(T.openProfile, "");
      tooltip.hidden = false;
      var wrap = block.querySelector(".map-wrap");
      if (!wrap || !wrap.getBoundingClientRect) return;
      var rect = wrap.getBoundingClientRect();
      tooltip.style.left = Math.min(x - rect.left + 14,
                                    rect.width - 250) + "px";
      tooltip.style.top = (y - rect.top + 14) + "px";
    }
    var dragMoved = false;
    block.querySelectorAll(".map-region").forEach(function (link) {
      link.addEventListener("pointermove", function (e) {
        showTooltip(link, e.clientX, e.clientY);
      });
      link.addEventListener("pointerleave", function () {
        if (tooltip) tooltip.hidden = true;
      });
      link.addEventListener("focus", function () {
        var r = link.getBoundingClientRect();
        showTooltip(link, r.left + r.width / 2, r.top);
      });
      link.addEventListener("blur", function () {
        if (tooltip) tooltip.hidden = true;
      });
      if (panel) link.addEventListener("click", function (e) {
        if (dragMoved) { dragMoved = false; return; }
        e.preventDefault();
        openPanel(link.getAttribute("data-region"));
      });
    });
    // Keyboard navigation (3.0): Tab reaches each region (they
    // are links); arrow keys move focus to the nearest region in
    // that direction (label-point centres), Space opens the
    // summary like Enter/click, Esc returns to the national
    // summary. Zoom buttons stay ordinary buttons.
    var regionLinks = {};
    block.querySelectorAll(".map-region").forEach(function (link) {
      var r = link.getAttribute("data-region");
      if (!regionLinks[r]) regionLinks[r] = link;
    });
    Object.keys(regionLinks).forEach(function (region) {
      var link = regionLinks[region];
      link.addEventListener("keydown", function (e) {
        var dirs = {ArrowLeft: [-1, 0], ArrowRight: [1, 0],
                    ArrowUp: [0, -1], ArrowDown: [0, 1]};
        if (dirs[e.key] && data.centers) {
          e.preventDefault();
          var c = data.centers[region], best = null, bestScore = 1e18;
          data.regions.forEach(function (other) {
            if (other === region) return;
            var o = data.centers[other];
            var dx = o[0] - c[0], dy = o[1] - c[1];
            var dist = Math.hypot(dx, dy) || 1;
            var dot = (dx * dirs[e.key][0] + dy * dirs[e.key][1]) / dist;
            if (dot < 0.35) return;
            var score = dist / dot;
            if (score < bestScore) { bestScore = score; best = other; }
          });
          if (best && regionLinks[best].focus) regionLinks[best].focus();
        } else if ((e.key === " " || e.key === "Spacebar") && panel) {
          e.preventDefault();
          openPanel(region);
        } else if (e.key === "Escape" && panel && selectedRegion) {
          e.preventDefault();
          closePanel();
        }
      });
    });
    if (block.addEventListener) block.addEventListener("keydown",
      function (e) {
        if (e.key === "Escape" && panel && selectedRegion &&
            !(e.target && e.target.classList &&
              e.target.classList.contains &&
              e.target.classList.contains("map-region"))) {
          closePanel();
        }
      });
    if (panelClose) panelClose.addEventListener("click", closePanel);
    // zoom / pan / fullscreen (viewBox manipulation, zero deps)
    function applyView() {
      if (svg && view) svg.setAttribute("viewBox",
        [view.x, view.y, view.w, view.h].map(function (v) {
          return v.toFixed(1); }).join(" "));
    }
    function zoomBy(factor, cx, cy) {
      if (!view) return;
      var nw = Math.max(homeView.w / 6,
                        Math.min(homeView.w, view.w * factor));
      var scale = nw / view.w;
      var px = cx === undefined ? view.x + view.w / 2 : cx;
      var py = cy === undefined ? view.y + view.h / 2 : cy;
      view.x = px - (px - view.x) * scale;
      view.y = py - (py - view.y) * scale;
      view.w = nw; view.h = view.h * scale;
      view.x = Math.max(homeView.x - view.w * 0.2,
        Math.min(homeView.x + homeView.w - view.w * 0.8, view.x));
      view.y = Math.max(homeView.y - view.h * 0.2,
        Math.min(homeView.y + homeView.h - view.h * 0.8, view.y));
      applyView();
    }
    function on(id, fn) {
      var n = el(id);
      if (n) n.addEventListener("click", fn);
    }
    on("inset-toggle", function () {
      var toggle = el("inset-toggle");
      toggle.setAttribute("aria-expanded", toggle.getAttribute("aria-expanded") !== "true" ? "true" : "false");
    });
    on("zoom-in", function () { zoomBy(0.7); });
    on("zoom-out", function () { zoomBy(1.4); });
    on("zoom-reset", function () {
      view = {x: homeView.x, y: homeView.y, w: homeView.w, h: homeView.h};
      applyView();
    });
    on("fullscreen", function () {
      var target = figure || block;
      if (target.requestFullscreen) target.requestFullscreen();
    });
    if (svg && svg.addEventListener) {
      var pointers = {}, lastPinch = 0, panStart = null;
      function svgPoint(e) {
        var rect = svg.getBoundingClientRect();
        return {x: view.x + (e.clientX - rect.left) / rect.width * view.w,
                y: view.y + (e.clientY - rect.top) / rect.height * view.h,
                px: e.clientX, py: e.clientY};
      }
      svg.addEventListener("wheel", function (e) {
        if (!e.ctrlKey && !e.metaKey) return; // keep page scroll
        e.preventDefault();
        var pt = svgPoint(e);
        zoomBy(e.deltaY < 0 ? 0.85 : 1.18, pt.x, pt.y);
      }, {passive: false});
      svg.addEventListener("pointerdown", function (e) {
        pointers[e.pointerId] = svgPoint(e);
        panStart = svgPoint(e);
        dragMoved = false;
      });
      svg.addEventListener("pointermove", function (e) {
        if (!pointers[e.pointerId]) return;
        var pt = svgPoint(e);
        pointers[e.pointerId] = pt;
        var ids = Object.keys(pointers);
        if (ids.length === 2) {
          var a = pointers[ids[0]], b = pointers[ids[1]];
          var dist = Math.hypot(a.px - b.px, a.py - b.py);
          if (lastPinch) zoomBy(lastPinch / dist,
                                (a.x + b.x) / 2, (a.y + b.y) / 2);
          lastPinch = dist;
          dragMoved = true;
        } else if (panStart && view.w < homeView.w) {
          var rect = svg.getBoundingClientRect();
          var dx = (e.clientX - panStart.px) / rect.width * view.w;
          var dy = (e.clientY - panStart.py) / rect.height * view.h;
          if (Math.abs(e.clientX - panStart.px) +
              Math.abs(e.clientY - panStart.py) > 4) dragMoved = true;
          view.x -= dx; view.y -= dy;
          panStart = pt;
          applyView();
        }
      });
      ["pointerup", "pointercancel"].forEach(function (t) {
        svg.addEventListener(t, function (e) {
          delete pointers[e.pointerId];
          lastPinch = 0; panStart = null;
        });
      });
    }
    // toggles
    function applyToggles() {
      var lg = el("toggle-legend"), lb = el("toggle-labels"),
          vl = el("toggle-values");
      if (lg && legend) legend.hidden = !lg.checked;
      if (classNote) classNote.hidden = lg ? !lg.checked : false;
      block.querySelectorAll(".map-label").forEach(function (n) {
        if (lb) { if (lb.checked) n.removeAttribute("hidden");
                  else n.setAttribute("hidden", ""); }
      });
      block.querySelectorAll(".map-value").forEach(function (n) {
        var named = block.getAttribute &&
          /^(largest|second)$/.test(block.getAttribute("data-mode"));
        if (((vl && vl.checked) || named) && (!lb || lb.checked))
          n.removeAttribute("hidden");
        else n.setAttribute("hidden", "");
      });
      var callout = el("callout");
      if (callout && lb) callout.hidden = !lb.checked;
      if (el("inset-toggle")) el("inset-toggle").hidden = lb && !lb.checked;
    }
    ["legend", "labels", "values"].forEach(function (k) {
      var t = el("toggle-" + k);
      if (t) t.addEventListener("change", function () {
        applyToggles(); writeUrl();
      });
    });
    // region search (datalist of localized region labels)
    if (searchInput) {
      var list = el("regions");
      if (list) list.innerHTML = data.regions.map(function (r) {
        return "<option value=\"" + esc(regionLabel(r)) + "\"></option>";
      }).join("");
      searchInput.addEventListener("change", function () {
        var q = searchInput.value.trim().toLowerCase();
        var hit = data.regions.filter(function (r) {
          return regionLabel(r).toLowerCase() === q ||
                 r.toLowerCase() === q ||
                 regionLabel(r).toLowerCase().indexOf(q) !== -1;
        })[0];
        if (q && hit) openPanel(hit);
      });
    }
    // downloads: CSV of current view, SVG/PNG export client-side
    function download(name, blob) {
      if (typeof URL === "undefined" || !URL.createObjectURL) return;
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = name;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    }
    function currentCsv() {
      var dsKey = dsSel.value, gid = grpSel.value, mode = measSel.value;
      var ds = data.datasets[dsKey];
      var lines = ["# EthnoAtlas UZ — map view export",
        "# Dataset: " + ds.kind_label + " · " + ds.reference_date,
        "# Indicator: " + T2.mode[mode] +
          (GROUP_MODES[mode] ? " · " + data.labels[gid] : ""),
        "# Classification: " + classSel.value,
        "# Boundaries: candidate research boundaries, not official",
        "# Full source and licence: About (#sources) on the site",
        "region,value,denominator"];
      data.regions.forEach(function (r) {
        var cell = ds.groups[gid] && ds.groups[gid][r];
        var denom = cell ? cell[2]
          : ds.groups[Object.keys(ds.groups)[0]][r][2];
        lines.push("\"" + r + "\"," + currentValues[r] + "," + denom);
      });
      return lines.join("\n") + "\n";
    }
    on("download-csv", function () {
      download("ethnoatlas-map-" + measSel.value + ".csv",
        new Blob([currentCsv()], {type: "text/csv"}));
    });
    function svgString() {
      var clone = svg.cloneNode(true);
      clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
      clone.setAttribute("viewBox",
        "0 0 " + homeView.w + " " + homeView.h);
      clone.setAttribute("width", homeView.w);
      clone.setAttribute("height", homeView.h);
      var bg = document.createElementNS(
        "http://www.w3.org/2000/svg", "rect");
      bg.setAttribute("width", homeView.w);
      bg.setAttribute("height", homeView.h);
      bg.setAttribute("fill", "#FFFFFF");
      clone.insertBefore(bg, clone.firstChild);
      return new XMLSerializer().serializeToString(clone);
    }
    on("download-svg", function () {
      download("ethnoatlas-map-" + measSel.value + ".svg",
        new Blob([svgString()], {type: "image/svg+xml"}));
    });
    on("download-png", function () {
      var img = new Image();
      img.onload = function () {
        var canvas = document.createElement("canvas");
        canvas.width = homeView.w * 2;
        canvas.height = homeView.h * 2;
        var ctx = canvas.getContext("2d");
        ctx.fillStyle = "#FFFFFF";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        canvas.toBlob(function (blob) {
          download("ethnoatlas-map-" + measSel.value + ".png", blob);
        });
      };
      img.src = "data:image/svg+xml;charset=utf-8," +
        encodeURIComponent(svgString());
    });
    // restore URL state (mode, legacy measure, region, toggles)
    var initialRegion = null;
    try {
      var q = new URLSearchParams(location.search);
      if (dsSel && data.datasets[q.get("dataset")])
        dsSel.value = q.get("dataset");
      if (grpSel && data.labels[q.get("group")])
        grpSel.value = q.get("group");
      var modeParam = q.get("mode") || q.get("measure");
      if (measSel && T2.mode[modeParam]) measSel.value = modeParam;
      if (classSel && T2.classNote[q.get("classification")])
        classSel.value = q.get("classification");
      ["legend", "labels", "values"].forEach(function (k) {
        var t = el("toggle-" + k);
        if (t && q.get(k) !== null) t.checked = q.get(k) === "1";
      });
      if (q.get("region")) {
        initialRegion = data.regions.filter(function (r) {
          return regionSlug(r) === q.get("region"); })[0] || null;
      }
    } catch (e) { /* no query string available */ }
    on("restore", function () {
      dsSel.value = "egov2021";
      syncGroupOptions();
      render();
      applyToggles();
      writeUrl();
      grpSel.focus();
    });
    [dsSel, grpSel, measSel, classSel].filter(Boolean)
      .forEach(function (sel) {
        sel.addEventListener("change", function () {
          syncGroupOptions();
          render();
          applyToggles();
          writeUrl();
        });
      });
    syncGroupOptions();
    render();
    applyToggles();
    if (initialRegion && panel) openPanel(initialRegion);
    if (el("atlas-link")) el("atlas-link").setAttribute("href", "atlas/?" + stateParams().toString());
  });
})();
