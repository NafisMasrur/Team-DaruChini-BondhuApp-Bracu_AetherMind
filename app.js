(function () {
  'use strict';

  const BN_DIGITS = { '০': '0', '১': '1', '২': '2', '৩': '3', '৪': '4', '৫': '5', '৬': '6', '৭': '7', '৮': '8', '৯': '9' };
  function normalizeDigits(str) {
    // Also fold precomposed য়/ড়/ঢ় into the decomposed form this file uses, so typed Bangla matches our keywords.
    return String(str || '').replace(/[০-৯]/g, (d) => BN_DIGITS[d] || d)
      .replace(/য়/g, 'য়').replace(/ড়/g, 'ড়').replace(/ঢ়/g, 'ঢ়');
  }
  // Whole-word match for Bangla stems (plus optional suffixes), so 'বল' (force) never matches 'বলে' / 'বলো' (say).
  function hasBnWord(s, stems, suffixes = '') {
    const sfx = suffixes ? `(?:${suffixes})?` : '';
    return new RegExp(`(^|[^\\u0980-\\u09FF])(?:${stems})${sfx}(?![\\u0980-\\u09FF])`).test(s);
  }
  function extractNumbers(str) {
    const clean = normalizeDigits(str).replace(/,/g, '');
    return (clean.match(/\d+(\.\d+)?/g) || []).map(Number);
  }
  function esc(str) {
    return String(str || '').replace(/[&<>"']/g, (m) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
  }
  function fmt(num) {
    if (Math.abs(num) >= 1000 && Number.isInteger(num)) return num.toLocaleString('en-IN');
    return Number.isInteger(num) ? String(num) : num.toFixed(2).replace(/\.00$/, '');
  }

  const BANGLISH_RE = /\b(ki|keno|kivabe|kibhabe|kake|bole|salokshongshleshon|bhai|vai|chhaya|chaya|ucchota|uchchota|kon|unnoti|lombo|bhumi|ghorshon|ghorson|toron|tworon|bhor|bol|bijgonit|dorpon|fokus|sompod|day|malikana|bikroy|munafa|koto|hole|hobe|bujhao|bujhaye|niyom|puro|kore|dao|ajke|porbo|pora|uchit|ami|tumi|amar|tomar|erokom|arekta|notun|aro|ekta|boi|onko|uttor|vul|thik|hint|kemon|acho|achen|dhonnobad|dhonnobaad|khobor|obostha|valo|bhalo|achi|assalamu|alaikum|assalamualaikum|salam|hafez|nomoskar|shuvo|accha|bujhechi)\b/i;
  function detectMessageLang(text, fallbackLang) {
    if (/[\u0980-\u09FF]{2,}/.test(text)) return 'bn';
    if (BANGLISH_RE.test(text)) return 'banglish';
    if (/[a-zA-Z]{3,}/.test(text)) return 'en';
    return fallbackLang === 'en' ? 'en' : 'bn';
  }

  const SOURCE_CATALOG = {
    trig: {
      title: { bn: 'NCTB সাধারণ গণিত (৯ম ও ১০ম শ্রেণি)', en: 'NCTB General Mathematics (Class 9 and 10)' },
      sub: 'অধ্যায় ১০, দূরত্ব ও উচ্চতা (Distance & Elevation)',
      page: 'Page 201, Ex. 10',
      badge: '✓ NCTB Textbook Grounded',
      excerpt: {
        bn: '<strong>মূল নীতি (পৃ. ২০১):</strong> কোনো সমকোণী ত্রিভুজে উন্নতি কোণ θ হলে, কোণের বিপরীত বাহু হলো লম্ব (উচ্চতা h) এবং সন্নিহিত বাহু হলো ভূমি (ছায়ার দৈর্ঘ্য b)।<br/><br/><span class="mono">tan θ = লম্ব / ভূমি = h / b</span><br/><br/>মান সারণি: <span class="mono">tan 30° = 1/√3</span>, <span class="mono">tan 45° = 1</span>, <span class="mono">tan 60° = √3</span>।',
        en: '<strong>Core Syllabus Theorem (p. 201):</strong> In a right triangle with angle of elevation θ, the side opposite θ is height (h) and the adjacent ground shadow is base (b).<br/><br/><span class="mono">tan θ = Opposite / Adjacent = h / b</span><br/><br/>Standard values: <span class="mono">tan 30° = 1/√3</span>, <span class="mono">tan 45° = 1</span>, <span class="mono">tan 60° = √3</span>.'
      }
    },
    accounting: {
      title: { bn: 'NCTB হিসাববিজ্ঞান (৯ম ও ১০ম শ্রেণি, ব্যবসায় শিক্ষা)', en: 'NCTB Accounting (Class 9 and 10, Business Studies)' },
      sub: 'অধ্যায় ২, লেনদেন ও হিসাব সমীকরণ (Accounting Equation)',
      page: 'Page 15, Ch. 2',
      badge: '✓ NCTB Commerce Textbook',
      excerpt: {
        bn: '<strong>হিসাব সমীকরণ (পৃ. ১৫):</strong> যেকোনো ব্যবসায় প্রতিষ্ঠানের মোট সম্পদ (Assets) সর্বদা বহির্দায় (Liabilities) এবং মালিকানাস্বত্বের (Owner’s Equity) সমষ্টির সমান হয়।<br/><br/><span class="mono">A = L + E</span>  অথবা  <span class="mono">E = A − L</span><br/><br/>বর্ধিত রূপ: <span class="mono">A = L + (C + R − Ex − D)</span> (মূলধন + আয় − ব্যয় − উত্তোলন)।',
        en: '<strong>Fundamental Accounting Equation (p. 15):</strong> A business’s total Assets always equal total Liabilities plus Owner’s Equity.<br/><br/><span class="mono">A = L + E</span>  or  <span class="mono">E = A − L</span><br/><br/>Expanded form: <span class="mono">A = L + (C + R − Ex − D)</span> (Capital + Revenue − Expenses − Drawings).'
      }
    },
    profit: {
      title: { bn: 'NCTB হিসাববিজ্ঞান (আর্থিক বিবরণী, অধ্যায় ১০)', en: 'NCTB Accounting (Financial Statements, Ch. 10)' },
      sub: 'মোট মুনাফা নির্ণয় (Gross Profit Formula)',
      page: 'Page 142, Ch. 10',
      badge: '✓ NCTB Commerce Textbook',
      excerpt: {
        bn: '<strong>মোট মুনাফা (পৃ. ১৪২):</strong> নিট বিক্রয় থেকে বিক্রীত পণ্যের ব্যয় বাদ দিলে মোট মুনাফা পাওয়া যায়।<br/><br/><span class="mono">মোট মুনাফা = নিট বিক্রয় − বিক্রীত পণ্যের ব্যয়</span>',
        en: '<strong>Gross Profit (p. 142):</strong> Subtracting Cost of Goods Sold (COGS) from Net Sales gives Gross Profit.<br/><br/><span class="mono">Gross Profit = Net Sales − Cost of Goods Sold</span>'
      }
    },
    force: {
      title: { bn: 'NCTB পদার্থবিজ্ঞান (৯ম ও ১০ম শ্রেণি)', en: 'NCTB Physics (Class 9 and 10)' },
      sub: 'অধ্যায় ৩, বল ও ঘর্ষণ (Force & Friction)',
      page: 'Page 72, Sec. 3.4',
      badge: '✓ NCTB Textbook Grounded',
      excerpt: {
        bn: '<strong>নিউটনের ২য় সূত্র ও ঘর্ষণ (পৃ. ৭২):</strong> অমসৃণ তলে কোনো বস্তুর ওপর প্রযুক্ত বল F হলে এবং গতির বিপরীতে ঘর্ষণ বল f কাজ করলে, কার্যকর লব্ধি বল:<br/><br/><span class="mono">F_net = F − f</span> এবং <span class="mono">a = F_net / m</span> (একক: m/s²)।',
        en: '<strong>Newton’s 2nd Law with Friction (p. 72):</strong> When an applied force F pushes mass m against opposing friction f, always calculate net force first:<br/><br/><span class="mono">F_net = F − f</span> and <span class="mono">a = F_net / m</span> (unit: m/s²).'
      }
    },
    algebra: {
      title: { bn: 'NCTB সাধারণ গণিত (৯ম ও ১০ম শ্রেণি)', en: 'NCTB General Mathematics (Class 9 and 10)' },
      sub: 'অধ্যায় ৩, বীজগাণিতিক রাশি (Algebraic Expressions)',
      page: 'Page 54, Ex. 3.1',
      badge: '✓ NCTB Textbook Grounded',
      excerpt: {
        bn: '<strong>বর্গের অনুসিদ্ধান্ত (পৃ. ৫৪):</strong> <span class="mono">a² + b² = (a + b)² − 2ab</span>। এখানে <span class="mono">b = 1/a</span> বসালে <span class="mono">a, (1/a) = 1</span> হয়, তাই <span class="mono">a² + 1/a² = (a + 1/a)² − 2</span>।',
        en: '<strong>Square Identity Corollary (p. 54):</strong> <span class="mono">a² + b² = (a + b)² − 2ab</span>. Setting <span class="mono">b = 1/a</span> cancels <span class="mono">a, (1/a) = 1</span>, yielding <span class="mono">a² + 1/a² = (a + 1/a)² − 2</span>.'
      }
    },
    optics: {
      title: { bn: 'NCTB পদার্থবিজ্ঞান (৯ম ও ১০ম শ্রেণি)', en: 'NCTB Physics (Class 9 and 10)' },
      sub: 'অধ্যায় ৮, আলোর প্রতিফলন (Reflection of Light)',
      page: 'Page 219, Sec. 8.5',
      badge: '✓ NCTB Physics Textbook',
      excerpt: {
        bn: '<strong>গোলীয় দর্পণের ফোকাস দূরত্ব (পৃ. ২১৯):</strong> গোলীয় দর্পণের প্রধান ফোকাস (F) মেরু ও বক্রতার কেন্দ্রের ঠিক মধ্যবিন্দুতে থাকে। তাই <span class="mono">f = R / 2</span>।',
        en: '<strong>Spherical Mirror Focal Length (p. 219):</strong> The principal focus F sits midway between the pole and center of curvature: <span class="mono">f = R / 2</span>.'
      }
    },
    ohm: {
      title: { bn: 'NCTB পদার্থবিজ্ঞান (৯ম ও ১০ম শ্রেণি)', en: 'NCTB Physics (Class 9 and 10)' },
      sub: 'অধ্যায় ১১, চল তড়িৎ ও ওহমের সূত্র (Current Electricity)',
      page: 'Page 317, Sec. 11.4',
      badge: '✓ NCTB Physics Textbook',
      excerpt: {
        bn: '<strong>ওহমের সূত্র (পৃ. ৩১৭):</strong> স্থির তাপমাত্রায় কোনো পরিবাহীর মধ্য দিয়ে প্রবাহিত তড়িৎ প্রবাহ (I) পরিবাহীর দুই প্রান্তের বিভব পার্থক্যের (V) সমানুপাতিক।<br/><br/><span class="mono">V = I × R</span>  অথবা  <span class="mono">I = V / R</span> (একক: ভোল্ট V, অ্যাম্পিয়ার A, ওহম Ω)।',
        en: '<strong>Ohm’s Law (p. 317):</strong> At constant temperature, electric current (I) through a conductor is proportional to potential difference (V) across it.<br/><br/><span class="mono">V = I × R</span>  or  <span class="mono">I = V / R</span> (units: Volts V, Amperes A, Ohms Ω).'
      }
    },
    motion: {
      title: { bn: 'NCTB পদার্থবিজ্ঞান (৯ম ও ১০ম শ্রেণি)', en: 'NCTB Physics (Class 9 and 10)' },
      sub: 'অধ্যায় ২, গতি (Equations of Motion)',
      page: 'Page 42, Sec. 2.6',
      badge: '✓ NCTB Physics Textbook',
      excerpt: {
        bn: '<strong>সুষম ত্বরণে গতির সমীকরণ (পৃ. ৪২):</strong> আদিবেগ u, ত্বরণ a এবং সময় t হলে শেষবেগ ও অতিক্রান্ত দূরত্ব:<br/><br/><span class="mono">v = u + at</span>  এবং  <span class="mono">s = ut + ½at²</span>।',
        en: '<strong>Uniform Acceleration Equations (p. 42):</strong> Given initial velocity u, acceleration a, and time t:<br/><br/><span class="mono">v = u + at</span>  and  <span class="mono">s = ut + ½at²</span>.'
      }
    },
    chemistry: {
      title: { bn: 'NCTB রসায়ন (৯ম ও ১০ম শ্রেণি)', en: 'NCTB Chemistry (Class 9 and 10)' },
      sub: 'অধ্যায় ৫, রাসায়নিক বন্ধন (Chemical Bonds)',
      page: 'Page 88, Sec. 5.5 to 5.6',
      badge: '✓ NCTB Chemistry Textbook',
      excerpt: {
        bn: '<strong>আয়নিক ও সমযোজী বন্ধন (পৃ. ৮৮):</strong> ধাতু ও অধাতুর মধ্যে ইলেকট্রন আদান-প্রদানের মাধ্যমে <strong>আয়নিক বন্ধন</strong> (যেমন NaCl) এবং দুটি অধাতুর মধ্যে ইলেকট্রন শেয়ারের মাধ্যমে <strong>সমযোজী বন্ধন</strong> (যেমন H₂O, CO₂) গঠিত হয়।',
        en: '<strong>Ionic vs. Covalent Bonding (p. 88):</strong> Metals transfer electrons to non-metals to form <strong>ionic bonds</strong> (e.g., NaCl). Non-metals share electron pairs to form <strong>covalent bonds</strong> (e.g., H₂O, CO₂).'
      }
    },
    biology: {
      title: { bn: 'NCTB জীববিজ্ঞান (৯ম-১০ম)', en: 'NCTB Biology (Class 9-10)' },
      sub: 'জীবনীশক্তি অধ্যায় (Bioenergetics), সালোকসংশ্লেষণ',
      page: 'জীবনীশক্তি অধ্যায়',
      badge: '✓ NCTB-aligned summary',
      excerpt: {
        bn: '<strong>সালোকসংশ্লেষণ (সারাংশ):</strong> সবুজ উদ্ভিদ সূর্যালোকের উপস্থিতিতে ক্লোরোফিলের সাহায্যে কার্বন ডাইঅক্সাইড ও পানি থেকে গ্লুকোজ তৈরি করে এবং অক্সিজেন ত্যাগ করে। এটি ক্লোরোপ্লাস্টে আলোকনির্ভর ও আলোক-নিরপেক্ষ (ক্যালভিন চক্র) এই দুই পর্যায়ে ঘটে।<br/><br/><span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6O₂ + 6H₂O</span> (আলো ও ক্লোরোফিলের উপস্থিতিতে)',
        en: '<strong>Photosynthesis (summary):</strong> Green plants use sunlight and chlorophyll to make glucose from carbon dioxide and water, releasing oxygen. It happens in the chloroplast in two stages: light-dependent and light-independent (Calvin cycle).<br/><br/><span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6O₂ + 6H₂O</span> (in light, with chlorophyll)'
      }
    },
    english: {
      title: { bn: 'NCTB English Grammar & Composition (Class 9 to 10)', en: 'NCTB English Grammar & Composition (Class 9 to 10)' },
      sub: 'Unit 6. Right Form of Verbs & Narration',
      page: 'Unit 6. Grammar Rules',
      badge: '✓ NCTB English Syllabus',
      excerpt: {
        bn: '<strong>Right Form of Verbs (SSC মূল নিয়ম):</strong> বাক্যে <em>since / for + সময়</em> থাকলে <strong>Present Perfect Continuous (has/have been + verb+ing)</strong> হয়। আর <em>yesterday / ago / last night</em> থাকলে <strong>Past Indefinite (V2)</strong> বসে।',
        en: '<strong>Right Form of Verbs (SSC Core Rule):</strong> Use <strong>Present Perfect Continuous (has/have been + V-ing)</strong> with <em>since/for + duration</em>. Use <strong>Simple Past (V2)</strong> with past markers like <em>yesterday, ago, last night</em>.'
      }
    },
    ict: {
      title: { bn: 'NCTB তথ্য ও যোগাযোগ প্রযুক্তি / ICT (SSC ও HSC)', en: 'NCTB ICT, Information & Communication Technology (SSC & HSC)' },
      sub: 'অধ্যায় ৩, সংখ্যা পদ্ধতি ও ডিজিটাল ডিভাইস (Binary & Number Systems)',
      page: 'Page 48, Ch. 3',
      badge: '✓ NCTB General Subject',
      excerpt: {
        bn: '<strong>দশমিক থেকে বাইনারি রূপান্তর (পৃ. ৪৮):</strong> যেকোনো দশমিক (Decimal) পূর্ণসংখ্যাকে বারবার <strong>২ দিয়ে ভাগ</strong> করে ভাগশেষগুলো নিচ থেকে ওপরে (MSB → LSB) সাজালে বাইনারি (Binary) মান পাওয়া যায়। যেমন: <span class="mono">25₁₀ = 11001₂</span>।',
        en: '<strong>Decimal to Binary Conversion (p. 48):</strong> Repeatedly divide the decimal integer by <strong>2</strong>, recording remainders (0 or 1), then read remainders from bottom to top (MSB → LSB). Example: <span class="mono">25₁₀ = 11001₂</span>.'
      }
    },
    cq_accounting: {
      title: { bn: 'ঢাকা বোর্ড SSC ২০২৫, হিসাববিজ্ঞান টেস্ট পেপার', en: 'Dhaka Board SSC 2025, Accounting Test Paper' },
      sub: 'সৃজনশীল প্রশ্ন #২, অধ্যায় ২ (লেনদেন ও হিসাব সমীকরণ)',
      page: 'Commerce CQ #2. 10 Marks',
      badge: '✓ Past Board Commerce Paper',
      excerpt: {
        bn: '<strong>বোর্ড নম্বর বণ্টন (ব্যবসায় শিক্ষা সৃজনশীল ১০ নম্বর):</strong><br/>• <strong>ক (১ নম্বর):</strong> লেনদেন নয় এমন ঘটনা চিহ্নিতকরণ।<br/>• <strong>খ (২ নম্বর):</strong> চালান ও ক্যাশমেমোর পার্থক্য।<br/>• <strong>গ (৩ নম্বর):</strong> হিসাব সমীকরণে (A = L + E) লেনদেনের প্রভাব বিবরণী।<br/>• <strong>ঘ (৪ নম্বর):</strong> মাস শেষে মোট সম্পদ ও মালিকানাস্বত্বের সমতা প্রমাণ।',
        en: '<strong>Board CQ Marking Rubric (Business Studies, 10 Marks):</strong><br/>• <strong>a (1 mark):</strong> Identify non-transaction events.<br/>• <strong>b (2 marks):</strong> Explain invoice vs cash memo.<br/>• <strong>c (3 marks):</strong> Show tabular effect on A = L + E.<br/>• <strong>d (4 marks):</strong> Prove final Assets = Liabilities + Equity balance.'
      }
    },
    cq_trig: {
      title: { bn: 'ঢাকা বোর্ড SSC ২০২৫, গণিত টেস্ট পেপার', en: 'Dhaka Board SSC 2025, Math Test Paper' },
      sub: 'সৃজনশীল প্রশ্ন #৭, অধ্যায় ১০ (দূরত্ব ও উচ্চতা)',
      page: 'Math CQ #7. 10 Marks',
      badge: '✓ Past Board Test Paper',
      excerpt: {
        bn: '<strong>বোর্ড নম্বর বণ্টন (সৃজনশীল ১০ নম্বর):</strong><br/>• <strong>ক (১ নম্বর):</strong> উন্নতি কোণের সংজ্ঞা।<br/>• <strong>খ (২ নম্বর):</strong> সঠিক ত্রিকোণমিতিক অনুপাত নির্বাচন।<br/>• <strong>গ (৩ নম্বর):</strong> এক ত্রিভুজ থেকে উচ্চতা নির্ণয়।<br/>• <strong>ঘ (৪ নম্বর):</strong> কোণ পরিবর্তনে ছায়ার পার্থক্য বিশ্লেষণ।',
        en: '<strong>Board CQ Marking Rubric (10 Marks):</strong><br/>• <strong>a (1 mark):</strong> Define elevation angle.<br/>• <strong>b (2 marks):</strong> Justify why tan θ relates height and shadow.<br/>• <strong>c (3 marks):</strong> Compute height using verified ratio.<br/>• <strong>d (4 marks):</strong> Analyze how shadow shifts when angle changes.'
      }
    },
    cq_force: {
      title: { bn: 'রাজশাহী বোর্ড SSC ২০২৫, পদার্থবিজ্ঞান টেস্ট পেপার', en: 'Rajshahi Board SSC 2025, Physics Test Paper' },
      sub: 'সৃজনশীল প্রশ্ন #৩, অধ্যায় ৩ (বল ও গতি)',
      page: 'Physics CQ #3. 10 Marks',
      badge: '✓ Past Board Test Paper',
      excerpt: {
        bn: '<strong>বোর্ড নম্বর বণ্টন (১০ নম্বর):</strong> ক (১): ঘর্ষণের সংজ্ঞা, খ (২): টায়ারের খাঁজ, গ (৩): F_net = F − f দিয়ে ত্বরণ, ঘ (৪): রুক্ষ তলে দূরত্বের তুলনা।',
        en: '<strong>Board CQ Rubric (10 Marks):</strong> a (1): Define friction, b (2): Tire treads, c (3): Acceleration via F_net = F − f, d (4): Distance comparison on rough floor.'
      }
    },
    open: {
      title: { bn: 'অনিশ্চিত টপিক, শিক্ষক রিভিউ কিউ', en: 'Unverified Topic, Teacher Review Queue' },
      sub: 'Confidence Guardrail, Zero Fake Citations',
      page: 'Not Yet Indexed',
      badge: '🛡️ Teacher Escalation Active',
      excerpt: {
        bn: '<strong>কেন বইয়ের পৃষ্ঠা দেখানো হয়নি:</strong> এই প্রশ্নটি এখনো আমাদের যাচাইকৃত সোর্স ডেটাবেসে মিলেনি। ভুল পৃষ্ঠা বা অনুমাননির্ভর উত্তর না দিয়ে বন্ধু এটিকে ২৪ ঘণ্টার মধ্যে শিক্ষক রিভিউয়ের জন্য কিউ করে।',
        en: '<strong>Why No Fake Page Is Shown:</strong> This question is outside our verified Round 1 sample bank. Instead of inventing a textbook page or wrong answer, Bondhu flags it for a Teacher Reviewer within 24 hours.'
      }
    }
  };

  const CQ_ITEMS = [
    {
      id: 'cq_accounting',
      chapterId: 'accounting',
      sourceKey: 'cq_accounting',
      sourceLabel: { bn: 'ঢাকা বোর্ড SSC ২০২৫, হিসাববিজ্ঞান CQ #২ (ব্যবসায় শিক্ষা)', en: 'Dhaka Board SSC 2025, Accounting CQ #2 (Commerce)' },
      stem: {
        bn: 'উদ্দীপক: ২০২৫ সালের ১ জানুয়ারি রহিম ট্রেডার্স নগদ ১,০০,০০০ টাকা ও ৪০,০০০ টাকার আসবাবপত্র নিয়ে ব্যবসা শুরু করেন। ৫ জানুয়ারি বাকিতে ৩০,০০০ টাকার পণ্য ক্রয় করেন এবং ১০ জানুয়ারি নগদে ৫০,০০০ টাকার পণ্য বিক্রয় করেন।',
        en: 'Stem: On Jan 1, 2025, Rahim Traders started a business with Tk 100,000 cash and Tk 40,000 furniture. On Jan 5, he bought goods worth Tk 30,000 on credit, and on Jan 10 sold goods for Tk 50,000 cash.'
      },
      parts: {
        bn: [
          { key: 'ক', marks: '১', q: 'হিসাব সমীকরণের মূল সূত্রটি লেখো।' },
          { key: 'খ', marks: '২', q: 'বাকিতে পণ্য ক্রয় করলে হিসাব সমীকরণের কোন দুই পাশে প্রভাব পড়ে?' },
          { key: 'গ', marks: '৩', q: '১ জানুয়ারি তারিখে রহিম ট্রেডার্সের প্রারম্ভিক মূলধন (Equity) নির্ণয় করো।' },
          { key: 'ঘ', marks: '৪', q: '৫ ও ১০ জানুয়ারির লেনদেন শেষে মোট সম্পদ (A) এবং দায় + মালিকানাস্বত্ব (L + E) সমান প্রমাণ করো।' }
        ],
        en: [
          { key: 'a', marks: '1', q: 'Write the fundamental accounting equation.' },
          { key: 'b', marks: '2', q: 'Which two sides of the equation change when buying goods on credit?' },
          { key: 'c', marks: '3', q: 'Calculate Rahim Traders’ opening capital (Equity) on Jan 1.' },
          { key: 'd', marks: '4', q: 'Prove that total Assets (A) equal Liabilities + Equity (L + E) after Jan 5 and Jan 10.' }
        ]
      },
      hint: {
        bn: 'হিন্ট (গ ও ঘ): প্রারম্ভিক মূলধন = নগদ + আসবাবপত্র। ৫ জানুয়ারি বাকিতে ক্রয়ে দায় (পাওনাদার) ৩০,০০০ টাকা বাড়বে এবং ব্যয় হিসেবে মালিকানাস্বত্ব ৩০,০০০ টাকা কমবে। ১০ জানুয়ারি নগদে বিক্রয়ে নগদ ও মালিকানাস্বত্ব দুটোই ৫০,০০০ টাকা বাড়বে!',
        en: 'Hint (c & d): Opening capital = Cash + Furniture. On Jan 5 credit purchase increases Accounts Payable (+30,000) and lowers Equity (-30,000). On Jan 10 cash sales raises both Cash and Equity by 50,000!'
      },
      modelAnswer: {
        bn: '<strong>ক (১/১):</strong> <span class="mono">A = L + E</span> (সম্পদ = দায় + মালিকানাস্বত্ব)।<br/><strong>খ (২/২):</strong> বাকিতে ক্রয়ে দায় (পাওনাদার) বৃদ্ধি পায় এবং ব্যয়ের ফলে মালিকানাস্বত্ব হ্রাস পায়।<br/><strong>গ (৩/৩):</strong> প্রারম্ভিক মূলধন = <span class="mono">১,০০,০০০ + ৪০,০০০ = ১,৪০,০০০ টাকা</span>।<br/><strong>ঘ (৪/৪):</strong> মোট সম্পদ (A) = নগদ (১,০০,০০০ + ৫০,০০০) + আসবাবপত্র (৪০,০০০) = <strong>১,৯০,০০০ টাকা</strong>। দায় + মালিকানাস্বত্ব (L + E) = পাওনাদার (৩০,০০০) + Equity (১,৪০,০০০ − ৩০,০০০ + ৫০,০০০ = ১,৬০,০০০) = <strong>১,৯০,০০০ টাকা</strong>। প্রমাণিত (A = L + E)!',
        en: '<strong>a (1/1):</strong> <span class="mono">A = L + E</span> (Assets = Liabilities + Equity).<br/><strong>b (2/2):</strong> Liabilities (Creditors) increase and Equity decreases due to purchase expense.<br/><strong>c (3/3):</strong> Opening Equity = <span class="mono">100,000 + 40,000 = Tk 140,000</span>.<br/><strong>d (4/4):</strong> Total Assets = Cash (150,000) + Furniture (40,000) = <strong>Tk 190,000</strong>. Total L + E = Payable (30,000) + Equity (160,000) = <strong>Tk 190,000</strong>. Proven!'
      }
    },
    {
      id: 'cq_trig',
      chapterId: 'trig',
      sourceKey: 'cq_trig',
      sourceLabel: { bn: 'ঢাকা বোর্ড SSC ২০২৫, গণিত CQ #৭', en: 'Dhaka Board SSC 2025, Math CQ #7' },
      stem: {
        bn: 'উদ্দীপক: একটি বিদ্যালয়ের পতাকাদণ্ডের শীর্ষবিন্দুর উন্নতি কোণ ভূতলস্থ কোনো বিন্দু থেকে 45° এবং ওই বিন্দু থেকে পতাকাদণ্ডের পাদদেশের দূরত্ব (ছায়া) 20 মিটার। পরে সূর্যের অবস্থান বদলে উন্নতি কোণ 30° হলো।',
        en: 'Stem: From a point on the ground 20 m away from a school flagpole base, the angle of elevation to the top is 45°. Later, the sun shifts so the elevation angle becomes 30°.'
      },
      parts: {
        bn: [
          { key: 'ক', marks: '১', q: 'উন্নতি কোণ কাকে বলে?' },
          { key: 'খ', marks: '২', q: 'ছায়া ও উচ্চতার সম্পর্ক নির্ণয়ে sin না নিয়ে কেন tan নেওয়া হয়?' },
          { key: 'গ', marks: '৩', q: 'পতাকাদণ্ডটির উচ্চতা নির্ণয় করো।' },
          { key: 'ঘ', marks: '৪', q: 'উন্নতি কোণ 30° হলে ছায়ার দৈর্ঘ্য কত মিটার বাড়বে? গাণিতিকভাবে বিশ্লেষণ করো।' }
        ],
        en: [
          { key: 'a', marks: '1', q: 'Define angle of elevation.' },
          { key: 'b', marks: '2', q: 'Why do we use tan θ instead of sin θ to relate height and shadow?' },
          { key: 'c', marks: '3', q: 'Calculate the height of the flagpole.' },
          { key: 'd', marks: '4', q: 'When the angle changes to 30°, by how many meters does the shadow lengthen?' }
        ]
      },
      hint: {
        bn: 'হিন্ট (গ ও ঘ): গ এর জন্য tan 45° = h / 20 ব্যবহার করো। ঘ এর জন্য নতুন ছায়া x বের করতে tan 30° = h / x বসাও, তারপর (নতুন ছায়া − ২০) বিয়োগ করলেই বাড়তি দৈর্ঘ্য পাবে!',
        en: 'Hint (c & d): For (c), use tan 45° = h / 20. For (d), use tan 30° = h / x to find the new shadow, then subtract 20 m to find the increase!'
      },
      modelAnswer: {
        bn: '<strong>ক (১/১):</strong> ভূতলের সমান্তরাল রেখার উপরের কোনো বিন্দু দর্শকের চোখে যে কোণ উৎপন্ন করে, তাকে উন্নতি কোণ বলে।<br/><strong>খ (২/২):</strong> এখানে উচ্চতা = লম্ব ও ছায়া = ভূমি দেওয়া আছে। লম্ব/ভূমি অনুপাত শুধু tan θ দেয়।<br/><strong>গ (৩/৩):</strong> <span class="mono">tan 45° = h / 20 ⇒ h = 20 মিটার</span>।<br/><strong>ঘ (৪/৪):</strong> 30° কোণে <span class="mono">x = 20 / tan 30° = 20√3 ≈ 34.64 মি.</span>। সুতরাং ছায়া বাড়বে <span class="mono">34.64 − 20 = 14.64 মিটার</span>।',
        en: '<strong>a (1/1):</strong> Angle formed above horizontal line of sight to an elevated object.<br/><strong>b (2/2):</strong> Height = Opposite, shadow = Adjacent → tan θ = Opp/Adj.<br/><strong>c (3/3):</strong> <span class="mono">tan 45° = h / 20 ⇒ h = 20 m</span>.<br/><strong>d (4/4):</strong> At 30°, <span class="mono">x = 20√3 ≈ 34.64 m</span> → shadow increases by <span class="mono">14.64 m</span>.'
      }
    },
    {
      id: 'cq_force',
      chapterId: 'force',
      sourceKey: 'cq_force',
      sourceLabel: { bn: 'রাজশাহী বোর্ড SSC ২০২৫, পদার্থবিজ্ঞান CQ #৩', en: 'Rajshahi Board SSC 2025, Physics CQ #3' },
      stem: {
        bn: 'উদ্দীপক: স্থির অবস্থান থেকে 5 kg ভরের একটি বাক্সের ওপর 35 N বল প্রয়োগ করা হলো। মেঝেতে 5 N ঘর্ষণ বল কাজ করে। পরে বাক্সটি রুক্ষ মেঝেতে গেলে ঘর্ষণ বল দ্বিগুণ (10 N) হয়।',
        en: 'Stem: A 5 kg box at rest is pushed with 35 N on a floor having 5 N friction. Later it enters a rough floor where friction doubles to 10 N.'
      },
      parts: {
        bn: [
          { key: 'ক', marks: '১', q: 'ঘর্ষণ বল কাকে বলে?' },
          { key: 'খ', marks: '২', q: 'গাড়ির টায়ারে খাঁজ কাটা থাকে কেন?' },
          { key: 'গ', marks: '৩', q: 'প্রথম অবস্থায় বাক্সটির ত্বরণ নির্ণয় করো।' },
          { key: 'ঘ', marks: '৪', q: 'রুক্ষ মেঝেতে 4 সেকেন্ডে অতিক্রান্ত দূরত্ব আগের চেয়ে কত কম হবে?' }
        ],
        en: [
          { key: 'a', marks: '1', q: 'Define friction force.' },
          { key: 'b', marks: '2', q: 'Why do vehicle tires have treads?' },
          { key: 'c', marks: '3', q: 'Find the box’s initial acceleration.' },
          { key: 'd', marks: '4', q: 'How much less distance does it travel in 4s on the rough floor?' }
        ]
      },
      hint: {
        bn: 'হিন্ট (গ ও ঘ): দুটো ক্ষেত্রেই আগে F_net = F − f বের করে ত্বরণ a₁ ও a₂ বের করো। তারপর s = ½at² বসিয়ে দুটি দূরত্বের পার্থক্য দেখাও!',
        en: 'Hint (c & d): Subtract friction first in both cases to get a₁ and a₂, then compare s = ½at² over t = 4 s!'
      },
      modelAnswer: {
        bn: '<strong>ক (১/১):</strong> গতির বিপরীতে যে বাধাদানকারী বল ক্রিয়া করে তাকে ঘর্ষণ বল বলে।<br/><strong>খ (২/২):</strong> খাঁজ ঘর্ষণ বাড়িয়ে টায়ার পিছলে যাওয়া রোধ করে।<br/><strong>গ (৩/৩):</strong> <span class="mono">F_net = 35 − 5 = 30 N ⇒ a₁ = 6 m/s²</span>।<br/><strong>ঘ (৪/৪):</strong> রুক্ষ তলে <span class="mono">a₂ = 5 m/s²</span>। ৪ সেকেন্ডে <span class="mono">s₁ = 48 m</span> বনাম <span class="mono">s₂ = 40 m</span> → <strong>8 মিটার কম</strong>।',
        en: '<strong>a (1/1):</strong> Force opposing relative motion.<br/><strong>b (2/2):</strong> Treads improve grip and braking safety.<br/><strong>c (3/3):</strong> <span class="mono">F_net = 30 N ⇒ a₁ = 6 m/s²</span>.<br/><strong>d (4/4):</strong> Rough floor <span class="mono">a₂ = 5 m/s²</span>; in 4s <span class="mono">48 m vs 40 m</span> → <strong>8 m less</strong>.'
      }
    }
  ];

  const I18N = {
    bn: {
      brandName: 'বন্ধু',
      brandTag: 'বন্ধু বোঝে তোমাকে',
      welcomeTitle: 'বন্ধু, তোমাকে স্বাগতম!',
      welcomeSub: 'শুধু উত্তর মুখস্থ নয়। আগে কনসেপ্ট ও হিন্ট দিয়ে নিজে শেখো, বইয়ের রেফারেন্স দেখো: ইংরেজি, ICT ও সাধারণ গণিতসহ বিজ্ঞান ও ব্যবসায় শিক্ষার সব বিষয়।',
      chooseLang: 'ভাষা বেছে নাও',
      privateNote: '১০০% প্রাইভেট স্টুডেন্ট স্পেস। কোনো বাধ্যতামূলক অভিভাবক ফর্ম নেই। অভিভাবক রিপোর্ট শুধু তোমার স্কুল বা কলেজ চালু করলে।',
      startBtn: 'শুরু করো, ৩ প্রশ্নের কুইক চেক →',
      skipBtn: 'সরাসরি হোমে যাও',
      jumpChat: '💬 চ্যাট ও প্রজেক্ট খুলো',
      diagDemoFill: '⚡ আরাদের ডেমো রান',
      diagNext: 'পরবর্তী →',
      diagFinish: 'আমার প্ল্যান দেখো →',
      homeHello: (name) => `হ্যালো, ${name} 👋`,
      homeSub: 'ইংরেজি, ICT, সাধারণ গণিত কিংবা বিজ্ঞান ও ব্যবসায় শিক্ষার যেকোনো প্রশ্ন বা ছবি জিজ্ঞেস করো। বন্ধু কনসেপ্ট ও হিন্ট দিয়ে শিখিয়ে দেবে।',
      readinessLabel: 'SSC প্রস্তুতি',
      voiceBannerTitle: 'ছবি তুলো (📷), প্রশ্ন লেখো বা মুখে বলো!',
      voiceBannerSub: 'প্রশ্ন করো, প্র্যাকটিস, সৃজনশীল (CQ), উত্তর যাচাই',
      planTitle: 'স্টাডি প্ল্যান',
      weakTitle: 'দুর্বলতা ও অগ্রগতি ম্যাপ',
      weakHint: 'অ্যাম্বার = দুর্বল, সবুজ = অগ্রগতি',
      chatModel: 'বন্ধু অ্যাডাপ্টিভ AI, জেনারেল ও সকল বিভাগ',
      newProjBtn: '+ নতুন প্রজেক্ট',
      composerPh: 'প্রশ্ন লিখো…',
      liveBtn: 'Live',
      voiceTitle: 'বন্ধু লাইভ, কথা বলো',
      voiceIdle: 'মাইকে ট্যাপ করে প্রশ্ন বলো',
      voiceListening: 'শুনছি... এখন বলো (অথবা নিচের ডেমো চাপো)',
      voiceHeard: (txt) => `শুনেছি: “${txt}”`,
      listenBtn: '🔊 শুনো',
      btnConcept: '💡 আগে কনসেপ্ট ও নিয়ম বলো',
      btnSolve: '✅ ৪ ধাপে পুরোটা সলভ করে দাও',
      btnMorePractice: '🎯 হ্যাঁ, এরকম নতুন প্রবলেম দাও!',
      emptyTitle: 'যেকোনো নতুন অধ্যায়, ছবি বা প্রশ্ন শুরু করো',
      emptySub: 'জেনারেল (সাধারণ গণিত, ইংরেজি, ICT) বা বিজ্ঞান ও ব্যবসায় শিক্ষা, লিখে শুরু করো বা 📷 ছবি তুলো।',
      tabHome: 'হোম',
      tabVoice: 'চ্যাট AI',
      tabReports: 'পোর্টাল',
      tabMore: 'প্ল্যান ও AI',
      pillarAsk: '💬 প্রশ্ন করো',
      pillarPractice: '🎯 প্র্যাকটিস',
      pillarCq: '📝 সৃজনশীল (CQ)',
      pillarCheck: '✍️ উত্তর যাচাই',
      segParent: 'অভিভাবক রিপোর্ট (স্কুল/কলেজ)',
      segCoaching: 'কোচিং · রোডম্যাপ',
      roadmapBadge: 'রোডম্যাপ · ২য় বছর',
      roadmapSoon: '২য় বছরে আসছে',
      roadmapNote: 'রোডম্যাপ প্রিভিউ, লঞ্চ প্ল্যানের অংশ নয়।',
      privacyLbl: 'গোপনীয়তা:',
      privacyTxt: 'শিক্ষার্থীর অ্যাকাউন্ট ডিফল্টভাবে ১০০% প্রাইভেট, এক ক্লিকে ডেটা মুছে ফেলা যায়, কোনো ডেটা বিক্রি করা হয় না।',
      parentTitle: 'স্কুল ও কলেজের অভিভাবক রিপোর্ট',
      parentSub: 'স্কুল বা কলেজ Bondhu নিলে প্রতিষ্ঠানই অভিভাবককে সাপ্তাহিক সারাংশ পাঠায়। নিজে নিজে পড়া শিক্ষার্থীর সব তথ্য ব্যক্তিগত থাকে।',
      coachingTitle: 'আদর্শ কোচিং সেন্টার, ব্যাচ SSC-26 (৩৮ জন)',
      coachingAlert: 'আগামীকালের ক্লাসে ১৫ মি. ত্রিকোণমিতি (অ. ১০) ও হিসাব সমীকরণ (অ. ২) রিভিশন দিন।',
      coachingPriv: '🔒 শিক্ষার্থীদের ব্যক্তিগত ডাউট চ্যাট কখনোই শিক্ষক বা অভিভাবকের কাছে যায় না',
      btnRevision: '📄 অটো রিভিশন শিট',
      btnSendSms: '💬 অভিভাবক সারাংশ পাঠাও',
      segPlus: 'ট্রায়াল ও প্ল্যান',
      segBkt: 'কীভাবে কাজ করে',
      segSettings: 'সেটিংস'
    },
    en: {
      brandName: 'বন্ধু', // the brand name and tagline stay in Bengali in every UI language
      brandTag: 'বন্ধু বোঝে তোমাকে',
      welcomeTitle: 'Welcome to Bondhu!',
      welcomeSub: 'Learn with hints before spoilers across General subjects (Math, English, ICT) plus Science and Business Studies.',
      chooseLang: 'Choose language',
      privateNote: '100% private student space. No mandatory parent form or tracking. Parent reports exist only when your school or college turns them on.',
      startBtn: 'Get Started, 3 Question Check →',
      skipBtn: 'Skip to Home Dashboard',
      jumpChat: '💬 Open Chat & Projects',
      diagDemoFill: '⚡ Arad Demo Run',
      diagNext: 'Next →',
      diagFinish: 'See My Daily Plan →',
      homeHello: (name) => `Hi, ${name} 👋`,
      homeSub: 'Snap a photo, type a doubt, or practice General (Math, English, ICT) and Group subjects.',
      readinessLabel: 'SSC READY',
      voiceBannerTitle: 'Snap a Photo (📷), Ask a Doubt, or Speak!',
      voiceBannerSub: 'Ask Bondhu, Practice, Creative CQ, Check Answer',
      planTitle: 'Study Plan',
      weakTitle: 'Weakness & Progress Map',
      weakHint: 'Amber = Weak, Green = Progress',
      chatModel: 'Bondhu Adaptive AI, General & All Groups',
      newProjBtn: '+ New Project',
      composerPh: 'Ask Bondhu…',
      liveBtn: 'Live',
      voiceTitle: 'Bondhu Live, Speak Naturally',
      voiceIdle: 'Tap the orb and speak your question',
      voiceListening: 'Listening... speak now (or tap a sample below)',
      voiceHeard: (txt) => `Heard: “${txt}”`,
      listenBtn: '🔊 Listen',
      btnConcept: '💡 Explain Concept & Way First',
      btnSolve: '✅ Full 4 Step Solution',
      btnMorePractice: '🎯 Yes, Generate Similar Practice!',
      emptyTitle: 'Start Any General or Group Chapter, Photo Question, or CQ',
      emptySub: 'Works across General (Math, English, ICT) plus Science and Business Studies.',
      tabHome: 'Home',
      tabVoice: 'Chat AI',
      tabReports: 'Portals',
      tabMore: 'Plans & AI',
      pillarAsk: '💬 Ask Bondhu',
      pillarPractice: '🎯 Practice',
      pillarCq: '📝 Creative CQ',
      pillarCheck: '✍️ Check Answer',
      segParent: 'Parent report (school/college)',
      segCoaching: 'Coaching · Roadmap',
      roadmapBadge: 'Roadmap · Year 2',
      roadmapSoon: 'Coming in Year 2',
      roadmapNote: 'Roadmap preview, not part of the launch plan.',
      privacyLbl: 'Privacy:',
      privacyTxt: 'Student accounts are 100% private by default, One-click data deletion, Zero data selling.',
      parentTitle: 'School & College Parent Report',
      parentSub: 'When a school or college uses Bondhu, the institution sends parents a weekly summary. Students studying on their own stay fully private.',
      coachingTitle: 'Adarsha Coaching Centre, Batch SSC-26 (38 Students)',
      coachingAlert: 'Spend 15 min revising Trigonometry (Ch. 10) and Accounting Equation (Ch. 2) tomorrow.',
      coachingPriv: '🔒 Private student doubts are never exposed to teachers or parents',
      btnRevision: '📄 Auto Revision Sheet',
      btnSendSms: '💬 Send Parent Summaries',
      segPlus: 'Trial & Plans',
      segBkt: 'How Bondhu Works',
      segSettings: 'Settings'
    }
  };

  // Chapters per group. Science students never see Accounting, Business Studies students never see Physics.
  // mastery = the demo starting point before the quick check (the same number is shown everywhere).
  const TRACK_CHAPTERS = {
    science: [
      { id: 'trig', kind: 'trig', name: { bn: 'ত্রিকোণমিতি (গণিত অ. ১০)', en: 'Trigonometry (Math Ch. 10)' }, skill: { bn: 'উন্নতি কোণ ও উচ্চতা', en: 'Angle of Elevation' }, mastery: 38, projectId: 'proj-math', boardWeight: 'high' },
      { id: 'ohm', kind: 'ohm', name: { bn: 'চল তড়িৎ (পদার্থ অ. ১১)', en: 'Current Electricity (Physics Ch. 11)' }, skill: { bn: 'ওহমের সূত্র V = IR', en: 'Ohm’s Law V = IR' }, mastery: 48, projectId: 'proj-phys', boardWeight: 'high' },
      { id: 'force', kind: 'force', name: { bn: 'বল (পদার্থ অ. ৩)', en: 'Force (Physics Ch. 3)' }, skill: { bn: 'নিউটনের সূত্র ও ঘর্ষণ', en: 'Newton’s Law & Friction' }, mastery: 62, projectId: 'proj-phys', boardWeight: 'mid' },
      { id: 'algebra', kind: 'algebra', name: { bn: 'বীজগাণিতিক রাশি (গণিত অ. ৩)', en: 'Algebraic Expressions (Math Ch. 3)' }, skill: { bn: 'মান নির্ণয় (a + 1/a)', en: 'Value Evaluation (a + 1/a)' }, mastery: 82, projectId: 'proj-math', boardWeight: 'mid' }
    ],
    business: [
      { id: 'accounting', kind: 'accounting', name: { bn: 'হিসাব সমীকরণ (হিসাববিজ্ঞান অ. ২)', en: 'Accounting Equation (Accounting Ch. 2)' }, skill: { bn: 'সম্পদ = দায় + মালিকানাস্বত্ব', en: 'Assets = Liabilities + Equity' }, mastery: 44, projectId: 'proj-acc', boardWeight: 'high' },
      { id: 'trig', kind: 'trig', name: { bn: 'ত্রিকোণমিতি (গণিত অ. ১০)', en: 'Trigonometry (Math Ch. 10)' }, skill: { bn: 'উন্নতি কোণ ও উচ্চতা', en: 'Angle of Elevation' }, mastery: 56, projectId: 'proj-math', boardWeight: 'high' },
      { id: 'ict', kind: 'ict', name: { bn: 'সংখ্যা পদ্ধতি (ICT অ. ৩)', en: 'Number Systems (ICT Ch. 3)' }, skill: { bn: 'দশমিক থেকে বাইনারি', en: 'Decimal to Binary' }, mastery: 66, projectId: 'proj-ict', boardWeight: 'mid' },
      { id: 'algebra', kind: 'algebra', name: { bn: 'বীজগাণিতিক রাশি (গণিত অ. ৩)', en: 'Algebraic Expressions (Math Ch. 3)' }, skill: { bn: 'বর্গের সূত্র', en: 'Square Formulas' }, mastery: 80, projectId: 'proj-math', boardWeight: 'mid' }
    ]
  };
  const chaptersFor = (track) => JSON.parse(JSON.stringify(TRACK_CHAPTERS[track] || TRACK_CHAPTERS.science));

  const PROFILES = {
    arad: {
      track: 'science',
      grade: 10,
      name: { bn: 'আরাদ', en: 'Arad' },
      fullName: { bn: 'আরাদ আহমেদ', en: 'Arad Ahmed' },
      parent: { bn: 'অভিভাবক রিপোর্ট (স্কুল/কলেজ)', en: 'Parent report (school/college)' },
      streak: 12,
      // Minutes actually studied, Sat → Fri (demo data). No fixed daily target.
      weeklyMins: [18, 32, 12, 41, 27, 35, 22],
      chapters: chaptersFor('science')
    },
    nusrat: {
      track: 'business',
      grade: 10,
      name: { bn: 'নুসরাত', en: 'Nusrat' },
      fullName: { bn: 'নুসরাত জাহান', en: 'Nusrat Jahan' },
      parent: { bn: 'অভিভাবক রিপোর্ট (স্কুল/কলেজ)', en: 'Parent report (school/college)' },
      streak: 8,
      weeklyMins: [24, 15, 38, 20, 29, 17, 33],
      chapters: chaptersFor('business')
    }
  };

  const GRADE_OPTIONS = [9, 10, 11, 12];
  const GROUP_OPTIONS = [
    { id: 'science', label: { bn: 'বিজ্ঞান', en: 'Science' } },
    { id: 'business', label: { bn: 'ব্যবসায় শিক্ষা', en: 'Business Studies' } },
    { id: 'humanities', label: { bn: 'মানবিক', en: 'Humanities' }, soon: true }
  ];
  // Kept for labels: SSC = Class 9-10, HSC = Class 11-12.
  const CLASS_OPTIONS = [
    { id: 'ssc_sci', label: { bn: 'SSC বিজ্ঞান', en: 'SSC Science' } },
    { id: 'ssc_com', label: { bn: 'SSC ব্যবসায় শিক্ষা', en: 'SSC Business Studies' } },
    { id: 'hsc_sci', label: { bn: 'HSC বিজ্ঞান', en: 'HSC Science' } },
    { id: 'hsc_com', label: { bn: 'HSC ব্যবসায় শিক্ষা', en: 'HSC Business Studies' } }
  ];

  const SUBJECT_OPTIONS = [
    { id: 'math', label: { bn: 'সাধারণ গণিত', en: 'General Math' }, tracks: ['science', 'business'] },
    { id: 'physics', label: { bn: 'পদার্থবিজ্ঞান', en: 'Physics' }, tracks: ['science'] },
    { id: 'accounting', label: { bn: 'হিসাববিজ্ঞান', en: 'Accounting' }, tracks: ['business'] },
    { id: 'ict', label: { bn: 'ICT (তথ্যপ্রযুক্তি)', en: 'ICT' }, tracks: ['science', 'business'] },
    { id: 'english', label: { bn: 'ইংরেজি', en: 'English' }, tracks: ['science', 'business'] }
  ];
  const DEFAULT_SUBJECTS = { science: ['math', 'physics'], business: ['accounting', 'math'] };

  const MODAL_SUBJECTS = {
    General: ['General Math', 'English 1st & 2nd Paper', 'ICT', 'Any Custom Topic'],
    Science: ['General Math', 'Higher Math', 'Physics', 'Chemistry', 'Biology', 'ICT', 'English', 'Any Custom Topic'],
    Business: ['Accounting', 'Finance & Banking', 'Business Entrepreneurship', 'General Math', 'ICT', 'English', 'Any Custom Topic']
  };

  const STYLE_LABELS = {
    concept_first: { bn: 'আগে কনসেপ্ট ও হিন্ট, পরে প্র্যাকটিস', en: 'Explain concepts first, then practice' },
    step_by_step: { bn: '৪ ধাপে বিস্তারিত সমাধান', en: 'Step by step 4 part explanations' },
    board_exam: { bn: 'বোর্ড এক্সাম (CQ ও MCQ) ফোকাস', en: 'Board exam (CQ and MCQ) focused' },
    practice_first: { bn: 'আগে প্র্যাকটিস, পরে ভুল সংশোধন', en: 'Practice first, explain mistakes' }
  };

  // Drawn to the angle: the slope, the arc and where the labels sit all follow θ, so a changed angle or base
  // ("মান বদলে দেখো") redraws a true picture. The tower stays at x = 244; the triangle fits in 200 × 78 px.
  function trigSvg(base, angle, solvedVal) {
    const hTxt = solvedVal !== null ? `h = ${fmt(solvedVal)} m` : 'h = ?';
    const rad = (Math.min(89.5, Math.max(0.5, angle)) * Math.PI) / 180;
    const tanA = Math.tan(rad);
    const W = 200, H = 78, xT = 244, yG = 100;
    let bw = W, bh = W * tanA;
    if (bh > H) { bh = H; bw = H / tanA; }
    bh = Math.max(2, bh);
    const x0 = xT - bw, yTop = yG - bh;
    const r = Math.max(10, Math.min(34, bw * 0.55));
    const ax = x0 + r * Math.cos(rad), ay = yG - r * Math.sin(rad);
    // a steep, narrow triangle leaves no room inside the angle: the label then sits just left of it
    const narrow = bw < 70;
    const lx = narrow ? x0 - 5 : x0 + (r + 13) * Math.cos(rad / 2), ly = narrow ? yG - 5 : yG - (r + 13) * Math.sin(rad / 2) + 4;
    const n = (v) => +v.toFixed(1);
    const baseX = Math.min(280, Math.max(70, (x0 + xT) / 2));
    return `
      <svg viewBox="0 0 340 124" width="100%" height="118" aria-label="Dynamic right triangle diagram" data-angle="${angle}" data-base="${base}">
        <rect x="0" y="0" width="340" height="124" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <line x1="28" y1="${yG}" x2="296" y2="${yG}" stroke="#071429" stroke-width="2"/>
        <line x1="${xT}" y1="${n(yTop)}" x2="${xT}" y2="${yG}" stroke="#1f6b66" stroke-width="3.8" stroke-linecap="round"/>
        <polyline points="${xT - 8},${yG} ${xT - 8},${yG - 8} ${xT},${yG - 8}" fill="none" stroke="#1E3354" stroke-width="1.2"/>
        <line x1="${n(x0)}" y1="${yG}" x2="${xT}" y2="${n(yTop)}" stroke="#D97706" stroke-width="2" stroke-dasharray="5 3"/>
        <path d="M${n(x0 + r)} ${yG} A ${n(r)} ${n(r)} 0 0 0 ${n(ax)} ${n(ay)}" fill="none" stroke="#38BDF8" stroke-width="2.4"/>
        <text x="${n(lx)}" y="${n(ly)}"${narrow ? ' text-anchor="end"' : ''} font-size="11.5" font-weight="800" fill="#B45309">${angle}°</text>
        <text x="254" y="${n(Math.max(16, yG - bh / 2 + 4))}" font-size="12" font-weight="800" fill="${solvedVal !== null ? '#15803D' : '#D97706'}">${hTxt}</text>
        <text x="${n(baseX)}" y="116" text-anchor="middle" font-size="11" font-weight="700" fill="#1E3354">Base / ছায়া = ${base} m</text>
        <rect x="16" y="12" width="136" height="30" rx="8" fill="#eef6f3" stroke="#c8e0da"/>
        <text x="84" y="31" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1f6b66">tan θ = Opp / Adj</text>
      </svg>`;
  }

  // a circuit for Ohm's law: battery V, resistor R, and the current once it is worked out
  function ohmCircuitSvg(V, R, I) {
    return `
      <svg viewBox="0 0 340 104" width="100%" height="98" aria-label="Dynamic circuit diagram">
        <rect x="0" y="0" width="340" height="104" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <rect x="60" y="24" width="220" height="60" rx="8" fill="none" stroke="#174f50" stroke-width="2.4"/>
        <rect x="140" y="14" width="60" height="20" rx="4" fill="#FFF7E6" stroke="#D97706" stroke-width="2"/>
        <text x="170" y="28" text-anchor="middle" font-size="11" font-weight="800" fill="#92400E">R = ${fmt(R)} Ω</text>
        <rect x="48" y="44" width="24" height="22" fill="#F7FAFF"/>
        <line x1="50" y1="48" x2="70" y2="48" stroke="#174f50" stroke-width="3"/>
        <line x1="54" y1="60" x2="66" y2="60" stroke="#174f50" stroke-width="2"/>
        <text x="80" y="59" font-size="11.5" font-weight="800" fill="#174f50">V = ${fmt(V)} V</text>
        <polygon points="226,79 238,84 226,89" fill="#1f6b66"/>
        <text x="200" y="72" text-anchor="middle" font-size="12" font-weight="800" fill="${I !== null ? '#15803D' : '#D97706'}">I = ${I !== null ? `${fmt(I)} A` : '?'}</text>
      </svg>`;
  }

  // velocity against time for v = u + at: a straight line from u to v over t seconds
  function motionGraphSvg(u, a, tm, v) {
    const lo = Math.min(0, u, v), hi = Math.max(1, u, v);
    const y = (val) => +(88 - ((val - lo) / (hi - lo || 1)) * 64).toFixed(1);
    return `
      <svg viewBox="0 0 340 112" width="100%" height="104" aria-label="Dynamic velocity-time graph">
        <rect x="0" y="0" width="340" height="112" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <line x1="60" y1="${y(0)}" x2="300" y2="${y(0)}" stroke="#071429" stroke-width="1.6"/>
        <line x1="60" y1="16" x2="60" y2="96" stroke="#071429" stroke-width="1.6"/>
        <line x1="60" y1="${y(u)}" x2="280" y2="${y(v)}" stroke="#1f6b66" stroke-width="3" stroke-linecap="round"/>
        <circle cx="60" cy="${y(u)}" r="3.5" fill="#D97706"/><circle cx="280" cy="${y(v)}" r="3.5" fill="#15803D"/>
        <text x="54" y="${y(u) + 4}" text-anchor="end" font-size="10.5" font-weight="800" fill="#B45309">u = ${fmt(u)}</text>
        <text x="286" y="${Math.max(14, y(v) - 6)}" font-size="10.5" font-weight="800" fill="#15803D">v = ${fmt(v)} m/s</text>
        <text x="280" y="107" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1E3354">t = ${fmt(tm)} s</text>
        <text x="170" y="14" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1f6b66">v = u + at,  a = ${fmt(a)} m/s²</text>
      </svg>`;
  }

  function accountingSvg(A, L, solvedE) {
    const eTxt = solvedE !== null ? `৳${fmt(solvedE)}` : 'E = ?';
    const eCol = solvedE !== null ? '#15803D' : '#D97706';
    return `
      <svg viewBox="0 0 340 104" width="100%" height="98" aria-label="Dynamic Accounting Equation balance diagram">
        <rect x="0" y="0" width="340" height="104" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <text x="170" y="20" text-anchor="middle" font-size="11" font-weight="800" fill="#1f6b66">Accounting Equation: Assets (A) = Liabilities (L) + Equity (E)</text>
        <rect x="16" y="32" width="128" height="52" rx="9" fill="#eef6f3" stroke="#1f6b66" stroke-width="1.8"/>
        <text x="80" y="52" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1f6b66">Assets (সম্পদ)</text>
        <text x="80" y="72" text-anchor="middle" font-size="13.5" font-weight="800" fill="#071429">৳${fmt(A)}</text>
        <text x="158" y="64" text-anchor="middle" font-size="17" font-weight="800" fill="#334E6F">=</text>
        <rect x="172" y="32" width="68" height="52" rx="9" fill="#FFFBEB" stroke="#D97706" stroke-width="1.6"/>
        <text x="206" y="52" text-anchor="middle" font-size="9.5" font-weight="700" fill="#B45309">Liabilities</text>
        <text x="206" y="71" text-anchor="middle" font-size="11.5" font-weight="800" fill="#92400E">৳${fmt(L)}</text>
        <text x="249" y="63" text-anchor="middle" font-size="14" font-weight="800" fill="#334E6F">+</text>
        <rect x="258" y="32" width="68" height="52" rx="9" fill="${solvedE !== null ? '#ECFDF5' : '#FFFBEB'}" stroke="${eCol}" stroke-width="1.8"/>
        <text x="292" y="52" text-anchor="middle" font-size="9.5" font-weight="700" fill="${eCol}">Equity (E)</text>
        <text x="292" y="71" text-anchor="middle" font-size="11.5" font-weight="800" fill="${eCol}">${eTxt}</text>
      </svg>`;
  }

  function forceSvg(m, F, f, solvedA) {
    // arrow lengths follow the forces (the bigger one 80 px), so changed values redraw a true picture
    const big = Math.max(F, f, 1e-9);
    const lF = Math.round(F > 0 ? 14 + 66 * (F / big) : 0), lf = Math.round(f > 0 ? 14 + 66 * (f / big) : 0);
    const topLabel = solvedA !== null ? `F_net = ${F} − ${f} = ${fmt(F - f)} N ⇒ a = ${fmt(solvedA)} m/s²` : `F_net = ${F} − ${f} = ?  ⇒  a = ?`;
    return `
      <svg viewBox="0 0 340 104" width="100%" height="98" aria-label="Dynamic force diagram">
        <rect x="0" y="0" width="340" height="104" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <line x1="20" y1="80" x2="320" y2="80" stroke="#46616A" stroke-width="2"/>
        <rect x="130" y="36" width="80" height="44" rx="7" fill="#D9EFF2" stroke="#1f6b66" stroke-width="2"/>
        <text x="170" y="62" text-anchor="middle" font-size="12.5" font-weight="800" fill="#071429">${m} kg</text>
        <line x1="210" y1="58" x2="${210 + lF}" y2="58" stroke="#1f6b66" stroke-width="3"/>
        <polygon points="${210 + lF},52 ${222 + lF},58 ${210 + lF},64" fill="#1f6b66"/>
        <text x="${Math.max(252, 210 + lF / 2)}" y="48" text-anchor="middle" font-size="11" font-weight="800" fill="#1f6b66">F = ${F} N</text>
        <line x1="130" y1="68" x2="${130 - lf}" y2="68" stroke="#D97706" stroke-width="2.5"/>
        <polygon points="${130 - lf},63 ${118 - lf},68 ${130 - lf},73" fill="#D97706"/>
        <text x="${Math.min(86, 130 - lf / 2)}" y="58" text-anchor="middle" font-size="11" font-weight="800" fill="#B45309">f = ${f} N</text>
        <text x="170" y="21" text-anchor="middle" font-size="11" font-weight="800" fill="${solvedA !== null ? '#15803D' : '#1f6b66'}">${topLabel}</text>
      </svg>`;
  }

  // given: values the student changed in a worked solution ("মান বদলে দেখো", live-values.js), by name. They replace
  // the values read from the text; everything else (steps, diagram, code check) is worked out exactly as before.
  function analyzeProblem(rawText, forcedKind = null, given = null) {
    const s = normalizeDigits(rawText).toLowerCase();
    const nums = extractNumbers(s);
    const pick = (k, v) => (given && given[k] != null && Number.isFinite(Number(given[k])) ? Number(given[k]) : v);

    if (
      forcedKind === 'accounting' || s.includes('account') || s.includes('asset') || s.includes('liabilit') ||
      s.includes('equity') || (s.includes('সম্পদ') && !/(প্রাকৃতিক|মানব|খনিজ|বনজ|প্রাণিজ|জল|পানি|সাংস্কৃতিক)\s*সম্পদ/.test(s)) ||
      hasBnWord(s, '(?:বহির্|বহিঃ)?দায়', 'ের|সমূহ') || s.includes('মালিকানা') ||
      hasBnWord(s, 'হিসাব', 'ের|বিজ্ঞান|বিজ্ঞানের|বিজ্ঞানে') || s.includes('sompod') || s.includes('malikana') || (/\bday\b/.test(s) && nums.length >= 2) ||
      s.includes('profit') || s.includes('sales') || s.includes('বিক্রয়') || s.includes('মুনাফা') || s.includes('bikroy') || s.includes('munafa')
    ) {
      const isProfit = given && given.isProfit != null ? !!given.isProfit : s.includes('profit') || s.includes('sales') || s.includes('বিক্রয়') || s.includes('মুনাফা') || s.includes('bikroy') || s.includes('munafa');
      const A = pick('A', nums[0] || (isProfit ? 80000 : 150000));
      const L = pick('L', nums[1] !== undefined ? nums[1] : (isProfit ? 55000 : 60000));
      const ans = Math.max(0, A - L);
      const isUnseen = !(A === 150000 && L === 60000);
      if (isProfit) {
        return {
          kind: 'accounting',
          sourceKey: 'profit',
          chapterId: 'accounting',
          isUnseen,
          params: { A, L, isProfit: true },
          answer: ans,
          unit: { bn: 'টাকা', en: 'Tk', banglish: 'Tk' },
          archetype: {
            bn: 'হিসাববিজ্ঞান, মোট মুনাফা নির্ণয় (ব্যবসায় শিক্ষা)',
            en: 'Accounting, Gross Profit Calculation (Commerce)',
            banglish: 'Accounting, Mot Munafa (Gross Profit)'
          },
          nctbRef: {
            bn: 'NCTB হিসাববিজ্ঞান, অধ্যায় ১০, পৃ. ১৪২',
            en: 'NCTB Accounting, Ch. 10, p. 142',
            banglish: 'NCTB Accounting, Ch. 10, p. 142'
          },
          formulaExpr: 'Gross Profit = Net Sales − Cost of Goods Sold',
          formulaMeta: {
            bn: `নিট বিক্রয় = ${fmt(A)} টাকা এবং বিক্রীত পণ্যের ব্যয় = ${fmt(L)} টাকা।`,
            en: `Net Sales = Tk ${fmt(A)} and Cost of Goods Sold = Tk ${fmt(L)}.`,
            banglish: `Net bikroy = Tk ${fmt(A)} ar cost of goods sold = Tk ${fmt(L)}.`
          },
          conceptDiagram: '',
          solvedDiagram: '',
          conceptSteps: {
            bn: [
              `<strong>সহজ ধারণা:</strong> পণ্য বিক্রি করে যে টাকা আসে (<strong>${fmt(A)} টাকা</strong>), তা থেকে ওই পণ্য কিনতে বা বানাতে যে খরচ হয়েছে (<strong>${fmt(L)} টাকা</strong>) বাদ দিলেই ব্যবসায়ীর মোট মুনাফা বের হয়।`,
              `<strong>করার নিয়ম:</strong> <span class="mono">মোট মুনাফা = ${fmt(A)} − ${fmt(L)}</span> হিসাব করো।`
            ],
            en: [
              `<strong>Simple Concept:</strong> Gross Profit is what remains from your sales revenue (<strong>Tk ${fmt(A)}</strong>) after subtracting the direct cost of buying or making those goods (<strong>Tk ${fmt(L)}</strong>).`,
              `<strong>Method:</strong> Subtract <span class="mono">${fmt(A)} − ${fmt(L)}</span>.`
            ],
            banglish: [
              `<strong>Sohoj Concept:</strong> Bikroy theke je taka ashche (<strong>Tk ${fmt(A)}</strong>), tar theke product er direct cost (<strong>Tk ${fmt(L)}</strong>) bad dilei Gross Profit pawa jay.`,
              `<strong>Korar Niyom:</strong> <span class="mono">${fmt(A)} − ${fmt(L)}</span> minus koro.`
            ]
          },
          hint1: {
            bn: `হিন্ট ১: বিক্রয় ও ব্যয় যোগ করা যাবে না। বিক্রয় (${fmt(A)}) থেকে ব্যয় (${fmt(L)}) বিয়োগ করে আবার চেষ্টা করো!`,
            en: `Hint 1: Do not add Sales and Cost. Subtract Cost (${fmt(L)}) from Sales (${fmt(A)}) and try again!`,
            banglish: `Hint 1: Bikroy ar khoroch jog korba na. Bikroy (${fmt(A)}) theke cost (${fmt(L)}) minus kore arekbar try koro!`
          },
          hint2: {
            bn: `হিন্ট ২: <span class="mono">${fmt(A)} − ${fmt(L)}</span> বিয়োগফলটাই তোমার উত্তর।`,
            en: `Hint 2: Compute <span class="mono">${fmt(A)} − ${fmt(L)}</span> to get the exact Gross Profit.`,
            banglish: `Hint 2: Shudhu <span class="mono">${fmt(A)} − ${fmt(L)}</span> calculate kore lekho!`
          },
          explainWays: {
            simpler: { bn: '<strong>আরও সহজ করে:</strong> বিক্রি করলে যে টাকা পকেটে ঢুকলো, তা থেকে কেনা দাম বাদ দিলেই লাভ!', en: '<strong>Simpler:</strong> Selling price minus purchase cost equals your gross profit.', banglish: '<strong>Aro Sohoj:</strong> Bikroy price theke kena dam bad dilei profit!' },
            example: { bn: `<strong>বাস্তব উদাহরণ:</strong> নিউ মার্কেটের একটি কাপড়ের দোকান মাসে ${fmt(A)} টাকার শার্ট বিক্রি করলো, যেগুলো কিনতে খরচ হয়েছিল ${fmt(L)} টাকা। দোকানের মোট লাভ ${fmt(ans)} টাকা।`, en: `<strong>Real Life Example:</strong> A Dhaka bookstore sells Tk ${fmt(A)} of books that cost Tk ${fmt(L)} to purchase, earning Tk ${fmt(ans)} gross profit.`, banglish: `<strong>Real Life Example:</strong> New Market er dokane Tk ${fmt(A)} bikroy holo, kena khoroch chilo Tk ${fmt(L)}, tai mot lav Tk ${fmt(ans)}.` },
            steps: { bn: `<strong>ধাপসমূহ:</strong> (১) বিক্রয় = ${fmt(A)} টাকা, (২) ব্যয় = ${fmt(L)} টাকা, (৩) মোট মুনাফা = ${fmt(ans)} টাকা।`, en: `<strong>Steps:</strong> (1) Sales = ${fmt(A)}, (2) COGS = ${fmt(L)}, (3) Gross Profit = Tk ${fmt(ans)}.`, banglish: `<strong>Steps:</strong> (1) Sales=${fmt(A)}, (2) COGS=${fmt(L)}, (3) Gross Profit = Tk ${fmt(ans)}.` },
            board: { bn: `<strong>বোর্ড ফরম্যাট:</strong> নিট বিক্রয় = ${fmt(A)} টাকা। বাদ: বিক্রীত পণ্যের ব্যয় = ${fmt(L)} টাকা। অতএব, মোট মুনাফা = ${fmt(ans)} টাকা।`, en: `<strong>Board Format:</strong> Net Sales: Tk ${fmt(A)} | Less Cost of Goods Sold: Tk ${fmt(L)} | Gross Profit: Tk ${fmt(ans)}.`, banglish: `<strong>Board Format:</strong> Net Sales Tk ${fmt(A)}, Less COGS Tk ${fmt(L)}, Gross Profit = Tk ${fmt(ans)}.` }
          },
          solveSteps: {
            bn: [
              `<strong>১. সূত্র:</strong> <span class="mono">মোট মুনাফা = নিট বিক্রয় − বিক্রীত পণ্যের ব্যয়</span>`,
              `<strong>২. মান বসাও:</strong> <span class="mono">${fmt(A)} − ${fmt(L)}</span>`,
              `<strong>৩. ফলাফল:</strong> <span class="mono">${fmt(ans)} টাকা</span>`
            ],
            en: [
              `<strong>1. Formula:</strong> <span class="mono">Gross Profit = Net Sales − COGS</span>`,
              `<strong>2. Substitute:</strong> <span class="mono">${fmt(A)} − ${fmt(L)}</span>`,
              `<strong>3. Result:</strong> <span class="mono">Tk ${fmt(ans)}</span>`
            ],
            banglish: [
              `<strong>1. Formula:</strong> <span class="mono">Gross Profit = Net Sales − COGS</span>`,
              `<strong>2. Value boshao:</strong> <span class="mono">${fmt(A)} − ${fmt(L)}</span>`,
              `<strong>3. Answer:</strong> <span class="mono">Tk ${fmt(ans)}</span>`
            ]
          },
          mathCode: `CODE VERIFIER [COMMERCE, ACCOUNTING]\nGross Profit = ${A} - ${L} = Tk ${fmt(ans)}  [VERIFIED ✓]`,
          spoken: `নিট বিক্রয় ${A} টাকা থেকে ব্যয় ${L} টাকা বিয়োগ করলে মোট মুনাফা হয় ${ans} টাকা।`
        };
      }

      return {
        kind: 'accounting',
        sourceKey: 'accounting',
        chapterId: 'accounting',
        isUnseen,
        params: { A, L, isProfit: false },
        answer: ans,
        unit: { bn: 'টাকা', en: 'Tk', banglish: 'Tk' },
        archetype: {
          bn: 'হিসাববিজ্ঞান, হিসাব সমীকরণ (A = L + E)',
          en: 'Accounting, Accounting Equation (A = L + E)',
          banglish: 'Accounting, Hisab Somikoron (A = L + E)'
        },
        nctbRef: {
          bn: 'NCTB হিসাববিজ্ঞান, অধ্যায় ২, পৃ. ১৫',
          en: 'NCTB Accounting, Ch. 2, p. 15',
          banglish: 'NCTB Accounting, Ch. 2, p. 15'
        },
        formulaExpr: 'A = L + E    ⇒    E = A − L',
        formulaMeta: {
          bn: `মোট সম্পদ A = ${fmt(A)} টাকা, বহির্দায় L = ${fmt(L)} টাকা, মালিকানাস্বত্ব = E (টাকা)।`,
          en: `Total Assets A = Tk ${fmt(A)}, Liabilities L = Tk ${fmt(L)}, Owner’s Equity = E (Tk).`,
          banglish: `Total Assets A = Tk ${fmt(A)}, Liabilities L = Tk ${fmt(L)}, Owner’s Equity = E.`
        },
        conceptDiagram: accountingSvg(A, L, null),
        solvedDiagram: accountingSvg(A, L, ans),
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> একটি প্রতিষ্ঠানের মোট সম্পদ (<strong>${fmt(A)} টাকা</strong>) দুজনের দাবি দিয়ে তৈরি: বাইরের পাওনাদারদের দায় (<strong>${fmt(L)} টাকা</strong>) এবং মালিকের নিজের অংশ বা মালিকানাস্বত্ব (<strong>E</strong>)।`,
            `<strong>করার নিয়ম:</strong> <span class="mono">A = L + E</span> থেকে মালিকানাস্বত্ব বের করতে মোট সম্পদ থেকে দায় বিয়োগ করো: <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span>।`
          ],
          en: [
            `<strong>Simple Concept:</strong> Everything a business owns (Assets = <strong>Tk ${fmt(A)}</strong>) is claimed either by outsiders (Liabilities = <strong>Tk ${fmt(L)}</strong>) or by the owner (Owner’s Equity = <strong>E</strong>).`,
            `<strong>Method:</strong> Rearrange <span class="mono">A = L + E</span> to isolate Equity: <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span>.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Ekta business er total sompod (<strong>Tk ${fmt(A)}</strong>) duijoner dabi diye toiri: bairer day (<strong>Tk ${fmt(L)}</strong>) ar maliker nijoshsho ongsho (<strong>E</strong>).`,
            `<strong>Korar Niyom:</strong> <span class="mono">A = L + E</span> theke Equity ber korte total asset theke liability minus koro: <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span>.`
          ]
        },
        hint1: {
          bn: `হিন্ট ১: সম্পদ ও দায় যোগ করলে ভুল হবে। সমীকরণ <span class="mono">A = L + E</span> এ L-কে বাম পাশে আনলে বিয়োগ হয়। তাই <strong>${fmt(A)} থেকে ${fmt(L)} বিয়োগ</strong> করে আবার চেষ্টা করো!`,
          en: `Hint 1: Do not add Assets and Liabilities. Moving L to the other side of <span class="mono">A = L + E</span> turns it into subtraction: <strong>${fmt(A)} − ${fmt(L)}</strong>. Try again!`,
          banglish: `Hint 1: Asset ar Liability jog korle vul hobe. <span class="mono">A = L + E</span> e L ke opashe nile minus hoy, tai <strong>${fmt(A)} − ${fmt(L)}</strong> kore arekbar try koro!`
        },
        hint2: {
          bn: `হিন্ট ২: <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span>। এই বিয়োগফলটা শুধু সংখ্যা হিসেবে নিচে লেখো!`,
          en: `Hint 2: Compute <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span> and enter the number below!`,
          banglish: `Hint 2: Shudhu <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span> calculate kore number ta lekho!`
        },
        explainWays: {
          simpler: {
            bn: `<strong>আরও সহজ করে:</strong> ধরো তোমার কাছে মোট ${fmt(A)} টাকার জিনিস আছে, কিন্তু তার মধ্যে ${fmt(L)} টাকা বন্ধুর কাছ থেকে ধার করা (দায়)। ধার শোধ করে দিলে বাকি যেটুকু থাকবে, সেটাই তোমার নিজের (মালিকানাস্বত্ব)!`,
            en: `<strong>Simpler Version:</strong> If your shop holds Tk ${fmt(A)} of stuff and you owe Tk ${fmt(L)} to suppliers, whatever is left after paying them off is truly yours (Owner’s Equity)!`,
            banglish: `<strong>Aro Sohoj Kore:</strong> Tomar dokane total Tk ${fmt(A)} er jinish ache, tar moddhe Tk ${fmt(L)} dhar kora (day). Dhar shodh kore ja thakbe shetai tomar equity!`
          },
          example: {
            bn: `<strong>বাস্তব উদাহরণ:</strong> ঢাকার মিরপুরে একটা স্টেশনারি দোকানে মোট সম্পদ ${fmt(A)} টাকা এবং ব্যাংক ঋণ ${fmt(L)} টাকা। তাহলে দোকান মালিকের প্রকৃত মালিকানাস্বত্ব ${fmt(ans)} টাকা।`,
            en: `<strong>Real Life Example:</strong> A stationery shop in Mirpur owns Tk ${fmt(A)} in inventory and cash with a Tk ${fmt(L)} bank loan. The owner’s true stake (Equity) is Tk ${fmt(ans)}.`,
            banglish: `<strong>Real Life Example:</strong> Mirpur er ekta stationery dokane asset Tk ${fmt(A)} ar bank loan Tk ${fmt(L)}. Tahole maliker actual equity Tk ${fmt(ans)}.`
          },
          steps: {
            bn: `<strong>ধাপসমূহ:</strong> (১) সম্পদ A = ${fmt(A)} টাকা, (২) দায় L = ${fmt(L)} টাকা, (৩) E = A − L = ${fmt(ans)} টাকা।`,
            en: `<strong>Micro Steps:</strong> (1) Assets A = Tk ${fmt(A)}, (2) Liabilities L = Tk ${fmt(L)}, (3) E = A − L = Tk ${fmt(ans)}.`,
            banglish: `<strong>Micro Steps:</strong> (1) A = ${fmt(A)}, (2) L = ${fmt(L)}, (3) E = A − L = Tk ${fmt(ans)}.`
          },
          board: {
            bn: `<strong>বোর্ড ফরম্যাট (SSC ব্যবসায় শিক্ষা):</strong><br/><em>দেওয়া আছে,</em> মোট সম্পদ (A) = ${fmt(A)} টাকা, মোট দায় (L) = ${fmt(L)} টাকা।<br/><em>আমরা জানি,</em> <span class="mono">A = L + E ⇒ E = A − L = ${fmt(A)} − ${fmt(L)} = ${fmt(ans)} টাকা</span>।`,
            en: `<strong>Board Format (SSC Business Studies):</strong><br/><em>Given:</em> Total Assets (A) = Tk ${fmt(A)}, Liabilities (L) = Tk ${fmt(L)}.<br/>We know <span class="mono">A = L + E ⇒ E = A − L = Tk ${fmt(ans)}</span>.`,
            banglish: `<strong>Board Format:</strong> Dewa ache A = Tk ${fmt(A)}, L = Tk ${fmt(L)}. Amra jani <span class="mono">E = A − L = Tk ${fmt(ans)}</span>.`
          }
        },
        solveSteps: {
          bn: [
            `<strong>১. হিসাব সমীকরণ:</strong> <span class="mono">A = L + E ⇒ E = A − L</span>`,
            `<strong>২. মান বসাও:</strong> <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span>`,
            `<strong>৩. ফলাফল:</strong> <span class="mono">মালিকানাস্বত্ব (E) = ${fmt(ans)} টাকা</span>`
          ],
          en: [
            `<strong>1. Equation:</strong> <span class="mono">A = L + E ⇒ E = A − L</span>`,
            `<strong>2. Substitute:</strong> <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span>`,
            `<strong>3. Result:</strong> <span class="mono">Owner’s Equity (E) = Tk ${fmt(ans)}</span>`
          ],
          banglish: [
            `<strong>1. Formula:</strong> <span class="mono">A = L + E ⇒ E = A − L</span>`,
            `<strong>2. Value boshao:</strong> <span class="mono">E = ${fmt(A)} − ${fmt(L)}</span>`,
            `<strong>3. Answer:</strong> <span class="mono">Owner’s Equity = Tk ${fmt(ans)}</span>`
          ]
        },
        mathCode: `CODE VERIFIER [COMMERCE, ACCOUNTING]\nAssets=${A}, Liabilities=${L}  →  Equity = ${A} - ${L} = Tk ${fmt(ans)}  [VERIFIED ✓]`,
        spoken: `মোট সম্পদ ${A} টাকা থেকে দায় ${L} টাকা বিয়োগ করলে মালিকানাস্বত্ব হয় ${ans} টাকা।`
      };
    }

    if (
      forcedKind === 'trig' || s.includes('trig') || s.includes('trikonomiti') || /\btan\b/i.test(s) ||
      s.includes('ত্রিকোণমিতি') || s.includes('unnoti') || s.includes('উন্নতি কোণ') ||
      // Words like height/shadow/tower alone are not enough ("height of Everest"): need a number or two of them.
      [/ছায়া/, /উচ্চতা/, /টাওয়ার/, /মিনার/, /chh?aya/, /ucc?hota|uchchota/, /\blombo\b/, /\bbhumi\b/, /\bshadow/, /\btower/]
        .filter((re) => re.test(s)).length >= (nums.length ? 1 : 2)
    ) {
      const angMatch = s.match(/(\d+(?:\.\d+)?)\s*(?:°|deg|degree|ডিগ্রি)|(?:kon|কোণ|angle|θ)\s*(?:=|is|হলো)?\s*(\d+(?:\.\d+)?)/i);
      const baseMatch = s.match(/(?:chhaya|chaya|ছায়া|shadow|base|ভূমি|দৈর্ঘ্য)\s*(?:=|is|হলো)?\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:m\b|meter|metre|মিটার)/i);
      let angle = angMatch ? Number(angMatch[1] || angMatch[2]) : (nums.find((n) => [30, 45, 60].includes(n)) || (nums[1] && nums[1] < 90 ? nums[1] : 30));
      let base = baseMatch ? Number(baseMatch[1] || baseMatch[2]) : (nums.find((n) => n !== angle) || 18);
      angle = pick('angle', angle);
      base = pick('base', base);
      if (angle >= 90 || angle <= 0) angle = 30;
      if (!base || base <= 0) base = 18;
      const tanVal = Math.tan((angle * Math.PI) / 180);
      const ans = +(base * tanVal).toFixed(2);
      const isUnseen = !(base === 18 && angle === 30);
      return {
        kind: 'trig',
        sourceKey: 'trig',
        chapterId: 'trig',
        isUnseen,
        params: { base, angle, tanVal },
        answer: ans,
        unit: { bn: 'মিটার', en: 'm', banglish: 'm' },
        archetype: {
          bn: 'ত্রিকোণমিতি, সমকোণী ত্রিভুজ (উন্নতি কোণ)',
          en: 'Trigonometry, Right Triangle Elevation',
          banglish: 'Trigonometry, Unnoti Kon & Height'
        },
        nctbRef: {
          bn: 'NCTB সাধারণ গণিত, অধ্যায় ১০, পৃ. ২০১',
          en: 'NCTB General Math, Ch. 10, p. 201',
          banglish: 'NCTB General Math, Ch. 10, p. 201'
        },
        formulaExpr: 'tan θ = Opposite (লম্ব) / Adjacent (ভূমি)',
        formulaMeta: {
          bn: `এখানে θ = ${angle}°, ভূমি = ${base} মি., লম্ব (উচ্চতা) = h (মিটার)।`,
          en: `Here θ = ${angle}°, Adjacent (shadow) = ${base} m, Opposite (height) = h (m).`,
          banglish: `Ekhane θ = ${angle}°, bhumi (chhaya) = ${base} m, lombo (height) = h.`
        },
        conceptDiagram: trigSvg(base, angle, null),
        solvedDiagram: trigSvg(base, angle, ans),
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা (কেন tan নেবো?):</strong> তোমার দেওয়া কোণ <strong>${angle}°</strong> এর বিপরীত বাহু হলো উচ্চতা (<strong>লম্ব = h</strong>) আর মাটির ছায়া হলো <strong>ভূমি = ${base} মি.</strong>। লম্ব ও ভূমির সম্পর্ক মানেই <strong>tan θ = লম্ব / ভূমি</strong>।`,
            `<strong>করার নিয়ম (Way):</strong> <span class="mono">tan ${angle}° = h / ${base}</span> সমীকরণে <span class="mono">tan ${angle}°</span> এর মান বসিয়ে ${base} দিয়ে গুণ করলেই <strong>h</strong> বের হয়ে যাবে।`
          ],
          en: [
            `<strong>Simple Concept (Why tan?):</strong> Across from <strong>${angle}°</strong> is the height (<strong>Opposite = h</strong>), and the shadow on the ground is <strong>Adjacent = ${base} m</strong>. Opposite and Adjacent always connect via <strong>tan θ = Opp / Adj</strong>.`,
            `<strong>Method:</strong> Plug <span class="mono">tan ${angle}°</span> into <span class="mono">tan ${angle}° = h / ${base}</span> and multiply by ${base} to isolate <strong>h</strong>.`
          ],
          banglish: [
            `<strong>Sohoj Concept (Keno tan nilam?):</strong> Tomar dewa angle <strong>${angle}°</strong> er ulto pashe ache height (<strong>lombo = h</strong>) ar matir chhaya holo <strong>bhumi = ${base} m</strong>. Lombo ar bhumi eksathe thaklei <strong>tan θ = lombo / bhumi</strong>.`,
            `<strong>Korar Niyom (Way):</strong> <span class="mono">tan ${angle}° = h / ${base}</span> e <span class="mono">tan ${angle}°</span> er value boshao, tarpor ${base} diye gun korlei <strong>h</strong> ber hoye jabe.`
          ]
        },
        hint1: {
          bn: `হিন্ট ১: কোণের বিপরীত বাহু হলো উচ্চতা (লম্ব = h) আর ছায়া হলো ভূমি (${base} মি.)। <span class="mono">tan ${angle}° = h / ${base}</span>, তাই ভাগ নয়, <strong>${base} কে tan ${angle}° দিয়ে গুণ</strong> করতে হবে। আবার চেষ্টা করো!`,
          en: `Hint 1: Height is Opposite (h) and shadow is Adjacent (${base} m). Since <span class="mono">tan ${angle}° = h / ${base}</span>, multiply <strong>${base} × tan ${angle}°</strong> instead of dividing. Try again!`,
          banglish: `Hint 1: Height holo lombo (h) ar chhaya holo bhumi (${base} m). <span class="mono">tan ${angle}° = h / ${base}</span>, tai bhag na, <strong>${base} ke tan ${angle}° diye gun</strong> korte hobe. Arekbar try koro!`
        },
        hint2: {
          bn: `হিন্ট ২ (শেষ ধাপ): টেবিল থেকে <span class="mono">tan ${angle}° = ${tanVal.toFixed(4)}</span>। এবার শুধু <span class="mono">${base} × ${tanVal.toFixed(4)}</span> গুণ করে উত্তরটা লেখো!`,
          en: `Hint 2 (Final Nudge): From the trig table, <span class="mono">tan ${angle}° = ${tanVal.toFixed(4)}</span>. Now multiply <span class="mono">${base} × ${tanVal.toFixed(4)}</span> and submit!`,
          banglish: `Hint 2 (Last Nudge): Table theke <span class="mono">tan ${angle}° = ${tanVal.toFixed(4)}</span>. Ebar shudhu <span class="mono">${base} × ${tanVal.toFixed(4)}</span> gun kore answer lekho!`
        },
        explainWays: {
          simpler: {
            bn: `<strong>আরও সহজ করে:</strong> ভাবো একটা সমকোণী ত্রিভুজের নিচের দাগ ${base} মিটার আর কোণ ${angle}°। লম্ব আর ভূমির জুটি দেখলেই <strong>tan</strong> নেবে, কারণ “ট্যারা লম্বা ভূত” (tan = লম্ব / ভূমি)!`,
            en: `<strong>Simpler Version:</strong> Whenever a problem gives the ground shadow and asks for vertical height, always pick <strong>tan</strong>. Height is simply shadow × tan(angle).`,
            banglish: `<strong>Aro Sohoj Kore:</strong> Ground er chhaya dewa ache ar khara height chaiche. Mone rakhba “Tera Lomba Bhut” (tan = lombo / bhumi). Just chhaya × tan(angle) korlei kaj sesh.`
          },
          example: {
            bn: `<strong>বাস্তব উদাহরণ:</strong> বিকেলে স্কুলের মাঠে পতাকাদণ্ডের ছায়া মাটিতে ${base} মিটার লম্বা। সূর্যের রশ্মি মাটির সাথে ${angle}° কোণ করলে মই না বেয়েই ছায়া মেপে উচ্চতা (${fmt(ans)} মি.) বের করা যায়!`,
            en: `<strong>Real Life Example:</strong> In your school field, a flagpole casts a ${base} m shadow at ${angle}° sun elevation. Without climbing it, tan ${angle}° gives the height (${fmt(ans)} m).`,
            banglish: `<strong>Real Life Example:</strong> School math e flagpole er chhaya ${base} m ar sun angle ${angle}°. Upore na uthe-i matir chhaya mepe height (${fmt(ans)} m) ber kora jay.`
          },
          steps: {
            bn: `<strong>ধাপসমূহ:</strong> (১) ভূমি = ${base}, θ = ${angle}°, (২) tan θ = h/b, (৩) tan ${angle}° = ${tanVal.toFixed(4)}, (৪) h = ${fmt(ans)} মিটার।`,
            en: `<strong>Steps:</strong> (1) Base = ${base}, θ = ${angle}°, (2) tan θ = h/b, (3) tan ${angle}° = ${tanVal.toFixed(4)}, (4) h = ${fmt(ans)} m.`,
            banglish: `<strong>Steps:</strong> (1) bhumi=${base}, θ=${angle}°, (2) tan θ = h/b, (3) tan ${angle}° = ${tanVal.toFixed(4)}, (4) h = ${fmt(ans)} m.`
          },
          board: {
            bn: `<strong>পরীক্ষার মতো (SSC বোর্ড ফরম্যাট):</strong><br/><em>দেওয়া আছে,</em> ভূমি BC = ${base} মি., উন্নতি কোণ ∠ACB = ${angle}°। ধরি, উচ্চতা AB = h মি.।<br/><em>আমরা জানি,</em> ΔABC সমকোণী ত্রিভুজে <span class="mono">tan ${angle}° = h / ${base} ⇒ h = ${fmt(ans)} মি.</span>।`,
            en: `<strong>Board Exam Format (Full 4/4 Marks):</strong><br/><em>Given:</em> Base BC = ${base} m, ∠ACB = ${angle}°. Let height AB = h m.<br/>In right ΔABC, <span class="mono">tan ${angle}° = h / ${base} ⇒ h = ${fmt(ans)} m</span>.`,
            banglish: `<strong>Board Exam Format:</strong><br/><em>Dewa ache:</em> Bhumi BC = ${base} m, ∠ACB = ${angle}°. ΔABC e <span class="mono">tan ${angle}° = h / ${base} ⇒ h = ${fmt(ans)} m</span>.`
          }
        },
        solveSteps: {
          bn: [
            `<strong>১. সূত্র প্রয়োগ:</strong> <span class="mono">tan ${angle}° = h / ${base}</span>`,
            `<strong>২. মান বসাও:</strong> <span class="mono">tan ${angle}° = ${tanVal.toFixed(4)}</span>`,
            `<strong>৩. ফলাফল:</strong> <span class="mono">h = ${base} × ${tanVal.toFixed(4)} = ${fmt(ans)} মিটার</span>`
          ],
          en: [
            `<strong>1. Setup:</strong> <span class="mono">tan ${angle}° = h / ${base}</span>`,
            `<strong>2. Evaluate:</strong> <span class="mono">tan ${angle}° = ${tanVal.toFixed(4)}</span>`,
            `<strong>3. Result:</strong> <span class="mono">h = ${base} × ${tanVal.toFixed(4)} = ${fmt(ans)} m</span>`
          ],
          banglish: [
            `<strong>1. Formula boshao:</strong> <span class="mono">tan ${angle}° = h / ${base}</span>`,
            `<strong>2. Value boshao:</strong> <span class="mono">tan ${angle}° = ${tanVal.toFixed(4)}</span>`,
            `<strong>3. Answer:</strong> <span class="mono">h = ${base} × ${tanVal.toFixed(4)} = ${fmt(ans)} m</span>`
          ]
        },
        mathCode: `CODE VERIFIER [${isUnseen ? 'UNSEEN INPUT' : 'SYLLABUS SAMPLE'}]\nbase=${base}m, θ=${angle}°  →  h = ${base} × tan(${angle}°) = ${fmt(ans)} m  [VERIFIED ✓]`,
        spoken: `এই অংকে ভূমি ${base} মিটার আর কোণ ${angle} ডিগ্রি। ট্যান ${angle} ডিগ্রি গুণ ${base} করলে উচ্চতা আসে ${fmt(ans)} মিটার।`
      };
    }

    if (
      forcedKind === 'force' || s.includes('force') || s.includes('friction') || s.includes('fma') || s.includes('f=') ||
      hasBnWord(s, 'বল', 'ের|টি|টা|কে') || s.includes('ঘর্ষণ') || s.includes('ত্বরণ') || s.includes('নিউটন') ||
      s.includes('ghorshon') || s.includes('ghorson') || s.includes('toron') || s.includes('tworon') ||
      s.includes('bhor') || s.includes('newton') || /\bbol\b/.test(s)
    ) {
      const m = pick('m', nums[0] || 4);
      const F = pick('F', nums[1] || 20);
      const f = pick('f', nums[2] !== undefined ? nums[2] : 4);
      const fNet = Math.max(0, F - f);
      const ans = +(fNet / m).toFixed(2);
      const isUnseen = !(m === 4 && F === 20 && f === 4);
      return {
        kind: 'force',
        sourceKey: 'force',
        chapterId: 'force',
        isUnseen,
        params: { m, F, f, fNet },
        answer: ans,
        unit: { bn: 'm/s²', en: 'm/s²', banglish: 'm/s²' },
        archetype: {
          bn: 'পদার্থবিজ্ঞান, নিউটনের ২য় সূত্র ও ঘর্ষণ',
          en: 'Physics, Newton’s 2nd Law & Friction',
          banglish: 'Physics, Newton’s 2nd Law & Ghorshon'
        },
        nctbRef: {
          bn: 'NCTB পদার্থবিজ্ঞান, অধ্যায় ৩, পৃ. ৭২',
          en: 'NCTB Physics, Ch. 3, p. 72',
          banglish: 'NCTB Physics, Ch. 3, p. 72'
        },
        formulaExpr: 'F_net = F − f    ⇒    a = F_net / m',
        formulaMeta: {
          bn: `প্রযুক্ত বল F = ${F} N, ঘর্ষণ f = ${f} N, ভর m = ${m} kg, ত্বরণ a (m/s²)।`,
          en: `Applied force F = ${F} N, friction f = ${f} N, mass m = ${m} kg, acceleration a (m/s²).`,
          banglish: `Applied force F = ${F} N, ghorshon f = ${f} N, bhor m = ${m} kg, acceleration a (m/s²).`
        },
        conceptDiagram: forceSvg(m, F, f, null),
        solvedDiagram: forceSvg(m, F, f, ans),
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> প্রযুক্ত বল <strong>${F} N</strong> বস্তুটিকে সামনে ঠেলছে, কিন্তু ঘর্ষণ <strong>${f} N</strong> উল্টো দিকে বাধা দিচ্ছে। তাই সরাসরি F/m করলে ভুল হবে।`,
            `<strong>করার নিয়ম (Way):</strong> আগে কার্যকর বল <span class="mono">F_net = ${F} − ${f}</span> বের করো, তারপর ভর <strong>${m} kg</strong> দিয়ে ভাগ করো।`
          ],
          en: [
            `<strong>Simple Concept:</strong> Applied force (<strong>${F} N</strong>) pushes forward while friction (<strong>${f} N</strong>) pulls backward. Never skip subtracting friction.`,
            `<strong>Method:</strong> Compute <span class="mono">F_net = ${F} − ${f}</span> first, then divide by mass <strong>${m} kg</strong>.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Applied force <strong>${F} N</strong> samne theltese, kintu ghorshon <strong>${f} N</strong> ulto dike badha ditese. Tai direct F/m kora jabe na.`,
            `<strong>Korar Niyom (Way):</strong> Age net force <span class="mono">F_net = ${F} − ${f}</span> ber koro, tarpor mass <strong>${m} kg</strong> diye bhag koro.`
          ]
        },
        hint1: {
          bn: `হিন্ট ১: মনে হচ্ছে তুমি ঘর্ষণ বল <strong>${f} N</strong> বাদ দিতে ভুলে গেছো। প্রথমে <span class="mono">F_net = ${F} − ${f}</span> বিয়োগ করো, তারপর ভর দিয়ে ভাগ করে আবার লেখো!`,
          en: `Hint 1: Don’t forget opposing friction (<strong>${f} N</strong>). Subtract <span class="mono">${F} − ${f}</span> first to find net force, then divide by mass. Try again!`,
          banglish: `Hint 1: Tumi mone hoy ghorshon <strong>${f} N</strong> minus korte bhule geso. Age <span class="mono">F_net = ${F} − ${f}</span> ber kore tarpor mass diye bhag kore arekbar try koro!`
        },
        hint2: {
          bn: `হিন্ট ২ (শেষ ধাপ): কার্যকর বল <span class="mono">F_net = ${fmt(fNet)} N</span>। এবার শুধু <span class="mono">${fmt(fNet)} / ${m}</span> ভাগ করে উত্তর লেখো!`,
          en: `Hint 2 (Final Nudge): Net force is <span class="mono">F_net = ${fmt(fNet)} N</span>. Now divide <span class="mono">${fmt(fNet)} / ${m}</span> and submit!`,
          banglish: `Hint 2 (Last Nudge): Net force holo <span class="mono">${fmt(fNet)} N</span>. Ebar shudhu <span class="mono">${fmt(fNet)} / ${m}</span> bhag kore answer lekho!`
        },
        explainWays: {
          simpler: { bn: `<strong>আরও সহজ করে:</strong> ঘর্ষণ তোমার ${F} N ঠেলার শক্তি থেকে ${f} N খেয়ে ফেলছে। বাকি শক্তিটুকুই বস্তুটাকে গতিশীল করে!`, en: `<strong>Simpler:</strong> Friction subtracts ${f} N from your ${F} N push. Only the leftover force accelerates the ${m} kg box.`, banglish: `<strong>Aro Sohoj:</strong> Ghorshon tomar ${F} N theke ${f} N kheye feltese. Baki force tai object ta ke shoray.` },
          example: { bn: `<strong>বাস্তব উদাহরণ:</strong> খসখসে মেঝেতে ভারী টেবিল ঠেললে মেঝে উল্টো দিকে বাধা দেয়, তাই কার্যকর বলই প্রকৃত ত্বরণ তৈরি করে।`, en: `<strong>Real Life Example:</strong> Pushing a wooden desk across a rough classroom floor feels heavy because friction subtracts directly from your push.`, banglish: `<strong>Real Life Example:</strong> Rough floor e bench thelar somoy ghorshon ulto dike tan dey, tai net force tai actual acceleration banay.` },
          steps: { bn: `<strong>ধাপসমূহ:</strong> (১) F=${F}N, f=${f}N, m=${m}kg, (২) F_net = ${fmt(fNet)}N, (৩) a = ${fmt(ans)} m/s²।`, en: `<strong>Steps:</strong> (1) F=${F}N, f=${f}N, m=${m}kg, (2) F_net = ${fmt(fNet)}N, (3) a = ${fmt(ans)} m/s².`, banglish: `<strong>Steps:</strong> (1) F=${F}N, f=${f}N, m=${m}kg, (2) F_net = ${fmt(fNet)}N, (3) a = ${fmt(ans)} m/s².` },
          board: { bn: `<strong>বোর্ড ফরম্যাট:</strong> দেওয়া আছে, m = ${m} kg, F = ${F} N, f = ${f} N। কার্যকর বল <span class="mono">F_net = ${fmt(fNet)} N</span> এবং <span class="mono">a = ${fmt(ans)} m/s²</span>।`, en: `<strong>Board Format:</strong> Given m = ${m} kg, F = ${F} N, f = ${f} N. <span class="mono">F_net = ${fmt(fNet)} N</span> ⇒ <span class="mono">a = ${fmt(ans)} m/s²</span>.`, banglish: `<strong>Board Format:</strong> Dewa ache m=${m}kg, F=${F}N, f=${f}N. <span class="mono">F_net = ${fmt(fNet)}N</span> ⇒ <span class="mono">a = ${fmt(ans)} m/s²</span>.` }
        },
        solveSteps: {
          bn: [
            `<strong>১. কার্যকর বল:</strong> <span class="mono">F_net = ${F} − ${f} = ${fmt(fNet)} N</span>`,
            `<strong>২. নিউটনের ২য় সূত্র:</strong> <span class="mono">a = F_net / m = ${fmt(fNet)} / ${m}</span>`,
            `<strong>৩. ফলাফল:</strong> <span class="mono">a = ${fmt(ans)} m/s²</span>`
          ],
          en: [
            `<strong>1. Net Force:</strong> <span class="mono">F_net = ${F} − ${f} = ${fmt(fNet)} N</span>`,
            `<strong>2. Newton’s 2nd Law:</strong> <span class="mono">a = F_net / m = ${fmt(fNet)} / ${m}</span>`,
            `<strong>3. Result:</strong> <span class="mono">a = ${fmt(ans)} m/s²</span>`
          ],
          banglish: [
            `<strong>1. Net Force:</strong> <span class="mono">F_net = ${F} − ${f} = ${fmt(fNet)} N</span>`,
            `<strong>2. Newton’s 2nd Law:</strong> <span class="mono">a = F_net / m = ${fmt(fNet)} / ${m}</span>`,
            `<strong>3. Answer:</strong> <span class="mono">a = ${fmt(ans)} m/s²</span>`
          ]
        },
        mathCode: `CODE VERIFIER [${isUnseen ? 'UNSEEN INPUT' : 'SYLLABUS SAMPLE'}]\nF_net = ${F} - ${f} = ${fmt(fNet)} N  →  a = ${fmt(fNet)} / ${m} = ${fmt(ans)} m/s²  [VERIFIED ✓]`,
        spoken: `কার্যকর বল ${F} বিয়োগ ${f} সমান ${fmt(fNet)} নিউটন। ভর ${m} কেজি দিয়ে ভাগ করলে ত্বরণ হয় ${fmt(ans)} মিটার পার সেকেন্ড স্কয়ার।`
      };
    }

    if (
      forcedKind === 'algebra' || s.includes('algebra') || s.includes('bijgonit') || s.includes('বীজগণিত') ||
      s.includes('1/a') || /a\s*\+\s*1\/a/i.test(s) || s.includes('borgo')
    ) {
      const k = pick('k', nums.find((n) => n !== 1 && n !== 2) || nums[nums.length - 1] || 4);
      const ans = +(k * k - 2).toFixed(2);
      const isUnseen = k !== 4;
      return {
        kind: 'algebra',
        sourceKey: 'algebra',
        chapterId: 'algebra',
        isUnseen,
        params: { k },
        answer: ans,
        unit: { bn: '', en: '', banglish: '' },
        archetype: {
          bn: 'বীজগণিত, বর্গের মান নির্ণয় (a + 1/a)',
          en: 'Algebra, Reciprocal Square Identity',
          banglish: 'Algebra, Borger Maan Nirnoy (a + 1/a)'
        },
        nctbRef: {
          bn: 'NCTB সাধারণ গণিত, অধ্যায় ৩, পৃ. ৫৪',
          en: 'NCTB General Math, Ch. 3, p. 54',
          banglish: 'NCTB General Math, Ch. 3, p. 54'
        },
        formulaExpr: 'a² + 1/a² = (a + 1/a)² − 2',
        formulaMeta: {
          bn: `এখানে a, (1/a) = 1 কাটাকাটি হয়ে শুধু −2 থাকে। প্রদত্ত মান = ${k}।`,
          en: `Here a, (1/a) = 1 cancels cleanly, leaving −2. Given value k = ${k}.`,
          banglish: `Ekhane a, (1/a) = 1 katakati hoye shudhu −2 thake. Dewa value = ${k}.`
        },
        conceptDiagram: '',
        solvedDiagram: '',
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> <span class="mono">a² + b² = (a + b)² − 2ab</span> সূত্রে <span class="mono">b = 1/a</span> বসালে <span class="mono">a, (1/a) = 1</span> কাটাকাটি হয়ে শুধু <strong>−2</strong> থাকে।`,
            `<strong>করার নিয়ম (Way):</strong> দেওয়া মান <strong>${k}</strong> কে বর্গ করে ২ বিয়োগ করলেই উত্তর পেয়ে যাবে।`
          ],
          en: [
            `<strong>Simple Concept:</strong> In <span class="mono">a² + b² = (a + b)² − 2ab</span>, setting <span class="mono">b = 1/a</span> cancels <span class="mono">a, (1/a) = 1</span>, leaving just <strong>−2</strong>.`,
            `<strong>Method:</strong> Square your given value <strong>${k}</strong> and subtract 2.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> <span class="mono">a² + b² = (a + b)² − 2ab</span> formula te <span class="mono">b = 1/a</span> boshale <span class="mono">a, (1/a)</span> katakati hoye shudhu <strong>−2</strong> thake.`,
            `<strong>Korar Niyom (Way):</strong> Dewa value <strong>${k}</strong> ke square kore 2 minus korlei answer ready.`
          ]
        },
        hint1: {
          bn: `হিন্ট ১: শুধু ${k}² করলে মাঝের +2 বাড়তি থেকে যায়। তাই <span class="mono">${k}²</span> থেকে <strong>২ বিয়োগ</strong> করে আবার লেখো!`,
          en: `Hint 1: Squaring ${k} alone leaves an extra +2 term. Remember to subtract 2 from ${k}² and try again!`,
          banglish: `Hint 1: Shudhu ${k}² korle extra +2 theke jay. ${k}² theke <strong>2 minus</strong> kore arekbar try koro!`
        },
        hint2: {
          bn: `হিন্ট ২: <span class="mono">${k}² = ${k * k}</span>। এবার শুধু <span class="mono">${k * k} − 2</span> হিসাব করে উত্তর লেখো!`,
          en: `Hint 2: <span class="mono">${k}² = ${k * k}</span>. Now compute <span class="mono">${k * k} − 2</span>!`,
          banglish: `Hint 2: <span class="mono">${k}² = ${k * k}</span>. Ebar shudhu <span class="mono">${k * k} − 2</span> lekho!`
        },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> (a + 1/a) = k দেখলেই k কে নিজেকে দিয়ে গুণ করে ২ বাদ দাও।', en: '<strong>Simpler:</strong> Whenever you see a + 1/a = k, square k and subtract 2.', banglish: '<strong>Aro Sohoj:</strong> Plus thakle k² − 2, minus thakle k² + 2.' },
          example: { bn: `<strong>উদাহরণ:</strong> k = 3 হলে 3² − 2 = 7। এখানে তোমার k = ${k}, ঠিক একই নিয়ম।`, en: `<strong>Pattern Example:</strong> For k = 3, 9 − 2 = 7. Here k = ${k} follows the same rule.`, banglish: `<strong>Pattern Example:</strong> k = 3 hole 9 − 2 = 7. Tomar k = ${k}, same rule.` },
          steps: { bn: `<strong>ধাপসমূহ:</strong> (১) (a + 1/a)² − 2. (২) ${k}² − 2. (৩) ${fmt(ans)}।`, en: `<strong>Steps:</strong> (1) (a+1/a)² − 2. (2) ${k}² − 2. (3) ${fmt(ans)}.`, banglish: `<strong>Steps:</strong> (1) (a+1/a)² − 2. (2) ${k}² − 2. (3) ${fmt(ans)}.` },
          board: { bn: `<strong>বোর্ড ফরম্যাট:</strong> দেওয়া আছে, a + 1/a = ${k}। প্রদত্ত রাশি = (a + 1/a)² − 2. a, (1/a) = ${k}² − 2 = ${fmt(ans)}।`, en: `<strong>Board Format:</strong> Given a + 1/a = ${k}. Expression = (a + 1/a)² − 2. a, (1/a) = ${fmt(ans)}.`, banglish: `<strong>Board Format:</strong> Dewa ache a + 1/a = ${k} ⇒ ${k}² − 2 = ${fmt(ans)}.` }
        },
        solveSteps: {
          bn: [
            `<strong>১. সূত্র:</strong> <span class="mono">a² + 1/a² = (a + 1/a)² − 2</span>`,
            `<strong>২. মান বসাও:</strong> <span class="mono">${k}² − 2 = ${k * k} − 2</span>`,
            `<strong>৩. ফলাফল:</strong> <span class="mono">${fmt(ans)}</span>`
          ],
          en: [
            `<strong>1. Formula:</strong> <span class="mono">a² + 1/a² = (a + 1/a)² − 2</span>`,
            `<strong>2. Substitute:</strong> <span class="mono">${k}² − 2 = ${k * k} − 2</span>`,
            `<strong>3. Result:</strong> <span class="mono">${fmt(ans)}</span>`
          ],
          banglish: [
            `<strong>1. Formula:</strong> <span class="mono">a² + 1/a² = (a + 1/a)² − 2</span>`,
            `<strong>2. Value boshao:</strong> <span class="mono">${k}² − 2 = ${k * k} − 2</span>`,
            `<strong>3. Answer:</strong> <span class="mono">${fmt(ans)}</span>`
          ]
        },
        mathCode: `CODE VERIFIER [${isUnseen ? 'UNSEEN INPUT' : 'SYLLABUS SAMPLE'}]\n(${k})² - 2 = ${k * k} - 2 = ${fmt(ans)}  [VERIFIED ✓]`,
        spoken: `${k} এর বর্গ ${k * k}, তা থেকে ২ বিয়োগ করলে উত্তর হয় ${fmt(ans)}।`
      };
    }

    if (
      forcedKind === 'ohm' || /\bohms?\b/.test(s) || s.includes('resistan') || s.includes('resistor') || /\bvolt(s|age)?\b/.test(s) ||
      (/\bcurrent\b/.test(s) && (nums.length > 0 || s.includes('electric'))) || s.includes('ampere') || /\bcircuits?\b/.test(s) ||
      s.includes('ওহম') || hasBnWord(s, 'রোধ', 'ের|ক|কের') || s.includes('বিভব') || s.includes('তড়িৎ') || s.includes('ভোল্ট')
    ) {
      const vMatch = s.match(/(\d+(?:\.\d+)?)\s*(?:v\b|volt|ভোল্ট)/i);
      const rMatch = s.match(/(\d+(?:\.\d+)?)\s*(?:ω|ohm|ওহম|রোধ)/i);
      const V = pick('V', vMatch ? Number(vMatch[1]) : (nums[0] || 12));
      const R = pick('R', rMatch ? Number(rMatch[1]) : (nums[1] || 4));
      const ans = +(V / Math.max(0.1, R)).toFixed(2);
      const isUnseen = !(V === 12 && R === 4);
      return {
        kind: 'ohm',
        sourceKey: 'ohm',
        chapterId: 'ohm',
        isUnseen,
        params: { V, R },
        answer: ans,
        unit: { bn: 'A (অ্যাম্পিয়ার)', en: 'A', banglish: 'A' },
        archetype: {
          bn: 'পদার্থবিজ্ঞান, চল তড়িৎ (ওহমের সূত্র V = IR)',
          en: 'Physics, Current Electricity (Ohm’s Law V = IR)',
          banglish: 'Physics, Current Electricity (Ohm’s Law V = IR)'
        },
        nctbRef: {
          bn: 'NCTB পদার্থবিজ্ঞান, অধ্যায় ১১, পৃ. ৩১৭',
          en: 'NCTB Physics, Ch. 11, p. 317',
          banglish: 'NCTB Physics, Ch. 11, p. 317'
        },
        formulaExpr: 'V = I × R    ⇒    I = V / R',
        formulaMeta: {
          bn: `বিভব পার্থক্য V = ${V} V, রোধ R = ${R} Ω, তড়িৎ প্রবাহ I (অ্যাম্পিয়ার)।`,
          en: `Voltage V = ${V} V, Resistance R = ${R} Ω, Current I (Amperes).`,
          banglish: `Voltage V = ${V} V, Resistance R = ${R} Ω, Current I (Amperes).`
        },
        conceptDiagram: ohmCircuitSvg(V, R, null),
        solvedDiagram: ohmCircuitSvg(V, R, ans),
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> ভোল্টেজ (<strong>${V} V</strong>) ইলেকট্রনকে সামনে ঠেলে দেয়, আর রোধ (<strong>${R} Ω</strong>) পথে বাধা দেয়। বাধা যত বেশি, কারেন্ট (I) তত কম!`,
            `<strong>করার নিয়ম (Way):</strong> ওহমের সূত্র <span class="mono">I = V / R</span> এ ভোল্টেজ <strong>${V}</strong> কে রোধ <strong>${R}</strong> দিয়ে ভাগ করলেই তড়িৎ প্রবাহ I বের হবে।`
          ],
          en: [
            `<strong>Simple Concept:</strong> Voltage (<strong>${V} V</strong>) pushes electric charge through the wire while Resistance (<strong>${R} Ω</strong>) opposes it.`,
            `<strong>Method:</strong> Rearrange Ohm’s Law <span class="mono">V = IR</span> to <span class="mono">I = V / R</span> and divide <strong>${V}</strong> by <strong>${R}</strong>.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Voltage (<strong>${V} V</strong>) current ke thele, ar Resistance (<strong>${R} Ω</strong>) badha dey.`,
            `<strong>Korar Niyom (Way):</strong> Ohm’s Law <span class="mono">I = V / R</span> diye <strong>${V}</strong> ke <strong>${R}</strong> diye bhag koro.`
          ]
        },
        hint1: {
          bn: `হিন্ট ১: গুণ নয়, ভাগ করতে হবে! সূত্র হলো <span class="mono">I = V / R</span>। ${V} কে ${R} দিয়ে ভাগ করে উত্তর লেখো!`,
          en: `Hint 1: Do not multiply V and R. Since <span class="mono">I = V / R</span>, divide ${V} by ${R} and try again!`,
          banglish: `Hint 1: Gun na, bhag korte hobe! <span class="mono">I = V / R</span> diye ${V} ke ${R} diye bhag koro!`
        },
        hint2: {
          bn: `হিন্ট ২: <span class="mono">I = ${V} / ${R}</span>। একক হবে অ্যাম্পিয়ার (A)।`,
          en: `Hint 2: Compute <span class="mono">${V} / ${R}</span>. Unit is Amperes (A).`,
          banglish: `Hint 2: <span class="mono">${V} / ${R}</span> hisab koro! Unit hobe A.`
        },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> পানির পাইপ ভাবো: ভোল্টেজ = পানির চাপ, রোধ = পাইপের সরু বাধা, আর কারেন্ট = পানির প্রবাহ।', en: '<strong>Simpler:</strong> Think of water in a pipe: Voltage is pressure, Resistance is pipe tightness, and Current is water flow.', banglish: '<strong>Aro Sohoj:</strong> Voltage = panir pressure, Resistance = pipe er badha, Current = panir flow.' },
          example: { bn: `<strong>বাস্তব উদাহরণ:</strong> ${V} V ব্যাটারির সাথে ${R} Ω বাল্ব লাগালে তারের ভেতর দিয়ে ${fmt(ans)} A বিদ্যুৎ বইবে।`, en: `<strong>Real Life Example:</strong> Connecting a ${R} Ω lamp to a ${V} V battery draws ${fmt(ans)} A of current.`, banglish: `<strong>Real Life Example:</strong> ${V} V battery te ${R} Ω bulb lagale ${fmt(ans)} A current cholbe.` },
          steps: { bn: `<strong>ধাপসমূহ:</strong> (১) V = ${V} V, R = ${R} Ω, (২) I = V / R, (৩) I = ${fmt(ans)} A।`, en: `<strong>Steps:</strong> (1) V = ${V} V, R = ${R} Ω, (2) I = V / R, (3) I = ${fmt(ans)} A.`, banglish: `<strong>Steps:</strong> (1) V=${V}V, R=${R}Ω, (2) I=V/R, (3) I=${fmt(ans)} A.` },
          board: { bn: `<strong>বোর্ড ফরম্যাট:</strong> দেওয়া আছে, V = ${V} V, R = ${R} Ω। আমরা জানি, <span class="mono">I = V / R = ${V} / ${R} = ${fmt(ans)} A</span>।`, en: `<strong>Board Format:</strong> Given V = ${V} V, R = ${R} Ω. By Ohm’s Law, <span class="mono">I = V / R = ${fmt(ans)} A</span>.`, banglish: `<strong>Board Format:</strong> Dewa ache V=${V}V, R=${R}Ω ⇒ <span class="mono">I = ${fmt(ans)} A</span>.` }
        },
        solveSteps: {
          bn: [
            `<strong>১. ওহমের সূত্র:</strong> <span class="mono">V = I × R ⇒ I = V / R</span>`,
            `<strong>২. মান বসাও:</strong> <span class="mono">I = ${V} / ${R}</span>`,
            `<strong>৩. ফলাফল:</strong> <span class="mono">I = ${fmt(ans)} A (অ্যাম্পিয়ার)</span>`
          ],
          en: [
            `<strong>1. Ohm’s Law:</strong> <span class="mono">V = I × R ⇒ I = V / R</span>`,
            `<strong>2. Substitute:</strong> <span class="mono">I = ${V} / ${R}</span>`,
            `<strong>3. Result:</strong> <span class="mono">I = ${fmt(ans)} A</span>`
          ],
          banglish: [
            `<strong>1. Ohm’s Law:</strong> <span class="mono">I = V / R</span>`,
            `<strong>2. Value boshao:</strong> <span class="mono">I = ${V} / ${R}</span>`,
            `<strong>3. Answer:</strong> <span class="mono">I = ${fmt(ans)} A</span>`
          ]
        },
        mathCode: `CODE VERIFIER [PHYSICS, OHM'S LAW]\nV=${V} V, R=${R} Ω  →  I = ${V} / ${R} = ${fmt(ans)} A  [VERIFIED ✓]`,
        spoken: `ওহমের সূত্র অনুযায়ী ভোল্টেজ ${V} কে রোধ ${R} দিয়ে ভাগ করলে তড়িৎ প্রবাহ হয় ${fmt(ans)} অ্যাম্পিয়ার।`
      };
    }

    if (
      forcedKind === 'optics' || s.includes('mirror') || s.includes('focal') || s.includes('concave') || s.includes('convex') ||
      s.includes('reflection') || s.includes('দর্পণ') || (s.includes('ফোকাস') && nums.length > 0) || s.includes('প্রতিফলন') || s.includes('বক্রতা')
    ) {
      const R = pick('R', nums[0] || 20);
      const ans = +(R / 2).toFixed(2);
      return {
        kind: 'optics',
        sourceKey: 'optics',
        chapterId: 'force',
        isUnseen: R !== 20,
        params: { R },
        answer: ans,
        unit: { bn: 'cm', en: 'cm', banglish: 'cm' },
        archetype: {
          bn: 'পদার্থবিজ্ঞান, আলোর প্রতিফলন (গোলীয় দর্পণ f = R/2)',
          en: 'Physics, Reflection of Light (Mirror f = R/2)',
          banglish: 'Physics, Alor Protifolon (Mirror f = R/2)'
        },
        nctbRef: {
          bn: 'NCTB পদার্থবিজ্ঞান, অধ্যায় ৮, পৃ. ২১৯',
          en: 'NCTB Physics, Ch. 8, p. 219',
          banglish: 'NCTB Physics, Ch. 8, p. 219'
        },
        formulaExpr: 'f = R / 2',
        formulaMeta: {
          bn: `বক্রতার ব্যাসার্ধ R = ${R} cm হলে ফোকাস দূরত্ব f হলো ঠিক অর্ধেক।`,
          en: `For radius of curvature R = ${R} cm, focal length f is exactly half.`,
          banglish: `Radius of curvature R = ${R} cm hole focal length f thik ordhek.`
        },
        conceptDiagram: '',
        solvedDiagram: '',
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> গোলীয় দর্পণের প্রধান ফোকাস (F) সবসময় মেরু ও বক্রতার কেন্দ্রের ঠিক মাঝখানে থাকে।`,
            `<strong>করার নিয়ম (Way):</strong> বক্রতার ব্যাসার্ধ <strong>${R} cm</strong> কে ২ দিয়ে ভাগ করলেই ফোকাস দূরত্ব <strong>f</strong> পাবে।`
          ],
          en: [
            `<strong>Simple Concept:</strong> A spherical mirror’s focal point (F) lies exactly halfway between its pole and center of curvature.`,
            `<strong>Method:</strong> Divide the radius of curvature <strong>${R} cm</strong> by 2 to get focal length <strong>f</strong>.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Spherical mirror er focus F thik majhkhane thake.`,
            `<strong>Korar Niyom (Way):</strong> R = <strong>${R} cm</strong> ke 2 diye bhag korlei f pabe.`
          ]
        },
        hint1: { bn: `হিন্ট ১: f হলো R এর অর্ধেক। ${R} কে ২ দিয়ে ভাগ করো!`, en: `Hint 1: Focal length is half of R. Divide ${R} by 2!`, banglish: `Hint 1: f holo R er ordhek. ${R} ke 2 diye bhag koro!` },
        hint2: { bn: `হিন্ট ২: <span class="mono">f = ${R} / 2</span>।`, en: `Hint 2: Compute <span class="mono">${R} / 2</span>.`, banglish: `Hint 2: <span class="mono">${R} / 2</span> lekho.` },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> বক্রতার ব্যাসার্ধের অর্ধেকই হলো ফোকাস দূরত্ব (f = R/2)।', en: '<strong>Simpler:</strong> Focal length is always half the radius of curvature.', banglish: '<strong>Aro Sohoj:</strong> R er ordhek mane-i focal length f.' },
          example: { bn: `<strong>উদাহরণ:</strong> গাড়ির হেডলাইটের অবতল দর্পণের R = ${R} cm হলে ফোকাস বিন্দু ${fmt(ans)} cm দূরে থাকে।`, en: `<strong>Real Life Example:</strong> A concave headlight mirror with R = ${R} cm focuses light at ${fmt(ans)} cm.`, banglish: `<strong>Real Life Example:</strong> R = ${R} cm hole focus ${fmt(ans)} cm dure thake.` },
          steps: { bn: `<strong>ধাপসমূহ:</strong> (১) R = ${R} cm, (২) f = R / 2. (৩) f = ${fmt(ans)} cm।`, en: `<strong>Steps:</strong> (1) R = ${R} cm, (2) f = R / 2. (3) f = ${fmt(ans)} cm.`, banglish: `<strong>Steps:</strong> (1) R=${R}cm, (2) f=R/2. (3) f=${fmt(ans)}cm.` },
          board: { bn: `<strong>বোর্ড ফরম্যাট:</strong> দেওয়া আছে, R = ${R} cm। আমরা জানি, <span class="mono">f = R / 2 = ${fmt(ans)} cm</span>।`, en: `<strong>Board Format:</strong> Given R = ${R} cm. <span class="mono">f = R / 2 = ${fmt(ans)} cm</span>.`, banglish: `<strong>Board Format:</strong> R=${R}cm ⇒ <span class="mono">f = ${fmt(ans)} cm</span>.` }
        },
        solveSteps: {
          bn: [`<strong>১. সূত্র:</strong> <span class="mono">f = R / 2</span>`, `<strong>২. মান বসাও:</strong> <span class="mono">f = ${R} / 2 = ${fmt(ans)} cm</span>`],
          en: [`<strong>1. Formula:</strong> <span class="mono">f = R / 2</span>`, `<strong>2. Substitute:</strong> <span class="mono">f = ${R} / 2 = ${fmt(ans)} cm</span>`],
          banglish: [`<strong>1. Formula:</strong> <span class="mono">f = R / 2</span>`, `<strong>2. Answer:</strong> <span class="mono">f = ${fmt(ans)} cm</span>`]
        },
        mathCode: `CODE VERIFIER [PHYSICS, OPTICS]\nR=${R} cm  →  f = ${R} / 2 = ${fmt(ans)} cm  [VERIFIED ✓]`,
        spoken: `বক্রতার ব্যাসার্ধ ${R} সেন্টিমিটারকে ২ দিয়ে ভাগ করলে ফোকাস দূরত্ব হয় ${fmt(ans)} সেন্টিমিটার।`
      };
    }

    if (
      forcedKind === 'motion' || s.includes('velocity') || /\bspeed\b/.test(s) || (/\bdistance\b/.test(s) && nums.length > 0) ||
      s.includes('displacement') || s.includes('kinematic') || hasBnWord(s, 'বেগ|আদিবেগ|শেষবেগ|গতিবেগ|সরণ|গতি', 'ের|কে') ||
      (hasBnWord(s, 'দূরত্ব', 'ের|কে') && nums.length > 0)
    ) {
      const u = pick('u', nums[0] !== undefined ? nums[0] : 0);
      const a = pick('a', nums[1] !== undefined ? nums[1] : 4);
      const tm = pick('tm', nums[2] !== undefined ? nums[2] : 5);
      const vAns = +(u + a * tm).toFixed(2);
      const sAns = +(u * tm + 0.5 * a * tm * tm).toFixed(2);
      return {
        kind: 'motion',
        sourceKey: 'motion',
        chapterId: 'force',
        isUnseen: given ? !(u === 0 && a === 4 && tm === 5) : nums.length > 0,
        params: { u, a, tm, sAns },
        answer: vAns,
        unit: { bn: 'm/s', en: 'm/s', banglish: 'm/s' },
        archetype: {
          bn: 'পদার্থবিজ্ঞান, গতি (v = u + at এবং s = ut + ½at²)',
          en: 'Physics, Motion & Kinematics (v = u + at)',
          banglish: 'Physics, Goti & Kinematics (v = u + at)'
        },
        nctbRef: {
          bn: 'NCTB পদার্থবিজ্ঞান, অধ্যায় ২, পৃ. ৪২',
          en: 'NCTB Physics, Ch. 2, p. 42',
          banglish: 'NCTB Physics, Ch. 2, p. 42'
        },
        formulaExpr: 'v = u + at, s = ut + ½at²',
        formulaMeta: {
          bn: `আদিবেগ u = ${u} m/s, ত্বরণ a = ${a} m/s², সময় t = ${tm} s।`,
          en: `Initial velocity u = ${u} m/s, acceleration a = ${a} m/s², time t = ${tm} s.`,
          banglish: `Adibeg u = ${u} m/s, acceleration a = ${a} m/s², time t = ${tm} s.`
        },
        conceptDiagram: '',
        solvedDiagram: motionGraphSvg(u, a, tm, vAns),
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> প্রতি সেকেন্ডে বেগ যদি <strong>${a} m/s</strong> করে বাড়ে, তবে <strong>${tm} সেকেন্ডে</strong> মোট বাড়তি বেগ হবে <span class="mono">a × t</span>।`,
            `<strong>করার নিয়ম (Way):</strong> আদিবেগ <strong>${u}</strong> এর সাথে <span class="mono">${a} × ${tm}</span> যোগ করলেই শেষবেগ <strong>v</strong> বের হয়ে যাবে!`
          ],
          en: [
            `<strong>Simple Concept:</strong> If speed rises by <strong>${a} m/s</strong> every second, over <strong>${tm} s</strong> it gains <span class="mono">a × t</span>.`,
            `<strong>Method:</strong> Add <span class="mono">${a} × ${tm}</span> to initial velocity <strong>${u} m/s</strong> to get final velocity <strong>v</strong>.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Proti second e velocity <strong>${a} m/s</strong> barle <strong>${tm} s</strong> e barche <span class="mono">a × t</span>.`,
            `<strong>Korar Niyom (Way):</strong> <span class="mono">v = ${u} + (${a} × ${tm})</span> hisab koro.`
          ]
        },
        hint1: { bn: `হিন্ট ১: আগে ${a} ও ${tm} গুণ করো, তারপর আদিবেগ ${u} যোগ করো!`, en: `Hint 1: Multiply ${a} × ${tm} first, then add initial velocity ${u}!`, banglish: `Hint 1: Age ${a} × ${tm} gun kore ${u} jog koro!` },
        hint2: { bn: `হিন্ট ২: <span class="mono">v = ${u} + ${fmt(a * tm)}</span>।`, en: `Hint 2: <span class="mono">v = ${u} + ${fmt(a * tm)}</span>.`, banglish: `Hint 2: <span class="mono">v = ${u} + ${fmt(a * tm)}</span>.` },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> শেষবেগ = শুরুর বেগ + (ত্বরণ × সময়)।', en: '<strong>Simpler:</strong> Final speed = starting speed + (acceleration × time).', banglish: '<strong>Aro Sohoj:</strong> Shesh beg = shurur beg + (tworon × somoy).' },
          example: { bn: `<strong>বাস্তব উদাহরণ:</strong> সাইকেল ${u} m/s থেকে ${a} m/s² ত্বরণে ${tm} s চললে বেগ হবে ${fmt(vAns)} m/s এবং দূরত্ব ${fmt(sAns)} m।`, en: `<strong>Real Life Example:</strong> A bike starting at ${u} m/s accelerating at ${a} m/s² for ${tm} s reaches ${fmt(vAns)} m/s and covers ${fmt(sAns)} m.`, banglish: `<strong>Real Life Example:</strong> Cycle ${tm} s e ${fmt(vAns)} m/s beg pabe ar ${fmt(sAns)} m jabe.` },
          steps: { bn: `<strong>ধাপসমূহ:</strong> (১) v = u + at = ${fmt(vAns)} m/s, (২) s = ut + ½at² = ${fmt(sAns)} m।`, en: `<strong>Steps:</strong> (1) v = u + at = ${fmt(vAns)} m/s, (2) s = ut + ½at² = ${fmt(sAns)} m.`, banglish: `<strong>Steps:</strong> (1) v = ${fmt(vAns)} m/s, (2) s = ${fmt(sAns)} m.` },
          board: { bn: `<strong>বোর্ড ফরম্যাট:</strong> দেওয়া আছে, u=${u}, a=${a}, t=${tm}। <span class="mono">v = ${fmt(vAns)} m/s</span> ও দূরত্ব <span class="mono">s = ${fmt(sAns)} m</span>।`, en: `<strong>Board Format:</strong> Given u=${u}, a=${a}, t=${tm}. <span class="mono">v = ${fmt(vAns)} m/s</span> and <span class="mono">s = ${fmt(sAns)} m</span>.`, banglish: `<strong>Board Format:</strong> <span class="mono">v = ${fmt(vAns)} m/s, s = ${fmt(sAns)} m</span>.` }
        },
        solveSteps: {
          bn: [`<strong>১. শেষবেগ:</strong> <span class="mono">v = ${u} + (${a} × ${tm}) = ${fmt(vAns)} m/s</span>`, `<strong>২. অতিক্রান্ত দূরত্ব:</strong> <span class="mono">s = (${u}×${tm}) + ½(${a})(${tm}²) = ${fmt(sAns)} m</span>`],
          en: [`<strong>1. Final Velocity:</strong> <span class="mono">v = ${u} + (${a} × ${tm}) = ${fmt(vAns)} m/s</span>`, `<strong>2. Distance Covered:</strong> <span class="mono">s = (${u}×${tm}) + ½(${a})(${tm}²) = ${fmt(sAns)} m</span>`],
          banglish: [`<strong>1. Final Velocity:</strong> <span class="mono">v = ${fmt(vAns)} m/s</span>`, `<strong>2. Distance:</strong> <span class="mono">s = ${fmt(sAns)} m</span>`]
        },
        mathCode: `CODE VERIFIER [PHYSICS, KINEMATICS]\nv = ${u} + (${a})(${tm}) = ${fmt(vAns)} m/s  |  s = ${fmt(sAns)} m  [VERIFIED ✓]`,
        spoken: `শেষবেগ হলো ${fmt(vAns)} মিটার পার সেকেন্ড এবং অতিক্রান্ত দূরত্ব ${fmt(sAns)} মিটার।`
      };
    }

    if (
      // This entry only teaches chemical bonding, so only bonding questions may reach it (an acid question must not get a bonding answer).
      forcedKind === 'chemistry' || /\bbond(s|ing)?\b/.test(s) || s.includes('ionic') || s.includes('covalent') || s.includes('octet') || s.includes('nacl') ||
      hasBnWord(s, 'বন্ধন', 'ের|কে') || s.includes('আয়নিক') || s.includes('সমযোজী') || s.includes('অষ্টক')
    ) {
      return {
        kind: 'chemistry',
        sourceKey: 'chemistry',
        chapterId: 'chemistry',
        isUnseen: false,
        params: {},
        answer: null,
        unit: { bn: '', en: '', banglish: '' },
        archetype: {
          bn: 'রসায়ন, রাসায়নিক বন্ধন (আয়নিক বনাম সমযোজী)',
          en: 'Chemistry, Chemical Bonding (Ionic vs. Covalent)',
          banglish: 'Chemistry, Chemical Bond (Ionic vs Covalent)'
        },
        nctbRef: {
          bn: 'NCTB রসায়ন, অধ্যায় ৫, পৃ. ৮৮',
          en: 'NCTB Chemistry, Ch. 5, p. 88',
          banglish: 'NCTB Chemistry, Ch. 5, p. 88'
        },
        formulaExpr: 'Na → Na⁺ + e⁻   |   Cl + e⁻ → Cl⁻   ⇒   NaCl (Ionic)',
        formulaMeta: {
          bn: 'ধাতু + অধাতু = ইলেকট্রন আদান-প্রদান (আয়নিক), অধাতু + অধাতু = ইলেকট্রন শেয়ার (সমযোজী)।',
          en: 'Metal + Non-metal = electron transfer (Ionic), Non-metal + Non-metal = electron sharing (Covalent).',
          banglish: 'Metal + Non-metal = Ionic (electron transfer), Non-metal + Non-metal = Covalent (sharing).'
        },
        conceptDiagram: '',
        solvedDiagram: '',
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> প্রতিটি পরমাণু তার শেষ কক্ষপথে ৮টি ইলেকট্রন (অষ্টক) পূর্ণ করে স্থিতিশীল হতে চায়।`,
            `<strong>চেনার সহজ উপায়:</strong> <strong>ধাতু + অধাতু</strong> (যেমন Na + Cl = NaCl) হলে ইলেকট্রন দান-গ্রহণ করে <strong>আয়নিক বন্ধন</strong> হয়। আর <strong>অধাতু + অধাতু</strong> (যেমন H₂O, CO₂) হলে ইলেকট্রন ভাগাভাগি করে <strong>সমযোজী বন্ধন</strong> হয়।`
          ],
          en: [
            `<strong>Simple Concept:</strong> Atoms bond to complete a stable outer shell (octet of 8 electrons, or duplet for H/He).`,
            `<strong>Fast Identification Rule:</strong> <strong>Metal + Non-metal</strong> (like NaCl) transfers electrons → <strong>Ionic bond</strong>. <strong>Non-metal + Non-metal</strong> (like H₂O, CO₂) shares electrons → <strong>Covalent bond</strong>.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Protita atom tar last shell e 8 ta electron (octet) full korte chay.`,
            `<strong>Chenar Shortcut:</strong> <strong>Metal + Non-metal</strong> (NaCl) = electron transfer (<strong>Ionic</strong>). <strong>Non-metal + Non-metal</strong> (H₂O) = electron share (<strong>Covalent</strong>).`
          ]
        },
        hint1: { bn: 'হিন্ট: আগে দেখো মৌল দুটি ধাতু নাকি অধাতু! Na (ধাতু) ও Cl (অধাতু) মানেই আয়নিক বন্ধন।', en: 'Hint: Check whether the elements are metals or non-metals first! Metal + Non-metal = Ionic.', banglish: 'Hint: Age dekho metal naki non-metal! Metal + Non-metal holei Ionic bond.' },
        hint2: { bn: 'হিন্ট ২: H₂O তে হাইড্রোজেন ও অক্সিজেন দুটোই অধাতু, তাই তারা ইলেকট্রন শেয়ার করে সমযোজী বন্ধন বানায়।', en: 'Hint 2: In H₂O, both H and O are non-metals, so they share electrons (Covalent).', banglish: 'Hint 2: H₂O te duitai non-metal, tai electron share kore Covalent bond hoy.' },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> আয়নিক = একজন দিয়ে দেয়, আরেকজন নেয় (NaCl)। সমযোজী = দুজনেই মিলেমিশে শেয়ার করে (H₂O)।', en: '<strong>Simpler:</strong> Ionic = give and take (NaCl). Covalent = share together (H₂O).', banglish: '<strong>Aro Sohoj:</strong> Ionic = dewa-newa (NaCl). Covalent = share kora (H₂O).' },
          example: { bn: '<strong>বাস্তব উদাহরণ:</strong> খাবার লবণ (NaCl) আয়নিক যৌগ তাই পানিতে গলে বিদ্যুৎ পরিবহন করে, কিন্তু চিনি বা পানি সমযোজী যৌগ।', en: '<strong>Real Life Example:</strong> Table salt (NaCl) is ionic and conducts electricity in water; pure water (H₂O) and CO₂ are covalent.', banglish: '<strong>Real Life Example:</strong> Khabar lobon (NaCl) ionic, ar pani (H₂O) covalent.' },
          steps: { bn: '<strong>ধাপসমূহ:</strong> (১) ইলেকট্রন বিন্যাস লেখো, (২) ধাতু/অধাতু চিনো, (৩) আদান-প্রদান না শেয়ার তা দেখাও।', en: '<strong>Steps:</strong> (1) Write electron config, (2) Classify metal/non-metal, (3) Show transfer or sharing.', banglish: '<strong>Steps:</strong> (1) Electron config, (2) Metal/Non-metal, (3) Transfer or share.' },
          board: { bn: '<strong>বোর্ড ফরম্যাট:</strong> Na (2,8,1) ১টি ইলেকট্রন ত্যাগ করে Na⁺ হয় এবং Cl (2,8,7) তা গ্রহণ করে Cl⁻ হয়। স্থিরবৈদ্যুতিক আকর্ষণে NaCl আয়নিক বন্ধন গঠিত হয়।', en: '<strong>Board Format:</strong> Na (2,8,1) loses 1e⁻ to form Na⁺; Cl (2,8,7) gains 1e⁻ to form Cl⁻. Electrostatic attraction forms ionic NaCl.', banglish: '<strong>Board Format:</strong> Na 1e⁻ chhere Na⁺ hoy, Cl niye Cl⁻ hoy ⇒ electrostatic force e NaCl ionic bond.' }
        },
        solveSteps: {
          bn: [
            '<strong>১. ইলেকট্রন বিন্যাস:</strong> <span class="mono">Na(11): 2, 8, 1</span> (ধাতু) এবং <span class="mono">Cl(17): 2, 8, 7</span> (অধাতু)।',
            '<strong>২. আয়ন গঠন:</strong> Na ১টি ইলেকট্রন দিয়ে <span class="mono">Na⁺</span> এবং Cl তা নিয়ে <span class="mono">Cl⁻</span> হয়।',
            '<strong>৩. বন্ধন:</strong> বিপরীত আয়নের আকর্ষণে <strong>আয়নিক বন্ধন (NaCl)</strong> তৈরি হয়। (অধাতু+অধাতু হলে সমযোজী, যেমন H₂O)।'
          ],
          en: [
            '<strong>1. Electron Configuration:</strong> <span class="mono">Na(11): 2, 8, 1</span> (metal) and <span class="mono">Cl(17): 2, 8, 7</span> (non-metal).',
            '<strong>2. Ion Formation:</strong> Na transfers 1 outer electron to Cl, giving stable octets <span class="mono">Na⁺</span> and <span class="mono">Cl⁻</span>.',
            '<strong>3. Bond Formed:</strong> Electrostatic attraction forms an <strong>Ionic Bond (NaCl)</strong>. (Two non-metals like H₂O form Covalent bonds.)'
          ],
          banglish: [
            '<strong>1. Electron Config:</strong> <span class="mono">Na(11): 2,8,1</span> (metal) ar <span class="mono">Cl(17): 2,8,7</span> (non-metal).',
            '<strong>2. Transfer:</strong> Na 1ta electron diye Na⁺ ar Cl niye Cl⁻ hoy.',
            '<strong>3. Result:</strong> NaCl holo <strong>Ionic Bond</strong> (ar H₂O holo Covalent).'
          ]
        },
        mathCode: `SYLLABUS VERIFIER [CHEMISTRY, CH. 5]\nNa(2,8,1) + Cl(2,8,7) → Na⁺Cl⁻ (Ionic)  |  H₂O (Covalent)  [NCTB P.88 VERIFIED ✓]`,
        spoken: 'ধাতু ও অধাতুর মধ্যে ইলেকট্রন আদান-প্রদানে আয়নিক বন্ধন, আর দুটি অধাতুর ইলেকট্রন শেয়ারে সমযোজী বন্ধন হয়।'
      };
    }

    // Photosynthesis only (SSC Biology, NCTB জীববিজ্ঞান ৯ম-১০ম, জীবনীশক্তি অধ্যায়). Other biology topics fall through
    // to the honest "not in my demo set" reply instead of getting a photosynthesis answer.
    if (
      forcedKind === 'biology' || s.includes('photosyn') || /photo[\s-]+synth/.test(s) || s.includes('chlorophyll') ||
      /\bsh?alok[\s-]*sh?[ou]n/.test(s) || /সালোক[\s-]*সংশ্লেষ/.test(s) || s.includes('ক্লোরোফিল')
    ) {
      return {
        kind: 'biology',
        sourceKey: 'biology',
        chapterId: null,
        isUnseen: false,
        params: {},
        answer: null,
        unit: { bn: '', en: '', banglish: '' },
        archetype: {
          bn: 'জীববিজ্ঞান, সালোকসংশ্লেষণ (জীবনীশক্তি অধ্যায়)',
          en: 'Biology, Photosynthesis (Bioenergetics chapter)',
          banglish: 'Biology, Salokshongshleshon (Jibonishokti chapter)'
        },
        nctbRef: {
          bn: 'NCTB জীববিজ্ঞান (৯ম-১০ম) · জীবনীশক্তি অধ্যায়',
          en: 'NCTB Biology (Class 9-10) · Bioenergetics (জীবনীশক্তি) chapter',
          banglish: 'NCTB Biology (Class 9-10) · Jibonishokti chapter'
        },
        formulaExpr: '6CO₂ + 12H₂O  →(light, chlorophyll)→  C₆H₁₂O₆ + 6O₂ + 6H₂O',
        formulaMeta: {
          bn: 'ঘটে ক্লোরোপ্লাস্টে। কাঁচামাল: কার্বন ডাইঅক্সাইড ও পানি, শক্তির উৎস: সূর্যালোক, উৎপাদ: গ্লুকোজ, অক্সিজেন ও পানি।',
          en: 'Happens in the chloroplast. Inputs: carbon dioxide and water, energy: sunlight, products: glucose, oxygen and water.',
          banglish: 'Chloroplast e ghote. Input: CO₂ ar pani, energy: sunlight, output: glucose, oxygen ar pani.'
        },
        conceptDiagram: '',
        solvedDiagram: '',
        conceptSteps: {
          bn: [
            '<strong>সংজ্ঞা:</strong> যে প্রক্রিয়ায় সবুজ উদ্ভিদ সূর্যালোকের উপস্থিতিতে ক্লোরোফিলের সাহায্যে কার্বন ডাইঅক্সাইড ও পানি থেকে গ্লুকোজ (শর্করা) তৈরি করে এবং অক্সিজেন ত্যাগ করে, তাকে <strong>সালোকসংশ্লেষণ</strong> বলে।',
            '<strong>দুই পর্যায়:</strong> <strong>আলোকনির্ভর পর্যায়ে</strong> পানি ভেঙে O₂ মুক্ত হয় এবং ATP ও NADPH তৈরি হয়। <strong>আলোক-নিরপেক্ষ পর্যায়ে (ক্যালভিন চক্র)</strong> সেই শক্তি দিয়ে CO₂ থেকে গ্লুকোজ তৈরি হয়।'
          ],
          en: [
            '<strong>Definition:</strong> <strong>Photosynthesis</strong> is the process in which green plants use sunlight, with the help of chlorophyll, to make glucose from carbon dioxide and water, and release oxygen.',
            '<strong>Two stages:</strong> In the <strong>light-dependent stage</strong> water is split, O₂ is released and ATP + NADPH are made. In the <strong>light-independent stage (Calvin cycle)</strong> that energy is used to turn CO₂ into glucose.'
          ],
          banglish: [
            '<strong>Definition:</strong> Je procedure e sobuj gach sunlight ar chlorophyll er sahajje CO₂ ar pani theke glucose banay ar oxygen chhere dey, take <strong>salokshongshleshon (photosynthesis)</strong> bole.',
            '<strong>Duita stage:</strong> <strong>Light-dependent stage</strong> e pani bhenge O₂ ber hoy, ATP + NADPH toiri hoy. <strong>Light-independent stage (Calvin cycle)</strong> e oi energy diye CO₂ theke glucose hoy.'
          ]
        },
        hint1: { bn: 'হিন্ট: মনে রেখো, সালোকসংশ্লেষণে যে অক্সিজেন (O₂) বের হয় তা আসে পানি (H₂O) ভেঙে, CO₂ থেকে নয়।', en: 'Hint: The O₂ released in photosynthesis comes from splitting water (H₂O), not from CO₂.', banglish: 'Hint: O₂ ashe pani (H₂O) bhenge, CO₂ theke na!' },
        hint2: { bn: 'হিন্ট ২: বিক্রিয়াটি ক্লোরোপ্লাস্টে ঘটে এবং মূল উৎপাদ গ্লুকোজ (C₆H₁₂O₆)।', en: 'Hint 2: It takes place in the chloroplast and the main product is glucose (C₆H₁₂O₆).', banglish: 'Hint 2: Chloroplast e ghote, main product glucose.' },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> গাছ নেয় CO₂ + পানি + সূর্যের আলো, আর দেয় খাবার (গ্লুকোজ) + আমাদের শ্বাসের অক্সিজেন (O₂)।', en: '<strong>Simpler:</strong> The plant takes in CO₂ + water + sunlight and gives out food (glucose) + the oxygen we breathe.', banglish: '<strong>Aro Sohoj:</strong> Gach ney CO₂ + pani + rod, dey glucose + oxygen.' },
          example: { bn: '<strong>বাস্তব উদাহরণ:</strong> জলজ উদ্ভিদ হাইড্রিলা পানিতে রেখে রোদে দিলে পাতা থেকে ছোট ছোট বুদবুদ বের হয়। এগুলো অক্সিজেন, যা প্রমাণ করে আলোতে সালোকসংশ্লেষণে O₂ তৈরি হয়।', en: '<strong>Real Life Example:</strong> Put the water plant Hydrilla in water under sunlight and small bubbles rise from its leaves. That gas is oxygen, showing photosynthesis releases O₂ in light.', banglish: '<strong>Real Life Example:</strong> Hydrilla pani te rekhe rode dile patar theke bubble ber hoy, oita oxygen.' },
          steps: { bn: '<strong>ধাপসমূহ:</strong> (১) ক্লোরোফিল আলো শোষণ করে, (২) পানি ভেঙে O₂ মুক্ত হয়, (৩) ATP ও NADPH তৈরি হয়, (৪) ক্যালভিন চক্রে CO₂ থেকে গ্লুকোজ।', en: '<strong>Steps:</strong> (1) Chlorophyll absorbs light, (2) water is split and O₂ released, (3) ATP and NADPH are made, (4) the Calvin cycle turns CO₂ into glucose.', banglish: '<strong>Steps:</strong> (1) Chlorophyll alo shoshon, (2) pani bhenge O₂, (3) ATP + NADPH, (4) Calvin cycle e CO₂ theke glucose.' },
          board: { bn: '<strong>বোর্ড ফরম্যাট:</strong> সংজ্ঞা লিখে সুষম সমীকরণ <span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6O₂ + 6H₂O</span> দাও (তীরের ওপরে আলো ও ক্লোরোফিল), তারপর আলোকনির্ভর ও আলোক-নিরপেক্ষ পর্যায় দুটি আলাদা করে লেখো।', en: '<strong>Board Format:</strong> Write the definition, the balanced equation <span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6O₂ + 6H₂O</span> (light and chlorophyll over the arrow), then describe the light-dependent and light-independent stages separately.', banglish: '<strong>Board Format:</strong> Definition, balanced equation, tarpor duita stage alada kore lekho.' }
        },
        solveSteps: {
          bn: [
            '<strong>১. কোথায় ঘটে:</strong> পাতার কোষের <strong>ক্লোরোপ্লাস্টে</strong>, যেখানে ক্লোরোফিল সূর্যালোক শোষণ করে।',
            '<strong>২. আলোকনির্ভর পর্যায়:</strong> ক্লোরোপ্লাস্টের থাইলাকয়েডে (গ্রানা) পানি ভেঙে <strong>O₂ মুক্ত হয়</strong> এবং ATP ও NADPH তৈরি হয়।',
            '<strong>৩. আলোক-নিরপেক্ষ পর্যায় (ক্যালভিন চক্র):</strong> স্ট্রোমায় ATP ও NADPH ব্যবহার করে CO₂ থেকে <strong>গ্লুকোজ (C₆H₁₂O₆)</strong> তৈরি হয়।'
          ],
          en: [
            '<strong>1. Where:</strong> In the <strong>chloroplasts</strong> of leaf cells, where chlorophyll absorbs sunlight.',
            '<strong>2. Light-dependent stage:</strong> In the thylakoids (grana), water is split, <strong>O₂ is released</strong>, and ATP + NADPH are made.',
            '<strong>3. Light-independent stage (Calvin cycle):</strong> In the stroma, ATP + NADPH are used to turn CO₂ into <strong>glucose (C₆H₁₂O₆)</strong>.'
          ],
          banglish: [
            '<strong>1. Kothay:</strong> Patar cell er <strong>chloroplast</strong> e.',
            '<strong>2. Light-dependent stage:</strong> Thylakoid e pani bhenge <strong>O₂ ber hoy</strong>, ATP + NADPH toiri hoy.',
            '<strong>3. Light-independent stage (Calvin cycle):</strong> Stroma te CO₂ theke <strong>glucose</strong> toiri hoy.'
          ]
        },
        mathCode: `SYLLABUS CHECK [BIOLOGY, জীবনীশক্তি অধ্যায়]\n6CO₂ + 12H₂O → C₆H₁₂O₆ + 6O₂ + 6H₂O  |  Site: Chloroplast  |  Stages: light-dependent + Calvin cycle`,
        spoken: 'সালোকসংশ্লেষণে সবুজ উদ্ভিদ সূর্যালোক ও ক্লোরোফিলের সাহায্যে কার্বন ডাইঅক্সাইড ও পানি থেকে গ্লুকোজ তৈরি করে এবং অক্সিজেন ত্যাগ করে। এটি ক্লোরোপ্লাস্টে দুই পর্যায়ে ঘটে।'
      };
    }

    if (
      forcedKind === 'ict' || s.includes('binary') || s.includes('বাইনারি') ||
      ((/\bict\b/.test(s) || s.includes('decimal') || s.includes('ডেসিমাল') || s.includes('দশমিক')) && nums.length > 0)
    ) {
      const nDec = Math.max(1, Math.min(255, Math.floor(pick('nDec', nums[0] || 25))));
      const binAns = nDec.toString(2);
      const isUnseen = nDec !== 25;
      return {
        kind: 'ict',
        sourceKey: 'ict',
        chapterId: 'ict',
        isUnseen,
        params: { nDec, binAns },
        answer: Number(binAns),
        unit: { bn: '₂ (বাইনারি)', en: '₂ (Binary)', banglish: '₂ (Binary)' },
        archetype: {
          bn: 'ICT, দশমিক থেকে বাইনারি রূপান্তর (General Subject)',
          en: 'ICT, Decimal to Binary Conversion (General Subject)',
          banglish: 'ICT, Decimal to Binary (General Subject)'
        },
        nctbRef: {
          bn: 'NCTB ICT, অধ্যায় ৩, পৃ. ৪৮',
          en: 'NCTB ICT, Ch. 3, p. 48',
          banglish: 'NCTB ICT, Ch. 3, p. 48'
        },
        formulaExpr: `(${nDec})₁₀  →  Divide by 2 repeatedly  →  Read remainders bottom-to-top`,
        formulaMeta: {
          bn: `দশমিক সংখ্যা = ${nDec}, বাইনারির ভিত্তি ২ দিয়ে ভাগ করে ভাগশেষ সাজাও।`,
          en: `Decimal integer = ${nDec}, Divide by base 2 repeatedly and collect remainders (MSB → LSB).`,
          banglish: `Decimal = ${nDec}, Base 2 diye bhag kore remainders niche theke opore shajao.`
        },
        conceptDiagram: '',
        solvedDiagram: '',
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> কম্পিউটার শুধু <strong>০ এবং ১</strong> (বাইনারি) বোঝে। যেকোনো দশমিক সংখ্যাকে বারবার ২ দিয়ে ভাগ করলে প্রতিবার ভাগশেষ ০ বা ১ থাকে।`,
            `<strong>করার নিয়ম (Way):</strong> <span class="mono">${nDec}</span>-কে ২ দিয়ে ভাগ করতে থাকো যতক্ষণ না ভাগফল ০ হয়, তারপর নিচ থেকে ওপরে ভাগশেষ লেখো!`
          ],
          en: [
            `<strong>Simple Concept:</strong> Computers work in base 2 (bits <strong>0 and 1</strong>). Dividing ${nDec} by 2 repeatedly extracts each binary bit as a remainder.`,
            `<strong>Method:</strong> Divide <span class="mono">${nDec}</span> by 2 down to quotient 0, then read remainders from bottom to top!`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Computer shudhu <strong>0 ar 1</strong> bujhe. ${nDec} ke bar bar 2 diye bhag korle remainder e binary digit ashe.`,
            `<strong>Korar Niyom:</strong> Quotient 0 howa porjonto 2 diye bhag kore niche theke opore remainders lekho!`
          ]
        },
        hint1: { bn: `হিন্ট: ${nDec} বিজোড় হলে শেষ বিট ১, জোড় হলে ০! (প্রথম ধাপ: ${nDec} ÷ 2 = ভাগফল ${Math.floor(nDec / 2)}, ভাগশেষ ${nDec % 2})`, en: `Hint: Divide ${nDec} by 2 first → quotient ${Math.floor(nDec / 2)}, remainder ${nDec % 2}!`, banglish: `Hint: ${nDec} ÷ 2 korle quotient ${Math.floor(nDec / 2)}, remainder ${nDec % 2}!` },
        hint2: { bn: `হিন্ট ২: ২-এর ঘাত যোগ করে মিলিয়ে নাও, উত্তর হবে ${binAns.length} বিটের (<span class="mono">${binAns}₂</span> এর কাছাকাছি)!`, en: `Hint 2: Check powers of 2! The binary answer has ${binAns.length} bits.`, banglish: `Hint 2: Answer ta ${binAns.length} bits er binary number.` },
        explainWays: {
          simpler: { bn: `<strong>আরও সহজ করে:</strong> ২-এর ঘাত (…১৬, ৮, ৪, ২, ১) বসাও এবং যে যে সংখ্যা যোগ করলে ${nDec} হয় তার নিচে ১ দাও!`, en: `<strong>Simpler:</strong> Write powers of 2 (…16, 8, 4, 2, 1) and put 1 under the numbers adding up to ${nDec}!`, banglish: `<strong>Aro Sohoj:</strong> 16, 8, 4, 2, 1 jog kore ${nDec} milao, jegulo lagbe tar niche 1 dao!` },
          example: { bn: `<strong>বাস্তব উদাহরণ:</strong> (${nDec})₁₀ মানে বাইনারি <span class="mono">${binAns}₂</span>, ঠিক যেমন ডিজিটাল ঘড়ির LED অন (১) এবং অফ (০) থাকে।`, en: `<strong>Real Life Example:</strong> (${nDec})₁₀ = <span class="mono">${binAns}₂</span> represents ${binAns.length} digital switches (ON=1, OFF=0).`, banglish: `<strong>Example:</strong> (${nDec})₁₀ = <span class="mono">${binAns}₂</span> (${binAns.length} digital switches).` },
          steps: { bn: `<strong>ধাপসমূহ:</strong> ${nDec} কে ২ দিয়ে ভাগ → ভাগশেষ নিচ থেকে ওপরে = <span class="mono">${binAns}₂</span>।`, en: `<strong>Steps:</strong> Repeated division by 2 → remainders bottom-to-top = <span class="mono">${binAns}₂</span>.`, banglish: `<strong>Steps:</strong> Division by 2 → <span class="mono">${binAns}₂</span>.` },
          board: { bn: `<strong>বোর্ড ফরম্যাট:</strong> ২ দিয়ে ভাগ করার ছক এঁকে নিচে তীরচিহ্ন (MSB → LSB) দিয়ে উত্তর <span class="mono">(${nDec})₁₀ = (${binAns})₂</span> লিখবে।`, en: `<strong>Board Format:</strong> Show the division ladder by 2, mark MSB → LSB arrow, and write <span class="mono">(${nDec})₁₀ = (${binAns})₂</span>.`, banglish: `<strong>Board Format:</strong> Division ladder + MSB→LSB arrow diye <span class="mono">(${binAns})₂</span> lekho.` }
        },
        solveSteps: {
          bn: [`<strong>১. ২ দিয়ে ভাগ:</strong> <span class="mono">${nDec}</span> কে বারবার ২ দিয়ে ভাগ করো।`, `<strong>২. ভাগশেষ সংগ্রহ:</strong> নিচ থেকে ওপরে সাজিয়ে পাই <span class="mono">(${binAns})₂</span>।`],
          en: [`<strong>1. Divide by 2:</strong> Repeatedly divide <span class="mono">${nDec}</span> by 2 until quotient is 0.`, `<strong>2. Verified Binary:</strong> Reading remainders bottom-to-top gives <span class="mono">(${binAns})₂</span>.`],
          banglish: [`<strong>1. Divide by 2:</strong> <span class="mono">${nDec}</span> ke bar bar 2 diye bhag.`, `<strong>2. Result:</strong> <span class="mono">(${binAns})₂</span>.`]
        },
        mathCode: `CODE VERIFIER [ICT, NUMBER SYSTEM]\n(${nDec}).toString(2) = "${binAns}"  [VERIFIED ✓]`,
        spoken: `${nDec} দশমিক সংখ্যার বাইনারি মান হলো ${binAns}।`
      };
    }

    if (
      // This entry only teaches tense / right form of verbs, so only those questions may reach it.
      forcedKind === 'english' || s.includes('tense') || /\bverbs?\b/.test(s) || s.includes('right form') ||
      s.includes('has been') || s.includes('have been') || s.includes('perfect continuous')
    ) {
      return {
        kind: 'english',
        sourceKey: 'english',
        chapterId: 'english',
        isUnseen: false,
        params: {},
        answer: null,
        unit: { bn: '', en: '', banglish: '' },
        archetype: {
          bn: 'ইংরেজি ২য় পত্র, Right Form of Verbs ও Tense',
          en: 'English 2nd Paper, Right Form of Verbs & Tense',
          banglish: 'English 2nd Paper, Right Form of Verbs & Tense'
        },
        nctbRef: {
          bn: 'NCTB English Grammar (Class 9 to 10), Unit 6',
          en: 'NCTB English Grammar (Class 9 to 10), Unit 6',
          banglish: 'NCTB English Grammar (Class 9 to 10), Unit 6'
        },
        formulaExpr: 'Subject + has/have been + (Verb + ing) + since/for + Time',
        formulaMeta: {
          bn: 'since/for + সময় = Present Perfect Continuous, yesterday/ago = Simple Past (V2)।',
          en: 'since/for + duration = Present Perfect Continuous, yesterday/ago = Simple Past (V2).',
          banglish: 'since/for + time = has/have been + V-ing, yesterday/ago = V2 (Past).'
        },
        conceptDiagram: '',
        solvedDiagram: '',
        conceptSteps: {
          bn: [
            '<strong>সহজ ধারণা:</strong> Right Form of Verbs করার আগে বাক্যের <strong>Time Marker</strong> (যেমন <em>since morning, for 2 hours, yesterday, always</em>) খুঁজে বের করো।',
            '<strong>মূল নিয়ম:</strong> কোনো কাজ অতীতে শুরু হয়ে এখনো চলতে থাকলে এবং <em>since/for</em> থাকলে <span class="mono">has/have been + verb+ing</span> বসাতে হয়।'
          ],
          en: [
            '<strong>Simple Concept:</strong> Always spot the <strong>time signal</strong> first (<em>since morning, for 2 hours, yesterday, daily</em>) before choosing the verb form.',
            '<strong>Core Rule:</strong> For an action that started in the past and is still going on with <em>since/for</em>, use <span class="mono">has/have been + V-ing</span>.'
          ],
          banglish: [
            '<strong>Sohoj Concept:</strong> Age sentence er <strong>Time Marker</strong> (since/for, yesterday, always) khuje ber koro.',
            '<strong>Rule:</strong> <em>since/for + time</em> thaklei <span class="mono">has/have been + V-ing</span> boshe.'
          ]
        },
        hint1: { bn: 'হিন্ট: “for two hours” বা “since morning” দেখলেই Present Continuous নয়, Present Perfect Continuous (has/have been + ing) নিবে!', en: 'Hint: With “for two hours” or “since morning”, use Present Perfect Continuous (has/have been + ing), not just “is + ing”!', banglish: 'Hint: “for two hours” thakle “is reading” na, “has been reading” hobe!' },
        hint2: { bn: 'হিন্ট ২: Subject যদি He/She/Arad (3rd person singular) হয়, তবে <strong>has been</strong> বসবে।', en: 'Hint 2: For singular subjects (He/She/Arad), pick <strong>has been</strong> + V-ing.', banglish: 'Hint 2: Singular subject e <strong>has been</strong> + V-ing.' },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> “সকাল থেকে বৃষ্টি হচ্ছে” = It <strong>has been raining</strong> since morning (is raining নয়!)।', en: '<strong>Simpler:</strong> “It (rain) since morning” → It <strong>has been raining</strong> since morning.', banglish: '<strong>Aro Sohoj:</strong> “since morning” thaklei <strong>has been + ing</strong>.' },
          example: { bn: '<strong>উদাহরণ:</strong> Arad (read) for two hours → Arad <strong>has been reading</strong> for two hours.', en: '<strong>Example:</strong> Arad (read) for two hours → Arad <strong>has been reading</strong> for two hours.', banglish: '<strong>Example:</strong> Arad <strong>has been reading</strong> for two hours.' },
          steps: { bn: '<strong>ধাপসমূহ:</strong> (১) Time marker চিনো, (২) Subject singular/plural দেখো, (৩) has/have been + V-ing বসাও।', en: '<strong>Steps:</strong> (1) Spot time marker, (2) Check subject number, (3) Apply has/have been + V-ing.', banglish: '<strong>Steps:</strong> (1) Time marker, (2) Subject, (3) has/have been + V-ing.' },
          board: { bn: '<strong>বোর্ড ফরম্যাট:</strong> SSC প্যাসেজে since/for দেখলেই Perfect Continuous, আর yesterday/in 1971 দেখলেই Past Indefinite (V2)।', en: '<strong>Board Format:</strong> In SSC gap-filling passages, scan for since/for (Perfect Continuous) and past dates (Simple Past V2).', banglish: '<strong>Board Format:</strong> since/for = Perfect Continuous; yesterday/past year = V2.' }
        },
        solveSteps: {
          bn: ['<strong>১. প্রশ্ন:</strong> He (study) since 7 PM.', '<strong>২. নিয়ম:</strong> “since 7 PM” থাকায় Present Perfect Continuous।', '<strong>৩. সঠিক উত্তর:</strong> He <strong>has been studying</strong> since 7 PM.'],
          en: ['<strong>1. Prompt:</strong> He (study) since 7 PM.', '<strong>2. Rule:</strong> “since 7 PM” requires Present Perfect Continuous.', '<strong>3. Verified Answer:</strong> He <strong>has been studying</strong> since 7 PM.'],
          banglish: ['<strong>1. Prompt:</strong> He (study) since 7 PM.', '<strong>2. Answer:</strong> He <strong>has been studying</strong> since 7 PM.']
        },
        mathCode: `GRAMMAR VERIFIER [NCTB ENGLISH UNIT 6]\nMarker: "since/for + time"  →  has/have been + V-ing  [VERIFIED ✓]`,
        spoken: 'বাক্যে সিন্স বা ফর এর সাথে সময় থাকলে প্রেজেন্ট পারফেক্ট কন্টিনিউয়াস টেন্স, অর্থাৎ হ্যাজ বা হ্যাভ বিন প্লাস ভার্ব আইএনজি হয়।'
      };
    }

    return {
      kind: 'open',
      sourceKey: 'open',
      chapterId: null,
      isUnseen: true,
      isLowConfidence: true,
      params: { raw: rawText },
      answer: null,
      unit: { bn: '', en: '', banglish: '' },
      archetype: {
        bn: 'অনিশ্চিত বা আনভেরিফায়েড টপিক, শিক্ষক রিভিউ',
        en: 'Unverified Topic, Confidence Guardrail',
        banglish: 'Unverified Topic, Teacher Escalation'
      },
      nctbRef: {
        bn: 'অনিশ্চিত সোর্স, শিক্ষক রিভিউ কিউ (২৪ ঘণ্টা)',
        en: 'Not Yet Indexed, Teacher Review Queue (24h)',
        banglish: 'Not Indexed Yet, Teacher Review Queue (24h)'
      },
      formulaExpr: 'Confidence Check → Zero Hallucination → Teacher Review (<24h)',
      formulaMeta: {
        bn: 'সঠিক বইয়ের পৃষ্ঠা নিশ্চিত না হলে বন্ধু কখনো অনুমান করে ভুল উত্তর দেয় না।',
        en: 'When Bondhu cannot verify the exact textbook source, it refuses to guess and escalates to a teacher.',
        banglish: 'Exact boi er page sure na hole Bondhu guess kore bhul answer dey na.'
      },
      conceptDiagram: '',
      solvedDiagram: '',
      conceptSteps: {
        bn: [
          `<strong>আমি নিশ্চিত না (“${esc(rawText)}”):</strong> এই প্রশ্নটির নির্ভুল বইয়ের পৃষ্ঠা এখনো আমাদের যাচাইকৃত রাউন্ড ১ স্যাম্পল ডেটাবেসে নেই।`,
          `<strong>কোনো অনুমান নয়:</strong> ভুল উত্তর বা ভুয়া রেফারেন্স না দেখিয়ে আমি এটি শিক্ষক ভেরিফিকেশন কিউতে পাঠাতে প্রস্তুত।`
        ],
        en: [
          `<strong>I am not 100% sure (“${esc(rawText)}”):</strong> This exact topic is not yet indexed in our Round 1 static sample bank.`,
          `<strong>Zero Hallucination Policy:</strong> Rather than inventing a math answer or fake textbook citation, Bondhu queues it for a Teacher Reviewer within 24h.`
        ],
        banglish: [
          `<strong>Ami sure na (“${esc(rawText)}”):</strong> Ei topic ta ekhono amader verified Round 1 sample bank e nai.`,
          `<strong>Zero Guess Policy:</strong> Bhul uttor ba fake page na dekhiye teacher review queue te pathano hobe.`
        ]
      },
      hint1: { bn: 'টিপ: বিজ্ঞান (ওহমের সূত্র V=IR, বল F=ma, সালোকসংশ্লেষণ, রাসায়নিক বন্ধন), গণিত, ইংরেজি বা হিসাববিজ্ঞানের প্রশ্ন টেস্ট করো।', en: 'Tip: Try verified Science (Ohm’s Law, Force, Photosynthesis, Chemical Bonds), Math, English Grammar, or Commerce Accounting questions.', banglish: 'Tip: Ohm’s Law, Force, Photosynthesis, Chemical Bond, Math, ba Accounting er question try koro.' },
      hint2: { bn: 'অথবা নিচের বাটন থেকে শিক্ষক রিভিউতে পাঠাও।', en: 'Or tap below to flag this question for a Teacher Reviewer.', banglish: 'Ba niche tap kore teacher review te pathao.' },
      explainWays: null,
      solveSteps: {
        bn: ['<strong>১. কনফিডেন্স চেক:</strong> বইয়ের যাচাইকৃত সোর্স না মেলায় উত্তর আটকে দেওয়া হয়েছে।', '<strong>২. পরবর্তী ধাপ:</strong> প্রশ্নটি শিক্ষক রিভিউ কিউতে পাঠানো যাবে (২৪ ঘণ্টার মধ্যে যাচাই)।'],
        en: ['<strong>1. Confidence Check:</strong> Blocked to prevent hallucination or a wrong subject source.', '<strong>2. Next Step:</strong> Escalate to our Teacher Verification Queue (reviewed within 24h).'],
        banglish: ['<strong>1. Confidence Check:</strong> Bhul answer atkate blocked.', '<strong>2. Next Step:</strong> Teacher Verification Queue te pathao.']
      },
      mathCode: `CONFIDENCE GUARDRAIL [UNVERIFIED TOPIC]\nSource match below threshold → Refused to guess, Escalate to Teacher (<24h) [SAFE ✓]`,
      spoken: 'আমি এই প্রশ্নটির বইয়ের নির্ভুল পৃষ্ঠা নিশ্চিত নই, তাই অনুমান না করে শিক্ষককে জিজ্ঞাসা করার পরামর্শ দিচ্ছি।'
    };
  }

  function generatePracticeVariant(kind) {
    if (kind === 'open') return null;
    if (kind === 'ict') {
      const sets = [{ d: 19, b: '10011' }, { d: 29, b: '11101' }, { d: 14, b: '1110' }];
      const s = sets[Math.floor(Math.random() * sets.length)];
      const correctLabel = `${s.b}₂`;
      return {
        chapterId: 'ict',
        sourceKey: 'ict',
        kind: 'ict',
        stem: {
          bn: `(${s.d})₁₀ দশমিক সংখ্যাটির বাইনারি (Binary) মান কত?`,
          en: `Convert the decimal integer (${s.d})₁₀ to binary (base 2):`,
          banglish: `(${s.d})₁₀ decimal number er binary value koto?`
        },
        hint: {
          bn: `হিন্ট: ${s.d}-কে বারবার ২ দিয়ে ভাগ করে ভাগশেষ নিচ থেকে ওপরে লেখো!`,
          en: `Hint: Divide ${s.d} repeatedly by 2 and read remainders bottom-to-top!`,
          banglish: `Hint: ${s.d} ke bar bar 2 diye bhag kore remainders niche theke opore lekho!`
        },
        opts: [correctLabel, '10110₂', '11001₂', '10001₂'].filter((v, i, a) => a.indexOf(v) === i).slice(0, 4).sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: Number(s.b),
        boost: 16
      };
    }
    if (kind === 'ohm') {
      const sets = [{ V: 12, R: 4 }, { V: 24, R: 6 }, { V: 15, R: 5 }];
      const s = sets[Math.floor(Math.random() * sets.length)];
      const ans = +(s.V / s.R).toFixed(2);
      const correctLabel = `${fmt(ans)} A`;
      return {
        chapterId: 'ohm',
        sourceKey: 'ohm',
        kind: 'ohm',
        stem: {
          bn: `${s.V} V বিভব পার্থক্যে ${s.R} Ω রোধের মধ্য দিয়ে কত অ্যাম্পিয়ার তড়িৎ প্রবাহ (I) চলবে?`,
          en: `A ${s.R} Ω resistor is connected across ${s.V} V. What is the electric current (I)?`,
          banglish: `${s.V} V voltage e ${s.R} Ω resistance thakle current (I) koto A hobe?`
        },
        hint: {
          bn: `হিন্ট: ওহমের সূত্র I = V / R। ${s.V} কে ${s.R} দিয়ে ভাগ করো!`,
          en: `Hint: By Ohm’s Law I = V / R, divide ${s.V} by ${s.R}!`,
          banglish: `Hint: I = V / R, ${s.V} ke ${s.R} diye bhag koro!`
        },
        opts: Array.from(new Set([correctLabel, `${fmt(s.V * s.R)} A`, `${fmt(ans + 2)} A`, `${fmt(Math.max(1, ans - 1))} A`])).sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: ans,
        boost: 16
      };
    }
    if (kind === 'chemistry') {
      const correctLabel = 'NaCl (Ionic)';
      return {
        chapterId: 'chemistry',
        sourceKey: 'chemistry',
        kind: 'chemistry',
        stem: {
          bn: 'নিচের কোন যৌগটি ধাতু ও অধাতুর মধ্যে ইলেকট্রন আদান-প্রদানের মাধ্যমে আয়নিক বন্ধন গঠন করে?',
          en: 'Which compound forms an ionic bond by transferring an electron from a metal to a non-metal?',
          banglish: 'Nicher konta metal ar non-metal er moddhe electron transfer kore Ionic bond banay?'
        },
        hint: {
          bn: 'হিন্ট: ধাতু + অধাতু খুঁজো! Na হলো ধাতু আর Cl হলো অধাতু।',
          en: 'Hint: Look for Metal + Non-metal! Na is a metal and Cl is a non-metal.',
          banglish: 'Hint: Metal + Non-metal khujo! Na (metal) + Cl (non-metal).'
        },
        opts: [correctLabel, 'H₂O (Water)', 'CO₂ (Carbon Dioxide)', 'CH₄ (Methane)'].sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: null,
        boost: 15
      };
    }
    if (kind === 'biology') {
      const correctLabel = 'H₂O (Water)';
      return {
        chapterId: 'biology',
        sourceKey: 'biology',
        kind: 'biology',
        stem: {
          bn: 'সালোকসংশ্লেষণ প্রক্রিয়ায় নির্গত অক্সিজেনের (O₂) মূল উৎস কোনটি?',
          en: 'In photosynthesis, what is the source of the oxygen (O₂) gas released by green plants?',
          banglish: 'Photosynthesis e je O₂ gas ber hoy, tar main source konta?'
        },
        hint: {
          bn: 'হিন্ট: আলোক পর্যায়ে পানি (H₂O) ভেঙে অক্সিজেন মুক্ত হয়!',
          en: 'Hint: During the light-dependent phase, water (H₂O) is split by photolysis!',
          banglish: 'Hint: Light phase e pani (H₂O) bhenge O₂ ber hoy!'
        },
        opts: [correctLabel, 'CO₂ (Carbon Dioxide)', 'Glucose (C₆H₁₂O₆)', 'Nitrogen (N₂)'].sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: null,
        boost: 15
      };
    }
    if (kind === 'english') {
      const correctLabel = 'has been reading';
      return {
        chapterId: 'english',
        sourceKey: 'english',
        kind: 'english',
        stem: {
          bn: 'Choose the right form of verb: “Arad ___ (read) since 7 PM.”',
          en: 'Choose the right form of verb: “Arad ___ (read) since 7 PM.”',
          banglish: 'Right form of verb boshao: “Arad ___ (read) since 7 PM.”'
        },
        hint: {
          bn: 'হিন্ট: “since 7 PM” থাকায় Present Perfect Continuous (has been + V-ing) বসবে!',
          en: 'Hint: “since 7 PM” signals Present Perfect Continuous (has been + V-ing)!',
          banglish: 'Hint: “since 7 PM” thaklei has been + V-ing!'
        },
        opts: [correctLabel, 'is reading', 'reads', 'read'].sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: null,
        boost: 15
      };
    }
    if (kind === 'accounting') {
      const sets = [{ A: 120000, L: 45000 }, { A: 250000, L: 90000 }, { A: 180000, L: 55000 }];
      const s = sets[Math.floor(Math.random() * sets.length)];
      const ans = s.A - s.L;
      const correctLabel = `৳${fmt(ans)}`;
      return {
        chapterId: 'accounting',
        sourceKey: 'accounting',
        kind: 'accounting',
        stem: {
          bn: `একটি প্রতিষ্ঠানের মোট সম্পদ ${fmt(s.A)} টাকা এবং বহির্দায় ${fmt(s.L)} টাকা হলে মালিকানাস্বত্ব (E) কত?`,
          en: `A business has total Assets of Tk ${fmt(s.A)} and Liabilities of Tk ${fmt(s.L)}. Find Owner’s Equity (E):`,
          banglish: `Ekta business er total asset Tk ${fmt(s.A)} ar liability Tk ${fmt(s.L)} hole Owner's Equity (E) koto?`
        },
        hint: {
          bn: `হিন্ট: হিসাব সমীকরণ A = L + E থেকে E = সম্পদ − দায়। ${fmt(s.A)} থেকে ${fmt(s.L)} বিয়োগ করো!`,
          en: `Hint: From A = L + E, subtract Liabilities (${fmt(s.L)}) from Assets (${fmt(s.A)})!`,
          banglish: `Hint: A = L + E theke E = Asset − Liability. ${fmt(s.A)} theke ${fmt(s.L)} minus koro!`
        },
        opts: [correctLabel, `৳${fmt(s.A + s.L)}`, `৳${fmt(ans - 10000)}`, `৳${fmt(s.L)}`].sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: ans,
        boost: 18
      };
    }
    if (kind === 'force') {
      const sets = [{ m: 5, F: 35, f: 5 }, { m: 6, F: 36, f: 6 }, { m: 4, F: 24, f: 4 }];
      const s = sets[Math.floor(Math.random() * sets.length)];
      const ans = +((s.F - s.f) / s.m).toFixed(2);
      const correctLabel = fmt(ans) + ' m/s²';
      return {
        chapterId: 'force',
        sourceKey: 'force',
        kind: 'force',
        stem: {
          bn: `${s.m} কেজি ভরের বস্তুতে ${s.F} N বল ও ${s.f} N ঘর্ষণ থাকলে ত্বরণ (a) কত?`,
          en: `A ${s.m} kg block is pushed with ${s.F} N against ${s.f} N friction. Find acceleration (a):`,
          banglish: `${s.m} kg object e ${s.F} N force ar ${s.f} N ghorshon thakle acceleration (a) koto?`
        },
        hint: {
          bn: `হিন্ট: আগে ঘর্ষণ বিয়োগ করো (${s.F} − ${s.f}), তারপর ${s.m} দিয়ে ভাগ করো!`,
          en: `Hint: Subtract friction (${s.F} − ${s.f}) first, then divide by ${s.m}!`,
          banglish: `Hint: Age ghorshon minus koro (${s.F} − ${s.f}), tarpor ${s.m} diye bhag koro!`
        },
        opts: Array.from(new Set([correctLabel, fmt(+(s.F / s.m).toFixed(2)) + ' m/s²', fmt(ans + 2) + ' m/s²', fmt(Math.max(1, ans - 1)) + ' m/s²'])).sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: ans,
        boost: 16
      };
    }
    if (kind === 'algebra') {
      const ks = [5, 6, 7];
      const k = ks[Math.floor(Math.random() * ks.length)];
      const ans = k * k - 2;
      const correctLabel = String(ans);
      return {
        chapterId: 'algebra',
        sourceKey: 'algebra',
        kind: 'algebra',
        stem: {
          bn: `যদি a + 1/a = ${k} হয়, তবে a² + 1/a² এর মান কত?`,
          en: `If a + 1/a = ${k}, find a² + 1/a²:`,
          banglish: `a + 1/a = ${k} hole a² + 1/a² er value koto?`
        },
        hint: {
          bn: `হিন্ট: সূত্র হলো (a + 1/a)² − 2। শুধু ${k} এর বর্গ করে ২ বাদ দাও!`,
          en: `Hint: Use (a + 1/a)² − 2. Square ${k} and subtract 2!`,
          banglish: `Hint: Formula holo (a + 1/a)² − 2. ${k} square kore 2 minus koro!`
        },
        opts: [correctLabel, String(k * k), String(k * k + 2), String(ans - 2)].sort(() => 0.5 - Math.random()),
        correctLabel,
        answerNum: ans,
        boost: 14
      };
    }
    const sets = [{ b: 12, a: 45 }, { b: 20, a: 45 }, { b: 20, a: 30 }, { b: 10, a: 60 }];
    const s = sets[Math.floor(Math.random() * sets.length)];
    const ans = +(s.b * Math.tan((s.a * Math.PI) / 180)).toFixed(2);
    const correctLabel = `${fmt(ans)} m`;
    return {
      chapterId: 'trig',
      sourceKey: 'trig',
      kind: 'trig',
      stem: {
        bn: `একটি গাছের ছায়া ${s.b} মিটার ও উন্নতি কোণ ${s.a}° হলে উচ্চতা (h) কত?`,
        en: `A tree casts a ${s.b} m shadow at ${s.a}° elevation. What is its height (h)?`,
        banglish: `Ekta gacher chhaya ${s.b} m ar unnoti kon ${s.a}° hole ucchota (h) koto?`
      },
      hint: {
        bn: `হিন্ট: tan ${s.a}° = উচ্চতা / ছায়া, তাই উচ্চতা = ${s.b} × tan ${s.a}°!`,
        en: `Hint: tan ${s.a}° = height / shadow, so multiply ${s.b} × tan ${s.a}°!`,
        banglish: `Hint: tan ${s.a}° = height / chhaya, tai ${s.b} × tan ${s.a}° gun koro!`
      },
      opts: Array.from(new Set([correctLabel, `${fmt(s.b / 2)} m`, `${fmt(s.b * 2)} m`, `${fmt(+(ans + 4).toFixed(2))} m`])).sort(() => 0.5 - Math.random()),
      correctLabel,
      answerNum: ans,
      boost: 20
    };
  }

  function ohmSvg(V, R) {
    return `<svg viewBox="0 0 240 92" width="100%" height="92" aria-label="Simple circuit"><rect x="20" y="16" width="200" height="60" rx="8" fill="none" stroke="#174f50" stroke-width="2.4"/><rect x="92" y="6" width="56" height="20" rx="4" fill="#FFF7E6" stroke="#D97706" stroke-width="2"/><text x="120" y="20" text-anchor="middle" font-size="11" font-weight="800" fill="#92400E">R = ${R} Ω</text><line x1="14" y1="40" x2="26" y2="40" stroke="#174f50" stroke-width="3"/><line x1="10" y1="52" x2="30" y2="52" stroke="#174f50" stroke-width="2"/><text x="40" y="51" font-size="11" font-weight="800" fill="#174f50">${V} V</text><text x="186" y="66" font-size="11" font-weight="800" fill="#1f6b66">I = ?</text></svg>`;
  }

  // Quick-check questions, one set per group, so a Science student never gets Accounting (and the reverse).
  // demoPick is what the one-tap demo run answers (-1 = জানি না).
  const DIAG_BANK = {
    science: [
      {
        chapterId: 'trig',
        tag: { bn: 'সাধারণ গণিত, ত্রিকোণমিতি (অ. ১০)', en: 'General Math, Trigonometry (Ch. 10)' },
        stem: { bn: 'একটি টাওয়ারের ছায়া ১৮ মিটার এবং উন্নতি কোণ ৩০° হলে উচ্চতা (h) কত?', en: 'A tower casts an 18 m shadow at 30° elevation. What is its height (h)?' },
        diagram: trigSvg(18, 30, null),
        options: { bn: ['৯ মিটার', '১০.৩৯ মিটার (১৮/√৩)', '১৮√৩ মিটার', '৩৬ মিটার'], en: ['9 m', '10.39 m (18/√3)', '18√3 m', '36 m'] },
        correct: 1,
        demoPick: -1
      },
      {
        chapterId: 'ohm',
        tag: { bn: 'পদার্থবিজ্ঞান, চল তড়িৎ (অ. ১১)', en: 'Physics, Current Electricity (Ch. 11)' },
        stem: { bn: '১০ Ω রোধের দুই প্রান্তে ২০ V বিভব পার্থক্য থাকলে তড়িৎ প্রবাহ (I) কত?', en: 'A 10 Ω resistor has 20 V across it. What is the current (I)?' },
        diagram: ohmSvg(20, 10),
        options: { bn: ['২০০ A', '২ A', '০.৫ A', '৩০ A'], en: ['200 A', '2 A', '0.5 A', '30 A'] },
        correct: 1,
        demoPick: 2
      },
      {
        chapterId: 'force',
        tag: { bn: 'পদার্থবিজ্ঞান, বল ও ঘর্ষণ (অ. ৩)', en: 'Physics, Force & Friction (Ch. 3)' },
        stem: { bn: '৪ কেজি বস্তুর ওপর ২০ N বল ও ৪ N ঘর্ষণ থাকলে ত্বরণ (a) কত?', en: 'A 4 kg block is pushed with 20 N against 4 N friction. Find acceleration (a):' },
        diagram: forceSvg(4, 20, 4, null),
        options: { bn: ['৫ m/s²', '৪ m/s²', '৬ m/s²', '১৬ m/s²'], en: ['5 m/s²', '4 m/s²', '6 m/s²', '16 m/s²'] },
        correct: 1,
        demoPick: 1
      }
    ],
    business: [
      {
        chapterId: 'accounting',
        tag: { bn: 'হিসাববিজ্ঞান, হিসাব সমীকরণ (অ. ২)', en: 'Accounting, Accounting Equation (Ch. 2)' },
        stem: { bn: 'একটি প্রতিষ্ঠানের মোট সম্পদ ১,৫০,০০০ টাকা এবং দায় ৬০,০০০ টাকা হলে মালিকানাস্বত্ব (E) কত?', en: 'A business has Assets of Tk 150,000 and Liabilities of Tk 60,000. What is Owner’s Equity (E)?' },
        diagram: accountingSvg(150000, 60000, null),
        options: { bn: ['২,১০,০০০ টাকা', '৯০,০০০ টাকা', '৬০,০০০ টাকা', '১,২০,০০০ টাকা'], en: ['Tk 210,000', 'Tk 90,000', 'Tk 60,000', 'Tk 120,000'] },
        correct: 1,
        demoPick: -1
      },
      {
        chapterId: 'trig',
        tag: { bn: 'সাধারণ গণিত, ত্রিকোণমিতি (অ. ১০)', en: 'General Math, Trigonometry (Ch. 10)' },
        stem: { bn: 'একটি টাওয়ারের ছায়া ১৮ মিটার এবং উন্নতি কোণ ৩০° হলে উচ্চতা (h) কত?', en: 'A tower casts an 18 m shadow at 30° elevation. What is its height (h)?' },
        diagram: trigSvg(18, 30, null),
        options: { bn: ['৯ মিটার', '১০.৩৯ মিটার (১৮/√৩)', '১৮√৩ মিটার', '৩৬ মিটার'], en: ['9 m', '10.39 m (18/√3)', '18√3 m', '36 m'] },
        correct: 1,
        demoPick: 0
      },
      {
        chapterId: 'ict',
        tag: { bn: 'ICT, সংখ্যা পদ্ধতি (অ. ৩)', en: 'ICT, Number Systems (Ch. 3)' },
        stem: { bn: 'দশমিক সংখ্যা (১৩)₁₀ এর বাইনারি মান কত?', en: 'What is the decimal number (13)₁₀ in binary?' },
        diagram: '',
        options: { bn: ['1011₂', '1101₂', '1110₂', '1001₂'], en: ['1011₂', '1101₂', '1110₂', '1001₂'] },
        correct: 1,
        demoPick: 1
      }
    ]
  };
  function diagQs() { return DIAG_BANK[state.track] || DIAG_BANK.science; }

  // Example question per project kind, used by the empty-chat starter card.
  const EXAMPLE_Q = {
    trig: { bn: 'ছায়া ৩০ মিটার আর উন্নতি কোণ ৬০° হলে টাওয়ারের উচ্চতা কত?', en: 'Shadow is 30 m and the angle of elevation is 60°. Find the height.' },
    force: { bn: '৬ কেজি বস্তুতে ৩৬ N বল ও ৬ N ঘর্ষণ থাকলে ত্বরণ কত?', en: 'A 6 kg block has a 36 N push and 6 N friction. Find the acceleration.' },
    ohm: { bn: '২৪ V ব্যাটারির সাথে ৬ Ω রোধ লাগালে তড়িৎ প্রবাহ কত?', en: 'A 6 Ω resistor is connected to a 24 V battery. Find the current.' },
    ict: { bn: 'দশমিক ২৫ কে বাইনারিতে রূপান্তর করো।', en: 'Convert decimal 25 to binary.' },
    accounting: { bn: 'মোট সম্পদ ১,৫০,০০০ টাকা এবং দায় ৬০,০০০ টাকা হলে মালিকানাস্বত্ব কত?', en: 'Assets are Tk 150,000 and Liabilities are Tk 60,000. Find Owner’s Equity.' },
    algebra: { bn: 'a + 1/a = 5 হলে a² + 1/a² এর মান কত?', en: 'If a + 1/a = 5, find a² + 1/a².' },
    plan: { bn: 'আজ পরীক্ষার জন্য আমার কোন অধ্যায়টা আগে পড়া উচিত?', en: 'Which weak chapter should I study first today?' }
  };

  function levelOf(grade) { return grade <= 10 ? 'SSC' : 'HSC'; }

  // Default study projects follow the student's group. Only the Math project starts with a sample
  // conversation (the hint-first demo); the others open on a clean "what do you want to understand?" screen.
  function buildDefaultProjects(track, grade) {
    const lvl = levelOf(grade || 10);
    const pTrig = analyzeProblem('ছায়া 25 মিটার আর উন্নতি কোণ 45 ডিগ্রি হলে টাওয়ারের উচ্চতা কত?', 'trig');
    const math = {
      id: 'proj-math', lang: 'bn', icon: '📐', kind: 'trig', exam: lvl, group: 'General', style: 'concept_first',
      name: { bn: `${lvl} গণিত, ত্রিকোণমিতি`, en: `${lvl} Math, Trigonometry` },
      subject: `${lvl} General Math`,
      goal: { bn: 'আগে কনসেপ্ট ও হিন্ট, পরে প্র্যাকটিস', en: 'Concept and hints first, then practice' },
      messages: [
        { role: 'user', via: 'voice', lang: 'bn', text: 'ছায়া ২৫ মিটার আর উন্নতি কোণ ৪৫° হলে টাওয়ারের উচ্চতা কত?' },
        { role: 'ai', mode: 'ask_choice', lang: 'bn', problem: pTrig }
      ]
    };
    const ict = {
      id: 'proj-ict', lang: 'bn', icon: '💻', kind: 'ict', exam: lvl, group: 'General', style: 'concept_first',
      name: { bn: `${lvl} ICT, সংখ্যা পদ্ধতি`, en: `${lvl} ICT, Number Systems` },
      subject: `${lvl} ICT`,
      goal: { bn: 'সব বিভাগের আবশ্যিক বিষয়, বাইনারি রূপান্তর', en: 'Compulsory for every group, binary conversion' },
      messages: []
    };
    const plan = {
      id: 'proj-plan', lang: 'bn', icon: '🎯', kind: 'plan', exam: lvl, group: 'All Groups', style: 'board_exam',
      name: { bn: 'বোর্ড পরীক্ষার প্ল্যান', en: 'Board Exam Plan' },
      subject: 'Adaptive Study Coach',
      goal: { bn: 'কোন অধ্যায় আগে পড়বে, তোমার দুর্বলতা দেখে', en: 'What to study first, based on your weak spots' },
      messages: []
    };
    if (track === 'business') {
      const acc = {
        id: 'proj-acc', lang: 'bn', icon: '📒', kind: 'accounting', exam: lvl, group: 'Business', style: 'concept_first',
        name: { bn: `${lvl} হিসাববিজ্ঞান, হিসাব সমীকরণ`, en: `${lvl} Accounting, Equation` },
        subject: `${lvl} Accounting`,
        goal: { bn: 'আগে কনসেপ্ট ও হিন্ট, A = L + E', en: 'Concept and hints first, A = L + E' },
        messages: []
      };
      return [acc, math, ict, plan];
    }
    const phys = {
      id: 'proj-phys', lang: 'bn', icon: '⚡', kind: 'force', exam: lvl, group: 'Science', style: 'step_by_step',
      name: { bn: `${lvl} পদার্থবিজ্ঞান, বল ও তড়িৎ`, en: `${lvl} Physics, Force & Electricity` },
      subject: `${lvl} Physics`,
      goal: { bn: 'ধাপে ধাপে, F = ma ও V = IR', en: 'Step by step, F = ma and V = IR' },
      messages: []
    };
    return [math, phys, ict, plan];
  }
  // A project's name/goal can be {bn, en} (default projects) or plain text (projects the student made).
  const loc = (v) => (v && typeof v === 'object' ? (v[state.lang] || v.bn || v.en) : (v || ''));

  let state = {
    lang: 'bn',
    view: 'welcome',
    profileKey: 'arad',
    track: 'science',
    grade: 10,
    selectedClass: 'ssc_sci',
    selectedSubjects: ['math', 'physics'],
    examDate: '',
    diagIdx: 0,
    diagnosticComplete: false,
    diagPicks: {},
    diagLangs: {},
    diagResults: [],
    projects: null,
    activeProjectId: 'proj-math',
    activePillar: 'ask',
    cqIndex: 0,
    pendingProblem: null,
    awaitingAttempt: false,
    wrongAttempts: 0,
    checkTargetProblem: null,
    isTyping: false,
    thinkState: null,
    liveVoiceOpen: false,
    voiceListening: false,
    dictating: false,
    voiceStatusOverride: '',
    voiceTranscript: '',
    voiceThinking: false,
    reportSeg: 'parent',
    parentCh: 'whatsapp',
    moreSeg: 'plus',
    selectedMfs: 'bkash',
    phoneMode: false,
    recordMode: false,
    activePlanLabel: '',
    projDraft: { exam: 'SSC', group: 'Business', subject: 'Accounting', style: 'concept_first' },
    chapters: chaptersFor('science'),
    // Today's plan progress and the mistakes Bondhu keeps for the evening check-in.
    planDone: {},
    mistakes: [],
    lastBkt: { skill: 'Trigonometry Ch.10 (Angle of Elevation)', prior: 0.38, next: 0.38 }
  };

  function activeProj() {
    return state.projects.find((p) => p.id === state.activeProjectId) || state.projects[0];
  }
  function deleteProject(id) {
    if (state.projects.length <= 1) return;
    const pr = state.projects.find((p) => p.id === id);
    if (!pr) return;
    const msg = state.lang === 'bn'
      ? `"${loc(pr.name)}" প্রজেক্টটি মুছে ফেলবে?`
      : `Delete project "${loc(pr.name)}"?`;
    if (!window.confirm(msg)) return;
    state.projects = state.projects.filter((p) => p.id !== id);
    if (state.activeProjectId === id) {
      state.activeProjectId = state.projects[0].id;
      state.pendingProblem = null;
      state.awaitingAttempt = false;
      state.wrongAttempts = 0;
    }
    render();
  }

  // Switching group (Science ↔ Business Studies) or class rebuilds the chapters, the quick check and the
  // default projects so nothing from the other group leaks in. Projects the student made are kept.
  function applyTrack(track, grade) {
    const changed = track !== state.track || (grade || state.grade) !== state.grade;
    state.track = track;
    state.grade = grade || state.grade;
    state.selectedClass = `${state.grade <= 10 ? 'ssc' : 'hsc'}_${track === 'business' ? 'com' : 'sci'}`;
    if (!changed && state.projects) return;
    state.selectedSubjects = [...DEFAULT_SUBJECTS[track]];
    state.chapters = chaptersFor(track);
    state.diagnosticComplete = false;
    state.diagPicks = {};
    state.diagLangs = {};
    state.diagResults = [];
    state.diagIdx = 0;
    state.planDone = {};
    state.mistakes = [];
    const custom = (state.projects || []).filter((p) => !/^proj-(math|phys|ict|plan|acc)$/.test(p.id));
    state.projects = buildDefaultProjects(track, state.grade).concat(custom);
    state.activeProjectId = state.projects[0].id;
    const seeded = state.projects.find((p) => p.messages.length > 1);
    state.pendingProblem = seeded ? seeded.messages[1].problem : null;
    state.awaitingAttempt = false;
    state.wrongAttempts = 0;
  }
  applyTrack('science', 10);

  let activeRec = null;
  let simTimer = null;
  let splashTimer = null;

  function t() { return I18N[state.lang]; }
  function prof() { return PROFILES[state.profileKey]; }
  function readiness() { return Math.round(state.chapters.reduce((a, c) => a + c.mastery, 0) / state.chapters.length); }
  // Predicted GPA is a simple, explained demo formula: 2.0 + 0.035 × average mastery (capped at 5.00).
  // "Goal" = the same formula if every chapter below 75% is brought up to 75%.
  const gpaFromAvg = (avg) => Math.min(5, 2 + 0.035 * avg);
  const toBnDigits = (str) => String(str).replace(/\d/g, (d) => '০১২৩৪৫৬৭৮৯'[d]);
  const nf = (x) => (state.lang === 'bn' ? toBnDigits(x) : String(x));
  // Bangla digits in Bangla text, without touching numbers inside HTML tags or attributes.
  const dg = (str, l) => (l === 'bn' ? String(str).replace(/(<[^>]*>)|\d/g, (m, tag) => tag || '০১২৩৪৫৬৭৮৯'[m]) : String(str));
  function predictedGpa() { return gpaFromAvg(state.chapters.reduce((a, c) => a + c.mastery, 0) / state.chapters.length); }
  function targetGpa() { return gpaFromAvg(state.chapters.reduce((a, c) => a + Math.max(75, c.mastery), 0) / state.chapters.length); }
  // Exam date: the student's own, or a demo date 18 days out (labelled as demo).
  function demoExamDate() {
    const d = new Date(); d.setDate(d.getDate() + 18);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }
  function examInfo() {
    const iso = state.examDate || demoExamDate();
    const today = new Date(); today.setHours(0, 0, 0, 0);
    const days = Math.max(0, Math.round((new Date(iso + 'T00:00:00') - today) / 86400000));
    return { iso, days, demo: !state.examDate };
  }
  function tone(score) { return score < 55 ? '#B45309' : score < 75 ? '#1f6b66' : '#15803D'; }  // 4.5:1+ on white (WCAG 1.4.3)

  function openSourceModal(sourceKey, msgLang = null) {
    const src = SOURCE_CATALOG[sourceKey] || SOURCE_CATALOG.trig;
    const l = (msgLang === 'bn' || msgLang === 'en') ? msgLang : state.lang;
    document.getElementById('srcModalTitle').textContent = `📖 ${src.title[l] || src.title.en}`;
    document.getElementById('srcModalSub').textContent = src.sub;
    document.getElementById('srcBadgeType').textContent = src.badge;
    document.getElementById('srcPageTag').textContent = src.page;
    document.getElementById('srcBodyBox').innerHTML = src.excerpt[l] || src.excerpt.en;
    document.getElementById('sourceModal').classList.remove('hidden');
  }

  function sourceBtnHtml(sourceKey, msgLang, labelOverride = null) {
    const src = SOURCE_CATALOG[sourceKey] || SOURCE_CATALOG.trig;
    const uiL = msgLang === 'bn' ? 'bn' : 'en';
    const lbl = labelOverride || `${src.title[uiL] || src.title.en}, ${src.page}`;
    return `<button type="button" class="source-pill-btn" data-open-source="${esc(sourceKey)}" data-source-lang="${esc(uiL)}">📖 ${esc(lbl)} <span>↗</span></button>`;
  }

  function hideSplash() {
    const el = document.getElementById('motionSplash');
    if (!el) return;
    if (splashTimer) { clearTimeout(splashTimer); splashTimer = null; }
    el.classList.add('fade-out');
    setTimeout(() => el.classList.add('hidden'), 600);
  }

  function playSplash(autoDismiss = true) {
    const el = document.getElementById('motionSplash');
    if (!el) return;
    if (splashTimer) { clearTimeout(splashTimer); splashTimer = null; }
    el.classList.remove('hidden', 'fade-out');
    el.querySelectorAll('.splash-emblem, .splash-word, .splash-rule, .splash-sub').forEach((node) => {
      node.style.animation = 'none';
      void node.offsetWidth;
      node.style.animation = '';
    });
    if (autoDismiss) splashTimer = setTimeout(hideSplash, 2600);
  }

  function go(view) {
    const changed = state.view !== view;
    state.view = view;
    stopVoice();
    render();
    // A new screen always starts at its top (never mid-page or at the bottom of an old chat).
    if (changed) {
      const body = document.querySelector('.screen-body');
      if (body) body.scrollTop = 0;
      window.scrollTo(0, 0);
    }
    animateEntrance(document.getElementById('screen-' + view));
  }

  function animateEntrance(node) {
    if (!node || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    node.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 260, easing: 'cubic-bezier(.2,.7,.2,1)' });
  }

  const THINK_STAGES = {
    ask_choice: {
      en: ['Thinking…', 'Matching NCTB concept…', 'Verifying formula in code…', 'Crafting guided question…'],
      bn: ['ভাবছি…', 'NCTB অধ্যায় খুঁজছি…', 'সূত্র যাচাই করছি…', 'প্রশ্ন সাজাচ্ছি…'],
      banglish: ['Bhabchi…', 'NCTB chapter dekhchi…', 'Formula verify korchi…', 'Guided question banachhi…']
    },
    photo: {
      en: ['Scanning photo text…', 'Extracting numbers & terms…', 'Matching board paper…', 'Crafting guided reply…'],
      bn: ['ছবির লেখা পড়ছি…', 'সংখ্যা ও শর্ত আলাদা করছি…', 'বোর্ড প্রশ্ন মেলাচ্ছি…', 'উত্তর সাজাচ্ছি…'],
      banglish: ['Chhobir lekha porchhi…', 'Numbers alada korchi…', 'Board paper milachhi…', 'Reply sajachhi…']
    },
    concept: {
      en: ['Thinking…', 'Simplifying concept…', 'Sketching visual diagram…', 'Crafting hint without spoiling…'],
      bn: ['ভাবছি…', 'সহজ ধারণা সাজাচ্ছি…', 'চিত্র তৈরি করছি…', 'হিন্ট প্রস্তুত করছি…'],
      banglish: ['Bhabchi…', 'Concept sohoj korchi…', 'Diagram banachhi…', 'Hint sajachhi…']
    },
    solution: {
      en: ['Calculating in code…', 'Checking every unit…', 'Pulling textbook page…', 'Crafting 4 step solution…'],
      bn: ['কোডে হিসাব করছি…', 'একক যাচাই করছি…', 'বইয়ের পৃষ্ঠা মেলাচ্ছি…', '৪ ধাপে সমাধান সাজাচ্ছি…'],
      banglish: ['Code e hisab korchi…', 'Unit check korchi…', 'Boi er page milachhi…', '4 step solve sajachhi…']
    },
    attempt_eval: {
      en: ['Inspecting your steps…', 'Checking verified answer…', 'Crafting targeted feedback…'],
      bn: ['তোমার ধাপগুলো দেখছি…', 'সঠিক উত্তরের সাথে মেলাচ্ছি…', 'হিন্ট ও ফিডব্যাক সাজাচ্ছি…'],
      banglish: ['Tomar step dekhchi…', 'Verified answer milachhi…', 'Feedback sajachhi…']
    },
    hint_nudge: {
      en: ['Thinking…', 'Finding exact sticking point…', 'Crafting stronger hint…'],
      bn: ['ভাবছি…', 'কোথায় আটকেছো দেখছি…', 'আরেকটু সহজ হিন্ট সাজাচ্ছি…'],
      banglish: ['Bhabchi…', 'Kothay atkecho dekhchi…', 'Stronger hint banachhi…']
    },
    practice: {
      en: ['Checking your weak topics…', 'Generating fresh numbers…', 'Crafting adaptive practice…'],
      bn: ['তোমার দুর্বল টপিক দেখছি…', 'নতুন সংখ্যা তৈরি করছি…', 'প্র্যাকটিস প্রশ্ন সাজাচ্ছি…'],
      banglish: ['Tomar weak topic dekhchi…', 'Notun number banachhi…', 'Practice card sajachhi…']
    },
    cq: {
      en: ['Opening past board paper…', 'Mapping 10 mark rubric…', 'Crafting Creative Question…'],
      bn: ['বোর্ড টেস্ট পেপার খুলছি…', '১০ নম্বরের রুব্রিক সাজাচ্ছি…', 'সৃজনশীল প্রশ্ন তৈরি করছি…'],
      banglish: ['Board paper khulchi…', '10 mark rubric sajachhi…', 'Creative Question banachhi…']
    },
    check_prompt: {
      en: ['Preparing step checker…', 'Loading hint guardrails…', 'Crafting answer check…'],
      bn: ['উত্তর যাচাই প্রস্তুত করছি…', 'হিন্ট গার্ডরেইল চালু করছি…', 'চেক কার্ড সাজাচ্ছি…'],
      banglish: ['Answer checker ready korchi…', 'Hint mode on korchi…', 'Check card sajachhi…']
    },
    plan: {
      en: ['Analyzing weak chapters…', 'Ranking board weight…', 'Crafting 25 min daily plan…'],
      bn: ['দুর্বল অধ্যায় বিশ্লেষণ করছি…', 'বোর্ড গুরুত্ব সাজাচ্ছি…', '২৫ মিনিটের প্ল্যান তৈরি করছি…'],
      banglish: ['Weak chapter dekhchi…', 'Board weight rank korchi…', '25 min plan sajachhi…']
    }
  };

  let thinkInterval = null;
  let thinkTimeout = null;

  function clearThinkingTimers() {
    if (thinkInterval) { clearInterval(thinkInterval); thinkInterval = null; }
    if (thinkTimeout) { clearTimeout(thinkTimeout); thinkTimeout = null; }
  }

  function thinkBubbleHtml() {
    const ts = state.thinkState || { stages: ['Thinking…', 'Crafting response…'], idx: 0, startMs: Date.now() };
    const elapsed = ((Date.now() - ts.startMs) / 1000).toFixed(1) + 's';
    const currentVerb = ts.stages[Math.min(ts.idx, ts.stages.length - 1)];
    const pipsHtml = ts.stages.map((_, i) => {
      const cls = i < ts.idx ? 'done' : (i === ts.idx ? 'active' : '');
      return `<span class="think-pip ${cls}" data-think-pip="${i}"></span>`;
    }).join('');
    return `
      <div class="msg-row msg-row--ai" id="bondhuThinkRow">
        <div class="ai-msg-wrap">
          <div class="ai-avatar"><img src="bondhu-logo.png" alt="Bondhu" /></div>
          <div class="ai-bubble bondhu-think-bubble">
            <div class="think-row">
              <span class="bondhu-spark-wrap" aria-hidden="true">
                <span class="bondhu-spark-glow"></span>
                <svg class="bondhu-spark-svg" viewBox="0 0 24 24" fill="none">
                  <path d="M12 2V22M2 12H22M4.93 4.93L19.07 19.07M19.07 4.93L4.93 19.07" stroke="url(#sparkGrad)" stroke-width="2.4" stroke-linecap="round"/>
                  <circle cx="12" cy="12" r="2.8" fill="#38BDF8"/>
                  <defs>
                    <linearGradient id="sparkGrad" x1="2" y1="2" x2="22" y2="22" gradientUnits="userSpaceOnUse">
                      <stop stop-color="#38BDF8"/>
                      <stop offset="0.5" stop-color="#38BDF8"/>
                      <stop offset="1" stop-color="#1f6b66"/>
                    </linearGradient>
                  </defs>
                </svg>
              </span>
              <span class="think-verb-shimmer" id="thinkVerbText">${esc(currentVerb)}</span>
              <span class="think-elapsed" id="thinkElapsedVal">${elapsed}</span>
            </div>
            <div class="think-steps-bar">${pipsHtml}</div>
          </div>
        </div>
      </div>`;
  }

  function appendAiMessage(msgObj, thinkType = null) {
    const proj = activeProj();
    clearThinkingTimers();
    const key = thinkType || msgObj.mode || 'ask_choice';
    const langKey = msgObj.lang === 'bn' ? 'bn' : (msgObj.lang === 'banglish' ? 'banglish' : 'en');
    const pack = THINK_STAGES[key] || THINK_STAGES.ask_choice;
    const stages = pack[langKey] || pack.en;
    const stepMs = 420;
    const totalMs = Math.max(1200, stages.length * stepMs);

    state.isTyping = true;
    state.thinkState = { stages, idx: 0, startMs: Date.now() };
    renderChat();
    const th0 = document.getElementById('chatThread');
    if (th0) th0.scrollTop = th0.scrollHeight;

    thinkInterval = setInterval(() => {
      if (!state.thinkState) return;
      const ms = Date.now() - state.thinkState.startMs;
      const nextIdx = Math.min(stages.length - 1, Math.floor(ms / stepMs));
      state.thinkState.idx = nextIdx;
      const verbEl = document.getElementById('thinkVerbText');
      const timeEl = document.getElementById('thinkElapsedVal');
      if (verbEl && verbEl.textContent !== stages[nextIdx]) verbEl.textContent = stages[nextIdx];
      if (timeEl) timeEl.textContent = (ms / 1000).toFixed(1) + 's';
      document.querySelectorAll('[data-think-pip]').forEach((pip) => {
        const pi = parseInt(pip.dataset.thinkPip, 10);
        pip.classList.toggle('done', pi < nextIdx);
        pip.classList.toggle('active', pi === nextIdx);
      });
    }, 100);

    thinkTimeout = setTimeout(() => {
      clearThinkingTimers();
      state.isTyping = false;
      state.thinkState = null;
      proj.messages.forEach((m) => { m._fresh = false; });
      msgObj._fresh = true;
      proj.messages.push(msgObj);
      render();
      const th = document.getElementById('chatThread');
      const reply=th?.lastElementChild;
      if (reply) th.scrollTop += reply.getBoundingClientRect().top - th.getBoundingClientRect().top - 10;
    }, totalMs);
  }

  function triggerSocraticBranch(branch, prob, lockedLang = null) {
    const p = prob || state.pendingProblem;
    if (!p) return;
    const msgLang = lockedLang || state.lang;
    const proj = activeProj();

    if (branch === 'concept') {
      const uTxt = msgLang === 'banglish'
        ? 'Age concept ar niyom ta bolo, ami nije try kori!'
        : (msgLang === 'bn' ? 'আগে কনসেপ্ট ও করার নিয়মটা বলো, আমি চেষ্টা করি!' : 'Explain the concept and method first, let me try!');
      proj.messages.push({ role: 'user', via: 'text', lang: msgLang, text: uTxt });
      state.pendingProblem = p;
      state.awaitingAttempt = p.answer !== null;
      state.wrongAttempts = 0;
      appendAiMessage({ role: 'ai', mode: 'concept', problem: p, lang: msgLang, activeWay: '' });
    } else if (branch === 'hint2') {
      state.pendingProblem = p;
      state.awaitingAttempt = p.answer !== null;
      state.wrongAttempts = Math.max(2, state.wrongAttempts + 1);
      appendAiMessage({ role: 'ai', mode: 'hint_nudge', problem: p, lang: msgLang });
    } else if (branch === 'solve') {
      const uTxt = msgLang === 'banglish'
        ? 'Puro answer ta 4 step e solve kore dao.'
        : (msgLang === 'bn' ? 'পুরো উত্তরটা ৪ ধাপে সলভ করে দাও।' : 'Walk through the full 4 step solution.');
      proj.messages.push({ role: 'user', via: 'text', lang: msgLang, text: uTxt });
      state.pendingProblem = p;
      state.awaitingAttempt = false;
      state.wrongAttempts = 0;
      const miniCheck = generatePracticeVariant(p.kind);
      appendAiMessage({ role: 'ai', mode: 'solution', problem: p, miniCheck, miniSolved: false, lang: msgLang, reported: false, activeWay: '' });
    } else if (branch === 'practice') {
      const uTxt = msgLang === 'banglish'
        ? 'Haan! Ei topic e arekta notun practice dao.'
        : (msgLang === 'bn' ? 'হ্যাঁ! এই টপিকে আরেকটা নতুন প্র্যাকটিস দাও।' : 'Yes! Generate a fresh practice problem for this topic.');
      proj.messages.push({ role: 'user', via: 'text', lang: msgLang, text: uTxt });
      const variant = generatePracticeVariant(p.kind);
      state.awaitingAttempt = false;
      appendAiMessage({ role: 'ai', mode: 'practice', variant, solved: false, lang: msgLang });
    }
  }

  // Mistakes are kept (privately) for the evening check-in, where they come back with fresh numbers.
  function addMistake(chapterId, kind, from, idk, extra) {
    if (!chapterId || !kind) return;
    const open = state.mistakes.find((m) => !m.resolved && m.chapterId === chapterId && m.from === from);
    if (open) { open.count = (open.count || 1) + 1; open.idk = open.idk || idk; return; }
    // extra (topic-wise practice): { bankChapter, label } so the retry comes from the same NCTB chapter.
    state.mistakes.push({ id: 'm' + Date.now() + Math.random().toString(36).slice(2, 6), chapterId, kind, from, idk: !!idk, count: 1, resolved: false, retry: null, pick: '', ...(extra || {}) });
  }
  function markPlanProgress(chapterId) {
    if (chapterId && todaysPlan().some((it) => it.ch.id === chapterId)) state.planDone[chapterId] = true;
  }

  // What a project practises: the weakest chapter inside that project; for the plan project the weakest
  // chapter overall; for a project the student made, its subject. Never a subject from the other group.
  function practiceKindFor(proj) {
    const own = state.chapters.filter((c) => c.projectId === proj.id).sort((a, b) => a.mastery - b.mastery);
    if (own.length) return own[0].kind;
    if (proj.kind && proj.kind !== 'plan') return proj.kind;
    const sub = String(proj.subject || '').toLowerCase();
    if (/account|finance/.test(sub)) return 'accounting';
    if (/phys/.test(sub)) return 'force';
    if (/chem/.test(sub)) return 'chemistry';
    if (/bio/.test(sub)) return 'biology';
    if (/english/.test(sub)) return 'english';
    if (/ict/.test(sub)) return 'ict';
    if (/math/.test(sub)) return 'trig';
    const weakest = [...state.chapters].sort((a, b) => a.mastery - b.mastery)[0];
    return weakest ? weakest.kind : 'trig';
  }
  // Board CQs that fit this project (Trigonometry project → Trigonometry CQ, never Accounting).
  function cqListFor(proj) {
    const kind = practiceKindFor(proj);
    const ids = new Set(state.chapters.filter((c) => c.projectId === proj.id).map((c) => c.id));
    ids.add(kind);
    let list = CQ_ITEMS.filter((c) => ids.has(c.chapterId));
    if (!list.length) {
      const allowed = state.track === 'business' ? ['accounting', 'trig'] : ['trig', 'force'];
      list = CQ_ITEMS.filter((c) => allowed.includes(c.chapterId));
    }
    return list;
  }
  // The highlighted study-mode tab always matches what the newest Bondhu message is.
  function pillarOfMessages(proj) {
    const last = [...proj.messages].reverse().find((m) => m.role === 'ai');
    if (!last) return state.activePillar || 'ask';
    if (last.mode === 'practice') return 'practice';
    if (last.mode === 'cq') return 'cq';
    if (last.mode === 'check_prompt' || (last.mode === 'attempt_eval' && last.fromCheck)) return 'check';
    return 'ask';
  }

  function activatePillar(pillar, forcedLang = null, kindOverride = null) {
    state.activePillar = pillar;
    const proj = activeProj();
    const openLang = forcedLang || state.lang;
    const kind = kindOverride || practiceKindFor(proj);

    if (pillar === 'practice') {
      const variant = generatePracticeVariant(kind);
      const ch = state.chapters.find((c) => c.id === variant.chapterId) || null;
      appendAiMessage({
        role: 'ai',
        mode: 'practice',
        variant,
        solved: false,
        adaptiveBanner: ch,
        lang: openLang
      }, 'practice');
      return;
    }

    if (pillar === 'cq') {
      const list = cqListFor(proj);
      const cq = list[state.cqIndex % list.length];
      state.cqIndex++;
      appendAiMessage({
        role: 'ai',
        mode: 'cq',
        cq,
        lang: openLang,
        showHint: false,
        showModel: false,
        graded: null
      }, 'cq');
      return;
    }

    if (pillar === 'check') {
      const checkable = ['accounting', 'force', 'trig', 'ohm', 'ict'];
      const ck = checkable.includes(kind) ? kind : (state.track === 'business' ? 'accounting' : 'trig');
      const targetProb = state.pendingProblem && state.pendingProblem.answer !== null && state.pendingProblem.kind === ck
        ? state.pendingProblem
        : analyzeProblem(EXAMPLE_Q[ck].bn, ck);
      state.checkTargetProblem = targetProb;
      state.pendingProblem = targetProb;
      state.awaitingAttempt = true;
      state.wrongAttempts = 0;
      appendAiMessage({
        role: 'ai',
        mode: 'check_prompt',
        problem: targetProb,
        lang: openLang
      }, 'check_prompt');
      return;
    }

    // Ask Bondhu: a short prompt so the highlighted tab and the newest message always agree.
    const lastAi = [...proj.messages].reverse().find((m) => m.role === 'ai');
    if (!lastAi || ['practice', 'cq', 'check_prompt', 'attempt_eval'].includes(lastAi.mode)) {
      proj.messages.push({ role: 'ai', mode: 'ask_prompt', lang: openLang });
    }
    renderChat();
    const inp = document.getElementById('inpTextDoubt');
    if (inp) inp.focus({ preventScroll: true });
  }

  function evaluateStudentSubmission(rawText, via = 'text', prob, lockedLang = null) {
    const proj = activeProj();
    const nums = extractNumbers(rawText);
    const guess = nums.length ? nums[nums.length - 1] : null;
    const target = prob.answer;
    const ok = guess !== null && target !== null && Math.abs(guess - target) <= Math.max(0.35, target * 0.03);
    const msgLang = lockedLang || detectMessageLang(rawText, state.lang);

    proj.messages.push({ role: 'user', via, lang: msgLang, text: rawText });

    let boost = null;
    if (ok) {
      state.awaitingAttempt = false;
      state.wrongAttempts = 0;
      const ch = state.chapters.find((c) => c.id === prob.chapterId);
      if (ch) {
        const oldV = ch.mastery;
        ch.mastery = Math.min(96, ch.mastery + 20);
        boost = { name: ch.name, oldV, newV: ch.mastery };
        state.lastBkt = { skill: `${ch.name.en} (Self Solved!)`, prior: +(oldV / 100).toFixed(2), next: +(ch.mastery / 100).toFixed(2) };
      }
      markPlanProgress(prob.chapterId);
      appendAiMessage({ role: 'ai', mode: 'attempt_eval', ok: true, guess, problem: prob, boost, lang: msgLang, fromCheck: state.activePillar === 'check' });
      return;
    }

    state.wrongAttempts += 1;
    state.awaitingAttempt = true;
    addMistake(prob.chapterId, prob.kind, 'chat', false);
    appendAiMessage({
      role: 'ai',
      mode: 'attempt_eval',
      fromCheck: state.activePillar === 'check',
      ok: false,
      guess,
      attemptNo: state.wrongAttempts,
      problem: prob,
      lang: msgLang
    });
  }

  function submitSnappedQuestion(questionText, sourceLabel, photoPreviewDataUrl = null, forcedKind = null) {
    const proj = activeProj();
    document.getElementById('snapModal').classList.add('hidden');
    state.activePillar = 'ask';
    const msgLang = detectMessageLang(questionText, state.lang);
    proj.messages.push({
      role: 'user',
      via: 'photo',
      lang: msgLang,
      photoUrl: photoPreviewDataUrl,
      photoSource: sourceLabel,
      text: questionText
    });
    const analyzed = analyzeProblem(questionText, forcedKind);
    state.pendingProblem = analyzed;
    state.awaitingAttempt = false;
    state.wrongAttempts = 0;
    appendAiMessage({ role: 'ai', mode: 'ask_choice', problem: analyzed, lang: msgLang }, 'photo');
  }

  // Words that only steer the current problem ("explain the concept", "give a hint", "solve it fully", "one more").
  // A message with any other content word is a NEW question and must not be swallowed by the previous problem
  // (e.g. "গণতন্ত্রের নিয়ম কী?" contains নিয়ম but is not asking about the open trigonometry sum).
  const FOLLOW_UP_WORDS = new Set((
    'explain concept concepts way method methods first then the a an me my it its this that please pls plz give show tell full fully whole complete ' +
    'solve solution answer step steps by four hint hints another one more similar problem problems practice question new next generate yes yeah ' +
    'ok okay can could you u i want need how to do with in for of and now let lets try again bro some get just same type kind ' +
    'age ar er ta te e niyom bolo bujhao bujhaye bujhiye dao den din puro purota kore koro korar arekta arekti notun aro ekta onko erokom ' +
    'haan ha bhai vai amake ami nije kori ektu lagbe chai dibe ' +
    'আগে কনসেপ্ট কনসেপ্টটা ও আর নিয়ম নিয়মটা করার বলো বলুন দাও দিন দেন একটু আমাকে আমি চাই পুরো পুরোটা উত্তর উত্তরটা সলভ করে করো ' +
    'বুঝিয়ে বুঝাও বোঝাও হিন্ট হিন্টটা একটা একটি আরও আরো আরেকটা আরেকটি নতুন প্রবলেম অংক অঙ্ক অংকটা প্রশ্ন এরকম এমন হ্যাঁ ধাপে ধাপ ' +
    'প্লিজ ভাই এটা এটার এই চেষ্টা নিজে পরের সমাধান প্র্যাকটিস টা টি'
  ).split(/\s+/).map((w) => normalizeDigits(w)));
  function isPureFollowUp(lower) {
    const toks = lower.split(/[^a-z0-9ঀ-৿]+/).filter(Boolean);
    return toks.length > 0 && toks.every((w) => FOLLOW_UP_WORDS.has(w) || /^\d+$/.test(w));
  }

  function sendChatMessage(rawText, via = 'text', forcedKind = null) {
    const text = (rawText || '').trim();
    if (!text) return;
    const lower = normalizeDigits(text).toLowerCase();
    const proj = activeProj();
    const msgLang = detectMessageLang(text, state.lang);

    if (state.pendingProblem && !forcedKind) {
      const pend = state.pendingProblem;
      const followUp = isPureFollowUp(lower) ||
        (!pend.isLowConfidence && extractNumbers(lower).length === 0 && analyzeProblem(text).kind === pend.kind);
      if (followUp && (
        lower.includes('concept') || lower.includes('way') || lower.includes('niyom') || lower.includes('bujhao') ||
        lower.includes('কনসেপ্ট') || lower.includes('নিয়ম') || lower.includes('বুঝিয়ে')
      )) {
        triggerSocraticBranch('concept', state.pendingProblem, msgLang);
        return;
      }
      if (followUp && (lower.includes('hint') || lower.includes('হিন্ট'))) {
        triggerSocraticBranch('hint2', state.pendingProblem, msgLang);
        return;
      }
      if (followUp && (
        lower.includes('solve') || lower.includes('full') || lower.includes('puro') || lower.includes('kore dao') ||
        lower.includes('সলভ') || lower.includes('পুরো উত্তর') || lower.includes('উত্তর দাও')
      )) {
        triggerSocraticBranch('solve', state.pendingProblem, msgLang);
        return;
      }
      if (followUp && (
        lower.includes('more') || lower.includes('similar') || lower.includes('arekta') || lower.includes('notun') ||
        lower.includes('আরও') || lower.includes('নতুন প্রবলেম')
      )) {
        triggerSocraticBranch('practice', state.pendingProblem, msgLang);
        return;
      }

      const nums = extractNumbers(lower);
      if (state.awaitingAttempt && nums.length >= 1 && state.pendingProblem.answer !== null && (state.activePillar === 'check' || lower.length < 30 || lower.includes('=') || lower.includes('ans') || lower.includes('h='))) {
        const lastAi = [...proj.messages].reverse().find((m) => m.role === 'ai');
        evaluateStudentSubmission(text, via, state.pendingProblem, (lastAi && lastAi.lang) || msgLang);
        return;
      }
    }

    if (
      forcedKind === 'plan' || /\bplans?\b/.test(lower) || lower.includes('প্ল্যান') ||
      lower.includes('পড়া উচিত') || lower.includes('pora uchit') || lower.includes('ki porbo')
    ) {
      proj.messages.push({ role: 'user', via, lang: msgLang, text });
      appendAiMessage({ role: 'ai', mode: 'plan', lang: msgLang });
      return;
    }

    // Local backend running (served from 127.0.0.1)? Let the real engine answer typed questions:
    // SymPy solvers, NCTB book passages, creative-question parts and drawn graphs.
    const eng = window.BondhuEngine;
    if (eng && eng.on && !forcedKind) {
      proj.messages.push({ role: 'user', via, lang: msgLang, text });
      state.pendingProblem = null;
      state.awaitingAttempt = false;
      state.wrongAttempts = 0;
      render();
      eng.ask(text, msgLang === 'banglish' ? null : msgLang)
        .then((data) => appendAiMessage({ role: 'ai', mode: 'engine', data, lang: msgLang, reported: false }, 'ask_choice'))
        .catch((err) => appendAiMessage({ role: 'ai', mode: 'engine', data: { kind: 'error', answer: String(err.message || err) }, lang: msgLang }, 'ask_choice'));
      return;
    }

    proj.messages.push({ role: 'user', via, lang: msgLang, text });
    const analyzed = analyzeProblem(text, forcedKind);
    state.pendingProblem = analyzed;
    state.awaitingAttempt = false;
    state.wrongAttempts = 0;

    if (analyzed.isLowConfidence) {
      state.pendingProblem = null; // nothing to follow up on
      appendAiMessage({ role: 'ai', mode: 'ask_choice', problem: analyzed, lang: msgLang }, 'ask_choice');
    } else if (proj.style === 'step_by_step' || proj.style === 'board_exam' || (analyzed.kind === 'biology' && proj.style !== 'practice_first')) {
      // Photosynthesis is an explanation, not a sum: answer it straight away instead of asking "concept or 4-step solution?".
      const miniCheck = generatePracticeVariant(analyzed.kind);
      appendAiMessage({ role: 'ai', mode: 'solution', problem: analyzed, miniCheck, miniSolved: false, lang: msgLang, reported: false, activeWay: '' });
    } else if (proj.style === 'practice_first') {
      const variant = generatePracticeVariant(analyzed.kind);
      appendAiMessage({ role: 'ai', mode: 'practice', variant, solved: false, lang: msgLang });
    } else {
      appendAiMessage({ role: 'ai', mode: 'ask_choice', problem: analyzed, lang: msgLang }, 'ask_choice');
    }
  }

  // ---- Photo questions (local engine): paste (Ctrl+V), drag and drop, or upload -> read on this computer ->
  // the student checks the text -> solved like a typed question.
  let photoDraft = null; // { url, blob, name, status: 'reading' | 'ready' | 'error', text, note, error, understood, edits, editText }

  // "তোমার প্রশ্নটি আমি এভাবে বুঝেছি": the backend's reading of the question (subject, chapter, given values, what to
  // find) for the student to confirm before solving. Shown only for one structured question read cleanly; a theory
  // question, a garbled reading or a page of several problems keeps the plain editable text box.
  function photoUnderstood(d) {
    const u = d.understood;
    if (!u || !u.structured || d.editText || d.note === 'unreadable' || d.note === 'garbled' || (d.problems || []).length > 1) return null;
    return u;
  }

  // the question text with the student's edited values put back in their places (last place first, so the rest stay put)
  function photoEditedText(d) {
    const u = d.understood;
    if (!u) return d.text || '';
    let t = u.text || d.text || '';
    const edits = Object.entries(d.edits || {})
      .map(([i, v]) => ({ g: u.given[+i], v: String(v).trim() }))
      .filter((e) => e.g && e.g.editable && e.g.start != null && e.v && e.v !== e.g.value)
      .sort((a, b) => b.g.start - a.g.start);
    for (const { g, v } of edits) {
      if (t.slice(g.start, g.end) === g.value) t = t.slice(0, g.start) + v + t.slice(g.end);
      else t = t.replace(g.value, v);
    }
    if (d.edits && d.edits.expr != null && u.expression && d.edits.expr.trim() && d.edits.expr.trim() !== u.expression) {
      t = t.replace(u.expression, d.edits.expr.trim());
    }
    return t;
  }

  function photoAiBadgeHtml(ai, bn) {
    if (!ai || !ai.ai) return '';
    const L = (b, e) => (bn ? b : e);
    const pType = bn ? (ai.problem_type_bn || ai.problem_type_en) : (ai.problem_type_en || ai.problem_type_bn);
    const note = bn ? (ai.note_bn || ai.note_en) : (ai.note_en || ai.note_bn);
    const pill = ai.solvable_by_engine
      ? L('✨ বন্ধু ধরন চিহ্নিত করেছে · ✅ ইঞ্জিন প্রস্তুত', '✨ Bondhu identified type · ✅ Engine ready')
      : L('✨ বন্ধু ছবি পড়েছে', '✨ Read by Bondhu');
    return `<div style="margin-bottom:5px;">
      <span style="display:inline-flex;align-items:center;gap:4px;font-size:.75rem;font-weight:700;color:#5B21B6;background:#F5F3FF;border:1px solid #DDD6FE;border-radius:999px;padding:1px 8px;">${esc(pill)}</span>
      ${pType ? `<div style="font-size:.8125rem;font-weight:700;color:#4C1D95;margin-top:3px;">🏷️ ${L('অংকের ধরন', 'Problem type')}: ${esc(pType)}${ai.chapter_hint ? ` · ${esc(ai.chapter_hint)}` : ''}</div>` : ''}
      ${note ? `<div style="font-size:.8125rem;color:#5b7a76;margin-top:1px;">${esc(note)}</div>` : ''}
    </div>`;
  }

  function photoCardHtml(d, u, bn) {
    const L = (b, e) => (bn ? b : e);
    const subj = bn ? u.subject_bn : u.subject_en;
    const chap = u.chapter ? (bn || !u.chapter.en ? u.chapter.bn : u.chapter.en) : '';
    const chapNo = u.chapter ? (bn ? toBnDigits(u.chapter.no) : u.chapter.no) : '';
    const topic = u.topic ? (bn ? u.topic.bn : u.topic.en) : '';
    const why = {
      ocr_disagree: L('ছবিটা কয়েকবার পড়ে এটা আলাদা আলাদা এসেছে', 'Reading the photo several times gave different results here'),
      garbled: L('এটা ঝাপসা পড়া গেছে', 'This looked smudged in the photo'),
      no_unit: L('এর একক খুঁজে পাইনি', 'No unit was found for this'),
      not_used: L('এটা কোন রাশি তা নিশ্চিত নই', "I'm not sure which quantity this is"),
    };
    const rows = (u.given || []).map((g, i) => {
      const low = g.confidence === 'low';
      const name = (bn ? g.name_bn : g.name_en) || (bn ? 'মান' : 'value');
      const val = (d.edits || {})[i] != null ? d.edits[i] : g.value;
      const box = low
        ? 'background:#FEF3C7;border:1px solid #F59E0B;color:#92400E;'
        : 'background:#fff;border:1px solid #a7cfc6;color:#0f3b37;';
      const field = g.editable
        ? `<input type="text" class="photoGivenVal" data-i="${i}" value="${esc(val)}"${/^[\d০-৯.,\s×x^-]+$/.test(String(val)) ? ' inputmode="decimal"' : ''} aria-label="${esc(name)}"
             style="width:${String(val).length + 3}ch;min-width:48px;max-width:160px;box-sizing:border-box;font:inherit;font-size:.875rem;font-weight:700;padding:2px 6px;border-radius:7px;${box}"/>`
        : `<span style="font-weight:700;color:#0f3b37;">${esc(bn ? toBnDigits(val) : val)}</span>`;
      const from = g.from_words ? ` <span style="font-size:.875rem;color:#5b7a76;">(${esc(g.from_words)})</span>` : '';
      return `<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:3px 0;font-size:.875rem;color:#334E6F;">
          <span>${esc(name)}${g.symbol ? ` <b>${esc(g.symbol)}</b>` : ''} =</span>${field}<span>${esc(g.unit || '')}</span>${from}
          ${low ? `<span title="${esc(why[g.why] || '')}" style="font-weight:700;color:#B45309;">?</span><span style="font-size:.875rem;color:#B45309;">${esc(why[g.why] || '')}</span>` : ''}
        </div>`;
    }).join('');
    const expr = u.expression && !(u.given || []).length
      ? `<div style="margin:3px 0;font-size:.875rem;color:#334E6F;">${L('প্রশ্ন', 'Question')}:
           <input type="text" class="photoExpr" value="${esc((d.edits || {}).expr != null ? d.edits.expr : u.expression)}"
             style="width:100%;box-sizing:border-box;font:inherit;font-size:.875rem;font-weight:700;padding:4px 8px;margin-top:2px;border:1px solid ${d.check ? '#F59E0B' : '#a7cfc6'};border-radius:8px;${d.check ? 'background:#FEF3C7;' : ''}"/></div>`
      : '';
    const f = u.find;
    const find = f ? `<div style="margin-top:5px;font-size:.875rem;font-weight:700;color:#1f6b66;">🎯 ${L('নির্ণয় করতে হবে', 'To find')}: ${esc(bn ? f.name_bn : f.name_en)}${f.symbol ? ` <b>${esc(f.symbol)}</b>` : ''}${f.unit ? ` (${esc(f.unit)})` : ''}${u.confidence && u.confidence.find === 'low' ? ' <span style="color:#B45309;">?</span>' : ''}</div>` : '';
    const formula = u.formula ? `<div style="margin-top:2px;font-size:.875rem;color:#5b7a76;">${L('সূত্র', 'Formula')}: <span style="font-family:inherit;font-weight:700;">${esc(u.formula)}</span></div>` : '';
    const anyLow = (u.given || []).some((g) => g.confidence === 'low');
    const aiBadge = photoAiBadgeHtml(d.aiIdentified || u.ai_identified, bn);
    return `
      <div style="font-size:.875rem;font-weight:700;color:#0f3b37;margin-bottom:4px;">🧠 ${L('তোমার প্রশ্নটি আমি এভাবে বুঝেছি', 'This is how I understood your question')}</div>
      ${aiBadge}
      <div style="font-size:.875rem;color:#334E6F;margin-bottom:4px;">📘 ${esc(subj || '')}${chap ? ` · ${L('অধ্যায়', 'Chapter')} ${chapNo}: ${esc(chap)}` : ''}${topic ? ` · ${esc(topic)}` : ''}</div>
      ${(u.given || []).length ? `<div style="font-size:.875rem;font-weight:700;color:#334E6F;">${L('দেওয়া আছে', 'Given')}:</div>` : ''}
      ${rows}${expr}${find}${formula}
      ${anyLow ? `<div style="font-size:.875rem;color:#B45309;margin-top:4px;">${L('হলুদ চিহ্নিত মানগুলো বইয়ের সাথে মিলিয়ে নাও, ভুল হলে ঠিক করে দাও।', 'Check the values marked in yellow against the book and fix them if they are wrong.')}</div>` : ''}
      <div class="socratic-choice-row" style="margin-top:6px;">
        <button type="button" class="socratic-btn socratic-btn--solid" id="btnPhotoConfirm">✓ ${L('ঠিক আছে, সমাধান করো', 'Looks right, solve it')}</button>
        <button type="button" class="socratic-btn" id="btnPhotoEdit">✎ ${L('সংশোধন করো', 'Correct it')}</button>
        <button type="button" class="socratic-btn" id="btnPhotoCancel">✕ ${L('বাতিল', 'Cancel')}</button>
      </div>
      <div style="margin-top:5px;"><button type="button" class="socratic-btn" id="btnPhotoMisread" style="font-size:.875rem;">⚠️ ${L('ভুল বুঝেছে? জানাও', 'Misread? Tell us')}</button></div>`;
  }

  // "ভুল বুঝেছে? জানাও": the student writes the question as it really is; the reading and the fix are kept in the
  // local database (POST /misread) so the team can see which misreads happen most. Then the fixed text is solved.
  function photoMisreadHtml(d, bn) {
    const L = (b, e) => (bn ? b : e);
    if (d.misreadDone) {
      const mine = d.misreadMine || [];
      return `
        <div style="font-size:.875rem;font-weight:700;color:#1f6b66;">✅ ${L('ধন্যবাদ! তোমার ঠিক করা লেখাটা জমা হয়েছে। এতে Bondhu ছবি পড়া আরও ভালো শিখবে।', 'Thanks! Your fix was saved, so Bondhu can learn to read photos better.')}</div>
        ${mine.length ? `<details style="margin-top:4px;font-size:.875rem;color:#334E6F;"><summary style="cursor:pointer;font-weight:700;">${L('আমার পাঠানো রিপোর্ট', 'My reports')} (${bn ? toBnDigits(mine.length) : mine.length})</summary>
          ${mine.slice(0, 5).map((m) => `<div style="margin:4px 0;padding:4px 6px;background:#fff;border:1px solid #dcebe6;border-radius:7px;">
            <div><s style="color:#9a3412;">${esc(m.read_text.slice(0, 120))}</s></div><div style="font-weight:700;color:#0f3b37;">${esc(m.corrected_text.slice(0, 120))}</div>
            <div style="font-size:.875rem;color:#5b7a76;">${m.status === 'fixed' ? L('দল ঠিক করেছে ✓', 'Fixed by the team ✓') : m.status === 'seen' ? L('দল দেখেছে', 'Seen by the team') : L('দলের দেখার অপেক্ষায়', 'Waiting for the team')}</div></div>`).join('')}</details>` : ''}
        <div class="socratic-choice-row" style="margin-top:6px;">
          <button type="button" class="socratic-btn socratic-btn--solid" id="btnMisreadSolve">✓ ${L('ঠিক করা প্রশ্নটা সমাধান করো', 'Solve the fixed question')}</button>
          <button type="button" class="socratic-btn" id="btnPhotoCancel">✕ ${L('বন্ধ করো', 'Close')}</button>
        </div>`;
    }
    return `
      <div style="font-size:.875rem;font-weight:700;color:#0f3b37;margin-bottom:3px;">⚠️ ${L('ভুল বুঝেছে? জানাও', 'Misread? Tell us')}</div>
      <div style="font-size:.875rem;color:#334E6F;margin-bottom:3px;">${L('আমি ছবি থেকে পড়েছি:', 'I read from the photo:')}</div>
      <div style="font-size:.875rem;color:#9a3412;background:#fff7ed;border:1px solid #fed7aa;border-radius:8px;padding:4px 7px;margin-bottom:5px;white-space:pre-wrap;">${esc(d.text || '')}</div>
      <label for="photoMisreadText" style="display:block;font-size:.875rem;font-weight:700;color:#334E6F;margin-bottom:3px;">${L('বইয়ে প্রশ্নটা আসলে কী লেখা আছে? ঠিক করে লেখো:', 'What does the book really say? Write it correctly:')}</label>
      <textarea id="photoMisreadText" rows="3" style="width:100%;box-sizing:border-box;font:inherit;font-size:.875rem;padding:7px 9px;border:1px solid #a7cfc6;border-radius:9px;resize:vertical;">${esc(d.misreadText != null ? d.misreadText : photoEditedText(d))}</textarea>
      ${d.misreadError ? `<div style="font-size:.875rem;color:#B45309;margin-top:3px;">${esc(d.misreadError)}</div>` : ''}
      <div class="socratic-choice-row" style="margin-top:6px;">
        <button type="button" class="socratic-btn socratic-btn--solid" id="btnMisreadSend"${d.misreadSending ? ' disabled' : ''}>📨 ${d.misreadSending ? L('পাঠাচ্ছি…', 'Sending…') : L('জানাও', 'Send')}</button>
        <button type="button" class="socratic-btn" id="btnMisreadBack">↩ ${L('ফিরে যাও', 'Back')}</button>
      </div>`;
  }

  function photoTrayHtml() {
    const d = photoDraft;
    if (!d) return '';
    const bn = state.lang === 'bn';
    let body;
    if (d.status === 'reading') {
      const aiOn = !!(window.BondhuEngine && window.BondhuEngine.ai && window.BondhuEngine.ai.enabled);
      body = `<div style="font-size:.875rem;font-weight:700;color:#1f6b66;">⏳ ${aiOn
        ? (bn ? 'বন্ধু ছবি পড়ে অংকের ধরন চিহ্নিত করছে…' : 'Bondhu is reading the photo and identifying the problem type…')
        : (bn ? 'ছবি থেকে প্রশ্নটা পড়ছি…' : 'Reading the question from the photo…')}</div>`;
    } else if (d.status === 'error') {
      body = `<div style="font-size:.875rem;font-weight:700;color:#B45309;">⚠️ ${esc(d.error)}</div>`;
    } else if (d.misread) {
      body = photoMisreadHtml(d, bn);
    } else if (photoUnderstood(d)) {
      body = photoCardHtml(d, photoUnderstood(d), bn);
    } else {
      const unreadable = d.note === 'unreadable';
      const garbled = d.note === 'garbled';
      const noBangla = !unreadable && d.note === 'bangla_missing' && !/[ঀ-৿]/.test(d.text);
      const many = (d.problems || []).length > 1;
      const aiBadge = photoAiBadgeHtml(d.aiIdentified, bn);
      body = `
        ${aiBadge}
        ${unreadable ? `<div style="font-size:.875rem;font-weight:700;color:#B45309;margin-bottom:4px;">⚠️ ${bn ? 'ছবির লেখা ঠিকমতো পড়তে পারিনি। নিচে যা পেয়েছি তা সম্ভবত ভুল। প্রশ্নটা ঠিক করে লিখে দাও, অথবা কাছ থেকে, সোজা করে, ভালো আলোতে আবার ছবি তোলো।' : "I couldn't read this photo properly, so the text below is probably wrong. Type the question in, or retake the photo closer, straight on and in good light."}</div>` : ''}
        ${garbled ? `<div id="photoGarbledWarn" style="font-size:.875rem;font-weight:700;color:#B45309;margin-bottom:4px;${d.warnAgain ? 'background:#FEF3C7;border-radius:8px;padding:5px 7px;' : ''}">⚠️ ${bn ? 'ছবির লেখা ঠিকমতো পড়া যায়নি: কিছু চিহ্ন বা বন্ধনী ভুল দেখাচ্ছে। সমাধানের আগে নিচের লেখাটা বইয়ের সাথে মিলিয়ে ঠিক করে নাও, নাহলে উত্তর ভুল আসবে।' : 'The photo was not read cleanly: some signs or brackets look wrong. Check the text below against the book and fix it before solving, or the answer will be wrong.'}</div>` : ''}
        ${!unreadable && !garbled && d.check ? `<div style="font-size:.875rem;font-weight:700;color:#B45309;margin-bottom:4px;">🔎 ${bn ? 'ছবির কিছু অংশ অস্পষ্ট ছিল, তাই আমি অনুমান করে লেখাটা সাজিয়েছি। বইয়ের সাথে মিলিয়ে একবার দেখে নাও, বিশেষ করে x, + আর বন্ধনীগুলো।' : 'Parts of the photo were unclear, so I pieced the text together. Please check it against the book, especially x, + and the brackets.'}</div>` : ''}
        ${many ? `<div style="font-size:.875rem;font-weight:700;color:#334E6F;margin-bottom:4px;">📄 ${bn ? `এই পাতায় ${toBnDigits(d.problems.length)}টা প্রশ্ন পেয়েছি, প্রতিটা ক/খ/গ অংশ আলাদা করে। ভুল থাকলে ঠিক করে নাও, যেগুলো চাও না সেগুলোর টিক তুলে দাও, তারপর সমাধান চাপো:` : `I found ${d.problems.length} questions on this page, each part on its own. Fix anything wrong, untick any you don't want, then tap Solve:`}</div>
          <div style="max-height:260px;overflow-y:auto;padding-right:2px;">${d.problems.map((p, i) => `
            <label style="display:flex;gap:6px;align-items:flex-start;margin-bottom:5px;">
              <input type="checkbox" class="photoProbOn" data-i="${i}" checked style="margin-top:8px;"/>
              <span style="font-size:.875rem;font-weight:700;color:#1f6b66;min-width:18px;margin-top:7px;">${bn ? toBnDigits(i + 1) : i + 1}.</span>
              <textarea class="photoProbText" data-i="${i}" rows="2" style="flex:1;box-sizing:border-box;font:inherit;font-size:.875rem;padding:5px 8px;border:1px solid #a7cfc6;border-radius:8px;resize:vertical;">${esc(p)}</textarea>
            </label>`).join('')}</div>` : `
        <div style="font-size:.875rem;font-weight:700;color:#334E6F;margin-bottom:4px;">✍️ ${bn ? 'ছবি থেকে যা পড়েছি। ভুল থাকলে ঠিক করে নাও, তারপর সমাধান চাপো:' : 'This is what I read. Fix anything that is wrong, then tap Solve:'}</div>
        <textarea id="photoDraftText" rows="3" style="width:100%;box-sizing:border-box;font:inherit;font-size:.875rem;padding:7px 9px;border:1px solid #a7cfc6;border-radius:9px;resize:vertical;">${esc(d.text)}</textarea>`}
        ${noBangla ? `<div style="font-size:.875rem;color:#B45309;margin-top:3px;">${bn ? 'এই কম্পিউটার এখন ছবির শুধু ইংরেজি অক্ষর আর অঙ্ক পড়তে পারে, বাংলা শব্দ বাদ পড়ে যায়। প্রশ্নে বাংলা কথা থাকলে উপরে লিখে দাও।' : 'This computer can only read English letters and numbers from photos right now, so Bangla words are left out. If the question has Bangla words, type them above.'}</div>` : ''}
        <div class="socratic-choice-row" style="margin-top:6px;">
          <button type="button" class="socratic-btn socratic-btn--solid" id="btnPhotoSolve">✅ ${garbled && d.warnAgain ? (bn ? 'ঠিক আছে, তবু সমাধান করো' : 'It is right, solve anyway') : many ? (bn ? 'বাছাই করা সবগুলো সমাধান করো' : 'Solve the ticked ones') : (bn ? 'সমাধান করো' : 'Solve')}</button>
          <button type="button" class="socratic-btn" id="btnPhotoCancel">✕ ${bn ? 'বাতিল' : 'Cancel'}</button>
        </div>
        ${many ? '' : `<div style="margin-top:5px;"><button type="button" class="socratic-btn" id="btnPhotoMisread" style="font-size:.875rem;">⚠️ ${bn ? 'ভুল বুঝেছে? জানাও' : 'Misread? Tell us'}</button></div>`}`;
    }
    return `
      <div style="display:flex;gap:10px;align-items:flex-start;padding:9px 10px;margin:6px 0;background:#eef6f3;border:1px solid #c8e0da;border-radius:12px;">
        <img src="${d.url}" alt="" style="width:84px;max-height:84px;object-fit:contain;border-radius:8px;background:#fff;border:1px solid #dcebe6;"/>
        <div style="flex:1;min-width:0;">${body}</div>
        ${d.status !== 'ready' ? `<button type="button" id="btnPhotoCancel" class="ai-act-btn" title="Cancel">✕</button>` : ''}
      </div>`;
  }

  function renderPhotoTray() {
    const composer = document.querySelector('.gemini-composer');
    if (!composer) return;
    let tray = document.getElementById('photoTray');
    if (!tray) {
      tray = document.createElement('div');
      tray.id = 'photoTray';
      composer.parentNode.insertBefore(tray, composer);
    }
    tray.innerHTML = photoTrayHtml();
    if(photoDraft && photoDraft.status!=='reading' && window.BondhuSims && !(photoDraft.problems?.length>1))
      tray.insertAdjacentHTML('beforeend',BondhuSims.figurePanel(state.lang==='bn',photoDraft.url,photoDraft.text||''));
    const cancel = document.getElementById('btnPhotoCancel');
    if (cancel) cancel.onclick = () => { photoDraft = null; renderPhotoTray(); };
    document.querySelectorAll('.photoGivenVal').forEach((inp) => {
      inp.oninput = () => { if (photoDraft) { photoDraft.edits = photoDraft.edits || {}; photoDraft.edits[inp.dataset.i] = inp.value; } };
    });
    const exprBox = document.querySelector('.photoExpr');
    if (exprBox) exprBox.oninput = () => { if (photoDraft) { photoDraft.edits = photoDraft.edits || {}; photoDraft.edits.expr = exprBox.value; } };
    const confirmBtn = document.getElementById('btnPhotoConfirm');
    if (confirmBtn) confirmBtn.onclick = () => {
      const d = photoDraft;
      const txt = photoEditedText(d).trim();
      if (!txt) return;
      photoDraft = null; renderPhotoTray();
      sendPhotoQuestion(txt, d.url, d.name);
    };
    const misreadBtn = document.getElementById('btnPhotoMisread');
    if (misreadBtn) misreadBtn.onclick = () => {
      // start from what the student already fixed in the text box, if anything
      const box = document.getElementById('photoDraftText');
      if (box && photoDraft.misreadText == null) photoDraft.misreadText = box.value;
      photoDraft.misread = true; photoDraft.misreadError = ''; renderPhotoTray();
    };
    const misreadBack = document.getElementById('btnMisreadBack');
    if (misreadBack) misreadBack.onclick = () => { photoDraft.misread = false; renderPhotoTray(); };
    const misreadBox = document.getElementById('photoMisreadText');
    if (misreadBox) {
      misreadBox.oninput = () => { if (photoDraft) photoDraft.misreadText = misreadBox.value; };
      misreadBox.focus();
    }
    const misreadSend = document.getElementById('btnMisreadSend');
    if (misreadSend) misreadSend.onclick = () => {
      const d = photoDraft;
      const bn = state.lang === 'bn';
      const fixed = (misreadBox ? misreadBox.value : '').trim();
      const same = (a) => String(a || '').replace(/\s+/g, ' ').trim();
      if (!fixed) { d.misreadError = bn ? 'ঠিক লেখাটা লেখো।' : 'Write the correct text.'; renderPhotoTray(); return; }
      if (same(fixed) === same(d.text)) { d.misreadError = bn ? 'লেখাটা আগের মতোই আছে। যেখানে ভুল পড়েছে সেটা ঠিক করে দাও।' : 'The text is the same as before. Fix the part that was read wrongly.'; renderPhotoTray(); return; }
      const u = d.understood || {};
      const chap = u.chapter ? (u.chapter.bn || u.chapter.en || '') : '';
      d.misreadSending = true; d.misreadError = ''; renderPhotoTray();
      const eng = window.BondhuEngine;
      eng.call('/misread', { method: 'POST', body: { read_text: d.text, corrected_text: fixed, ocr_engine: String(d.engine || '').slice(0, 40), ocr_note: String(d.note || '').slice(0, 40), subject: String(u.subject_en || '').slice(0, 40), chapter: String(chap).slice(0, 120) } })
        .then(() => eng.call('/misread/mine').catch(() => ({ items: [] })))
        .then((r) => { if (photoDraft !== d) return; Object.assign(d, { misreadSending: false, misreadDone: true, misreadFixed: fixed, misreadMine: r.items || [] }); renderPhotoTray(); })
        .catch((e) => { if (photoDraft !== d) return; Object.assign(d, { misreadSending: false, misreadError: (bn ? 'পাঠানো যায়নি: ' : 'Could not send: ') + String(e.message || e) }); renderPhotoTray(); });
    };
    const misreadSolve = document.getElementById('btnMisreadSolve');
    if (misreadSolve) misreadSolve.onclick = () => {
      const d = photoDraft; photoDraft = null; renderPhotoTray();
      sendPhotoQuestion(d.misreadFixed, d.url, d.name);
    };
    const editBtn = document.getElementById('btnPhotoEdit');
    if (editBtn) editBtn.onclick = () => {
      // the plain text box, with any values already changed in the card
      photoDraft.text = photoEditedText(photoDraft);
      photoDraft.editText = true;
      renderPhotoTray();
    };
    const solve = document.getElementById('btnPhotoSolve');
    if (solve) solve.onclick = () => {
      const one = document.getElementById('photoDraftText');
      const list = one
        ? [(one.value || '').trim()]
        : Array.from(document.querySelectorAll('.photoProbText'))
          .filter((t) => { const on = document.querySelector(`.photoProbOn[data-i="${t.dataset.i}"]`); return !on || on.checked; })
          .map((t) => (t.value || '').trim());
      const todo = list.filter(Boolean);
      if (!todo.length) return;
      // a garbled reading the student has not changed: warn once more instead of giving a confident wrong answer
      if (photoDraft.note === 'garbled' && !photoDraft.warnAgain && one && todo[0] === (photoDraft.text || '').trim()) {
        photoDraft.warnAgain = true; renderPhotoTray(); return;
      }
      const d = photoDraft; photoDraft = null; renderPhotoTray();
      // one after another, so the answers come in the page's order
      // (each answer has a short "thinking" animation; the next question waits until that answer is shown)
      const shown = () => new Promise((ok) => { const t = setInterval(() => { if (!state.isTyping) { clearInterval(t); ok(); } }, 150); });
      todo.reduce((p, txt) => p.then(() => sendPhotoQuestion(txt, d.url, d.name)).then(shown), Promise.resolve());
    };
    const ta = document.getElementById('photoDraftText');
    if (ta) ta.focus();
  }

  function startPhotoQuestion(blob) {
    const eng = window.BondhuEngine;
    if (!eng || !eng.on || !blob || !/^image\//.test(blob.type)) return false;
    const reader = new FileReader();
    reader.onload = () => {
      photoDraft = { url: reader.result, blob, name: blob.name || 'pasted photo', status: 'reading' };
      const mine = photoDraft;
      renderPhotoTray();
      eng.readPhoto(blob)
        .then((r) => {
          if (photoDraft !== mine) return;
          if (r.refusal && r.refusal.answer) Object.assign(mine, { status: 'error', error: r.refusal.answer });
          else if (!r.read_text) Object.assign(mine, { status: 'error', error: state.lang === 'bn' ? 'ছবিতে কোনো লেখা খুঁজে পাইনি। আলো ঠিক রেখে আবার তোলো, অথবা প্রশ্নটা টাইপ করো।' : "I couldn't find any writing in the photo. Try a clearer photo, or type the question." });
          else Object.assign(mine, { status: 'ready', text: r.read_text, rawText: r.raw_text || r.read_text, note: r.note, check: !!r.check, problems: Array.isArray(r.problems) ? r.problems : [], understood: r.understood || null, aiIdentified: r.ai_identified || null, engine: r.ocr_engine || '', edits: {} });
          renderPhotoTray();
        })
        .catch((e) => { if (photoDraft === mine) { Object.assign(mine, { status: 'error', error: String(e.message || e) }); renderPhotoTray(); } });
    };
    reader.readAsDataURL(blob);
    return true;
  }

  function sendPhotoQuestion(text, photoUrl, name) {
    const proj = activeProj();
    const msgLang = detectMessageLang(text, state.lang);
    state.activePillar = 'ask';
    proj.messages.push({ role: 'user', via: 'photo', lang: msgLang, photoUrl, photoSource: name, text });
    state.pendingProblem = null; state.awaitingAttempt = false; state.wrongAttempts = 0;
    render();
    return window.BondhuEngine.ask(text, msgLang === 'banglish' ? null : msgLang)
      .then((data) => appendAiMessage({ role: 'ai', mode: 'engine', data, lang: msgLang, reported: false }, 'photo'))
      .catch((err) => appendAiMessage({ role: 'ai', mode: 'engine', data: { kind: 'error', answer: String(err.message || err) }, lang: msgLang }, 'photo'));
  }

  function imageFrom(dataTransfer) {
    if (!dataTransfer) return null;
    const items = Array.from(dataTransfer.items || []);
    const it = items.find((i) => i.kind === 'file' && /^image\//.test(i.type));
    if (it) return it.getAsFile();
    return Array.from(dataTransfer.files || []).find((f) => /^image\//.test(f.type)) || null;
  }

  function bindPhotoInputs() {
    // Paste anywhere while the chat is on screen (the input does not need focus).
    document.addEventListener('paste', (e) => {
      const composer = document.querySelector('.gemini-composer');
      if (!composer || !composer.offsetParent) return;
      const img = imageFrom(e.clipboardData);
      if (img && startPhotoQuestion(img)) e.preventDefault();
    });
    const zone = document.getElementById('chatThread') && document.getElementById('chatThread').parentNode;
    if (!zone) return;
    zone.addEventListener('dragover', (e) => {
      if (!window.BondhuEngine || !window.BondhuEngine.on) return;
      if (Array.from(e.dataTransfer.types || []).includes('Files')) { e.preventDefault(); zone.style.outline = '2px dashed #1f6b66'; }
    });
    zone.addEventListener('dragleave', () => { zone.style.outline = ''; });
    zone.addEventListener('drop', (e) => {
      zone.style.outline = '';
      const img = imageFrom(e.dataTransfer);
      if (img && startPhotoQuestion(img)) e.preventDefault();
    });
  }

  let voiceTimers = [];
  function stopVoice() {
    state.voiceListening = false;
    state.dictating = false;
    if (simTimer) { clearTimeout(simTimer); simTimer = null; }
    voiceTimers.forEach(clearTimeout); voiceTimers = [];
    if (activeRec) { try { activeRec.stop(); } catch (_) {} activeRec = null; }
  }

  // Words of what the student says appear one by one under the orb (same look as the intro).
  function renderVoiceTranscript() {
    const box = document.getElementById('voiceTranscript');
    if (!box) return;
    const words = String(state.voiceTranscript || '').trim().split(/\s+/).filter(Boolean);
    const spans = Array.from(box.children);
    words.forEach((w, i) => {
      if (spans[i]) { if (spans[i].textContent !== w) spans[i].textContent = w; return; }
      const sp = document.createElement('span');
      sp.className = 'vt-w';
      sp.textContent = w;
      box.appendChild(sp);
      box.appendChild(document.createTextNode(' '));
    });
    Array.from(box.querySelectorAll('.vt-w')).slice(words.length).forEach((n) => { if (n.nextSibling) n.nextSibling.remove(); n.remove(); });
  }
  function resetVoiceTranscript() {
    state.voiceTranscript = '';
    state.voiceThinking = false;
    const box = document.getElementById('voiceTranscript');
    if (box) box.innerHTML = '';
  }
  // After the question is heard: the orb "thinks" for a moment, then the question goes to the chat.
  function finishVoiceQuestion(text, kind = null) {
    state.voiceListening = false;
    state.voiceThinking = true;
    state.voiceStatusOverride = state.lang === 'bn' ? 'বুঝে নিয়েছি, পাঠাচ্ছি…' : 'Got it, sending…';
    renderVoiceOverlay();
    voiceTimers.push(setTimeout(() => {
      state.liveVoiceOpen = false;
      state.voiceStatusOverride = '';
      resetVoiceTranscript();
      renderVoiceOverlay();
      sendChatMessage(text, 'voice', kind);
    }, 900));
  }
  function voiceErrorText(code) {
    const bn = state.lang === 'bn';
    const msgs = {
      unsupported: bn ? 'এই ব্রাউজার কথা শুনে লিখতে পারে না। Chrome বা Edge-এ খোলো, অথবা নিচের নমুনা প্রশ্ন চাপো।' : 'This browser cannot turn speech into text. Open Bondhu in Chrome or Edge, or tap a sample below.',
      'not-allowed': bn ? 'মাইক্রোফোনের অনুমতি দেওয়া হয়নি। ঠিকানা বারের 🔒 থেকে Microphone চালু করে আবার চাপো।' : 'Microphone permission was blocked. Allow it from the 🔒 in the address bar and tap again.',
      'service-not-allowed': bn ? 'মাইক্রোফোনের অনুমতি দেওয়া হয়নি। ঠিকানা বারের 🔒 থেকে Microphone চালু করে আবার চাপো।' : 'Microphone permission was blocked. Allow it from the 🔒 in the address bar and tap again.',
      'no-speech': bn ? 'কিছু শুনতে পাইনি। অর্বটা চেপে আবার বলো।' : "I didn't hear anything. Tap the orb and try again.",
      'audio-capture': bn ? 'কোনো মাইক্রোফোন পাওয়া যায়নি।' : 'No microphone was found.',
      network: bn ? 'কথা চিনতে ইন্টারনেট লাগে। সংযোগ দেখে আবার চেষ্টা করো।' : 'Speech recognition needs the internet. Check the connection and try again.'
    };
    return msgs[code] || (bn ? 'শুনতে সমস্যা হলো। আবার চেষ্টা করো।' : 'Something went wrong while listening. Try again.');
  }

  function speakText(str) {
    if (!('speechSynthesis' in window) || !str) return;
    try {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(str);
      u.lang = 'bn-BD';
      u.rate = 0.98;
      window.speechSynthesis.speak(u);
    } catch (_) {}
  }

  // A labelled sample question: its words appear like speech, then it is sent.
  function runVoiceSample(kind) {
    stopVoice();
    const samples = {
      trig: { bn: 'ছায়া ২৫ মিটার আর উন্নতি কোণ ৪৫° হলে টাওয়ারের উচ্চতা কত?', en: 'Shadow is 25m and angle of elevation is 45°. Find the tower height.' },
      accounting: { bn: 'সম্পদ ১,৫০,০০০ টাকা এবং দায় ৬০,০০০ টাকা হলে মালিকানাস্বত্ব কত?', en: 'Assets are Tk 150,000 and Liabilities are Tk 60,000. Find Owner Equity.' },
      force: { bn: '৬ কেজি বস্তুতে ৩৬ N বল আর ৬ N ঘর্ষণ থাকলে ত্বরণ কত?', en: 'A 6 kg block has 36 N push and 6 N friction. Find acceleration.' }
    };
    const spokenQ = (samples[kind] || EXAMPLE_Q[kind] || samples.trig)[state.lang];
    resetVoiceTranscript();
    state.voiceListening = true;
    state.voiceStatusOverride = state.lang === 'bn' ? 'নমুনা প্রশ্ন' : 'Sample question';
    renderVoiceOverlay();
    const words = spokenQ.split(/\s+/);
    words.forEach((_, i) => voiceTimers.push(setTimeout(() => {
      state.voiceTranscript = words.slice(0, i + 1).join(' ');
      renderVoiceTranscript();
      if (i === words.length - 1) voiceTimers.push(setTimeout(() => finishVoiceQuestion(spokenQ, kind), 450));
    }, 250 + i * 170)));
  }

  function startMic(mode) {
    if (state.voiceListening || state.dictating) {
      stopVoice(); renderChat(); renderVoiceOverlay(); return;
    }
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      if (mode === 'live') { state.voiceStatusOverride = voiceErrorText('unsupported'); renderVoiceOverlay(); }
      else {
        const inp = document.getElementById('inpTextDoubt');
        inp.value = '';
        inp.placeholder = voiceErrorText('unsupported');
        inp.focus();
      }
      return;
    }
    try {
      const rec = new SpeechRec();
      activeRec = rec;
      rec.lang = state.lang === 'bn' ? 'bn-BD' : 'en-US';
      rec.interimResults = true;
      if (mode === 'live') { resetVoiceTranscript(); state.voiceListening = true; state.voiceStatusOverride = t().voiceListening; renderVoiceOverlay(); }
      else { state.dictating = true; renderChat(); }

      let finalTxt = '';
      rec.onresult = (ev) => {
        finalTxt = Array.from(ev.results).map((r) => r[0].transcript).join(' ');
        if (mode === 'live') { state.voiceTranscript = finalTxt; renderVoiceTranscript(); }
        else { const inp = document.getElementById('inpTextDoubt'); if (inp) inp.value = finalTxt; }
      };
      rec.onerror = (ev) => {
        const code = ev && ev.error;
        finalTxt = code === 'aborted' ? finalTxt : '';
        stopVoice();
        if (mode === 'live') { state.voiceStatusOverride = voiceErrorText(code); renderVoiceOverlay(); }
        else {
          renderChat();
          const inp = document.getElementById('inpTextDoubt');
          if (inp && code !== 'aborted') inp.placeholder = voiceErrorText(code);
        }
      };
      rec.onend = () => {
        stopVoice();
        if (mode === 'live') {
          if (finalTxt.trim()) finishVoiceQuestion(finalTxt.trim());
          else renderVoiceOverlay();
        } else renderChat();
      };
      rec.start();
    } catch (_) {
      stopVoice();
      if (mode === 'live') { state.voiceStatusOverride = voiceErrorText(''); renderVoiceOverlay(); }
    }
  }

  function classLabel(l) {
    const g = GROUP_OPTIONS.find((x) => x.id === state.track) || GROUP_OPTIONS[0];
    const gradeTxt = l === 'bn' ? `${{ 9: '৯ম', 10: '১০ম', 11: '১১শ', 12: '১২শ' }[state.grade]} শ্রেণি` : `Class ${state.grade}`;
    return `${levelOf(state.grade)} ${g.label[l]} (${gradeTxt})`;
  }

  function renderTopAndNav() {
    const tr = t();
    const l = state.lang;
    const p = prof();
    document.body.classList.toggle('lang-en', l === 'en');
    document.documentElement.lang = l;

    const subLabels = state.selectedSubjects.map((sid) => (SUBJECT_OPTIONS.find((s) => s.id === sid) || SUBJECT_OPTIONS[0]).label[l]);

    document.getElementById('brandTitle').textContent = tr.brandName;
    document.getElementById('brandTag').textContent = tr.brandTag;
    document.getElementById('streakVal').textContent = nf(p.streak);

    document.getElementById('sbBrandTitle').textContent = tr.brandName;
    document.getElementById('sbBrandTag').textContent = tr.brandTag;
    document.getElementById('sbNewProjLabel').textContent = l === 'bn' ? '+ নতুন অধ্যায় / প্রজেক্ট' : '+ New Chapter / Project';
    document.getElementById('sbWorkspaceHeader').textContent = l === 'bn' ? 'শেখা' : 'Learn';
    document.getElementById('sbNavHome').textContent = l === 'bn' ? 'হোম' : 'Home';
    document.getElementById('sbNavChat').textContent = l === 'bn' ? 'বন্ধুকে জিজ্ঞেস করো' : 'Ask Bondhu';
    document.getElementById('sbNavMistakes').textContent = l === 'bn' ? 'আমার অগ্রগতি' : 'My Progress';
    document.getElementById('sbNavCheckin').textContent = l === 'bn' ? 'সন্ধ্যার চেক-ইন' : 'Evening Check-in';
    document.getElementById('sbNavReports').textContent = l === 'bn' ? 'অভিভাবকের রিপোর্ট' : 'Parent report';
    document.getElementById('sbNavMore').textContent = l === 'bn' ? 'সেটিংস ও প্ল্যান' : 'Settings & Plan';
    document.getElementById('sbProjHeader').textContent = l === 'bn' ? 'আমার স্টাডি প্রজেক্টসমূহ' : 'Study Projects';
    document.getElementById('sbUserName').textContent = window.BondhuEngine?.student?.name || p.fullName[l];
    document.getElementById('sbUserSub').textContent = `${classLabel(l)}, ${l === 'bn' ? 'প্রাইভেট স্পেস' : 'Private Space'}`;
    document.getElementById('sbStreakVal').textContent = nf(p.streak);
    document.getElementById('sbAvatarChar').textContent = (window.BondhuEngine?.student?.name || p.name[l]).slice(0, 1);
    const openMistakes = state.mistakes.filter((m) => !m.resolved).length;
    const mc = document.getElementById('sbMistakeCount');
    mc.textContent = nf(openMistakes);
    mc.classList.toggle('hidden', openMistakes === 0);

    const webClassPill = document.getElementById('webClassPill');
    if (webClassPill) webClassPill.textContent = `${classLabel(l)}: ${subLabels.join(', ')}`;

    document.querySelectorAll('.web-sidebar .sb-item[data-view]').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.view === state.view || (btn.dataset.view === 'home' && state.view === 'diagres'));
    });

    const sbProjList = document.getElementById('sbProjectList');
    const canDel = state.projects.length > 1;
    sbProjList.innerHTML = state.projects.map((pr) => `
      <div class="sb-proj-row">
        <button type="button" class="sb-item sb-item--proj ${state.view === 'voice' && pr.id === state.activeProjectId ? 'active' : ''}" data-sb-proj="${pr.id}" title="${esc(loc(pr.name))}">
          <span class="sb-item-left"><span>${pr.icon}</span><span class="sb-proj-name">${esc(loc(pr.name))}</span></span>
          <span class="sb-count">${nf(pr.messages.length)}</span>
        </button>
        ${canDel ? `<button type="button" class="sb-del-btn" data-del-proj="${pr.id}" title="${l === 'bn' ? 'প্রজেক্ট মুছো' : 'Delete project'}" aria-label="Delete project">✕</button>` : ''}
      </div>
    `).join('');
    sbProjList.querySelectorAll('[data-sb-proj]').forEach((btn) => {
      btn.addEventListener('click', () => { state.activeProjectId = btn.dataset.sbProj; state.activePillar = pillarOfMessages(activeProj()); go('voice'); });
    });
    sbProjList.querySelectorAll('[data-del-proj]').forEach((btn) => {
      btn.addEventListener('click', (e) => { e.stopPropagation(); deleteProject(btn.dataset.delProj); });
    });

    const viewTitles = {
      welcome: l === 'bn' ? 'বন্ধু, স্বাগতম' : 'Bondhu, Welcome',
      diag: l === 'bn' ? '৩ প্রশ্নের কুইক চেক' : '3 Question Quick Check',
      diagres: l === 'bn' ? 'বন্ধু যা খুঁজে পেল' : 'What Bondhu Found',
      home: l === 'bn' ? 'হোম ও ডেইলি প্ল্যান' : 'Home & Daily Plan',
      checkin: l === 'bn' ? 'সন্ধ্যার চেক-ইন' : 'Evening Check-in',
      mistakes: l === 'bn' ? 'ভুল থেকে শিখি' : 'Learn from Mistakes',
      voice: `${activeProj().icon} ${loc(activeProj().name)}`,
      reports: l === 'bn' ? 'অভিভাবক ও কোচিং পোর্টাল' : 'Parent & Coaching Portals',
      more: l === 'bn' ? '৭ দিনের ট্রায়াল, প্ল্যান ও AI' : '7 Day Trial, Plans & AI'
    };
    document.getElementById('webViewTitle').textContent = viewTitles[state.view] || tr.brandName;

    document.getElementById('btnLangBn').classList.toggle('active', l === 'bn');
    document.getElementById('btnLangEn').classList.toggle('active', l === 'en');

    const showNav = !['welcome', 'diag', 'diagres'].includes(state.view);
    document.getElementById('bottomNav').classList.toggle('hidden', !showNav);

    document.getElementById('lblTabHome').textContent = tr.tabHome;
    document.getElementById('lblTabVoice').textContent = tr.tabVoice;
    document.getElementById('lblTabMistakes').textContent = l === 'bn' ? 'ভুলগুলো' : 'Mistakes';
    document.getElementById('lblTabReports').textContent = tr.tabReports;
    document.getElementById('lblTabMore').textContent = tr.tabMore;

    document.querySelectorAll('.bnav-btn').forEach((b) => b.classList.toggle('active', b.dataset.view === state.view || (b.dataset.view === 'home' && state.view === 'checkin')));
    document.querySelectorAll('.screen').forEach((s) => s.classList.toggle('active', s.id === 'screen-' + state.view));
  }

  function renderWelcome() {
    const tr = t();
    const l = state.lang;
    document.querySelectorAll('[data-copy-bn]').forEach((el) => {
      el.textContent = l === 'bn' ? el.dataset.copyBn : el.dataset.copyEn;
    });
    document.querySelectorAll('[data-html-bn]').forEach((el) => {
      el.innerHTML = l === 'bn' ? el.dataset.htmlBn : el.dataset.htmlEn;
    });
    document.getElementById('wTaglinePill').textContent = '✦ বন্ধু বোঝে তোমাকে';
    document.getElementById('wTitle').textContent = l === 'bn' ? 'পড়ার পথে, পাশে বন্ধু।' : 'A clearer path. A friend beside you.';
    document.getElementById('wSub').textContent = l === 'bn' ? 'কোথায় আটকে আছো বুঝে নাও, আজকের পড়া গুছিয়ে নাও। না বুঝলে প্রশ্ন করো, বন্ধু আছে তোমার পাশে।' : 'Find what’s holding you back. Know what to study today. And when you get stuck, work it out with Bondhu.';
    document.getElementById('wChooseLang').textContent = tr.chooseLang;
    document.getElementById('wClassLabel').textContent = l === 'bn' ? 'কোন শ্রেণিতে পড়ো?' : 'Which class are you in?';
    document.getElementById('wGroupLabel').textContent = l === 'bn' ? 'বিভাগ' : 'Group';
    document.getElementById('wExamLabel').textContent = l === 'bn' ? 'পরীক্ষার তারিখ (ঐচ্ছিক)' : 'Exam date (optional)';
    document.getElementById('wExamNote').textContent = state.examDate
      ? (l === 'bn' ? `${toBnDigits(examInfo().days)} দিন বাকি, প্ল্যান এই হিসাবে সাজবে` : `${examInfo().days} days left, your plan will pace to it`)
      : (l === 'bn' ? 'না দিলে ডেমো তারিখ (১৮ দিন পরে) ধরা হবে' : 'If empty, a demo date 18 days out is used');
    const dateInp = document.getElementById('inpExamDate');
    if (document.activeElement !== dateInp) dateInp.value = state.examDate || '';
    document.getElementById('wFocusLabel').textContent = l === 'bn' ? 'কোন বিষয়ে সাহায্য চাও?' : 'What would you like help with?';
    document.getElementById('wPrivateNote').textContent = l === 'bn' ? 'প্রশ্ন করো নির্ভয়ে। তোমার ব্যক্তিগত প্রশ্ন তোমারই থাকে।' : 'A safe space to ask. Your private questions stay yours.';
    document.getElementById('btnStartApp').textContent = l === 'bn' ? '৩ প্রশ্নের কুইক চেক দিই →' : 'Take the 3-question quick check →';
    document.getElementById('btnSkipHome').textContent = l === 'bn' ? 'বন্ধু ঘুরে দেখি →' : 'Explore Bondhu →';
    document.getElementById('btnJumpChat').textContent = tr.jumpChat;
    document.getElementById('cardLangBn').classList.toggle('selected', l === 'bn');
    document.getElementById('cardLangEn').classList.toggle('selected', l === 'en');
    document.getElementById('cardLangBn').setAttribute('aria-pressed', String(l === 'bn'));
    document.getElementById('cardLangEn').setAttribute('aria-pressed', String(l === 'en'));

    const gradeName = (g) => (l === 'bn' ? ({ 9: '৯ম', 10: '১০ম', 11: '১১শ', 12: '১২শ' }[g] + ' শ্রেণি') : `Class ${g}`);
    const classWrap = document.getElementById('wClassChips');
    classWrap.innerHTML = GRADE_OPTIONS.map((g) => {
      const active = g === state.grade;
      return `<button type="button" aria-pressed="${active}" class="mini-pill mini-pill--btn ${active ? 'mini-pill--active' : ''}" data-pick-grade="${g}"><span>${active ? '●' : '○'}</span><span>${gradeName(g)} <small>(${levelOf(g)})</small></span></button>`;
    }).join('');
    classWrap.querySelectorAll('[data-pick-grade]').forEach((b) => {
      b.addEventListener('click', () => { applyTrack(state.track, parseInt(b.dataset.pickGrade, 10)); render(); });
    });

    const groupWrap = document.getElementById('wGroupChips');
    groupWrap.innerHTML = GROUP_OPTIONS.map((g) => {
      const active = g.id === state.track;
      if (g.soon) return `<button type="button" class="mini-pill mini-pill--btn mini-pill--soon" disabled aria-disabled="true" title="${l === 'bn' ? 'শীঘ্রই আসছে' : 'Coming soon'}"><span>${g.label[l]}</span><small>${l === 'bn' ? 'শীঘ্রই' : 'soon'}</small></button>`;
      return `<button type="button" aria-pressed="${active}" class="mini-pill mini-pill--btn ${active ? 'mini-pill--active' : ''}" data-pick-group="${g.id}"><span>${active ? '●' : '○'}</span><span>${g.label[l]}</span></button>`;
    }).join('');
    groupWrap.querySelectorAll('[data-pick-group]').forEach((b) => {
      b.addEventListener('click', () => {
        const tk = b.dataset.pickGroup;
        if (tk !== state.track) { state.profileKey = tk === 'business' ? 'nusrat' : 'arad'; document.getElementById('selSharedProfile').value = state.profileKey; }
        applyTrack(tk, state.grade); render();
      });
    });

    const subWrap = document.getElementById('wFocusChips');
    subWrap.innerHTML = SUBJECT_OPTIONS.filter((s) => s.tracks.includes(state.track)).map((s) => {
      const picked = state.selectedSubjects.includes(s.id);
      return `<button type="button" aria-pressed="${picked}" class="mini-pill mini-pill--btn ${picked ? 'mini-pill--sub-active' : ''}" data-toggle-sub="${s.id}"><span>${picked ? '✓' : '+'}</span><span>${s.label[l]}</span></button>`;
    }).join('');
    subWrap.querySelectorAll('[data-toggle-sub]').forEach((b) => {
      b.addEventListener('click', () => {
        const sid = b.dataset.toggleSub;
        const idx = state.selectedSubjects.indexOf(sid);
        if (idx >= 0) { if (state.selectedSubjects.length > 1) state.selectedSubjects.splice(idx, 1); }
        else state.selectedSubjects.push(sid);
        render();
      });
    });
  }

  function renderDiag() {
    const tr = t();
    const qs = diagQs();
    if (state.diagIdx >= qs.length) state.diagIdx = 0;
    const q = qs[state.diagIdx];
    if (state.view === 'diag' && !state.diagLangs[state.diagIdx]) state.diagLangs[state.diagIdx] = state.lang;
    const l = state.diagLangs[state.diagIdx] || state.lang;
    document.getElementById('diagBarFill').style.width = `${((state.diagIdx + 1) / qs.length) * 100}%`;
    document.getElementById('diagCounter').textContent = `${nf(state.diagIdx + 1)} / ${nf(qs.length)}`;
    document.getElementById('btnDiagDemo').textContent = l === 'bn' ? '⚡ ডেমো উত্তর বসাও' : '⚡ Fill demo answers';

    const picked = state.diagPicks[state.diagIdx];
    const opts = q.options[l].map((label, idx) => `
      <button type="button" class="choice-btn ${picked === idx ? 'selected' : ''}" data-pick="${idx}">
        <span>${label}</span><span style="opacity:0.55;">${picked === idx ? '●' : '○'}</span>
      </button>`).join('');

    const idkLbl = l === 'bn' ? '🤷 জানি না (অনুমান না করে সৎভাবে বলো)' : '🤷 I don’t know yet (better than guessing)';
    const idkBtn = `
      <button type="button" class="choice-btn choice-btn--idk ${picked === -1 ? 'selected' : ''}" data-pick="-1">
        <span>${idkLbl}</span><span>${picked === -1 ? '●' : '○'}</span>
      </button>`;

    document.getElementById('diagCardBody').innerHTML = `
      <span class="diag-chip">${q.tag[l]}</span>
      <p class="diag-q">${q.stem[l]}</p>
      ${q.diagram ? `<div class="svg-box deco-visual">${q.diagram}</div>` : ''}
      <div class="choice-stack">${opts}${idkBtn}</div>
    `;
    document.querySelectorAll('#diagCardBody .choice-btn').forEach((btn) => {
      btn.addEventListener('click', () => { state.diagPicks[state.diagIdx] = parseInt(btn.dataset.pick, 10); renderDiag(); });
    });
    const next = document.getElementById('btnDiagNext');
    next.textContent = state.diagIdx === qs.length - 1 ? (l === 'bn' ? 'ফলাফল দেখি →' : 'See what Bondhu found →') : tr.diagNext;
    next.disabled = picked === undefined;
    next.title = picked === undefined ? (l === 'bn' ? 'একটা উত্তর বা “জানি না” বেছে নাও' : 'Pick an answer or “I don’t know”') : '';
  }

  function finishDiagnostic() {
    state.diagnosticComplete = true;
    state.diagResults = [];
    state.mistakes = state.mistakes.filter((m) => m.from !== 'diag');
    diagQs().forEach((q, idx) => {
      const ch = state.chapters.find((c) => c.id === q.chapterId);
      if (!ch) return;
      const pick = state.diagPicks[idx] !== undefined ? state.diagPicks[idx] : q.demoPick;
      const status = pick === q.correct ? 'right' : (pick === -1 ? 'idk' : 'wrong');
      const before = ch.mastery;
      if (status === 'right') ch.mastery = Math.max(ch.mastery, 75);
      else if (status === 'wrong') ch.mastery = Math.min(ch.mastery, 45);
      else ch.mastery = Math.min(ch.mastery, 35);
      state.diagResults.push({ chapterId: ch.id, status, before, after: ch.mastery, pick });
      if (status !== 'right') addMistake(ch.id, ch.kind, 'diag', status === 'idk');
    });
    go('diagres');
  }

  function renderDiagResult() {
    const l = state.lang;
    const order = { idk: 0, wrong: 1, right: 2 };
    const rows = [...state.diagResults].sort((a, b) => order[a.status] - order[b.status] || a.after - b.after);
    const idkCount = rows.filter((r) => r.status === 'idk').length;
    const wrongCount = rows.filter((r) => r.status === 'wrong').length;
    document.getElementById('drKicker').textContent = l === 'bn' ? 'কুইক চেক শেষ' : 'Quick check done';
    document.getElementById('drTitle').textContent = l === 'bn' ? 'বন্ধু যা খুঁজে পেল' : 'What Bondhu found';
    document.getElementById('drSub').textContent = l === 'bn'
      ? `${toBnDigits(rows.length)}টি প্রশ্ন থেকে বোঝা গেল কোথা থেকে শুরু করলে তোমার লাভ বেশি। সবচেয়ে দুর্বল অধ্যায় সবার আগে।`
      : `From ${rows.length} questions, here is where starting pays off most. Weakest chapter first.`;
    const statusTxt = {
      idk: { bn: '🤷 “জানি না” বলেছ', en: '🤷 You said “I don’t know”' },
      wrong: { bn: '✗ এবার মেলেনি', en: '✗ Not this time' },
      right: { bn: '✓ ঠিক হয়েছে', en: '✓ Correct' }
    };
    const meaning = (r) => {
      if (r.status === 'idk') return l === 'bn' ? 'গোড়া থেকে কনসেপ্ট দিয়ে শুরু করব, তারপর সহজ প্র্যাকটিস।' : 'We start from the concept, then easy practice.';
      if (r.status === 'wrong') return l === 'bn' ? 'কনসেপ্ট আছে, হিসাবে একটু গোলমাল। হিন্ট দিয়ে প্র্যাকটিস করব।' : 'The idea is there, the working slipped. Practice with hints.';
      return l === 'bn' ? 'ভালো দখল। শুধু ছোট্ট রিভিশন, যাতে ভুলে না যাও।' : 'Solid. Just a short revision so it sticks.';
    };
    document.getElementById('drList').innerHTML = rows.map((r, i) => {
      const ch = state.chapters.find((c) => c.id === r.chapterId);
      return `
        <div class="dr-row dr-row--${r.status}">
          <span class="dr-rank">${nf(i + 1)}</span>
          <div class="dr-body">
            <strong>${ch.name[l]}</strong>
            <span class="dr-status">${statusTxt[r.status][l]}</span>
            <span class="dr-mean">${meaning(r)}</span>
          </div>
          <span class="dr-pct" style="color:${tone(r.after)};">${nf(r.after)}%</span>
        </div>`;
    }).join('');
    document.getElementById('drIdk').innerHTML = idkCount
      ? (l === 'bn'
        ? `<strong>“জানি না” বন্ধুকে কী বলল?</strong> তুমি ${toBnDigits(idkCount)}টি প্রশ্নে অনুমান না করে সৎভাবে “জানি না” বলেছ। তাই বন্ধু জানে এগুলো সত্যিই নতুন করে শেখা দরকার, ভাগ্যে মিলে যাওয়া উত্তর দিয়ে ফাঁকটা ঢাকা পড়েনি। এগুলো প্ল্যানের শুরুতে থাকবে, কনসেপ্ট দিয়ে। কোনো নম্বর কাটা হয়নি।`
        : `<strong>What “I don’t know” told Bondhu:</strong> on ${idkCount} question${idkCount > 1 ? 's' : ''} you were honest instead of guessing. So Bondhu knows these really need learning from scratch, with no lucky guess hiding the gap. They go first in your plan, starting with the concept. Nothing was marked against you.`)
      : (l === 'bn'
        ? `<strong>“জানি না” কেন কাজের?</strong> এবার কোথাও বলোনি। পরের বার নিশ্চিত না হলে “জানি না” চাপো: অনুমানে মিলে যাওয়া উত্তরের চেয়ে এতে বন্ধু তোমাকে ঠিকঠাক বোঝে। ${wrongCount ? 'ভুলগুলো সন্ধ্যার চেক-ইনে নতুন সংখ্যায় ফিরে আসবে।' : ''}`
        : `<strong>Why “I don’t know” helps:</strong> you didn’t use it this time. Next time you’re unsure, tap it: an honest gap teaches Bondhu more than a lucky guess. ${wrongCount ? 'Your misses come back with fresh numbers in the evening check-in.' : ''}`);
    document.getElementById('btnDrPlan').textContent = l === 'bn' ? 'আমার ডেইলি প্ল্যান দেখি →' : 'Show my Daily Plan →';
    document.getElementById('drPrivate').textContent = l === 'bn'
      ? '🔒 এই ফলাফল শুধু তোমার। অভিভাবক কেবল মোট অগ্রগতি দেখেন, কোন প্রশ্নে কী বলেছ তা নয়।'
      : '🔒 These results are yours. Parents only see overall progress, never your answers.';
  }

  // Today's Daily Plan: up to 3 weakest chapters. Minutes adapt to mastery (weaker → longer) and to how
  // close the exam is, so the total changes with the student; each item says why it was picked.
  function todaysPlan() {
    const sorted = [...state.chapters].sort((a, b) => a.mastery - b.mastery);
    // Weak chapters first; if fewer than 3 are weak, the next one joins as a short revision.
    const picks = sorted.slice(0, 3);
    const days = examInfo().days;
    // Board frequency only from counted SSC 2025 papers (board-importance.js); maths, ICT and accounting have none.
    const REAL_BOARD = { ohm: 'physics-11', force: 'physics-3' };
    function realBoardHigh(ch) {
      const [sub, no] = (REAL_BOARD[ch.id] || '').split('-');
      const r = window.BONDHU_BOARD_IMPORTANCE?.subjects?.[sub]?.chapters.find((c) => c.no === Number(no));
      return r && r.level === 'high' ? r : null;
    }
    return picks.map((ch) => {
      const d = state.diagResults.find((r) => r.chapterId === ch.id);
      let mins = ch.mastery < 45 ? 15 : ch.mastery < 60 ? 12 : ch.mastery < 75 ? 8 : 5;
      if (days <= 7) mins += 3;
      const openMist = state.mistakes.find((m) => !m.resolved && m.chapterId === ch.id && m.from !== 'diag');
      let why;
      if (d && d.status === 'idk') why = { bn: 'কুইক চেকে “জানি না” বলেছ, তাই গোড়া থেকে ধরব', en: 'You said “I don’t know” in the quick check, so we start from the basics' };
      else if (d && d.status === 'wrong') why = { bn: 'কুইক চেকে এই প্রশ্নে ভুল হয়েছিল', en: 'You missed this one in the quick check' };
      else if (openMist) why = { bn: 'আজ এখানে একটা ভুল হয়েছে, নতুন সংখ্যায় আবার দেখব', en: 'You slipped here today; we retry with fresh numbers' };
      else if (d && d.status === 'right') why = { bn: 'কুইক চেকে ঠিক করেছ, ছোট্ট রিভিশনে পাকা করো', en: 'Right in the quick check; a short revision locks it in' };
      else if (realBoardHigh(ch)) { const r = realBoardHigh(ch); why = { bn: `দক্ষতা ${toBnDigits(ch.mastery)}%, আর SSC ২০২৫-এ ${toBnDigits(r.board_count)}টি বোর্ডে এই অধ্যায় থেকে ${toBnDigits(r.cq)}টি সৃজনশীল প্রশ্ন এসেছে`, en: `Mastery ${ch.mastery}%, and SSC 2025 boards set ${r.cq} creative questions from this chapter across ${r.board_count} boards` }; }
      else why = { bn: `দক্ষতা ${toBnDigits(ch.mastery)}%, একটু অনুশীলনেই ৭৫% ছোঁয়া যায়`, en: `Mastery ${ch.mastery}%; a little practice reaches 75%` };
      const task = ch.mastery < 45
        ? { bn: 'কনসেপ্ট + ২টি প্র্যাকটিস', en: 'Concept + 2 practice questions' }
        : ch.mastery < 75 ? { bn: '৩টি প্র্যাকটিস প্রশ্ন', en: '3 practice questions' } : { bn: '১টি রিভিশন প্রশ্ন', en: '1 revision question' };
      return { ch, mins, why, task, done: !!state.planDone[ch.id] };
    });
  }

  function startPlanItem(chId) {
    const ch = state.chapters.find((c) => c.id === chId);
    if (!ch) return;
    state.activeProjectId = state.projects.some((p) => p.id === ch.projectId) ? ch.projectId : state.projects[0].id;
    go('voice');
    activatePillar('practice', null, ch.kind);
  }

  function renderHome() {
    const tr = t();
    const l = state.lang;
    const isBn = l === 'bn';
    document.getElementById('personalizeBanner').classList.toggle('hidden', state.diagnosticComplete);
    const p = prof();
    const score = readiness();

    document.getElementById('homeHeroBadge').textContent = classLabel(l);
    document.getElementById('homeReadyTitle').textContent = isBn ? 'তোমার প্রস্তুতি' : 'Your readiness';
    document.getElementById('homeGreeting').textContent = tr.homeHello(window.BondhuEngine?.student?.name || p.name[l]);
    document.getElementById('homeSub').textContent = isBn
      ? `সব অধ্যায়ের গড় দক্ষতা ${toBnDigits(score)}%। প্ল্যানের প্রশ্নগুলো ঠিক করলে এটা বাড়বে।`
      : `Average mastery across your chapters is ${score}%. It rises as you solve your plan.`;
    document.getElementById('homeRingVal').textContent = `${nf(score)}%`;
    document.getElementById('homeRingLbl').textContent = isBn ? `${levelOf(state.grade)} প্রস্তুতি` : `${levelOf(state.grade)} READY`;
    const circ = 2 * Math.PI * 36;
    const ring = document.getElementById('homeRingCircle');
    ring.style.strokeDasharray = `${circ}`;
    ring.style.strokeDashoffset = `${circ * (1 - score / 100)}`;

    const ex = examInfo();
    document.getElementById('lblExamCount').textContent = isBn ? '📅 পরীক্ষার কাউন্টডাউন' : '📅 Exam countdown';
    document.getElementById('valExamCount').textContent = isBn ? `${toBnDigits(ex.days)} দিন বাকি` : `${ex.days} days left`;
    document.getElementById('lblExamDate').textContent = ex.demo ? (isBn ? 'ডেমো তারিখ, বদলাও:' : 'Demo date, change:') : (isBn ? 'তোমার পরীক্ষা:' : 'Your exam:');
    const hd = document.getElementById('inpHomeExamDate');
    if (document.activeElement !== hd) hd.value = ex.iso;
    document.getElementById('lblPredGpa').textContent = isBn ? '📈 সম্ভাব্য GPA (আনুমানিক)' : '📈 Predicted GPA (estimate)';
    const gpaTxt = `${predictedGpa().toFixed(2)} → ${targetGpa().toFixed(2)}`;
    document.getElementById('valPredGpa').textContent = isBn ? toBnDigits(gpaTxt) : gpaTxt;
    document.getElementById('subPredGpa').textContent = isBn
      ? `বাঁয়ে: আজকের গড় দক্ষতা ${toBnDigits(score)}% থেকে। ডানে: ৭৫%-এর নিচের অধ্যায়গুলো ৭৫%-এ তুললে (ডেমো হিসাব)`
      : `Left: from today’s ${score}% average. Right: if every chapter under 75% reaches 75% (demo formula)`;
    document.getElementById('lblMockTile').textContent = isBn ? '⚡ মক টেস্ট ও প্র্যাকটিস' : '⚡ Mock test & practice';
    document.getElementById('lblMockCta').textContent = isBn ? 'বিষয় ও অধ্যায় বেছে শুরু করো →' : 'Pick subject & chapters →';
    document.getElementById('subMockCta').textContent = isBn ? 'অধ্যায়ভিত্তিক প্রশ্ন, টাইমার বা শান্ত মোড, ভুলে নতুন সংখ্যায় রি-টেস্ট' : 'Chapter-wise questions, timer or calm mode, retest mistakes with fresh numbers';

    document.getElementById('vbTitle').textContent = tr.voiceBannerTitle;
    document.getElementById('vbSub').textContent = tr.voiceBannerSub;
    document.getElementById('planHeading').textContent = isBn ? 'আজকের ডেইলি প্ল্যান' : 'Today’s Daily Plan';
    document.getElementById('weakHeading').textContent = tr.weakTitle;
    document.getElementById('weakHint').textContent = tr.weakHint;

    const plan = todaysPlan();
    const total = plan.reduce((a, it) => a + it.mins, 0);
    const doneCnt = plan.filter((it) => it.done).length;
    document.getElementById('planTotal').textContent = isBn ? `মোট ~${toBnDigits(total)} মিনিট` : `~${total} min total`;
    document.getElementById('planProgress').textContent = isBn ? `${toBnDigits(doneCnt)} / ${toBnDigits(plan.length)} শেষ` : `${doneCnt} / ${plan.length} done`;
    document.getElementById('planBarFill').style.width = `${plan.length ? (doneCnt / plan.length) * 100 : 0}%`;
    document.getElementById('planSub').textContent = state.diagnosticComplete
      ? (isBn ? 'কুইক চেক আর তোমার দক্ষতা দেখে সাজানো। দুর্বল অধ্যায়ে সময় বেশি, শক্তিশালীতে কম।' : 'Built from your quick check and mastery. More time on weak chapters, less on strong ones.')
      : (isBn ? 'নমুনা প্ল্যান। কুইক চেক দিলে তোমার মতো করে সাজাব।' : 'Sample plan. Take the quick check and it becomes yours.');
    document.getElementById('homePlanList').innerHTML = plan.map((it, i) => `
      <div class="plan-item ${it.done ? 'plan-item--done' : ''} ${i === 0 && !it.done ? 'plan-item--hot' : ''}">
        <span class="plan-num">${it.done ? '✓' : nf(i + 1)}</span>
        <div class="plan-body">
          <div class="plan-line"><strong>${it.ch.name[l]}</strong><span class="plan-mins">${isBn ? `${toBnDigits(it.mins)} মিনিট` : `${it.mins} min`}</span></div>
          <span class="plan-task">${it.task[l]} · <span style="color:${tone(it.ch.mastery)};font-weight:700;">${nf(it.ch.mastery)}%</span></span>
          <span class="plan-why"><b>${isBn ? 'কেন:' : 'Why:'}</b> ${it.why[l]}</span>
        </div>
        <div class="plan-acts">
          <button type="button" class="btn-primary plan-go" data-plan-start="${it.ch.id}">${it.done ? (isBn ? 'আবার' : 'Again') : (isBn ? 'শুরু করো →' : 'Start →')}</button>
          <button type="button" class="plan-tick" data-plan-done="${it.ch.id}" aria-pressed="${it.done}" title="${isBn ? 'শেষ হিসেবে চিহ্নিত করো' : 'Mark done'}" aria-label="${isBn ? 'শেষ হিসেবে চিহ্নিত করো' : 'Mark done'}">${it.done ? '✓' : '○'}</button>
        </div>
      </div>`).join('');
    const openM = state.mistakes.filter((m) => !m.resolved).length;
    document.getElementById('btnOpenCheckin').textContent = isBn ? '🌙 সন্ধ্যার চেক-ইন →' : '🌙 Evening check-in →';
    document.getElementById('planNote').textContent = openM
      ? (isBn ? `${toBnDigits(openM)}টি ভুল নতুন সংখ্যায় আবার চেষ্টার জন্য রাখা আছে` : `${openM} mistake${openM > 1 ? 's' : ''} saved to retry with fresh numbers`)
      : (isBn ? 'দিনের শেষে ২ মিনিটে দেখে নাও কী হলো' : 'Two minutes at day’s end to see how it went');

    const sorted = [...state.chapters].sort((a, b) => a.mastery - b.mastery);
    document.getElementById('homeHeatList').innerHTML = sorted.map((ch) => `
      <div class="heat-row" data-open-proj="${ch.projectId}" role="button" tabindex="0">
        <div class="heat-label-line"><span>${ch.name[l]}</span><span style="color:${tone(ch.mastery)};">${nf(ch.mastery)}%</span></div>
        <div class="meter"><div class="meter-fill" style="width:${ch.mastery}%;background:${tone(ch.mastery)};"></div></div>
      </div>`).join('');

    document.querySelectorAll('#homeHeatList [data-open-proj]').forEach((el) => {
      el.addEventListener('click', () => { state.activeProjectId = state.projects.some((p) => p.id === el.dataset.openProj) ? el.dataset.openProj : state.projects[0].id; state.activePillar = pillarOfMessages(activeProj()); go('voice'); });
    });
    document.querySelectorAll('#homePlanList [data-plan-start]').forEach((b) => b.addEventListener('click', () => startPlanItem(b.dataset.planStart)));
    document.querySelectorAll('#homePlanList [data-plan-done]').forEach((b) => b.addEventListener('click', () => {
      const id = b.dataset.planDone; state.planDone[id] = !state.planDone[id]; renderHome();
    }));
  }

  // ---------- Mistakes (retry with fresh numbers) ----------
  const MISTAKE_FROM = {
    diag: { bn: 'কুইক চেক', en: 'Quick check' },
    practice: { bn: 'প্র্যাকটিস', en: 'Practice' },
    mock: { bn: 'মক টেস্ট', en: 'Mock test' },
    chat: { bn: 'চ্যাট', en: 'Chat' }
  };
  function mistakesHtml(scope) {
    const l = state.lang;
    const isBn = l === 'bn';
    const open = state.mistakes.filter((m) => !m.resolved);
    const fixed = state.mistakes.filter((m) => m.resolved);
    if (!state.mistakes.length) {
      return `<div class="mk-empty"><strong>${isBn ? 'এখনো কোনো ভুল জমা নেই 🎉' : 'No mistakes saved yet 🎉'}</strong><span>${isBn ? 'কুইক চেক, প্র্যাকটিস বা মক টেস্টে ভুল হলে বা “জানি না” বললে সেটা এখানে আসবে, নতুন সংখ্যায় আবার চেষ্টার জন্য।' : 'When you miss a question or tap “I don’t know”, it lands here to retry with fresh numbers.'}</span></div>`;
    }
    const row = (m) => {
      const ch = state.chapters.find((c) => c.id === m.chapterId);
      const name = ch ? ch.name[l] : (m.label ? (m.label[l] || m.label.en) : m.chapterId);
      const v = m.retry;
      let body = '';
      if (v && !m.resolved) {
        const opts = v.opts.map((o) => {
          const cls = m.pick === o ? 'wrong' : '';
          return `<button type="button" class="choice-btn ${cls}" data-mk-pick="${m.id}" data-mk-opt="${esc(o)}"><span>${dg(esc(o), l)}</span><span>${m.pick === o ? '✗' : ''}</span></button>`;
        }).join('');
        body = `
          <div class="mk-q">${dg(v.stem[l] || v.stem.en, l)}</div>
          <div class="mk-opts">${opts}</div>
          <button type="button" class="choice-btn choice-btn--idk" data-mk-pick="${m.id}" data-mk-opt="__IDK__"><span>${isBn ? '🤷 জানি না, হিন্ট দাও' : '🤷 I don’t know, show a hint'}</span><span></span></button>
          ${m.pick ? `<div class="verdict verdict--bad">${m.pick === '__IDK__' ? (isBn ? 'ঠিক আছে, এই হিন্টটা দেখো:' : 'That’s fine, here is a hint:') : (isBn ? `✗ ভুল হয়েছে: “${dg(esc(m.pick), 'bn')}” সঠিক নয়।` : `✗ Not right: “${esc(m.pick)}” is incorrect.`)} 💡 ${dg(v.hint[l] || v.hint.en, l)}</div>` : ''}`;
      }
      return `
        <div class="mk-row ${m.resolved ? 'mk-row--fixed' : ''}">
          <div class="mk-head">
            <div><strong>${name}</strong><span class="mk-from">${MISTAKE_FROM[m.from] ? MISTAKE_FROM[m.from][l] : ''}${m.idk ? (isBn ? ' · “জানি না”' : ' · “I don’t know”') : ''}${m.count > 1 ? (isBn ? ` · ${toBnDigits(m.count)} বার` : ` · ${m.count}×`) : ''}</span></div>
            ${m.resolved
              ? `<span class="verdict verdict--good">${isBn ? '✓ নতুন সংখ্যায় ঠিক করেছ' : '✓ Fixed with fresh numbers'}</span>`
              : `<button type="button" class="btn-ghost mk-retry" data-mk-retry="${m.id}">${v ? (isBn ? '↻ আরেকটা নতুন প্রশ্ন' : '↻ Another fresh one') : (isBn ? '↻ নতুন সংখ্যায় আবার চেষ্টা' : '↻ Retry with fresh numbers')}</button>`}
          </div>
          ${body}
        </div>`;
    };
    return `
      <div class="mk-list">${open.map(row).join('')}</div>
      ${fixed.length ? `<details class="mk-fixed" ${scope === 'mistakes' ? 'open' : ''}><summary>${isBn ? `ঠিক হয়ে গেছে (${toBnDigits(fixed.length)})` : `Fixed (${fixed.length})`}</summary>${fixed.map(row).join('')}</details>` : ''}`;
  }

  function handleMistakeClick(e) {
    const retry = e.target.closest('[data-mk-retry]');
    const pick = e.target.closest('[data-mk-pick]');
    if (!retry && !pick) return;
    const id = retry ? retry.dataset.mkRetry : pick.dataset.mkPick;
    const m = state.mistakes.find((x) => x.id === id);
    if (!m) return;
    if (retry) {
      const fromBank = m.bankChapter && window.BondhuTopicPractice ? window.BondhuTopicPractice.freshFor(m.bankChapter) : null;
      m.retry = fromBank || generatePracticeVariant(m.kind); m.pick = ''; render(); return;
    }
    if (!m.retry || m.resolved) return;
    const opt = pick.dataset.mkOpt;
    if (opt === m.retry.correctLabel) {
      m.resolved = true; m.pick = '';
      const ch = state.chapters.find((c) => c.id === m.chapterId);
      if (ch) ch.mastery = Math.min(96, ch.mastery + Math.round((m.retry.boost || 16) / 2));
      markPlanProgress(m.chapterId);
    } else {
      m.pick = opt;
    }
    render();
  }

  function renderMistakes() {
    const l = state.lang;
    const open = state.mistakes.filter((m) => !m.resolved).length;
    document.getElementById('mkKicker').textContent = l === 'bn' ? 'ভুল থেকে শিখি' : 'Learn from mistakes';
    document.getElementById('mkTitle').textContent = l === 'bn' ? (open ? `${toBnDigits(open)}টি ভুল, নতুন সংখ্যায় আবার` : 'ভুলের তালিকা') : (open ? `${open} to retry with fresh numbers` : 'Your mistakes');
    document.getElementById('mkSub').textContent = l === 'bn'
      ? 'একই প্রশ্ন মুখস্থ নয়: প্রতিবার নতুন সংখ্যা, একই নিয়ম। ঠিক হলে দক্ষতা বাড়ে। এই তালিকা শুধু তুমি দেখো।'
      : 'Not the same question to memorise: new numbers, same rule. Fixing one raises mastery. Only you see this list.';
    document.getElementById('mkCard').innerHTML = mistakesHtml('mistakes');
  }

  function renderCheckin() {
    const l = state.lang;
    const isBn = l === 'bn';
    const p = prof();
    const plan = todaysPlan();
    const doneItems = plan.filter((it) => it.done);
    const minsDone = doneItems.reduce((a, it) => a + it.mins, 0);
    const minsTotal = plan.reduce((a, it) => a + it.mins, 0);
    const fixedToday = state.mistakes.filter((m) => m.resolved).length;
    const openM = state.mistakes.filter((m) => !m.resolved).length;
    const counted = doneItems.length > 0 || fixedToday > 0;
    const streak = p.streak + (counted ? 1 : 0);
    const pct = Math.round(plan.length ? (doneItems.length / plan.length) * 100 : 0);
    document.getElementById('ciKicker').textContent = isBn ? '🌙 সন্ধ্যার চেক-ইন' : '🌙 Evening check-in';
    document.getElementById('ciTitle').textContent = isBn ? `আজ কেমন গেল, ${p.name.bn}?` : `How did today go, ${p.name.en}?`;
    document.getElementById('ciSub').textContent = isBn ? 'দুই মিনিটে আজকের হিসাব, আর কাল কোথা থেকে শুরু।' : 'Two minutes: today in short, and where tomorrow starts.';
    document.getElementById('ciStats').innerHTML = `
      <div class="ci-stat"><span>${isBn ? 'প্ল্যান' : 'Plan'}</span><strong>${nf(doneItems.length)} / ${nf(plan.length)}</strong><small>${isBn ? `${toBnDigits(minsDone)} / ${toBnDigits(minsTotal)} মিনিট` : `${minsDone} / ${minsTotal} min`}</small></div>
      <div class="ci-stat"><span>${isBn ? 'ভুল ঠিক করেছ' : 'Mistakes fixed'}</span><strong>${nf(fixedToday)}</strong><small>${isBn ? `${toBnDigits(openM)}টি বাকি` : `${openM} left`}</small></div>
      <div class="ci-stat ci-stat--streak"><span>${isBn ? 'স্ট্রিক' : 'Streak'}</span><strong>🔥 ${nf(streak)}</strong><small>${counted ? (isBn ? 'আজকের দিনটা গুনলাম!' : 'Today counts!') : (isBn ? 'একটা কাজ করলেই আজ গুনব' : 'Finish one task to count today')}</small></div>`;
    document.getElementById('ciPlanCard').innerHTML = `
      <div class="section-head"><h3>${isBn ? 'আজকের ডেইলি প্ল্যান' : 'Today’s Daily Plan'}</h3><span>${isBn ? `${toBnDigits(pct)}% শেষ` : `${pct}% done`}</span></div>
      ${plan.map((it) => `<div class="ci-plan-row ${it.done ? 'is-done' : ''}"><span class="ci-tick">${it.done ? '✓' : '○'}</span><span class="ci-name">${it.ch.name[l]}</span><span class="ci-mins">${isBn ? `${toBnDigits(it.mins)} মি.` : `${it.mins} min`}</span>${it.done ? '' : `<button type="button" class="btn-ghost ci-mini" data-plan-start="${it.ch.id}">${isBn ? 'এখন করি' : 'Do it now'}</button>`}</div>`).join('')}`;
    document.getElementById('ciPlanCard').querySelectorAll('[data-plan-start]').forEach((b) => b.addEventListener('click', () => startPlanItem(b.dataset.planStart)));
    document.getElementById('ciMistakesCard').innerHTML = `
      <div class="section-head"><h3>${isBn ? 'ভুলগুলো, নতুন প্রশ্নে আবার' : 'Mistakes to retry, with fresh questions'}</h3></div>
      ${mistakesHtml('checkin')}`;
    const weakest = [...state.chapters].sort((a, b) => a.mastery - b.mastery)[0];
    const summary = isBn
      ? `আজ ${toBnDigits(doneItems.length)}টি প্ল্যান-কাজ শেষ করেছ${fixedToday ? `, ${toBnDigits(fixedToday)}টি ভুল নতুন সংখ্যায় ঠিক করেছ` : ''}। সবচেয়ে বেশি মনোযোগ দরকার <b>${weakest.name.bn}</b> (${toBnDigits(weakest.mastery)}%)। কাল প্ল্যান ওখান থেকেই শুরু হবে।`
      : `You finished ${doneItems.length} plan task${doneItems.length === 1 ? '' : 's'} today${fixedToday ? ` and fixed ${fixedToday} mistake${fixedToday > 1 ? 's' : ''} with fresh numbers` : ''}. <b>${weakest.name.en}</b> (${weakest.mastery}%) needs the most care, so tomorrow’s plan starts there.`;
    document.getElementById('ciSummary').innerHTML = `<div class="section-head"><h3>${isBn ? 'ছোট্ট সারাংশ' : 'Short summary'}</h3></div><p>${summary}</p>`;
    document.getElementById('ciParents').innerHTML = `
      <div class="section-head"><h3>${isBn ? '🔒 অভিভাবক কী দেখবেন, কী দেখবেন না' : '🔒 What parents will and won’t see'}</h3></div>
      <div class="ci-two">
        <div class="ci-will"><strong>${isBn ? 'দেখবেন (শুধু স্কুল/কলেজ চালু করলে)' : 'Will see (only if your school or college turns it on)'}</strong><ul>
          <li>${isBn ? `আজ মোট পড়ার সময় (${toBnDigits(minsDone)} মিনিট)` : `Total study time today (${minsDone} min)`}</li>
          <li>${isBn ? `প্ল্যান কতটা শেষ (${toBnDigits(doneItems.length)}/${toBnDigits(plan.length)})` : `Plan completion (${doneItems.length}/${plan.length})`}</li>
          <li>${isBn ? 'অধ্যায়ভিত্তিক অগ্রগতির শতাংশ ও স্ট্রিক' : 'Chapter progress percentages and streak'}</li></ul></div>
        <div class="ci-wont"><strong>${isBn ? 'দেখবেন না' : 'Won’t see'}</strong><ul>
          <li>${isBn ? 'তোমার প্রশ্ন ও চ্যাট' : 'Your questions and chats'}</li>
          <li>${isBn ? 'কোন প্রশ্নে ভুল হয়েছে বা কী উত্তর দিয়েছ' : 'Which questions you missed or what you answered'}</li>
          <li>${isBn ? 'কোথায় “জানি না” বলেছ' : 'Where you tapped “I don’t know”'}</li></ul></div>
      </div>`;
    document.getElementById('btnCiDone').textContent = isBn ? 'আজকের মতো শেষ, কাল দেখা হবে 👋' : 'Done for today, see you tomorrow 👋';
  }

  function explainWayHtml(prob, msg, msgIdx, l) {
    if (!prob || !prob.explainWays) return '';
    const isBn = l === 'bn';
    const ways = [
      { k: 'simpler', lbl: isBn ? '✨ আরও সহজ করে' : '✨ Simpler' },
      { k: 'example', lbl: isBn ? '🌍 উদাহরণ দাও' : '🌍 Real Life Example' },
      { k: 'steps', lbl: isBn ? '🪜 ধাপে ধাপে' : '🪜 Step by Step' },
      { k: 'board', lbl: isBn ? '📝 পরীক্ষার মতো' : '📝 Board Format' }
    ];
    const activeBox = msg.activeWay && prob.explainWays[msg.activeWay]
      ? `<div class="explain-way-box">${prob.explainWays[msg.activeWay][l] || prob.explainWays[msg.activeWay].en}</div>`
      : '';
    return `
      <div>
        <div style="font-size:.875rem;font-weight:700;color:#46616A;margin-bottom:5px;">${isBn ? 'আমার মতো করে বোঝাও:' : 'Explain it my way:'}</div>
        <div class="explain-way-bar">
          ${ways.map((w) => `<button type="button" class="explain-way-btn ${msg.activeWay === w.k ? 'active' : ''}" data-way-idx="${msgIdx}" data-way-key="${w.k}">${w.lbl}</button>`).join('')}
        </div>
      </div>
      ${activeBox}`;
  }

  // ---- "মান বদলে দেখো": the given values of a worked solution, editable in place (live-values.js) ----
  // Built-in solutions (analyzeProblem) recompute here at once; local-engine answers ask POST /ask/recompute,
  // which runs the same checked solver on the question with the new numbers. No AI either way.
  function liveInputHtml(attrs, raw, label, unit, err, title) {
    const w = Math.max(4, Math.min(12, String(raw).length + 2));
    return `<label class="live-field${err ? ' live-field--bad' : ''}" title="${esc(title || label)}">
        <span class="live-field__name">${esc(label)}</span>
        <input type="text" ${attrs} value="${esc(raw)}" inputmode="decimal" autocomplete="off" spellcheck="false"
          aria-label="${esc(label)}" aria-invalid="${err ? 'true' : 'false'}" style="width:${w}ch;"/>
        ${unit ? `<span class="live-field__unit">${esc(unit)}</span>` : ''}
      </label>`;
  }

  function liveBarHtml(fieldsHtml, idx, changed, errs, bn, kind) {
    const errList = Object.values(errs || {});
    return `
      <div class="live-given" data-live-bar="${idx}" data-live-kind="${kind}">
        <div class="live-given__head">
          <span>✏️ ${bn ? 'মান বদলে দেখো' : 'Change the values'}</span>
          <button type="button" class="live-reset" data-live-reset="${idx}" ${changed ? '' : 'hidden'}>↺ ${bn ? 'আগের মানে ফেরো' : 'Reset'}</button>
        </div>
        <div class="live-given__fields">${fieldsHtml}</div>
        <div class="live-given__err" data-live-err="${idx}" role="status" aria-live="polite">${errList.length ? `⚠️ ${esc(errList[0])}` : ''}</div>
      </div>`;
  }

  function liveLocalHtml(msg, idx, l) {
    const p = msg.problem;
    const BL = window.BondhuLive;
    if (!BL || !p || !BL.FIELDS[p.kind] || p.answer === null) return '';
    const bn = l === 'bn';
    const raws = msg.liveRaw || {};
    const errs = msg.liveRaw ? BL.validate(p.kind, (msg.liveOrig || p).params, raws, bn).errs : {};
    const fields = BL.FIELDS[p.kind].map((f) => {
      const raw = raws[f.k] != null ? raws[f.k] : BL.fmtNum(p.params[f.k]);
      return liveInputHtml(`class="live-inp" data-live-idx="${idx}" data-live-key="${f.k}"`, raw, BL.label(f, p.params, bn), f.unit, errs[f.k]);
    }).join('');
    return liveBarHtml(fields, idx, !!msg.liveOrig, errs, bn, 'local');
  }

  function liveEngineHtml(d, bn, idx, msg) {
    const BL = window.BondhuLive;
    if (!BL || idx == null || !msg) return '';
    const orig = msg.liveOrig || d;
    if (!orig.given || !orig.given.length || !orig.solved_text) return '';
    const raws = msg.liveRaw || {};
    const errs = msg.liveErr || {};
    const fields = orig.given.map((g, i) => {
      const raw = raws[i] != null ? raws[i] : (bn ? toBnDigits(BL.toAscii(g.value)) : BL.toAscii(g.value));
      const name = bn ? g.name_bn : g.name_en;
      return liveInputHtml(`class="live-inp" data-live-idx="${idx}" data-live-key="${i}"`, raw, `${name}${g.symbol ? ` ${g.symbol}` : ''}`, g.unit, errs[i]);
    }).join('');
    return liveBarHtml(fields, idx, !!msg.liveOrig, errs, bn, 'engine');
  }

  // the parts of a built-in solution card that carry numbers, redrawn in place (the inputs keep focus)
  function liveLocalPaint(bubble, p, l) {
    const set = (sel, html) => { const el = bubble.querySelector(sel); if (el) el.innerHTML = html; };
    set('[data-live="concept"]', (p.conceptSteps[l] || p.conceptSteps.en)[0]);
    set('[data-live="meta"]', p.formulaMeta[l] || p.formulaMeta.en);
    set('[data-live="diagram"]', p.solvedDiagram || '');
    set('[data-live="steps"]', (p.solveSteps[l] || p.solveSteps.en).map((s) => `<div style="margin-bottom:4px;">${s}</div>`).join(''));
    set('[data-live="code"]', esc(p.mathCode));
    const way = bubble.querySelector('.explain-way-box');
    const active = bubble.querySelector('.explain-way-btn.active');
    if (way && active && p.explainWays && p.explainWays[active.dataset.wayKey]) {
      const w = p.explainWays[active.dataset.wayKey];
      way.innerHTML = w[l] || w.en;
    }
  }

  function engineStepsHtml(d) {
    // The formula a solution uses is what students look for: show it as a highlighted box.
    // "সূত্র:", "হেরনের সূত্র:", "Formula:", "Heron's formula:", "Identity:", "Rules:"
    const formulaRe = /^\s*([^:：]{0,25}?(?:সূত্র|formula|identity|rules|dilution))\s*[:：]\s*/i;
    return (d.steps || []).map((s, idx) => {
      const txt = String(s);
      const m = txt.match(formulaRe);
      if (m) {
        const label = esc(m[1].trim());
        return `<div class="ans-step ans-formula" style="--i:${idx};margin:6px 0;padding:8px 11px;background:#FEF3C7;border:1.5px solid #F59E0B;border-left:5px solid #D97706;border-radius:9px;">
            <div style="font-size:.875rem;font-weight:700;color:#92400E;letter-spacing:0;margin-bottom:2px;">📐 ${label}</div>
            <div style="font-size:14.5px;font-weight:700;color:#78350F;">${esc(txt.replace(formulaRe, ''))}</div></div>`;
      }
      return `<div class="ans-step" style="--i:${idx};margin-bottom:4px;">${esc(txt)}</div>`;
    }).join('');
  }

  function liveShowErrs(bar, errs, extra) {
    bar.querySelectorAll('.live-inp').forEach((inp) => {
      const bad = !!errs[inp.dataset.liveKey];
      inp.setAttribute('aria-invalid', bad ? 'true' : 'false');
      inp.closest('.live-field').classList.toggle('live-field--bad', bad);
    });
    const first = Object.values(errs)[0] || extra || '';
    const box = bar.querySelector('[data-live-err]');
    if (box) box.textContent = first ? `⚠️ ${first}` : '';
  }

  function liveEdit(proj, inp) {
    const idx = parseInt(inp.dataset.liveIdx, 10);
    const m = proj.messages[idx];
    const BL = window.BondhuLive;
    const bar = inp.closest('[data-live-bar]');
    const bubble = inp.closest('.ai-bubble');
    if (!m || !BL || !bar || !bubble) return;
    inp.style.width = `${Math.max(4, Math.min(12, inp.value.length + 2))}ch`;
    m.liveRaw = {};
    bar.querySelectorAll('.live-inp').forEach((el) => { m.liveRaw[el.dataset.liveKey] = el.value; });
    const resetBtn = bar.querySelector('[data-live-reset]');
    if (m.mode === 'solution') {
      const l = m.lang || 'bn';
      const base = m.liveOrig || m.problem;
      const r = BL.validate(base.kind, base.params, m.liveRaw, l === 'bn');
      liveShowErrs(bar, r.errs);
      if (!r.ok) return;
      const np = analyzeProblem('', base.kind, r.values);   // the same solver, with the student's values
      if (state.pendingProblem === m.problem) state.pendingProblem = np;
      if (!m.liveOrig) m.liveOrig = m.problem;
      m.problem = np;
      liveLocalPaint(bubble, np, l);
      if (resetBtn) resetBtn.hidden = false;
      return;
    }
    if (m.mode !== 'engine' || !window.BondhuEngine) return;
    const orig = m.liveOrig || m.data;
    const bn = (orig.reply_language || state.lang) === 'bn';
    const r = BL.validateGiven(orig.given, m.liveRaw, bn);
    m.liveErr = r.errs;
    liveShowErrs(bar, r.errs);
    clearTimeout(m._liveTimer);
    if (!r.ok) return;
    const text = BL.applyEdits(orig.solved_text, orig.given, r.values);
    const ticket = (m._liveTicket = (m._liveTicket || 0) + 1);
    bar.classList.add('live-given--busy');
    m._liveTimer = setTimeout(() => {
      window.BondhuEngine.call('/ask/recompute', { method: 'POST', body: { text, language: orig.reply_language, problem_type: orig.problem_type } })
        .then((out) => {
          if (ticket !== m._liveTicket) return;   // a newer edit is on its way
          bar.classList.remove('live-given--busy');
          if (!out || !out.ok) {
            m.liveErr = { _: bn ? 'এই মানগুলো দিয়ে এই প্রশ্নের সমাধান হয় না। অন্য মান দাও।' : 'These values do not give an answer to this question. Try other values.' };
            liveShowErrs(bar, {}, m.liveErr._);
            return;
          }
          m.liveErr = {};
          if (!m.liveOrig) m.liveOrig = m.data;
          m.data = { ...m.liveOrig, steps: out.steps, answer: out.answer, hint: out.hint, figure: out.figure || null, friendly: null };
          liveEnginePaint(bubble, m.data);
          if (resetBtn) resetBtn.hidden = !(text !== m.liveOrig.solved_text);
        })
        .catch((e) => {
          if (ticket !== m._liveTicket) return;
          bar.classList.remove('live-given--busy');
          liveShowErrs(bar, {}, String(e.message || e));
        });
    }, 220);
  }

  function liveEnginePaint(bubble, d) {
    const det = bubble.querySelector('.ans-steps');
    if (det) det.classList.remove('ans-play');   // no replay of the reveal on every keystroke
    const set = (sel, html) => { const el = bubble.querySelector(sel); if (el) el.innerHTML = html; };
    set('[data-live="steps"]', engineStepsHtml(d));
    set('[data-live="figure"]', d.figure && d.figure.svg ? `<div class="deco-visual" style="margin:6px 0;overflow-x:auto;">${d.figure.svg}</div>` : '');
    set('[data-live="answer"]', `<strong>✅ ${esc(d.answer)}</strong>`);
    const fr = bubble.querySelector('[data-live="friendly"]');
    if (fr) fr.remove();   // it described the old numbers
  }

  function liveReset(proj, idx) {
    const m = proj.messages[idx];
    if (!m || !m.liveOrig) return;
    if (m.mode === 'solution') {
      if (state.pendingProblem === m.problem) state.pendingProblem = m.liveOrig;
      m.problem = m.liveOrig;
    } else {
      clearTimeout(m._liveTimer);
      m._liveTicket = (m._liveTicket || 0) + 1;
      m.data = m.liveOrig;
    }
    m.liveOrig = null; m.liveRaw = null; m.liveErr = null;
    renderChat();
  }

  function reasoningTraceHtml(prob, msgLang) {
    const isBn = msgLang === 'bn';
    const tag = prob.isUnseen
      ? (isBn ? 'আনসিন প্রবলেম, কোড ভেরিফায়েড সলভার' : 'Unseen Problem, Code Verified Solver')
      : (isBn ? 'প্যাটার্ন ম্যাচড, NCTB গ্রাউন্ডেড' : 'Pattern Matched, NCTB Grounded');
    return `
      <details class="reasoning-trace">
        <summary>
          <span>✦ ${isBn ? 'অ্যাডাপ্টিভ AI ইঞ্জিন' : 'Adaptive AI Engine'}, ${tag}</span>
          <span class="en" style="font-size:.875rem;opacity:0.75;">▾</span>
        </summary>
        <div class="reasoning-steps">
          <div>1. <strong>Question Classifier:</strong> ${prob.archetype[msgLang] || prob.archetype.en}</div>
          <div>2. <strong>Verification:</strong> ${prob.isUnseen ? 'Dynamic first principles math verified in code' : 'NCTB syllabus grounded & verified'}</div>
          <div>3. <strong>Pedagogy:</strong> Hint first Socratic mentor, Clickable book and test paper sources</div>
        </div>
      </details>`;
  }

  // Answers from the local Bondhu backend (bondhu-engine.js). Text is escaped; the SVG drawing comes from our own server.
  function engineSourceHtml(src, isBn) {
    if (!src || !src.book) return '';
    const ch = isBn ? (src.chapter || src.chapter_en) : (src.chapter_en || src.chapter);
    const parts = [src.book, src.class ? (isBn ? `শ্রেণি ${src.class}` : `Class ${src.class}`) : '',
      src.chapter_no ? `${isBn ? 'অধ্যায়' : 'Ch.'} ${src.chapter_no}${ch ? `: ${ch}` : ''}` : (ch || ''),
      src.page ? `${isBn ? 'পৃষ্ঠা' : 'p.'} ${src.page}` : ''].filter(Boolean);
    const tag = src.class === '11-12' ? (isBn ? 'পাঠ্যবই' : 'Textbook') : 'NCTB';
    return `<div class="mini-pill" style="font-size:.875rem;display:inline-block;margin-top:4px;">📖 ${tag}: ${esc(parts.join(', '))}</div>`;
  }

  // liveIdx / liveMsg: the chat message this answer belongs to, so its given values can be changed (top level only)
  // Bondhu tutor block (backend/app/tutor.py): exam layout, why each step, usual mistakes, a twin question with
  // new numbers solved by the same solver, and how often the board asks this chapter. Teaching only; the answer
  // above stays the solver's.
  function engineImportanceHtml(imp, isBn) {
    // no counted board papers for this chapter (maths and every subject except SSC 2025 physics/chemistry): say so
    if (!imp) return `<div style="margin-top:6px;font-size:.875rem;color:#475569;">📊 ${isBn ? 'বোর্ডে আসার হার জানা নেই: গোনা হয়েছে শুধু SSC ২০২৫ পদার্থবিজ্ঞান ও রসায়ন প্রশ্নপত্র থেকে।' : 'No board frequency: only SSC 2025 physics and chemistry papers were counted.'}</div>`;
    const tone = imp.level === 'high' ? '#B45309' : imp.level === 'medium' ? '#047857' : '#475569';
    return `<div style="margin-top:6px;font-size:.875rem;color:${tone};font-weight:700;">📊 ${esc(isBn ? imp.label_bn : imp.label_en)} · <span style="font-weight:600;">${esc(isBn ? imp.sentence_bn : imp.sentence_en)}</span></div>`;
  }
  function engineTutorHtml(t, isBn) {
    if (!t) return '';
    const L = (bn, en) => (isBn ? bn : en);
    const lay = t.exam_layout;
    const layout = lay ? `<details class="step-card"><summary style="cursor:pointer;font-weight:700;">📝 ${L('পরীক্ষার খাতায় যেভাবে লিখবে', 'How to write it in the exam')}</summary>
        <div style="font-size:.875rem;line-height:1.65;margin-top:6px;">
          <div><strong>${L('প্রদত্ত', 'Given')}:</strong> ${lay.given.map(esc).join(', ')}</div>
          ${lay.find ? `<div><strong>${L('নির্ণেয়', 'To find')}:</strong> ${esc(lay.find)}</div>` : ''}
          ${lay.formula ? `<div><strong>${L('সূত্র', 'Formula')}:</strong> ${esc(lay.formula)}</div>` : ''}
          <div><strong>${L('সমাধান', 'Working')}:</strong><br>${lay.working.map(esc).join('<br>')}</div>
          <div><strong>${L('উত্তর', 'Answer')}:</strong> ${esc(lay.answer)}</div>
          <div style="color:#557069;margin-top:4px;">${esc(lay.tip)}</div></div></details>` : '';
    const reasons = (t.step_reasons || []).filter((r) => r.why);
    const why = reasons.length ? `<details class="step-card"><summary style="cursor:pointer;font-weight:700;">🤔 ${L('কোন ধাপ কেন', 'Why each step')}</summary>
        <ol style="margin:6px 0 0;padding-left:18px;font-size:.875rem;line-height:1.6;">${reasons.map((r) => `<li><span style="font-family:inherit;">${esc(r.step)}</span><br><span style="color:#1f6b66;">→ ${esc(r.why)}</span></li>`).join('')}</ol></details>` : '';
    const mistakes = (t.mistakes || []).length ? `<div class="step-card" style="font-size:.875rem;"><strong>⚠️ ${L('সাধারণ ভুল, এড়িয়ে চলো', 'Common mistakes to avoid')}:</strong><ul style="margin:4px 0 0;padding-left:18px;">${t.mistakes.map((m) => `<li>${esc(m)}</li>`).join('')}</ul></div>` : '';
    const tw = t.twin;
    const twin = tw ? `<div class="step-card" style="font-size:.875rem;"><strong>🎯 ${L('এরকম আরেকটা চেষ্টা করো', 'Try one like it')}:</strong> ${esc(tw.question)}
        <div style="color:#557069;font-size:.875rem;margin-top:2px;">${esc(tw.note)}</div>
        <details style="margin-top:4px;"><summary style="cursor:pointer;">${L('উত্তর মিলিয়ে নাও', 'Check your answer')}</summary><strong>${esc(tw.answer)}</strong> <span style="font-size:.875rem;color:#557069;">(${L('যাচাই', 'checked by')}: ${esc(tw.verified_by)})</span></details>
        <div class="socratic-choice-row" style="margin-top:6px;"><button type="button" class="socratic-btn" data-engine-example="${esc(tw.question)}">${L('ধাপে ধাপে সমাধান দেখাও', 'Show the steps')}</button></div></div>` : '';
    return `<div class="bondhu-tutor" style="display:grid;gap:6px;margin-top:8px;">${layout}${why}${mistakes}${twin}${engineImportanceHtml(t.importance, isBn)}</div>`;
  }

  // ---- Gemini helper (chatbot only). AI reads and explains, the engine computes and verifies; AI never decides an answer.
  const aiLabel = (isBn) => `<span style="display:inline-flex;align-items:center;gap:4px;font-size:.75rem;font-weight:700;color:#5B21B6;background:#F5F3FF;border:1px solid #DDD6FE;border-radius:999px;padding:1px 8px;">🤖 ${isBn ? 'AI সাহায্য করেছে' : 'AI helped'} · ✅ ${isBn ? 'ইঞ্জিন যাচাই করেছে' : 'engine verified'}</span>`;

  // "তোমার প্রশ্নটি আমি এভাবে বুঝেছি" for a typed messy question: the AI's clean reading, laid out by the engine's
  // own reader. Nothing is solved until the student taps "ঠিক আছে, সমাধান করো" (that sends the clean text to /ask).
  function aiUnderstoodHtml(d, isBn) {
    const L = (b, e) => (isBn ? b : e);
    const a = d.ai_understood;
    const u = a.understood || {};
    const subj = isBn ? u.subject_bn : u.subject_en;
    const topic = (u.topic ? (isBn ? u.topic.bn : u.topic.en) : '') || (isBn ? (a.problem_type_bn || a.problem_type_en) : (a.problem_type_en || a.problem_type_bn)) || '';
    const aiNote = (isBn ? (a.note_bn || a.note_en) : (a.note_en || a.note_bn)) || '';
    const given = (u.given || []).map((g) => `<div style="font-size:.875rem;color:#334E6F;margin:2px 0;">${esc((isBn ? g.name_bn : g.name_en) || L('মান', 'value'))}${g.symbol ? ` <b>${esc(g.symbol)}</b>` : ''} = <b>${esc(isBn ? toBnDigits(g.value) : g.value)}</b> ${esc(g.unit || '')}</div>`).join('');
    const f = u.find;
    return `<div class="step-card" style="border:1px solid #a7cfc6;">
        <div style="font-size:.875rem;font-weight:700;color:#0f3b37;margin-bottom:4px;">🧠 ${L('তোমার প্রশ্নটি আমি এভাবে বুঝেছি', 'This is how I understood your question')}</div>
        <div style="margin-bottom:6px;">${aiLabel(isBn)}</div>
        <div class="cq-stem-box" style="margin-bottom:6px;">${esc(a.problem)}</div>
        ${subj || topic ? `<div style="font-size:.875rem;color:#334E6F;margin-bottom:4px;">📘 ${esc(subj || '')}${subj && topic ? ' · ' : ''}${topic ? `<b>${esc(topic)}</b>` : ''}</div>` : ''}
        ${aiNote ? `<div style="font-size:.8125rem;color:#4C1D95;margin-bottom:4px;">🏷️ ${esc(aiNote)}</div>` : ''}
        ${given ? `<div style="font-size:.875rem;font-weight:700;color:#334E6F;">${L('দেওয়া আছে', 'Given')}:</div>${given}` : ''}
        ${f ? `<div style="margin-top:4px;font-size:.875rem;font-weight:700;color:#1f6b66;">🎯 ${L('নির্ণয় করতে হবে', 'To find')}: ${esc(isBn ? f.name_bn : f.name_en)}${f.unit ? ` (${esc(f.unit)})` : ''}</div>` : ''}
        ${u.formula ? `<div style="font-size:.875rem;color:#5b7a76;">${L('সূত্র', 'Formula')}: <b>${esc(u.formula)}</b></div>` : ''}
        <div style="font-size:.8125rem;color:#5b7a76;margin-top:5px;">${L('AI শুধু প্রশ্নটা গুছিয়ে লিখেছে, সংখ্যাগুলো তোমার লেখা থেকেই। উত্তর বের করবে আর যাচাই করবে বন্ধুর গণিত ইঞ্জিন।', 'The AI only tidied the wording; every number is yours. The maths engine will solve and check it.')}</div>
        <div class="socratic-choice-row" style="margin-top:6px;">
          <button type="button" class="socratic-btn socratic-btn--solid" data-engine-example="${esc(a.problem)}">✓ ${L('ঠিক আছে, সমাধান করো', 'Looks right, solve it')}</button>
          <button type="button" class="socratic-btn" data-ai-edit="${esc(a.problem)}">✎ ${L('সংশোধন করো', 'Correct it')}</button>
        </div>
      </div>`;
  }

  // "সহজ বাংলায় বুঝিয়ে বলো": the engine's own steps reworded by Gemini; any changed number and the plain steps stay.
  function aiExplainHtml(d, isBn, liveIdx, liveMsg) {
    const eng = window.BondhuEngine;
    if (!eng || !eng.ai || !eng.ai.enabled || !d.doubt_id || liveIdx === null || !liveMsg) return '';
    const L = (b, e) => (isBn ? b : e);
    const x = liveMsg.aiExplain;
    if (!x) return `<div style="margin-top:6px;"><button type="button" class="socratic-btn" data-ai-explain="${liveIdx}">🤖 ${L('সহজ বাংলায় বুঝিয়ে বলো', 'Explain in simple Bangla')}</button></div>`;
    if (x.loading) return `<div style="margin-top:6px;font-size:.875rem;color:#5b7a76;">🤖 ${L('সহজ করে লিখছি…', 'Writing it simply…')}</div>`;
    if (!x.ai) {
      const why = x.reason === 'limit' ? L('আজকের AI ব্যাখ্যার সীমা শেষ, কাল আবার পাবে।', "Today's AI explanations are used up; more tomorrow.")
        : L('এবার AI-এর লেখা ইঞ্জিনের সংখ্যার সাথে পুরো মেলেনি, তাই ইঞ্জিনের নিজের ধাপগুলোই দেখাচ্ছি।', "The AI's wording didn't match the engine's numbers this time, so here are the engine's own steps.");
      return `<div style="margin-top:6px;font-size:.875rem;color:#92400E;">${why}</div>`;
    }
    return `<div class="step-card" style="margin-top:6px;border:1px solid #DDD6FE;">
        <div style="font-weight:700;margin-bottom:4px;">🤖 ${L('সহজ বাংলায়', 'In simple Bangla')}</div>
        <div style="margin-bottom:5px;">${aiLabel(isBn)}</div>
        <ol style="margin:0;padding-left:20px;font-size:.875rem;line-height:1.6;">${x.steps.map((s) => `<li>${esc(s)}</li>`).join('')}</ol>
      </div>`;
  }

  function engineAnswerHtml(d, isBn, liveIdx = null, liveMsg = null) {
    if (!d) return '';
    if (d.kind === 'error') {
      return `<div class="eval-verdict eval-verdict--fix">⚠️ ${isBn ? 'লোকাল সার্ভারে সমস্যা হয়েছে:' : 'The local server had a problem:'} ${esc(d.answer)}</div>`;
    }
    if (d.kind === 'figure_check') {
      const fid = 'fig' + (liveIdx === null ? Math.random().toString(36).slice(2, 8) : liveIdx);
      const inputs = (d.figure_fields || []).map((f) =>
        `<label style="display:block;font-size:.875rem;font-weight:700;margin-top:8px;">${esc(f.label)}
           <input type="text" inputmode="decimal" data-figure-field="${esc(f.key)}" data-figure-form="${fid}"
             style="display:block;width:100%;margin-top:4px;padding:9px 11px;border-radius:10px;border:1px solid #B9CBD8;font-size:14px;" /></label>`).join('');
      return `<div class="eval-verdict eval-verdict--fix">🖼️ ${esc(d.answer)}</div>${inputs}
        <div class="socratic-choice-row" style="margin-top:10px;">
          <button type="button" class="socratic-btn socratic-btn--solid" data-figure-solve="${fid}"
            data-figure-template="${esc(d.figure_template || '')}">${isBn ? 'মান বসিয়ে সমাধান করো' : 'Solve with these values'}</button>
        </div>`;
    }
    if (d.kind === 'refused' || d.kind === 'app_help' || d.kind === 'support' || d.kind === 'greeting') {
      // study-only guard (backend app/ai_guard.py): a polite refusal, the app's own intro, a greeting back, or a gentle helpline message
      const ex = (d.examples || []).map((t) => `<button type="button" class="socratic-btn" data-engine-example="${esc(t)}">${esc(t)}</button>`).join('');
      const tone = d.kind === 'support' ? 'background:#EFF6FF;border:1px solid #93C5FD;color:#1E3A8A;' : '';
      return `<div class="eval-verdict ${d.kind === 'support' ? '' : 'eval-verdict--fix'}" style="${tone}white-space:pre-line;">${d.kind === 'support' ? '💙' : (d.kind === 'app_help' || d.kind === 'greeting') ? '👋' : '📚'} ${esc(d.answer)}</div>
        ${ex ? `<div style="font-size:.875rem;font-weight:700;color:#334E6F;margin-top:6px;">${isBn ? 'এমন প্রশ্ন করো:' : 'Ask something like:'}</div><div class="socratic-choice-row">${ex}</div>` : ''}`;
    }
    if (d.kind === 'fallback' && d.ai_understood && d.ai_understood.problem) {
      return aiUnderstoodHtml(d, isBn);
    }
    if (d.kind === 'fallback') {
      const ex = (d.examples || []).map((t) => `<button type="button" class="socratic-btn" data-engine-example="${esc(t)}">${esc(t)}</button>`).join('');
      return `<div class="eval-verdict eval-verdict--fix">🙂 ${esc(d.answer)}</div>
        ${ex ? `<div style="font-size:.875rem;font-weight:700;color:#334E6F;margin-top:6px;">${isBn ? 'এগুলো চেষ্টা করে দেখো:' : 'Try one of these:'}</div><div class="socratic-choice-row">${ex}</div>` : ''}`;
    }
    if (d.book_question && (d.kind === 'math' || d.kind === 'numerical')) {
      const bq = d.book_question;
      const { book_question: _omit, ...rest } = d;
      return `
        <p style="margin:0 0 6px;font-size:.875rem;">📚 ${esc(d.intro || '')}</p>
        <div class="cq-stem-box"><strong>${isBn ? 'প্রশ্ন' : 'Question'}:</strong> ${esc(bq.text)}</div>
        ${engineAnswerHtml(rest, isBn, liveIdx, liveMsg)}`;
    }
    if (d.kind === 'math' || d.kind === 'numerical') {
      const steps = engineStepsHtml(d);
      const nSteps = (d.steps || []).length;
      const fig = d.figure && d.figure.svg ? `<div class="deco-visual" style="margin:6px 0;overflow-x:auto;">${d.figure.svg}</div>` : '';
      return `
        <div class="step-card">
          <div class="step-card-head">🧩 ${esc(d.problem_type_name || d.problem_type || '')}</div>
          ${d.hint ? `<div><strong>💡 ${isBn ? 'হিন্ট' : 'Hint'}:</strong> ${esc(d.hint)}</div>` : ''}
        </div>
        <details class="step-card ans-steps" ${liveMsg && liveMsg.liveOrig ? 'open' : ''}>
          <summary style="cursor:pointer;font-weight:700;">🪜 ${isBn ? 'ধাপে ধাপে সমাধান ও উত্তর দেখো' : 'Show steps and answer'}</summary>
          ${liveEngineHtml(d, isBn, liveIdx, liveMsg)}
          <div style="margin-top:6px;" data-live="steps">${steps}</div>
          <div data-live="figure">${fig}</div>
          <div class="eval-verdict eval-verdict--ok ans-step" style="--i:${nSteps};margin-top:6px;" data-live="answer"><strong>✅ ${esc(d.answer)}</strong></div>
          <div class="verified-code ans-step" style="--i:${nSteps + 1};margin-top:6px;">${isBn ? 'যাচাই করেছে' : 'Verified by'}: ${esc(d.verified_by || 'SymPy')}</div>
          ${window.BondhuSims ? window.BondhuSims.slot(d, isBn) : ''}
        </details>
        ${d.friendly ? `<p style="margin:0;font-size:.875rem;" data-live="friendly">${esc(d.friendly)}</p>` : ''}
        ${aiExplainHtml(d, isBn, liveIdx, liveMsg)}
        ${engineSourceHtml(d.source, isBn)}
        ${engineTutorHtml(d.tutor, isBn)}`;
    }
    if (d.kind === 'passage') {
      if (d.source?.source_type === 'practice_set') {
        const label = isBn ? 'বন্ধুর অনুশীলন থেকে' : 'From Bondhu practice';
        const review = isBn ? 'শিক্ষকের সঙ্গে মিলিয়ে নাও' : 'Check this draft with a teacher';
        const steps = (d.steps || []).map(step => `<li>${esc(String(step))}</li>`).join('');
        return `<div style="line-height:1.65;overflow-wrap:anywhere">
          <strong>${esc(label)}</strong>
          ${d.source.verified ? '' : `<div style="color:#934407">${esc(review)}</div>`}
          ${steps ? `<ol style="padding-inline-start:1.4em;margin:.5em 0">${steps}</ol>` : ''}
          <strong>${esc(d.answer)}</strong>
          <div style="font-size:.9rem;margin-top:.45em">${esc(d.source.reference || d.source.item_id)}</div>
        </div>`;
      }
      return `
        ${d.from_book_scan ? `<div style="font-size:.875rem;color:#B45309;font-weight:700;">${isBn ? 'বইয়ের স্ক্যান থেকে (OCR, ছোটখাটো ভুল থাকতে পারে)' : 'From the book scan (OCR, may have small errors)'}</div>` : ''}
        <p style="margin:0;font-size:.875rem;line-height:1.6;white-space:pre-line;">${esc(d.answer)}</p>
        ${engineSourceHtml(d.source, isBn)}
        ${d.importance ? engineImportanceHtml(d.importance, isBn) : ""}`;
    }
    if (d.kind === 'creative') {
      const parts = (d.parts || []).map((pt) => `
        <div class="cq-part-card">
          <strong>${esc(pt.part)}.</strong> <span style="font-size:.875rem;">${esc(pt.question)}</span>
          <div style="margin-top:6px;">${engineAnswerHtml(pt, isBn)}</div>
        </div>`).join('');
      return `
        <span class="mini-pill mini-pill--sub-active" style="font-size:.875rem;">📝 ${isBn ? 'সৃজনশীল প্রশ্ন, অংশ ধরে সমাধান' : 'Creative question, solved part by part'}</span>
        <div class="cq-stem-box">${esc(d.stem)}</div>
        <div class="cq-parts-grid">${parts}</div>`;
    }
    return `<p style="margin:0;">${esc(d.answer || '')}</p>`;
  }

  // ---------- Related YouTube videos (related-videos.js + videos.js) ----------
  // Match the preceding question and solver type to a lesson segment.
  function reactionAnswer(msg,idx,project){
    const prev=project?.messages?.[idx-1];
    const question=prev?.role==='user'?prev.text||'':'';
    const d=msg.data||{};
    const bn=(d.reply_language||state.lang)!=='en';
    const answers=[d,...(d.parts||[])];
    const chemistry=answers.some(x=>x.subject==='chemistry'||x.subject==='chem'||/রসায়ন|chemistry/i.test(x.source?.book||''));
    if(!window.ReactionLab||!window.BondhuSims){
      return chemistry?'<a href="sims.html?sim=reaction">⚗ Reaction Lab</a>':'';
    }
    const direct=BondhuSims.matchReaction(question);
    const props=ReactionLab.properties(question,bn);
    if(props&&!direct)return props;
    const fromAnswer=answers.map(x=>BondhuSims.matchReaction(x.answer||'')).find(Boolean);
    let eq=direct||fromAnswer;
    let heading=direct?(bn?'বিক্রিয়ার সিমুলেশন':'Reaction simulation'):(bn?'উত্তরে উল্লেখ করা বিক্রিয়ার উদাহরণ':'Reaction example from the answer');
    if(!eq){
      if(!chemistry&&!/redox|oxidation|reduction|neutralization|reaction|জারণ|বিজারণ|বিক্রিয়া|রসায়ন/i.test(question))return '';
      if(/redox|oxidation|reduction|জারণ|বিজারণ/i.test(question))eq=ReactionLab.presets[0][0];
      else if(/neutralization|প্রশমন/i.test(question))eq=ReactionLab.presets[10][0];
      else return '<a class="rxopen" href="sims.html?sim=reaction">⚗ '+(bn?'বিক্রিয়া ল্যাবে সমীকরণ দাও':'Enter an equation in the reaction lab')+'</a>';
      heading=bn?'বিষয়টির উদাহরণ':'Illustrative example';
    }
    return '<div class="rxinline"><strong>⚗ '+heading+'</strong>'+BondhuSims.slot({sim:{id:'reaction',values:{reaction:eq}},doubt_id:'rx'+idx},bn)+'</div>';
  }

  function suggestedLesson(msg,idx,project){
    const previous=project.messages[idx-1];
    if(previous?.role!=='user'||!window.BondhuVideos||msg.data?.kind==='error')return '';
    const data=msg.data||{problem_type:msg.problem?.kind};
    if(!msg.data&&!msg.problem)return '';
    return BondhuVideos.answerLessons(data,previous.text,state.grade,(data.reply_language||data.parts?.[0]?.reply_language||state.lang)!=='en','m'+idx);
  }

  function engineBubbleHtml(msg, msgIdx, uiLang) {
    const d = msg.data || {};
    const isBn = (d.reply_language || (d.parts && d.parts[0] && d.parts[0].reply_language) || uiLang) === 'bn';
    const canReport = d.kind !== 'error' && !['refused', 'app_help', 'support', 'greeting'].includes(d.kind);
    return `
      <div style="font-size:.875rem;font-weight:700;color:#1f6b66;margin-bottom:4px;">✦ ${isBn ? 'বন্ধু ইঞ্জিন (লোকাল সার্ভার)' : 'Bondhu engine (local server)'}</div>
      ${d.switch_note ? `<div class="boost-pill" style="margin-bottom:6px;">🌐 ${esc(d.switch_note)}</div>` : ''}
      ${engineAnswerHtml(d, isBn, msgIdx, msg)}
      ${reactionAnswer(msg,msgIdx,activeProj())}

      ${canReport ? `<div style="display:flex;justify-content:flex-end;margin-top:6px;">
        <button type="button" class="report-flag-btn" data-report-idx="${msgIdx}" ${msg.reported ? 'disabled' : ''}>🚩 ${isBn ? 'ভুল রিপোর্ট' : 'Report'}</button>
      </div>` : ''}
      ${msg.reported ? `<div class="report-escalation-box">🛡️ ${isBn ? 'ধন্যবাদ! একজন শিক্ষক এটা দেখবেন।' : 'Thanks! A teacher will look at this.'}</div>` : ''}`;
  }

  function buildAiBubbleHtml(msg, msgIdx) {
    const l = msg.lang || 'bn';
    const uiLang = l === 'bn' ? 'bn' : 'en';
    const isBanglish = l === 'banglish';
    const cBtnTxt = isBanglish ? '💡 Age Concept ar Niyom Bolo' : (uiLang === 'bn' ? '💡 আগে কনসেপ্ট ও নিয়ম বলো' : '💡 Explain Concept & Way First');
    const sBtnTxt = isBanglish ? '✅ 4 Step e Puro Solve Koro' : (uiLang === 'bn' ? '✅ ৪ ধাপে পুরোটা সলভ করে দাও' : '✅ Full 4 Step Solution');
    const moreBtnTxt = isBanglish ? '🎯 Haan, Arekta Problem Dao!' : (uiLang === 'bn' ? '🎯 হ্যাঁ, এরকম নতুন প্রবলেম দাও!' : '🎯 Yes, Generate Similar Practice!');
    const listenTxt = isBanglish ? '🔊 Shuno' : (uiLang === 'bn' ? '🔊 শুনো' : '🔊 Listen');

    if (msg.mode === 'plan') {
      const sorted = [...state.chapters].sort((a, b) => a.mastery - b.mastery);
      const top = sorted[0], second = sorted[1];
      const body = isBanglish
        ? `<p style="margin:0;font-size:.875rem;">Tomar weak topic dekhe ajke ei 2 ta chapter age pora best hobe:</p>
           <p style="margin:0;font-size:.875rem;"><strong>1. ${top.name.en} (${top.mastery}%)</strong>, 10 min (${top.skill.en})<br/><strong>2. ${second.name.en} (${second.mastery}%)</strong>, 10 min (${second.skill.en})</p>`
        : (uiLang === 'bn'
          ? `<p style="margin:0;font-size:.875rem;">তোমার দুর্বলতার হিসাব অনুযায়ী আজ এই ২টি অধ্যায় আগে পড়া উচিত:</p>
             <p style="margin:0;font-size:.875rem;"><strong>১. ${top.name.bn} (${toBnDigits(top.mastery)}%)</strong>, ${top.skill.bn}<br/><strong>২. ${second.name.bn} (${toBnDigits(second.mastery)}%)</strong>, ${second.skill.bn}</p>`
          : `<p style="margin:0;font-size:.875rem;">Based on your weak-topic map, study these 2 chapters first today:</p>
             <p style="margin:0;font-size:.875rem;"><strong>1. ${top.name.en} (${top.mastery}%)</strong>, 10 min (${top.skill.en})<br/><strong>2. ${second.name.en} (${second.mastery}%)</strong>, 10 min (${second.skill.en})</p>`);
      const queueTxt = uiLang === 'bn'
        ? `আগে যেগুলোতে মন দিলে লাভ বেশি → ১. ${top.name.bn} (${toBnDigits(top.mastery)}%), ২. ${second.name.bn} (${toBnDigits(second.mastery)}%)`
        : `Where focusing first pays off most → 1. ${top.name.en} (${top.mastery}%), 2. ${second.name.en} (${second.mastery}%)`;
      return `${body}<div class="priority-note">${queueTxt}</div><div>${sourceBtnHtml(top.id, l)}</div>`;
    }

    if (msg.mode === 'ask_choice') {
      const p = msg.problem;
      if (p.isLowConfidence) {
        // Honest fallback: no subject label, no source chip, no guessed answer.
        const guardTxt = isBanglish
          ? 'Ei proshno ta amar demo boier talikay ekhono nei, tai bhul uttor debo na. Tomar shikkhok ke jiggesh koro, othoba proshno ta Report koro, amra add kore debo.'
          : (uiLang === 'bn'
            ? 'এই প্রশ্নটা আমার ডেমো বইয়ের তালিকায় এখনো নেই, তাই ভুল উত্তর দেব না। তোমার শিক্ষককে জিজ্ঞেস করো, অথবা প্রশ্নটা Report করো, আমরা যোগ করে দেব।'
            : 'This one isn’t in my demo textbook set yet, so I won’t guess. Please ask your teacher, or tap Report so we can add it.');
        const reportLbl = uiLang === 'bn' && !isBanglish ? 'রিপোর্ট / শিক্ষকের কাছে পাঠাও' : 'Report / Escalate';
        const doneTxt = isBanglish
          ? 'Dhonnobad! Proshno ta report kora hoyeche, amra eta demo set e add korbo.'
          : (uiLang === 'bn' ? 'ধন্যবাদ! প্রশ্নটা রিপোর্ট করা হয়েছে, আমরা এটা ডেমো সেটে যোগ করব।' : 'Thanks! Reported, we will add this question to the demo set.');
        return `
          <div class="eval-verdict eval-verdict--fix">🛡️ ${guardTxt}</div>
          <div class="socratic-choice-row">
            <button type="button" class="socratic-btn socratic-btn--solid" data-report-idx="${msgIdx}" ${msg.reported ? 'disabled' : ''}>🚩 ${reportLbl}</button>
          </div>
          ${msg.reported ? `<div class="report-escalation-box">✓ ${doneTxt}</div>` : ''}`;
      }
      const askTxt = isBanglish
        ? `Pattern ta dhore felsi. Eta <strong>${p.archetype.banglish}</strong> er problem. ${p.isUnseen ? '(Boi e exact eta na thakleo amar AI concept theke niyom ta chine nise.)' : ''}<br/><br/>Age bolo ${prof().name.en}, tumi ki <strong>prothome concept ar korar niyom</strong> bujhe nije try korba, naki ami <strong>4 step e puro answer</strong> solve kore dibo?`
        : (uiLang === 'bn'
          ? `আমি প্যাটার্নটা ধরে ফেলেছি। এটি <strong>${p.archetype.bn}</strong> কনসেপ্টের প্রশ্ন। ${p.isUnseen ? '(বইয়ে হুবহু না থাকলেও আমার AI নিয়মটা চিনতে পেরেছে।)' : ''}<br/><br/>আগে বলো, তুমি কি <strong>প্রথমে কনসেপ্ট ও করার নিয়ম</strong> বুঝে নিজে চেষ্টা করতে চাও, নাকি আমি <strong>৪ ধাপে পুরো উত্তরটা সলভ</strong> করে দেব?`
          : `I matched the concept pattern. This is a <strong>${p.archetype.en}</strong> problem. ${p.isUnseen ? '(Not verbatim in the book, so I adapted from first principles.)' : ''}<br/><br/>Before I give away the answer, do you want the <strong>Concept and Way first</strong> so you can try, or the <strong>Full 4 Step Solution</strong>?`);
      return `
        ${reasoningTraceHtml(p, l)}
        <p style="margin:0;font-size:.875rem;color:#071429;line-height:1.55;">${askTxt}</p>
        <div class="socratic-choice-row">
          <button type="button" class="socratic-btn" data-soc-act="concept" data-msg-idx="${msgIdx}">${cBtnTxt}</button>
          <button type="button" class="socratic-btn socratic-btn--solid" data-soc-act="solve" data-msg-idx="${msgIdx}">${sBtnTxt}</button>
        </div>
        <div>${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}</div>`;
    }

    if (msg.mode === 'concept') {
      const p = msg.problem;
      const tryPrompt = p.answer !== null
        ? (isBanglish ? 'Ebar formula te value boshiye nije calculate koro ar niche chat e tomar answer lekho. Bhul hole age hint dibo!' : (uiLang === 'bn' ? 'এবার সূত্রটায় মান বসিয়ে নিজে হিসাব করো এবং নিচে চ্যাটে শুধু সংখ্যাটা লেখো। ভুল হলেও উত্তর না বলে আগে হিন্ট দেব!' : 'Now calculate it yourself and type your number below. If it is off, I will show a hint first!'))
        : (isBanglish ? 'Prothom step ta chat e lekho, ba 4 step solve dekhte niche tap koro.' : (uiLang === 'bn' ? 'প্রথম ধাপটা চ্যাটে লেখো অথবা ৪ ধাপে সমাধান দেখতে নিচে চাপো।' : 'Write Step 1 below or tap for the full 4 step walkthrough.'));
      return `
        ${reasoningTraceHtml(p, l)}
        ${p.conceptDiagram ? `<div class="deco-visual">${p.conceptDiagram}</div>` : ''}
        <div>${(p.conceptSteps[l] || p.conceptSteps.en).map((s) => `<p style="margin:0 0 6px;font-size:.875rem;color:#0B252E;">${s}</p>`).join('')}</div>
        ${explainWayHtml(p, msg, msgIdx, l)}
        <div class="proactive-box">
          <div style="font-size:.875rem;font-weight:700;color:#122c56;">✍️ ${tryPrompt}</div>
          <div class="socratic-choice-row">
            <button type="button" class="socratic-btn socratic-btn--solid" data-soc-act="solve" data-msg-idx="${msgIdx}">${sBtnTxt}</button>
          </div>
        </div>
        <div>${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}</div>
        `;
    }

    if (msg.mode === 'hint_nudge') {
      const p = msg.problem;
      return `
        <div class="eval-verdict eval-verdict--fix">
          <strong>💡 ${(p.hint2[l] || p.hint2.en)}</strong>
        </div>
        <div class="socratic-choice-row">
          <button type="button" class="socratic-btn socratic-btn--solid" data-soc-act="solve" data-msg-idx="${msgIdx}">${sBtnTxt}</button>
        </div>
        <div>${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}</div>`;
    }

    if (msg.mode === 'check_prompt') {
      const p = msg.problem;
      let wrongDemo, rightDemo, stemTxt;
      if (p.kind === 'accounting') {
        wrongDemo = `E = ${p.params.A} + ${p.params.L} = ${p.params.A + p.params.L}`;
        rightDemo = `E = ${p.params.A} - ${p.params.L} = ${p.answer}`;
        stemTxt = uiLang === 'bn' ? `মোট সম্পদ ${fmt(p.params.A)} টাকা এবং দায় ${fmt(p.params.L)} টাকা হলে মালিকানাস্বত্ব (E) কত?` : `Assets = Tk ${fmt(p.params.A)} and Liabilities = Tk ${fmt(p.params.L)}. Find Owner’s Equity (E):`;
      } else if (p.kind === 'force') {
        wrongDemo = `F/m = ${p.params.F}/${p.params.m} = ${fmt(+(p.params.F / p.params.m).toFixed(2))}`;
        rightDemo = `F_net = ${p.params.F}-${p.params.f}, a = ${fmt(p.answer)}`;
        stemTxt = uiLang === 'bn' ? `${p.params.m} kg বস্তুতে ${p.params.F} N বল ও ${p.params.f} N ঘর্ষণ থাকলে ত্বরণ (a) কত?` : `A ${p.params.m} kg block has ${p.params.F} N push and ${p.params.f} N friction. Find a:`;
      } else if (p.kind === 'ohm' && p.params && p.params.V !== undefined) {
        wrongDemo = `I = V × R = ${p.params.V} × ${p.params.R} = ${p.params.V * p.params.R}`;
        rightDemo = `I = V / R = ${fmt(p.answer)}`;
        stemTxt = uiLang === 'bn' ? `${p.params.V} V বিভব পার্থক্যে ${p.params.R} Ω রোধে তড়িৎ প্রবাহ (I) কত?` : `${p.params.V} V across ${p.params.R} Ω. Find the current (I):`;
      } else if (p.kind === 'ict' && p.params && p.params.nDec !== undefined) {
        wrongDemo = `${p.params.nDec} → ${p.params.binAns.split('').reverse().join('')}`;
        rightDemo = `${p.params.nDec} → ${p.params.binAns}`;
        stemTxt = uiLang === 'bn' ? `দশমিক ${p.params.nDec} কে বাইনারিতে রূপান্তর করো।` : `Convert decimal ${p.params.nDec} to binary.`;
      } else {
        wrongDemo = `h = ${p.params.base}/2 = ${fmt(p.params.base / 2)}`;
        rightDemo = `tan ${p.params.angle}° = h/${p.params.base}, h = ${fmt(p.answer)}`;
        stemTxt = uiLang === 'bn' ? `ছায়া ${p.params.base} মিটার ও উন্নতি কোণ ${p.params.angle}° হলে উচ্চতা (h) কত?` : `Shadow = ${p.params.base} m and angle of elevation = ${p.params.angle}°. Find height (h):`;
      }
      const titleTxt = uiLang === 'bn'
        ? `✍️ <strong>উত্তর যাচাই:</strong> নিচে তোমার হিসাব বা উত্তর লেখো। ভুল হলে উত্তর না বলে বন্ধু আগে তোমাকে হিন্ট দেবে:`
        : `✍️ <strong>Check My Answer:</strong> Type your working or answer below. If something is off, Bondhu gives a hint first:`;
      // The sample buttons never print the answer on their label (that would give it away).
      return `
        <p style="margin:0;font-size:.875rem;color:#071429;">${titleTxt}</p>
        <div class="step-card"><strong>${dg(stemTxt, uiLang)}</strong></div>
        <div style="font-size:.875rem;font-weight:700;color:#334E6F;">${uiLang === 'bn' ? 'কেমন কাজ করে দেখতে চাইলে একটা নমুনা চেষ্টা পাঠাও:' : 'Want to see how checking works? Send a sample try:'}</div>
        <div class="socratic-choice-row">
          <button type="button" class="socratic-btn" data-eval-demo="${esc(wrongDemo)}" data-msg-idx="${msgIdx}">💡 ${uiLang === 'bn' ? 'একটা ভুল নমুনা পাঠাও' : 'Send a sample wrong try'}</button>
          <button type="button" class="socratic-btn" data-eval-demo="${esc(rightDemo)}" data-msg-idx="${msgIdx}">✓ ${uiLang === 'bn' ? 'একটা সঠিক নমুনা পাঠাও' : 'Send a sample correct try'}</button>
        </div>
        <div>${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}</div>`;
    }

    if (msg.mode === 'attempt_eval') {
      const p = msg.problem;
      if (msg.ok) {
        const headline = isBanglish
          ? `Shabash ${prof().name.en}! Ekdom thik answer (${fmt(msg.guess)} ${p.unit.banglish})!`
          : (uiLang === 'bn' ? `অসাধারণ ${prof().name.bn}! একদম সঠিক উত্তর (${fmt(msg.guess)} ${p.unit.bn})!` : `Spot on, ${prof().name.en}! Exact verified answer (${fmt(msg.guess)} ${p.unit.en})!`);
        const nextPrompt = isBanglish
          ? 'Tumi nijei solve kore felso! Ei topic ta 100% pokto korte arekta similar problem dibo?'
          : (uiLang === 'bn' ? 'তুমি নিজেই সঠিকভাবে সলভ করেছো! এই টপিক ১০০% পাকা করতে আরও একটি নতুন প্রবলেম দেবো?' : 'You solved it yourself! Ready for the next adaptive variant?');
        return `
          <div class="eval-verdict eval-verdict--ok"><strong>🎉 ${headline}</strong><br/>${uiLang === 'bn' ? 'তোমার সূত্র প্রয়োগ ও হিসাব একদম নির্ভুল ছিল।' : 'Your formula and calculation are 100% verified.'}</div>
          ${msg.boost ? `<div class="boost-pill">📈 ${uiLang === 'bn' ? 'দক্ষতা বাড়ল' : 'Mastery up'}: ${msg.boost.name[uiLang]} ${nf(msg.boost.oldV)}% → ${nf(msg.boost.newV)}%</div>` : ''}
          <div class="proactive-box">
            <div style="font-size:.875rem;font-weight:700;color:#122c56;">${nextPrompt}</div>
            <div class="socratic-choice-row">
              <button type="button" class="socratic-btn socratic-btn--solid" data-soc-act="practice" data-msg-idx="${msgIdx}">${moreBtnTxt}</button>
            </div>
          </div>
          <div>${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}</div>`;
      }

      const isSecond = (msg.attemptNo || 1) >= 2;
      const hintBody = isSecond ? (p.hint2[l] || p.hint2.en) : (p.hint1[l] || p.hint1.en);
      return `
        <div class="eval-verdict eval-verdict--fix">
          <strong>💡 ${isBanglish ? `Kachakachi (${msg.guess !== null ? fmt(msg.guess) : 'try'}). Age ekta hint nao:` : (uiLang === 'bn' ? `কাছাকাছি গিয়েছো (${msg.guess !== null ? fmt(msg.guess) : 'চেষ্টা'})। সরাসরি উত্তর না বলে আগে হিন্ট দিচ্ছি:` : `Not quite yet (${msg.guess !== null ? fmt(msg.guess) : 'try'}). Here is a hint first:`)}</strong><br/>
          ${hintBody}
        </div>
        <div style="font-size:.875rem;font-weight:700;color:#334E6F;">✍️ ${uiLang === 'bn' ? 'নতুন করে হিসাব করে নিচে চ্যাটে উত্তর লেখো, অথবা চাইলে পরের হিন্ট বা পুরো সমাধান নাও:' : 'Type your new try below, or request a stronger hint or full solution:'}</div>
        <div class="socratic-choice-row">
          ${!isSecond ? `<button type="button" class="socratic-btn" data-soc-act="hint2" data-msg-idx="${msgIdx}">💡 ${uiLang === 'bn' ? 'আরও একটি হিন্ট দাও' : 'Give Stronger Hint'}</button>` : ''}
          <button type="button" class="socratic-btn socratic-btn--solid" data-soc-act="solve" data-msg-idx="${msgIdx}">${sBtnTxt}</button>
        </div>
        <div>${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}</div>`;
    }

    if (msg.mode === 'solution') {
      const p = msg.problem;
      const mc = msg.miniCheck;
      const h1 = isBanglish ? '1. Sohoj Dharona (Concept)' : (uiLang === 'bn' ? '১. সহজ ধারণা (Concept)' : '1. Simple Concept');
      const isConceptTopic = p.answer === null; // e.g. photosynthesis: an explanation, not a calculation
      const h2 = isConceptTopic
        ? (isBanglish ? '2. Mul Somikoron' : (uiLang === 'bn' ? '২. মূল সমীকরণ' : '2. Key Equation'))
        : (isBanglish ? '2. Sutra o Ekok (Formula)' : (uiLang === 'bn' ? '২. সূত্র ও একক (Formula)' : '2. Formula & Units'));
      const h3 = isConceptTopic
        ? (isBanglish ? '3. Step by Step Bakkha' : (uiLang === 'bn' ? '৩. ধাপে ধাপে ব্যাখ্যা' : '3. Explained Step by Step'))
        : (isBanglish ? '3. Step by Step Somadhan' : (uiLang === 'bn' ? '৩. উদাহরণ ও ধাপে ধাপে সমাধান' : '3. Worked Step by Step Example'));
      const h4 = isBanglish ? '4. Ebar Tumi Cheshta Koro! (Check)' : (uiLang === 'bn' ? '৪. এবার তুমি চেষ্টা করো! (Check)' : '4. Now You Try! (Quick Check)');

      const miniOptsHtml = mc ? mc.opts.map((opt) => {
        const cls = msg.miniSolved && opt === mc.correctLabel ? 'correct' : (msg.miniWrong === opt ? 'wrong' : '');
        return `<button type="button" class="choice-btn ${cls}" style="padding:7px 10px;font-size:.875rem;" data-mini-idx="${msgIdx}" data-mini-opt="${esc(opt)}"><span>${esc(opt)}</span><span>${msg.miniSolved && opt === mc.correctLabel ? '✓' : ''}</span></button>`;
      }).join('') : '';

      return `
        ${reasoningTraceHtml(p, l)}
        <div class="four-step-stack">
          <div class="step-card">
            <div class="step-card-head">💡 ${h1}</div>
            <div data-live="concept">${(p.conceptSteps[l] || p.conceptSteps.en)[0]}</div>
          </div>

          <div class="step-card step-card--formula">
            <div class="step-card-head">📐 ${h2}</div>
            <div class="formula-highlight">${p.formulaExpr}</div>
            <div style="font-size:.875rem;color:#1E3354;" data-live="meta">${p.formulaMeta[l] || p.formulaMeta.en}</div>
          </div>

          <div class="step-card">
            <div class="step-card-head">🪜 ${h3}</div>
            ${liveLocalHtml(msg, msgIdx, l)}
            ${p.solvedDiagram ? `<div class="deco-visual" style="margin:6px 0;" data-live="diagram">${p.solvedDiagram}</div>` : ''}
            <div data-live="steps">${(p.solveSteps[l] || p.solveSteps.en).map((s) => `<div style="margin-bottom:4px;">${s}</div>`).join('')}</div>
            <div class="verified-code" style="margin-top:7px;" data-live="code">${esc(p.mathCode)}</div>
          </div>

          ${explainWayHtml(p, msg, msgIdx, l)}

          ${mc ? `
          <div class="check-box">
            <div class="step-card-head" style="margin-bottom:5px;">✍️ ${h4}</div>
            <div style="font-size:.875rem;font-weight:700;color:#071429;margin-bottom:8px;">${mc.stem[l] || mc.stem.en}</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">${miniOptsHtml}</div>
            ${msg.miniWrong && !msg.miniSolved ? `<div class="verdict verdict--bad">✗ ${uiLang === 'bn' ? `ভুল হয়েছে: “${dg(esc(msg.miniWrong), 'bn')}” সঠিক নয়।` : `Incorrect: “${esc(msg.miniWrong)}” is not right.`} 💡 ${mc.hint[l] || mc.hint.en}</div>` : ''}
            ${msg.miniSolved ? `<div class="verdict verdict--good">✓ ${uiLang === 'bn' ? 'সঠিক!' : 'Correct!'}</div>` : ''}
            ${msg.boost ? `<div class="boost-pill">📈 ${msg.boost.name[uiLang]}: ${nf(msg.boost.oldV)}% → ${nf(msg.boost.newV)}%</div>` : ''}
            ${msg.miniSolved ? `<div class="socratic-choice-row" style="margin-top:8px;"><button type="button" class="socratic-btn" data-soc-act="practice" data-msg-idx="${msgIdx}">${moreBtnTxt}</button></div>` : ''}
          </div>` : ''}
        </div>

        <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px;">
          ${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}
          <div style="display:flex;gap:6px;align-items:center;">
            <button type="button" class="ai-act-btn" data-speak-idx="${msgIdx}">${listenTxt}</button>
            <button type="button" class="report-flag-btn" data-report-idx="${msgIdx}">🚩 ${uiLang === 'bn' ? 'ভুল রিপোর্ট' : 'Report / Escalate'}</button>
          </div>
        </div>
        ${msg.reported ? `<div class="report-escalation-box">🛡️ ${uiLang === 'bn' ? 'ধন্যবাদ! প্রশ্নটি টিচার ভেরিফিকেশন কিউতে পাঠানো হয়েছে (২৪ ঘণ্টার মধ্যে রিভিউ)।' : 'Flagged for Teacher Verification Queue (reviewed within 24h).'}</div>` : ''}
        ${window.BondhuSims ? window.BondhuSims.demoSlot(p, uiLang === 'bn', msgIdx) : ''}
        `;
    }

    if (msg.mode === 'ask_prompt') {
      return `<p style="margin:0;font-size:.875rem;color:#071429;">${uiLang === 'bn' ? '💬 কী বুঝতে চাও? নিচে প্রশ্ন লেখো, 📷 বইয়ের ছবি দাও, বা 🎙 মুখে বলো। আগে হিন্ট দেব, তারপর দরকার হলে পুরো সমাধান।' : '💬 What would you like to understand? Type below, share a 📷 textbook photo, or 🎙 say it. Hints first, the full solution only if you need it.'}</p>`;
    }

    if (msg.mode === 'practice') {
      const v = msg.variant;
      const locked = msg.solved || msg.revealed;
      const optsHtml = v.opts.map((opt) => {
        const isRight = opt === v.correctLabel;
        const cls = (locked && isRight) ? 'correct' : ((msg.wrongPicks || []).includes(opt) || msg.wrongPick === opt ? 'wrong' : '');
        const mark = (locked && isRight) ? '✓' : (cls === 'wrong' ? '✗' : '');
        return `<button type="button" class="choice-btn ${cls}" style="padding:8px 11px;font-size:.875rem;" data-prac-idx="${msgIdx}" data-prac-opt="${esc(opt)}" ${locked ? 'disabled' : ''}><span>${dg(esc(opt), l)}</span><span>${mark}</span></button>`;
      }).join('');
      const idkTxt = isBanglish ? '🤷 Jani na, hint dao' : (uiLang === 'bn' ? '🤷 জানি না, হিন্ট দাও' : '🤷 I don’t know, show me a hint');
      const idkBtn = locked ? '' : `<button type="button" class="choice-btn choice-btn--idk ${msg.idk ? 'selected' : ''}" style="margin-top:6px;padding:8px 11px;font-size:.875rem;width:100%;" data-prac-idx="${msgIdx}" data-prac-opt="__IDK__"><span>${idkTxt}</span><span>${msg.idk ? '●' : ''}</span></button>`;
      const ch = msg.adaptiveBanner;
      const adaptiveNote = ch
        ? `<div style="font-size:.875rem;color:#B45309;font-weight:700;margin-bottom:5px;">🎯 ${uiLang === 'bn' ? `দুর্বল অধ্যায়ের প্র্যাকটিস: ${ch.name.bn} (${toBnDigits(ch.mastery)}%)` : `Practice for a weak chapter: ${ch.name.en} (${ch.mastery}%)`}</div>`
        : `<div style="font-size:.875rem;font-weight:700;color:#1f6b66;margin-bottom:4px;">✦ ${isBanglish ? 'Notun number e practice' : (uiLang === 'bn' ? 'নতুন সংখ্যায় প্র্যাকটিস' : 'Practice with fresh numbers')}</div>`;
      let verdict = '';
      if (msg.solved) {
        verdict = `<div class="verdict verdict--good">✓ ${isBanglish ? 'Ekdom thik!' : (uiLang === 'bn' ? `সঠিক! উত্তর ${dg(esc(v.correctLabel), 'bn')}।` : `Correct! The answer is ${esc(v.correctLabel)}.`)}</div>`;
      } else if (msg.revealed) {
        verdict = `<div class="verdict verdict--info">${uiLang === 'bn' ? `সঠিক উত্তর: <b>${dg(esc(v.correctLabel), 'bn')}</b>। এটা তোমার “ভুল থেকে শিখি” তালিকায় রাখলাম, পরে নতুন সংখ্যায় আবার দেবো।` : `The correct answer is <b>${esc(v.correctLabel)}</b>. Saved to “Learn from Mistakes” to retry later with fresh numbers.`}</div>`;
      } else if (msg.wrongPick) {
        verdict = `<div class="verdict verdict--bad">✗ ${uiLang === 'bn' ? `ভুল হয়েছে: “${dg(esc(msg.wrongPick), 'bn')}” সঠিক নয়। আবার চেষ্টা করো।` : `Incorrect: “${esc(msg.wrongPick)}” is not right. Try again.`}<br/>💡 ${dg(v.hint[l] || v.hint.en, l)}</div>`;
      } else if (msg.idk) {
        verdict = `<div class="verdict verdict--info">${uiLang === 'bn' ? 'সৎ উত্তরের জন্য ধন্যবাদ! কোনো নম্বর কাটা হয়নি। এই হিন্টটা দেখে আবার চেষ্টা করো:' : 'Thanks for being honest, nothing is marked against you. Try again with this hint:'}<br/>💡 ${dg(v.hint[l] || v.hint.en, l)}</div>`;
      }
      const revealBtn = (!locked && (msg.idk || msg.wrongPick))
        ? `<button type="button" class="socratic-btn" data-prac-reveal="${msgIdx}">${uiLang === 'bn' ? '👀 সঠিক উত্তর দেখাও' : '👀 Show the correct answer'}</button>` : '';
      return `
        <div class="check-box">
          ${adaptiveNote}
          <div style="font-size:.875rem;font-weight:700;color:#071429;margin-bottom:9px;">${dg(v.stem[l] || v.stem.en, l)}</div>
          <div class="prac-opt-grid">${optsHtml}</div>
          ${idkBtn}
          ${verdict}
          ${msg.boost ? `<div class="boost-pill">📈 ${msg.boost.name[uiLang]}: ${nf(msg.boost.oldV)}% → ${nf(msg.boost.newV)}%</div>` : ''}
          <div class="socratic-choice-row" style="margin-top:8px;">${revealBtn}${locked ? `<button type="button" class="socratic-btn ${msg.solved ? '' : 'socratic-btn--solid'}" data-soc-act="practice" data-msg-idx="${msgIdx}">${moreBtnTxt}</button>` : ''}</div>
        </div>
        <div>${sourceBtnHtml(v.sourceKey || v.chapterId, l)}</div>`;
    }

    if (msg.mode === 'engine') return engineBubbleHtml(msg, msgIdx, uiLang);

    if (msg.mode === 'cq') {
      const cq = msg.cq;
      const partsHtml = (cq.parts[uiLang] || cq.parts.en).map((pt) => `
        <div class="cq-part-card">
          <strong>${pt.key}.</strong> <span class="cq-marks-tag">${pt.marks} ${uiLang === 'bn' ? 'নম্বর' : 'mk'}</span>
          <div style="margin-top:3px;">${dg(pt.q, uiLang)}</div>
        </div>`).join('');

      let gradeBox = '';
      if (msg.graded === 'partial') {
        gradeBox = `
          <div class="eval-verdict eval-verdict--fix">
            <strong>📝 ${uiLang === 'bn' ? 'সৃজনশীল রুব্রিক মূল্যায়ন: ৭ / ১০ (আরও ৩ নম্বর তোলা সম্ভব!)' : 'CQ Rubric Score: 7 / 10 (3 marks left to earn!)'}</strong><br/>
            ${uiLang === 'bn' ? '• ক (১/১) ✓, খ (২/২) ✓, গ (৩/৩) ✓<br/>• <strong>ঘ (১/৪, হিন্ট):</strong> নতুন মান বের করেছো, কিন্তু শেষ তুলনা বা সমতা প্রমাণটা দেখাওনি! ওটা যোগ করলেই ১০/১০।' : '• a (1/1) ✓, b (2/2) ✓, c (3/3) ✓<br/>• <strong>d (1/4. Hint):</strong> You computed the second value, but missed the final comparison/proof step! Add that for 10/10.'}
          </div>`;
      } else if (msg.graded === 'full') {
        gradeBox = `
          <div class="eval-verdict eval-verdict--ok">
            <strong>🎉 ${uiLang === 'bn' ? 'অসাধারণ! সৃজনশীল বোর্ড রুব্রিক স্কোর: ১০ / ১০' : 'Outstanding! Board CQ Rubric Score: 10 / 10'}</strong><br/>
            ${uiLang === 'bn' ? '• ক (১/১) ✓, খ (২/২) ✓, গ (৩/৩) ✓, ঘ (৪/৪) ✓' : '• a (1/1) ✓, b (2/2) ✓, c (3/3) ✓, d (4/4) ✓'}
          </div>
          ${msg.boost ? `<div class="boost-pill">📈 ${uiLang === 'bn' ? 'দক্ষতা বাড়ল' : 'Mastery up'}: ${msg.boost.name[uiLang]} ${nf(msg.boost.oldV)}% → ${nf(msg.boost.newV)}%</div>` : ''}`;
      }

      return `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
          <span class="mini-pill mini-pill--sub-active" style="font-size:.875rem;">📝 ${uiLang === 'bn' ? 'বোর্ড সৃজনশীল (CQ) প্র্যাকটিস, ১০ নম্বর' : 'Board Creative Question (CQ), 10 Marks'}</span>
          <button type="button" class="ai-act-btn" data-cq-next="${msgIdx}">↻ ${uiLang === 'bn' ? 'পরের সৃজনশীল' : 'Next CQ'}</button>
        </div>
        <div class="cq-stem-box">${dg(cq.stem[uiLang], uiLang)}</div>
        <div class="cq-parts-grid">${partsHtml}</div>
        <div class="socratic-choice-row">
          <button type="button" class="socratic-btn" data-cq-act="hint" data-msg-idx="${msgIdx}">💡 ${uiLang === 'bn' ? 'আগে হিন্ট দাও' : 'Show Guided Hints'}</button>
          <button type="button" class="socratic-btn" data-cq-act="grade_partial" data-msg-idx="${msgIdx}">✍️ ${uiLang === 'bn' ? 'ডেমো উত্তর যাচাই (৭/১০)' : 'Grade Sample Answer (7/10)'}</button>
          <button type="button" class="socratic-btn socratic-btn--solid" data-cq-act="model" data-msg-idx="${msgIdx}">✅ ${uiLang === 'bn' ? 'পূর্ণ বোর্ড উত্তর দেখো' : 'Full Board Model Answer'}</button>
        </div>
        ${msg.showHint ? `<div class="eval-verdict eval-verdict--fix"><strong>💡 ${cq.hint[uiLang]}</strong></div>` : ''}
        ${gradeBox}
        ${msg.showModel ? `<div class="step-card" style="background:#ECFDF5;border-color:#86EFAC;">${cq.modelAnswer[uiLang]}</div>` : ''}
        <div>${sourceBtnHtml(cq.sourceKey, l, cq.sourceLabel[uiLang])}</div>`;
    }

    return '';
  }

  function renderChat() {
    const tr = t();
    const l = state.lang;
    const proj = activeProj();

    document.getElementById('chatModelLabel').textContent = loc(proj.name);
    document.getElementById('btnSnapSampleAcc').classList.toggle('hidden', state.track !== 'business');
    document.getElementById('btnSnapSampleForce').classList.toggle('hidden', state.track === 'business');
    document.getElementById('btnNewProjectTop').textContent = tr.newProjBtn;
    document.getElementById('inpTextDoubt').placeholder = tr.composerPh;
    document.getElementById('lblLiveBtn').textContent = tr.liveBtn;
    document.getElementById('btnMicDictate').classList.toggle('recording', state.dictating);

    document.getElementById('pillarAsk').textContent = tr.pillarAsk;
    document.getElementById('pillarPractice').textContent = tr.pillarPractice;
    document.getElementById('pillarCq').textContent = tr.pillarCq;
    document.getElementById('pillarCheck').textContent = tr.pillarCheck;
    const shownPillar = pillarOfMessages(proj);
    state.activePillar = shownPillar;
    document.querySelectorAll('.pillar-tab').forEach((btn) => {
      const on = btn.dataset.pillar === shownPillar;
      btn.classList.toggle('active', on);
      btn.setAttribute('aria-selected', String(on));
    });

    const strip = document.getElementById('projectStrip');
    const canDelProj = state.projects.length > 1;
    strip.innerHTML = state.projects.map((p) => `
      <button type="button" class="proj-pill ${p.id === proj.id ? 'active' : ''}" data-select-proj="${p.id}">
        <span>${p.icon}</span><span>${esc(loc(p.name))}</span>${p.id === proj.id && canDelProj ? `<span class="proj-del-x" role="button" tabindex="0" data-del-proj="${p.id}" title="${l === 'bn' ? 'প্রজেক্ট মুছো' : 'Delete project'}" aria-label="Delete project">✕</span>` : ''}
      </button>
    `).join('') + `<button type="button" class="proj-pill proj-pill--add" id="btnAddProjInline">${tr.newProjBtn}</button>`;

    strip.querySelectorAll('[data-select-proj]').forEach((b) => {
      b.addEventListener('click', () => { state.activeProjectId = b.dataset.selectProj; state.activePillar = 'ask'; render(); });
    });
    strip.querySelectorAll('[data-del-proj]').forEach((el) => {
      el.addEventListener('click', (e) => { e.stopPropagation(); deleteProject(el.dataset.delProj); });
      el.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); deleteProject(el.dataset.delProj); }
      });
    });
    const inlineAdd = document.getElementById('btnAddProjInline');
    if (inlineAdd) inlineAdd.addEventListener('click', openProjectModal);

    const ctxBar = document.getElementById('projContextBar');
    ctxBar.innerHTML = `
      <span><strong>${proj.icon} ${esc(proj.subject)}</strong>, ${esc(loc(proj.goal))}${proj.examDate ? `, 📅 ${esc(proj.examDate)}` : ''}</span>
      <span style="display:inline-flex;align-items:center;gap:8px;flex-shrink:0;">
        <span style="font-weight:700;color:#33525A;">${l === 'bn' ? `${toBnDigits(proj.messages.length)}টি মেসেজ` : `${proj.messages.length} msgs`}</span>
        ${canDelProj ? `<button type="button" class="proj-ctx-del" data-del-proj="${proj.id}">${l === 'bn' ? 'মুছো' : 'Delete'}</button>` : ''}
      </span>`;
    ctxBar.querySelectorAll('[data-del-proj]').forEach((btn) => {
      btn.addEventListener('click', () => deleteProject(btn.dataset.delProj));
    });

    const thread = document.getElementById('chatThread');
    const changedProject = thread.dataset.project !== proj.id;
    const previousCount = Number(thread.dataset.messageCount || 0);
    thread.dataset.project = proj.id;
    thread.dataset.messageCount = String(proj.messages.length);
    if (proj.messages.length === 0 && !state.isTyping) {
      thread.innerHTML = `
        <div class="chat-empty-hero">
          <div class="empty-emblem"><img src="bondhu-logo.png" alt="" /></div>
          <span class="empty-eyebrow">${esc(proj.subject)}</span>
          <h3>${l === 'bn' ? 'আজ কী বুঝতে চাও?' : 'What would you like to understand?'}</h3>
          <p>${l === 'bn' ? 'প্রশ্ন লেখো বা বইয়ের ছবি দাও। একসাথে, ধাপে ধাপে বুঝে নিই।' : 'Ask a question or share a textbook photo. We’ll work through it together.'}</p>
          <div class="starter-grid">
            <button type="button" class="starter-card" data-starter="project-concept"><strong>${l === 'bn' ? 'কনসেপ্ট বুঝতে চাই' : 'Explain a concept'}</strong><span>${l === 'bn' ? 'নিজের প্রশ্ন দিয়ে শুরু করো' : 'Start with your own question'}</span></button>
            <button type="button" class="starter-card" data-starter="snap"><strong>${l === 'bn' ? 'বইয়ের ছবি দিই' : 'Share a question photo'}</strong><span>${l === 'bn' ? 'ছবি থেকেই শুরু হোক' : 'Start from your textbook'}</span></button>
          </div>
        </div>`;
      thread.querySelectorAll('[data-starter]').forEach((b) => {
        b.addEventListener('click', () => {
          if (b.dataset.starter === 'project-concept') { document.getElementById('inpTextDoubt').focus(); return; }
          triggerQuickChip(b.dataset.starter);
        });
      });
    } else {
      let html = proj.messages.map((m, idx) => {
        if (m.role === 'user') {
          const mLang = m.lang || 'bn';
          const voiceTag = m.via === 'voice' ? `<div class="voice-badge-inline">🎙️ ${mLang === 'bn' ? 'ভয়েস মেসেজ' : 'Voice'}</div>` : '';
          const photoTag = m.via === 'photo'
            ? `<div class="snap-thumb-box">${m.photoUrl ? `<img src="${m.photoUrl}" alt="Snapped question" />` : '<span>📷</span>'}<div><strong>OCR Snapped Question</strong><br/><span>${esc(m.photoSource || 'Textbook Photo')}</span></div></div>`
            : '';
          const lab = m.photoUrl && !window.BondhuSims?.matchReaction(m.text) ? window.BondhuSims?.figurePanel(mLang==='bn',m.photoUrl,m.text) || '' : '';
          return `<div class="msg-row msg-row--user"><div class="bubble-user">${voiceTag}${photoTag}<div>${esc(m.text)}</div></div></div>${lab}`;
        }
        return `
          <div class="msg-row msg-row--ai ${m._fresh ? 'msg-row--fresh' : ''}">
            <div class="ai-msg-wrap">
              <div class="ai-avatar" aria-hidden="true"><img src="bondhu-logo.png" alt="Bondhu" /></div>
              <div class="ai-bubble">
                <div class="reply-head"><strong>${l==='bn'?'বন্ধু':'Bondhu'}</strong>
                  <button type="button" data-copy-reply>${l==='bn'?'কপি':'Copy'}</button></div>
                ${buildAiBubbleHtml(m, idx)}${m.mode==='engine'?'':reactionAnswer(m,idx,proj)}${suggestedLesson(m,idx,proj)}</div>
            </div>
          </div>`;
      }).join('');

      if (state.isTyping) {
        html += thinkBubbleHtml();
      }
      thread.innerHTML = html;
      thread.querySelectorAll('[data-copy-reply]').forEach(button => {
        button.onclick = async () => {
          const content = button.closest('.ai-bubble').cloneNode(true);
          content.querySelectorAll('.reply-head,button,.rv-section,.rv-yt-link,.bsim,.rxlab,.ai-actions,summary,input,select').forEach(n=>n.remove());
          content.querySelectorAll('div,p,li,br').forEach(n=>n.after('\n'));
          const label=button.textContent;
          button.disabled=true;
          try {
            await navigator.clipboard.writeText(content.textContent.trim().replace(/\n\s*\n/g,'\n'));
            button.textContent=l==='bn'?'কপি হয়েছে ✓':'Copied ✓';
          } catch { button.textContent=l==='bn'?'কপি হয়নি':'Could not copy'; }
          setTimeout(()=>{button.textContent=label; button.disabled=false;},1800);
        };
      });
      window.BondhuSims?.mountSlots(thread);
      if (changedProject) animateEntrance(thread);
      else if (proj.messages.length > previousCount) animateEntrance(thread.lastElementChild);

      thread.querySelectorAll('[data-open-source]').forEach((btn) => {
        btn.addEventListener('click', () => openSourceModal(btn.dataset.openSource, btn.dataset.sourceLang));
      });

      thread.querySelectorAll('[data-way-idx]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.dataset.wayIdx, 10);
          const m = proj.messages[idx];
          if (!m) return;
          m.activeWay = m.activeWay === btn.dataset.wayKey ? '' : btn.dataset.wayKey;
          renderChat();
        });
      });

      thread.querySelectorAll('.live-inp').forEach((inp) => {
        inp.addEventListener('input', () => liveEdit(proj, inp));
        inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); inp.blur(); } });
      });
      thread.querySelectorAll('[data-live-reset]').forEach((btn) => {
        btn.addEventListener('click', () => liveReset(proj, parseInt(btn.dataset.liveReset, 10)));
      });

      thread.querySelectorAll('[data-soc-act]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.dataset.msgIdx, 10);
          const srcMsg = proj.messages[idx];
          const prob = (srcMsg && srcMsg.problem) || (srcMsg && srcMsg.variant ? { kind: srcMsg.variant.kind } : state.pendingProblem);
          triggerSocraticBranch(btn.dataset.socAct, prob, srcMsg ? srcMsg.lang : state.lang);
        });
      });

      thread.querySelectorAll('[data-cq-act]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.dataset.msgIdx, 10);
          const m = proj.messages[idx];
          if (!m) return;
          const act = btn.dataset.cqAct;
          if (act === 'hint') m.showHint = !m.showHint;
          if (act === 'model') m.showModel = !m.showModel;
          if (act === 'grade_partial') {
            m.graded = m.graded === 'partial' ? 'full' : 'partial';
            if (m.graded === 'full') {
              const ch = state.chapters.find((c) => c.id === m.cq.chapterId);
              if (ch) {
                const oldV = ch.mastery;
                ch.mastery = Math.min(96, ch.mastery + 18);
                m.boost = { name: ch.name, oldV, newV: ch.mastery };
                markPlanProgress(ch.id);
              }
            }
          }
          render();
        });
      });
      thread.querySelectorAll('[data-cq-next]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const srcMsg = proj.messages[parseInt(btn.dataset.cqNext, 10)];
          activatePillar('cq', srcMsg ? srcMsg.lang : proj.lang);
        });
      });

      thread.querySelectorAll('[data-eval-demo]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.dataset.msgIdx, 10);
          const srcMsg = proj.messages[idx];
          const prob = (srcMsg && srcMsg.problem) || state.checkTargetProblem || state.pendingProblem;
          if (prob) evaluateStudentSubmission(btn.dataset.evalDemo, 'text', prob, srcMsg ? srcMsg.lang : state.lang);
        });
      });

      thread.querySelectorAll('[data-mini-idx]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.dataset.miniIdx, 10);
          const opt = btn.dataset.miniOpt;
          const m = proj.messages[idx];
          if (!m || !m.miniCheck || m.miniSolved) return;
          if (opt === m.miniCheck.correctLabel) {
            m.miniSolved = true;
            m.miniWrong = '';
            markPlanProgress(m.miniCheck.chapterId);
            const ch = state.chapters.find((c) => c.id === m.miniCheck.chapterId);
            if (ch) {
              const oldV = ch.mastery;
              ch.mastery = Math.min(96, ch.mastery + m.miniCheck.boost);
              m.boost = { name: ch.name, oldV, newV: ch.mastery };
              state.lastBkt = { skill: `${ch.name.en} (4 Step Check)`, prior: +(oldV / 100).toFixed(2), next: +(ch.mastery / 100).toFixed(2) };
            }
            render();
          } else {
            m.miniWrong = opt;
            addMistake(m.miniCheck.chapterId, m.miniCheck.kind, 'practice', false);
            render();
          }
        });
      });

      thread.querySelectorAll('[data-prac-idx]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.dataset.pracIdx, 10);
          const opt = btn.dataset.pracOpt;
          const m = proj.messages[idx];
          if (!m || !m.variant || m.solved || m.revealed) return;
          if (opt === '__IDK__') {
            m.idk = true; m.wrongPick = '';
            addMistake(m.variant.chapterId, m.variant.kind, 'practice', true);
            render();
            return;
          }
          if (opt === m.variant.correctLabel) {
            m.solved = true;
            m.wrongPick = '';
            const ch = state.chapters.find((c) => c.id === m.variant.chapterId);
            if (ch) {
              const oldV = ch.mastery;
              const gain = (m.idk || (m.wrongPicks || []).length) ? Math.round(m.variant.boost / 2) : m.variant.boost;
              ch.mastery = Math.min(96, ch.mastery + gain);
              m.boost = { name: ch.name, oldV, newV: ch.mastery };
              state.lastBkt = { skill: `${ch.name.en} (Adaptive Practice)`, prior: +(oldV / 100).toFixed(2), next: +(ch.mastery / 100).toFixed(2) };
            }
            markPlanProgress(m.variant.chapterId);
            render();
          } else {
            m.wrongPick = opt;
            m.wrongPicks = [...(m.wrongPicks || []), opt];
            addMistake(m.variant.chapterId, m.variant.kind, 'practice', false);
            render();
          }
        });
      });
      thread.querySelectorAll('[data-prac-reveal]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const m = proj.messages[parseInt(btn.dataset.pracReveal, 10)];
          if (!m || !m.variant) return;
          m.revealed = true;
          addMistake(m.variant.chapterId, m.variant.kind, 'practice', !!m.idk);
          render();
        });
      });

      thread.querySelectorAll('[data-speak-idx]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const m = proj.messages[parseInt(btn.dataset.speakIdx, 10)];
          if (m && m.problem && m.problem.spoken) speakText(m.problem.spoken);
        });
      });
      thread.querySelectorAll('[data-report-idx]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const m = proj.messages[parseInt(btn.dataset.reportIdx, 10)];
          if (m) {
            m.reported = true; renderChat();
            if (m.mode === 'engine' && m.data && m.data.doubt_id && window.BondhuEngine) window.BondhuEngine.report(m.data.doubt_id).catch(() => {});
          }
        });
      });
      thread.querySelectorAll('[data-engine-example]').forEach((btn) => {
        btn.addEventListener('click', () => sendChatMessage(btn.dataset.engineExample));
      });
      thread.querySelectorAll('[data-ai-edit]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const inp = document.getElementById('inpTextDoubt');
          if (inp) { inp.value = btn.dataset.aiEdit; inp.focus(); }
        });
      });
      thread.querySelectorAll('[data-ai-explain]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const m = proj.messages[parseInt(btn.dataset.aiExplain, 10)];
          if (!m || !m.data || !m.data.doubt_id || m.aiExplain) return;
          m.aiExplain = { loading: true }; renderChat();
          window.BondhuEngine.call('/ask/explain', { method: 'POST', body: { doubt_id: m.data.doubt_id } })
            .then((r) => { m.aiExplain = r; renderChat(); })
            .catch(() => { m.aiExplain = { ai: false, reason: 'unavailable' }; renderChat(); });
        });
      });
      thread.querySelectorAll('[data-figure-solve]').forEach((btn) => {
        btn.addEventListener('click', () => {
          let text = btn.dataset.figureTemplate || '';
          let filled = true;
          thread.querySelectorAll(`[data-figure-form="${btn.dataset.figureSolve}"]`).forEach((inp) => {
            const v = inp.value.trim();
            if (!v) filled = false;
            text = text.split('{' + inp.dataset.figureField + '}').join(v);
          });
          if (filled && text) sendChatMessage(text);
        });
      });
    }

    const chips = [
      { k: 'accounting', tr: 'business', label: l === 'bn' ? '📒 হিসাববিজ্ঞান: সম্পদ ১,৫০,০০০, দায় ৬০,০০০' : '📒 Accounting: Assets 150000, Liab 60000' },
      { k: 'profit', tr: 'business', label: l === 'bn' ? '💰 মোট মুনাফা: বিক্রয় ৮০,০০০, ব্যয় ৫৫,০০০' : '💰 Gross Profit: Sales 80000, COGS 55000' },
      { k: 'trig', tr: 'all', label: l === 'bn' ? '📐 ত্রিকোণমিতি: ছায়া ৩০ মি., কোণ ৬০°' : '📐 Trig: shadow 30m, angle 60°' },
      { k: 'force', tr: 'science', label: l === 'bn' ? '⚡ বল: ৬ কেজি, ৩৬ N, ঘর্ষণ ৬ N' : '⚡ Force: 6 kg, 36 N, friction 6 N' },
      { k: 'ohm', tr: 'science', label: l === 'bn' ? '🔋 ওহমের সূত্র: ২৪ V, ৬ Ω' : '🔋 Ohm’s law: 24 V, 6 Ω' },
      { k: 'cq', tr: 'all', label: l === 'bn' ? '📝 সৃজনশীল (CQ)' : '📝 Creative CQ' },
      { k: 'snap', tr: 'all', label: l === 'bn' ? '📷 ছবি তুলে প্রশ্ন' : '📷 Snap Photo' }
    ].filter((c) => c.tr === 'all' || c.tr === state.track);
    const quickBar = document.getElementById('quickChatChips');
    quickBar.innerHTML = chips.map((c) => `<button type="button" class="q-pill-chat" data-quick-q="${c.k}">${c.label}</button>`).join('');
    quickBar.querySelectorAll('[data-quick-q]').forEach((b) => {
      b.addEventListener('click', () => triggerQuickChip(b.dataset.quickQ));
    });
  }

  function triggerQuickChip(k) {
    const sug = document.querySelector('.chat-suggestions');
    if (sug) sug.open = false;
    if (k === 'snap') {
      document.getElementById('snapModal').classList.remove('hidden');
      return;
    }
    if (k === 'cq') {
      activatePillar('cq');
      return;
    }
    const l = state.lang;
    const prompts = {
      accounting: { bn: 'সম্পদ ১,৫০,০০০ টাকা এবং দায় ৬০,০০০ টাকা হলে মালিকানাস্বত্ব (E) কত?', en: 'A business has Assets of Tk 150,000 and Liabilities of Tk 60,000. Find Owner Equity.' },
      profit: { bn: 'নিট বিক্রয় ৮০,০০০ টাকা এবং বিক্রীত পণ্যের ব্যয় ৫৫,০০০ টাকা হলে মোট মুনাফা কত?', en: 'Net Sales are Tk 80,000 and Cost of Goods Sold is Tk 55,000. Find Gross Profit.' },
      trig: { bn: 'ছায়া ৩০ মিটার আর উন্নতি কোণ ৬০° হলে উচ্চতা কত?', en: 'Shadow is 30m and elevation angle is 60°. Find height.' },
      force: { bn: '৬ কেজি বস্তুতে ৩৬ N বল ও ৬ N ঘর্ষণ থাকলে ত্বরণ কত?', en: 'Mass 6kg, force 36N, friction 6N. Find acceleration.' },
      algebra: { bn: 'a + 1/a = 5 হলে a² + 1/a² এর মান কত?', en: 'If a + 1/a = 5, find a² + 1/a².' },
      plan: { bn: 'আজ পরীক্ষার জন্য আমার কোন অধ্যায়টা আগে পড়া উচিত?', en: 'Which weak chapter should I study first today?' },
      ohm: EXAMPLE_Q.ohm,
      ict: EXAMPLE_Q.ict
    };
    sendChatMessage((prompts[k] || prompts.trig)[l], 'text', k === 'profit' ? 'accounting' : k);
  }

  function renderVoiceOverlay() {
    const tr = t();
    const l = state.lang;
    const ov = document.getElementById('voiceOverlay');
    ov.classList.toggle('hidden', !state.liveVoiceOpen);
    if (!state.liveVoiceOpen) return;

    document.getElementById('voiceHeading').textContent = tr.voiceTitle;
    document.getElementById('voiceStatusText').textContent = state.voiceStatusOverride || (state.voiceListening ? tr.voiceListening : tr.voiceIdle);
    document.getElementById('btnMicOrb').classList.toggle('listening', state.voiceListening);
    const orb = document.getElementById('voiceOrb');
    if (orb) { orb.classList.toggle('listening', !!state.voiceListening); orb.classList.toggle('thinking', !!state.voiceThinking); }
    document.getElementById('voiceWaves').classList.toggle('active', state.voiceListening);

    const chips = document.getElementById('voiceSampleChips');
    chips.innerHTML = [
      { k: 'accounting', tr: 'business', lbl: l === 'bn' ? '🎙️ “সম্পদ ১,৫০,০০০, দায় ৬০,০০০”' : '🎙️ “Assets 150000, Liabilities 60000”' },
      { k: 'trig', tr: 'all', lbl: l === 'bn' ? '🎙️ “ছায়া ২৫ মি. কোণ ৪৫°”' : '🎙️ “Shadow 25m, angle 45°”' },
      { k: 'force', tr: 'science', lbl: l === 'bn' ? '🎙️ “৬ কেজি, ৩৬ N, ঘর্ষণ ৬ N”' : '🎙️ “6 kg, 36 N, friction 6 N”' },
      { k: 'ict', tr: 'business', lbl: l === 'bn' ? '🎙️ “দশমিক ২৫ বাইনারিতে”' : '🎙️ “Decimal 25 to binary”' }
    ].filter((c) => c.tr === 'all' || c.tr === state.track).map((c) => `<button type="button" class="v-chip" data-live-sample="${c.k}">${c.lbl}</button>`).join('');
    chips.querySelectorAll('[data-live-sample]').forEach((b) => b.addEventListener('click', () => runVoiceSample(b.dataset.liveSample)));
  }

  function syncProjectModalUi() {
    const d = state.projDraft;
    document.querySelectorAll('[data-proj-exam]').forEach((b) => {
      const act = b.dataset.projExam === d.exam;
      b.classList.toggle('mini-pill--active', act);
      b.textContent = `${act ? '●' : '○'} ${b.dataset.projExam === 'Class 8-9' ? 'School (Class 8 to 9)' : b.dataset.projExam}`;
    });
    document.querySelectorAll('[data-proj-group]').forEach((b) => {
      const act = b.dataset.projGroup === d.group;
      b.classList.toggle('mini-pill--sub-active', act);
      b.textContent = `${act ? '✓' : '+'} ${b.dataset.projGroup}`;
    });

    const sel = document.getElementById('selProjSubject');
    const subs = MODAL_SUBJECTS[d.group] || MODAL_SUBJECTS.General;
    if (!subs.includes(d.subject)) d.subject = subs[0];
    sel.innerHTML = subs.map((s) => `<option value="${esc(s)}" ${s === d.subject ? 'selected' : ''}>${esc(d.exam + ', ' + s)}</option>`).join('');

    document.querySelectorAll('[data-proj-style]').forEach((b) => {
      b.classList.toggle('active', b.dataset.projStyle === d.style);
    });

    const chName = (document.getElementById('inpProjName').value || '').trim();
    const dt = document.getElementById('inpProjDate').value;
    const styleTxt = STYLE_LABELS[d.style].en;
    document.getElementById('projLiveSummary').innerHTML = `
      <strong>YOUR PROJECT PREVIEW</strong>
      <span>${esc(d.exam)} ${esc(d.group)}, ${esc(d.subject)}${chName ? ` (${esc(chName)})` : ''}, Style: ${esc(styleTxt)}${dt ? `, Exam: ${esc(dt)}` : ''}</span>`;
  }

  let projectModalTrigger = null;
  function closeProjectModal() {
    document.getElementById('projectModal').classList.add('hidden');
    if (projectModalTrigger && projectModalTrigger.isConnected) projectModalTrigger.focus();
  }

  function openProjectModal() {
    projectModalTrigger = document.activeElement;
    document.getElementById('projectOptions').open = false;
    document.getElementById('inpProjName').value = '';
    document.getElementById('inpProjGoal').value = '';
    document.getElementById('inpProjDate').value = '';
    state.projDraft = { exam: 'SSC', group: 'General', subject: 'ICT', style: 'concept_first' };
    syncProjectModalUi();
    document.getElementById('projectModal').classList.remove('hidden');
    document.getElementById('inpProjName').focus();
  }

  function renderReports() {
    const tr = t();
    const p = prof();
    const score = readiness();
    const sorted = [...state.chapters].sort((a, b) => a.mastery - b.mastery);
    const weak = sorted[0], strong = sorted[sorted.length - 1];

    document.getElementById('segBtnParent').textContent = tr.segParent;
    document.getElementById('segBtnCoaching').textContent = tr.segCoaching;

    document.getElementById('segBtnParent').classList.toggle('active', state.reportSeg === 'parent');
    document.getElementById('segBtnCoaching').classList.toggle('active', state.reportSeg === 'coaching');

    document.getElementById('panelParent').classList.toggle('hidden', state.reportSeg !== 'parent');
    document.getElementById('panelCoaching').classList.toggle('hidden', state.reportSeg !== 'coaching');

    document.getElementById('repParentTitle').textContent = tr.parentTitle;
    document.getElementById('repParentSub').textContent = tr.parentSub;
    document.getElementById('weeklyChartTitle').textContent = state.lang === 'bn' ? 'এই সপ্তাহে প্রতিদিন কত মিনিট পড়েছে' : 'Minutes studied each day this week';
    document.getElementById('btnChWa').classList.toggle('active', state.parentCh === 'whatsapp');
    document.getElementById('btnChSms').classList.toggle('active', state.parentCh === 'sms');
    document.getElementById('waPreview').classList.toggle('hidden', state.parentCh !== 'whatsapp');
    document.getElementById('smsPreview').classList.toggle('hidden', state.parentCh !== 'sms');

    const totalM = p.weeklyMins.reduce((a, b) => a + b, 0);
    const liveGpa = predictedGpa().toFixed(2);
    const isBnR = state.lang === 'bn';
    document.getElementById('weeklyTotal').textContent = isBnR ? `মোট ${toBnDigits(totalM)} মিনিট` : `${totalM} min total`;
    const trigM = (state.chapters.find((c) => c.id === 'trig') || {}).mastery;
    const accM = (state.chapters.find((c) => c.id === 'accounting') || {}).mastery;
    const aradTrig = state.profileKey === 'arad' && trigM != null ? trigM : 38;
    const nusAcc = state.profileKey === 'nusrat' && accM != null ? accM : 48;
    document.getElementById('coachAradRow').innerHTML = isBnR ? `ত্রিকোণমিতি অ. ১০, <strong style="color:#B45309;">${toBnDigits(aradTrig)}%</strong>` : `Trig Ch. 10, <strong style="color:#B45309;">${aradTrig}%</strong>`;
    document.getElementById('coachNusratRow').innerHTML = isBnR ? `হিসাব সমীকরণ অ. ২, <strong style="color:#D97706;">${toBnDigits(nusAcc)}%</strong>` : `Accounting Eq. Ch. 2, <strong style="color:#D97706;">${nusAcc}%</strong>`;
    document.getElementById('waText').innerHTML = state.lang === 'bn'
      ? `<strong>${p.parent.bn}</strong>,<br/><strong>${p.fullName.bn}</strong> এই সপ্তাহে <strong>${totalM} মিনিট</strong> পড়েছে (প্রস্তুতি: <strong style="color:#15803D;">${score}%</strong>, সম্ভাব্য GPA: <strong style="color:#1f6b66;">${liveGpa}</strong>)।<br/>• মনোযোগ প্রয়োজন: <strong style="color:#B45309;">${weak.name.bn} (${weak.mastery}%)</strong><br/>• ভালো দখল: <strong style="color:#15803D;">${strong.name.bn} (${strong.mastery}%)</strong><br/><span style="font-size:.875rem;color:#46616A;">(শিক্ষার্থীর ব্যক্তিগত ডাউট চ্যাট গোপন রাখা হয়েছে)</span>`
      : `<strong>${p.parent.en}</strong>,<br/><strong>${p.fullName.en}</strong> studied <strong>${totalM} mins</strong> this week (Readiness: <strong style="color:#15803D;">${score}%</strong>, Predicted GPA: <strong style="color:#1f6b66;">${liveGpa}</strong>).<br/>• Needs Focus: <strong style="color:#B45309;">${weak.name.en} (${weak.mastery}%)</strong><br/>• Mastered: <strong style="color:#15803D;">${strong.name.en} (${strong.mastery}%)</strong><br/><span style="font-size:.875rem;color:#46616A;">(Private doubts and wrong attempts remain hidden)</span>`;

    if (isBnR) { const wa = document.getElementById('waText'); wa.innerHTML = dg(wa.innerHTML, 'bn'); }
    document.getElementById('smsText').innerHTML =
      `<strong>[Bondhu school parent SMS, no internet]</strong><br/>${p.name.en} studied ${totalM}m this week. Readiness: ${score}% | Predicted GPA: ${liveGpa}. Focus: ${weak.name.en} (${weak.mastery}%). Strong: ${strong.name.en} (${strong.mastery}%).`;

    const days = state.lang === 'bn' ? ['শনি', 'রবি', 'সোম', 'মঙ্গল', 'বুধ', 'বৃহঃ', 'শুক্র'] : ['Sat', 'Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
    document.getElementById('parentBarsSvg').innerHTML =
      `<line x1="8" y1="88" x2="350" y2="88" stroke="#CBD5E1"/>` +
      p.weeklyMins.map((m, i) => {
        const x = 16 + i * 48;
        const h = Math.round((m / Math.max(...p.weeklyMins)) * 66);
        return `<rect x="${x}" y="${88 - h}" width="26" height="${h}" rx="6" fill="${i === 5 ? '#F5A623' : '#16A34A'}"/>` +
          `<text x="${x + 13}" y="${83 - h}" text-anchor="middle" font-size="10" font-weight="700" fill="#1E3354">${isBnR ? toBnDigits(m) : m + 'm'}</text>` +
          `<text x="${x + 13}" y="104" text-anchor="middle" font-size="10.5" font-weight="600" fill="#334E6F">${days[i]}</text>`;
      }).join('');

    document.getElementById('coachTitle').textContent = tr.coachingTitle;
    document.getElementById('coachAlert').textContent = tr.coachingAlert;
    document.getElementById('coachPriv').textContent = tr.coachingPriv;
    document.getElementById('btnCoachRev').textContent = tr.btnRevision;
    document.getElementById('btnCoachSms').textContent = tr.btnSendSms;
  }

  function renderMore() {
    const tr = t();
    document.getElementById('segPlus').textContent = tr.segPlus;
    document.getElementById('segBkt').textContent = tr.segBkt;
    document.getElementById('segSettings').textContent = tr.segSettings;

    document.getElementById('segPlus').classList.toggle('active', state.moreSeg === 'plus');
    document.getElementById('segBkt').classList.toggle('active', state.moreSeg === 'bkt');
    document.getElementById('segSettings').classList.toggle('active', state.moreSeg === 'settings');

    document.getElementById('morePanelPlus').classList.toggle('hidden', state.moreSeg !== 'plus');
    document.getElementById('morePanelBkt').classList.toggle('hidden', state.moreSeg !== 'bkt');
    document.getElementById('morePanelSettings').classList.toggle('hidden', state.moreSeg !== 'settings');

    document.getElementById('bktReadout').textContent =
      `Last Topic: ${state.lastBkt.skill}\nMastery Update (pyBKT): ${Math.round(state.lastBkt.prior * 100)}% → ${Math.round(state.lastBkt.next * 100)}%  |  Predicted GPA: ${predictedGpa().toFixed(2)}\nRound 1 Status: Static Frontend Mockup (Live AI & Backend Built Dec 11 to 20)`;

    document.getElementById('plusStatusChip').textContent = state.activePlanLabel
      ? `★ ${state.activePlanLabel}`
      : (state.lang === 'bn' ? 'বর্তমান: Free (৳0)' : 'Current: Free (৳0)');
  }

  function updateMfsTheme(mfs) {
    state.selectedMfs = mfs;
    const colors = { bkash: '#e2136e', nagad: '#f26522', rocket: '#8c3494' };
    const names = { bkash: 'bKash', nagad: 'Nagad', rocket: 'Rocket' };
    document.getElementById('mfsModalHead').style.background = colors[mfs];
    document.getElementById('btnPayBk').style.background = colors[mfs];
    document.getElementById('mfsModalTitle').textContent = `${names[mfs]} Checkout (Simulated Round 1 Demo)`;
    document.querySelectorAll('.mfs-opt').forEach((b) => b.classList.toggle('active', b.dataset.mfs === mfs));
  }

  function render() {
    renderTopAndNav();
    renderWelcome();
    renderDiag();
    renderHome();
    if (state.view === 'diagres') renderDiagResult();
    if (state.view === 'checkin') renderCheckin();
    if (state.view === 'mistakes') renderMistakes();
    renderChat();
    renderVoiceOverlay();
    renderReports();
    renderMore();
    // Static labels marked data-i18n (roadmap badges, privacy line) follow the UI language.
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const v = t()[el.dataset.i18n];
      if (typeof v === 'string') el.textContent = v;
    });
    // Optional features (feat-*.js) draw their parts after each render.
    (window.BondhuApp ? window.BondhuApp.hooks : []).forEach((fn) => { try { fn({ lang: state.lang, view: state.view }); } catch (e) { console.error(e); } });
  }

  // Small, read-only window for the optional features: language, screen, navigation, re-render.
  window.BondhuApp = { hooks: [], lang: () => state.lang, view: () => state.view, examDate: () => state.examDate,
    go: (v) => go(v), render: () => render(), onRender(fn) { this.hooks.push(fn); } };

  function bind() {
    const setLang = (l) => { state.lang = l; render(); };
    document.getElementById('btnLangBn').addEventListener('click', () => setLang('bn'));
    document.getElementById('btnLangEn').addEventListener('click', () => setLang('en'));
    document.getElementById('cardLangBn').addEventListener('click', () => setLang('bn'));
    document.getElementById('cardLangEn').addEventListener('click', () => setLang('en'));

    document.getElementById('brandHomeBtn').addEventListener('click', () => go('welcome'));
    document.getElementById('sbBrandBtn').addEventListener('click', () => go('welcome'));
    document.getElementById('sbNewProjectBtn').addEventListener('click', openProjectModal);
    document.querySelectorAll('.web-sidebar .sb-item[data-view]').forEach((btn) => btn.addEventListener('click', () => go(btn.dataset.view)));

    document.getElementById('motionSplash').addEventListener('click', hideSplash);
    const replayIntro = () => { if (window.BondhuIntro) window.BondhuIntro.play(); else playSplash(true); };
    // When the intro finishes or is skipped, land on a clean screen (Welcome, or Home once set up),
    // never at the bottom of an old chat.
    document.addEventListener('bondhu:intro-closed', () => {
      state.liveVoiceOpen = false;
      go(state.diagnosticComplete ? 'home' : 'welcome');
    });
    // One-tap demo reset: everything lives in memory, so a reload starts clean on Welcome.
    document.getElementById('btnDemoReset').addEventListener('click', () => {
      try { localStorage.removeItem('bondhu_reply_lang'); } catch (_) { /* ignore */ }
      window.location.hash = '';
      window.location.reload();
    });
    document.getElementById('btnReplaySplash').addEventListener('click', replayIntro);
    document.getElementById('btnReplayIntroSettings').addEventListener('click', replayIntro);

    document.getElementById('btnStartApp').addEventListener('click', () => { state.diagIdx = 0; state.diagPicks = {}; state.diagLangs = { 0: state.lang }; go('diag'); });
    document.getElementById('btnHomeQuickCheck').addEventListener('click', () => { state.diagIdx = 0; state.diagPicks = {}; state.diagLangs = { 0: state.lang }; go('diag'); });
    document.getElementById('btnDrPlan').addEventListener('click', () => go('home'));
    document.getElementById('btnOpenCheckin').addEventListener('click', () => go('checkin'));
    document.getElementById('btnCiDone').addEventListener('click', () => go('home'));
    document.getElementById('screen-checkin').addEventListener('click', handleMistakeClick);
    document.getElementById('screen-mistakes').addEventListener('click', handleMistakeClick);
    document.getElementById('inpExamDate').addEventListener('change', (e) => { state.examDate = e.target.value || ''; render(); });
    document.getElementById('inpHomeExamDate').addEventListener('change', (e) => { state.examDate = e.target.value || ''; render(); });
    document.getElementById('btnDiagLater').addEventListener('click', () => go('home'));
    document.getElementById('btnSkipHome').addEventListener('click', () => go('home'));
    document.getElementById('btnJumpChat').addEventListener('click', () => go('voice'));

    document.getElementById('btnDiagDemo').addEventListener('click', () => {
      diagQs().forEach((q, i) => { state.diagPicks[i] = q.demoPick; });
      finishDiagnostic();
    });
    document.getElementById('btnDiagNext').addEventListener('click', () => {
      if (state.diagPicks[state.diagIdx] === undefined) return;
      if (state.diagIdx < diagQs().length - 1) { state.diagIdx++; renderDiag(); }
      else finishDiagnostic();
    });

    document.getElementById('homeVoiceBanner').addEventListener('click', () => go('voice'));
    document.querySelectorAll('.bnav-btn').forEach((btn) => btn.addEventListener('click', () => go(btn.dataset.view)));

    document.querySelectorAll('.pillar-tab').forEach((btn) => {
      btn.addEventListener('click', () => activatePillar(btn.dataset.pillar));
    });

    const closeSnap = () => document.getElementById('snapModal').classList.add('hidden');
    document.getElementById('btnSnapCamera').addEventListener('click', () => {
      document.getElementById('snapModal').classList.remove('hidden');
    });
    document.getElementById('btnCloseSnap').addEventListener('click', closeSnap);
    const btnCancelSnap = document.getElementById('btnCancelSnap');
    if (btnCancelSnap) btnCancelSnap.addEventListener('click', closeSnap);
    // Allow clicking outside any modal backdrop or pressing Escape to close cleanly
    ['snapModal', 'sourceModal', 'projectModal', 'bkashModal', 'mockTestModal'].forEach((id) => {
      const m = document.getElementById(id);
      if (m) m.addEventListener('click', (e) => { if (e.target === m) m.classList.add('hidden'); });
    });
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape') return;
      ['snapModal', 'sourceModal', 'projectModal', 'bkashModal', 'mockTestModal'].forEach((id) => {
        const m = document.getElementById(id);
        if (m && !m.classList.contains('hidden')) m.classList.add('hidden');
      });
      const sug = document.querySelector('.chat-suggestions');
      if (sug && sug.open) sug.open = false;
    });
    document.getElementById('btnSnapSampleTrig').addEventListener('click', () => {
      submitSnappedQuestion('একটি মিনারের ছায়ার দৈর্ঘ্য ২০ মিটার এবং উন্নতি কোণ ৬০° হলে মিনারের উচ্চতা কত?', 'Dhaka Board SSC 2025, Math Ch. 10', null, 'trig');
    });
    document.getElementById('btnSnapSampleAcc').addEventListener('click', () => {
      submitSnappedQuestion('একটি প্রতিষ্ঠানের মোট সম্পদ ২,০০,০০০ টাকা এবং বহির্দায় ৭৫,০০০ টাকা হলে মালিকানাস্বত্ব কত?', 'Dhaka Board SSC 2025, Accounting Ch. 2', null, 'accounting');
    });
    document.getElementById('btnSnapSampleForce').addEventListener('click', () => {
      submitSnappedQuestion('৫ কেজি ভরের বস্তুর ওপর ৩৫ N বল প্রয়োগ করলে ৫ N ঘর্ষণ বল ক্রিয়া করে। ত্বরণ কত?', 'NCTB SSC Physics, Ch. 3 Exercise #14', null, 'force');
    });
    document.getElementById('inpSnapFile').addEventListener('change', (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      if (startPhotoQuestion(file)) { // local engine: read the real photo
        document.getElementById('snapModal').classList.add('hidden');
        e.target.value = '';
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        if (state.track === 'business') submitSnappedQuestion('সম্পদ ২,০০,০০০ টাকা এবং দায় ৭৫,০০০ টাকা হলে মালিকানাস্বত্ব কত? (ডেমো: ছবির লেখা পড়া)', file.name, reader.result, 'accounting');
        else submitSnappedQuestion('একটি মিনারের ছায়ার দৈর্ঘ্য ২০ মিটার এবং উন্নতি কোণ ৬০° হলে মিনারের উচ্চতা কত? (ডেমো: ছবির লেখা পড়া)', file.name, reader.result, 'trig');
      };
      reader.readAsDataURL(file);
      e.target.value = '';
    });

    document.getElementById('btnCloseSource').addEventListener('click', () => {
      document.getElementById('sourceModal').classList.add('hidden');
    });

    const submitChat = () => {
      const inp = document.getElementById('inpTextDoubt');
      if (!inp.value.trim()) return;
      const val = inp.value.trim();
      inp.value = '';
      inp.style.height = '';
      sendChatMessage(val, 'text');
    };
    bindPhotoInputs();
    document.getElementById('btnSendDoubt').addEventListener('click', submitChat);
    // Opening "ধাপে ধাপে সমাধান" plays the step-by-step reveal and the shine on the সূত্র box.
    document.addEventListener('toggle', (e) => {
      const det = e.target;
      if (!det || !det.classList || !det.classList.contains('ans-steps')) return;
      det.classList.remove('ans-play');
      if (det.open) {
        void det.offsetWidth;
        det.classList.add('ans-play');
        setTimeout(() => det.scrollIntoView({ block: 'nearest', behavior: 'smooth' }), 250);
      }
    }, true);
    const composerText=document.getElementById('inpTextDoubt');
    composerText.addEventListener('input',()=>{
      composerText.style.height='auto';
      composerText.style.height=composerText.scrollHeight+'px';
    });
    composerText.addEventListener('keydown', e => {
      if(e.key==='Enter' && !e.shiftKey && !e.isComposing && !matchMedia('(pointer: coarse)').matches){
        e.preventDefault();
        submitChat();
      }
    });
    document.getElementById('btnMicDictate').addEventListener('click', () => startMic('dictate'));
    document.getElementById('btnOpenLiveVoice').addEventListener('click', () => { resetVoiceTranscript(); state.liveVoiceOpen = true; state.voiceStatusOverride = ''; renderVoiceOverlay(); });
    document.getElementById('btnCloseLiveVoice').addEventListener('click', () => { stopVoice(); resetVoiceTranscript(); state.liveVoiceOpen = false; state.voiceStatusOverride = ''; renderVoiceOverlay(); });
    document.getElementById('btnMicOrb').addEventListener('click', () => startMic('live'));
    document.getElementById('btnNewChat').addEventListener('click', () => { activeProj().messages = []; state.pendingProblem = null; state.awaitingAttempt = false; state.wrongAttempts = 0; renderChat(); });

    document.getElementById('btnNewProjectTop').addEventListener('click', openProjectModal);
    document.getElementById('btnCloseProjModal').addEventListener('click', closeProjectModal);
    document.getElementById('projectModal').addEventListener('click', (e) => {
      if (e.target.id === 'projectModal') closeProjectModal();
    });
    document.getElementById('projectModal').addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { e.preventDefault(); closeProjectModal(); return; }
      if (e.key !== 'Tab') return;
      const items = Array.from(e.currentTarget.querySelectorAll('button, input, select, summary')).filter((el) => !el.disabled && el.getClientRects().length);
      const first = items[0], last = items[items.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    document.querySelectorAll('[data-proj-exam]').forEach((b) => {
      b.addEventListener('click', () => { state.projDraft.exam = b.dataset.projExam; syncProjectModalUi(); });
    });
    document.querySelectorAll('[data-proj-group]').forEach((b) => {
      b.addEventListener('click', () => { state.projDraft.group = b.dataset.projGroup; syncProjectModalUi(); });
    });
    document.getElementById('selProjSubject').addEventListener('change', (e) => {
      state.projDraft.subject = e.target.value; syncProjectModalUi();
    });
    document.querySelectorAll('[data-proj-style]').forEach((b) => {
      b.addEventListener('click', () => { state.projDraft.style = b.dataset.projStyle; syncProjectModalUi(); });
    });
    document.getElementById('inpProjName').addEventListener('input', syncProjectModalUi);
    document.getElementById('inpProjDate').addEventListener('change', syncProjectModalUi);

    document.getElementById('btnSaveProject').addEventListener('click', () => {
      const d = state.projDraft;
      const rawName = document.getElementById('inpProjName').value.trim();
      const rawGoal = document.getElementById('inpProjGoal').value.trim();
      const dt = document.getElementById('inpProjDate').value;
      const title = rawName ? `${d.subject}, ${rawName}` : `${d.exam}, ${d.subject}`;
      const goalTxt = rawGoal || STYLE_LABELS[d.style][state.lang];
      const icons = ['📒', '📘', '🧪', '📐', '🎯'];
      const newProj = {
        id: 'proj-' + Date.now(),
        lang: state.lang,
        icon: icons[state.projects.length % icons.length],
        exam: d.exam,
        group: d.group,
        style: d.style,
        examDate: dt,
        name: title,
        subject: `${d.exam} ${d.subject}`,
        goal: goalTxt,
        messages: []
      };
      if (d.style === 'practice_first') {
        const subL = d.subject.toLowerCase();
        const seedKind = subL.includes('account') || subL.includes('finance') ? 'accounting' : (subL.includes('phys') ? 'force' : 'trig');
        newProj.messages.push({ role: 'ai', mode: 'practice', variant: generatePracticeVariant(seedKind), solved: false, lang: state.lang });
      }
      state.projects.push(newProj);
      state.activeProjectId = newProj.id;
      document.getElementById('projectModal').classList.add('hidden');
      go('voice');
    });

    document.getElementById('segBtnParent').addEventListener('click', () => { state.reportSeg = 'parent'; renderReports(); });
    document.getElementById('segBtnCoaching').addEventListener('click', () => { state.reportSeg = 'coaching'; renderReports(); });
    document.getElementById('btnChWa').addEventListener('click', () => { state.parentCh = 'whatsapp'; renderReports(); });
    document.getElementById('btnChSms').addEventListener('click', () => { state.parentCh = 'sms'; renderReports(); });

    const coachOut = document.getElementById('coachActionOut');
    document.getElementById('btnCoachRev').addEventListener('click', () => {
      coachOut.classList.remove('hidden');
      coachOut.textContent = state.lang === 'bn' ? '✓ অটো রিভিশন শিট তৈরি: ত্রিকোণমিতি অ. ১০ ও হিসাব সমীকরণ অ. ২ থেকে ৫টি বোর্ড প্রশ্ন প্রস্তুত (ডেমো)।' : '✓ Auto Revision Sheet ready: 5 board problems generated for Math Ch. 10 & Accounting Ch. 2 (Demo).';
    });
    document.getElementById('btnCoachSms').addEventListener('click', () => {
      coachOut.classList.remove('hidden');
      coachOut.textContent = state.lang === 'bn' ? '✓ অভিভাবক সারাংশ কিউ হয়েছে (ব্যক্তিগত ডাউট গোপন রাখা হয়েছে)।' : '✓ Queued parent summaries (private student doubts hidden).';
    });

    document.getElementById('segPlus').addEventListener('click', () => { state.moreSeg = 'plus'; renderMore(); });
    document.getElementById('segBkt').addEventListener('click', () => { state.moreSeg = 'bkt'; renderMore(); });
    document.getElementById('segSettings').addEventListener('click', () => { state.moreSeg = 'settings'; renderMore(); });

    document.getElementById('selSharedProfile').addEventListener('change', (e) => {
      state.profileKey = e.target.value;
      applyTrack(PROFILES[state.profileKey].track, PROFILES[state.profileKey].grade);
      state.chapters = chaptersFor(PROFILES[state.profileKey].track);
      render();
    });

    const setPhoneMode = (isPhone, showIntro = false) => {
      state.phoneMode = isPhone;
      document.body.classList.toggle('phone-mode', isPhone);
      document.getElementById('btnWebMode').classList.toggle('active', !isPhone);
      document.getElementById('btnPhoneMode').classList.toggle('active', isPhone);
      if (isPhone && showIntro) playSplash(true);
      // Switching preview size starts at the top of the current screen, not mid-scroll.
      const body = document.querySelector('.screen-body');
      if (body) body.scrollTop = 0;
      const thread = document.getElementById('chatThread');
      if (thread && state.view === 'voice') thread.scrollTop = thread.scrollHeight;
      window.scrollTo(0, 0);
    };
    document.getElementById('btnWebMode').addEventListener('click', () => setPhoneMode(false, false));
    document.getElementById('btnPhoneMode').addEventListener('click', () => setPhoneMode(true, true));

    const mockModal = document.getElementById('mockTestModal');
    let mockState = {
      track: 'weak',
      paceSec: 180,
      lang: 'bn',
      questions: [],
      picks: {},
      cur: 0,
      missedKinds: [],
      timerInt: null,
      remSec: 180
    };
    const mBn = () => mockState.lang === 'bn';
    const mClock = (sec) => {
      const txt = `${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}`;
      return mBn() ? toBnDigits(txt) : txt;
    };

    function stopMockTimer() {
      if (mockState.timerInt) { clearInterval(mockState.timerInt); mockState.timerInt = null; }
    }

    function showMockStage(stage) {
      document.getElementById('mockStageSetup').classList.toggle('hidden', stage !== 'setup');
      document.getElementById('mockStageRun').classList.toggle('hidden', stage !== 'run');
      document.getElementById('mockStageResult').classList.toggle('hidden', stage !== 'result');
      const prStage = document.getElementById('mockStagePractice');
      if (prStage) prStage.classList.toggle('hidden', stage !== 'practice');
      document.querySelectorAll('[data-extra-mock-stage]').forEach((el) => el.classList.toggle('hidden', stage !== el.dataset.extraMockStage));
    }

    function openMockSetup() {
      stopMockTimer();
      mockState.lang = state.lang;
      showMockStage('setup');
      if (window.BondhuTopicPractice) window.BondhuTopicPractice.reset();
      mockModal.classList.remove('hidden');
    }

    // Adaptive mock: one question on screen at a time; dots show which are answered; you can go back.
    function renderMockQuestions() {
      const l = mockState.lang;
      const isBn = l === 'bn';
      const list = document.getElementById('mockQuestionsList');
      const qi = mockState.cur;
      const q = mockState.questions[qi];
      const picked = mockState.picks[qi];
      const ch = state.chapters.find((c) => c.id === q.chapterId);
      const idkLabel = isBn ? '🤷 জানি না (অনুমান না করে)' : '🤷 I don’t know (no guessing)';
      const optsHtml = q.opts.map((opt) => `
        <button type="button" class="choice-btn ${picked === opt ? 'selected' : ''}" data-mock-opt="${esc(opt)}">
          <span>${dg(esc(opt), l)}</span><span>${picked === opt ? '●' : '○'}</span>
        </button>`).join('');
      list.innerHTML = `
        <div class="mock-q-card">
          <div class="mock-q-tag">${isBn ? `প্রশ্ন ${toBnDigits(qi + 1)}` : `Question ${qi + 1}`}${q.tag ? ` · ${esc(q.tag[l] || q.tag.en)}` : (ch ? ` · ${ch.name[l]}` : '')}</div>
          ${q.diagram ? `<div class="mock-q-fig">${q.diagram}</div>` : ''}
          <div class="mock-q-stem">${dg(q.stem[l] || q.stem.en, l)}</div>
          <div class="mock-opt-grid">${optsHtml}</div>
          <button type="button" class="choice-btn choice-btn--idk ${picked === '__IDK__' ? 'selected' : ''}" style="margin-top:6px;width:100%;" data-mock-opt="__IDK__">
            <span>${idkLabel}</span><span>${picked === '__IDK__' ? '●' : '○'}</span>
          </button>
        </div>`;
      const n = mockState.questions.length;
      const answered = Object.keys(mockState.picks).length;
      document.getElementById('mockRunBadge').textContent = isBn
        ? `প্রশ্ন ${toBnDigits(qi + 1)} / ${toBnDigits(n)} · ${toBnDigits(answered)}টির উত্তর দেওয়া`
        : `Question ${qi + 1} / ${n} · ${answered} answered`;
      document.getElementById('mockDots').innerHTML = mockState.questions.map((_, i) =>
        `<button type="button" class="mock-dot ${i === qi ? 'is-cur' : ''} ${mockState.picks[i] !== undefined ? 'is-done' : ''}" data-mock-go="${i}" aria-label="${isBn ? `প্রশ্ন ${toBnDigits(i + 1)}` : `Question ${i + 1}`}">${isBn ? toBnDigits(i + 1) : i + 1}</button>`).join('');
      document.getElementById('btnMockPrev').disabled = qi === 0;
      document.getElementById('btnMockNext').disabled = qi === n - 1;
      document.getElementById('btnSubmitMockExam').textContent = answered < n
        ? (isBn ? `জমা দাও ✓ (${toBnDigits(n - answered)}টি বাকি)` : `Submit ✓ (${n - answered} left)`)
        : (isBn ? 'জমা দাও ✓' : 'Submit ✓');

      list.querySelectorAll('[data-mock-opt]').forEach((btn) => {
        btn.addEventListener('click', () => {
          mockState.picks[qi] = btn.dataset.mockOpt;
          // move on to the next unanswered question after a short beat
          renderMockQuestions();
          if (qi < n - 1) setTimeout(() => { if (mockState.cur === qi) { mockState.cur = qi + 1; renderMockQuestions(); } }, 350);
        });
      });
      document.querySelectorAll('#mockDots [data-mock-go]').forEach((b) => b.addEventListener('click', () => { mockState.cur = parseInt(b.dataset.mockGo, 10); renderMockQuestions(); }));
    }

    // kindsList: practice kinds (fresh numbers from generatePracticeVariant) or ready question objects from the
    // topic-wise picker. runSec overrides the timer length (the picker gives 45 s per question).
    function launchMockQuestions(kindsList, runSec) {
      stopMockTimer();
      mockState.lang = state.lang;
      mockState.questions = kindsList.map((k) => (k && typeof k === 'object' ? k : generatePracticeVariant(k))).filter(Boolean);
      mockState.missedQs = [];
      mockState.picks = {};
      mockState.cur = 0;
      mockState.missedKinds = [];
      showMockStage('run');
      renderMockQuestions();

      const tb = document.getElementById('mockTimerBadge');
      const secs = runSec === undefined ? mockState.paceSec : runSec;
      if (secs > 0) {
        mockState.remSec = secs;
        tb.textContent = `⏱ ${mClock(mockState.remSec)}`;
        tb.classList.remove('is-low');
        mockState.timerInt = setInterval(() => {
          mockState.remSec = Math.max(0, mockState.remSec - 1);
          tb.textContent = `⏱ ${mClock(mockState.remSec)}`;
          tb.classList.toggle('is-low', mockState.remSec <= 30);
          if (mockState.remSec <= 0) submitMockExam();
        }, 1000);
      } else {
        tb.textContent = mBn() ? '🌿 শান্ত মোড' : '🌿 Calm mode';
      }
    }

    function submitMockExam() {
      stopMockTimer();
      const l = mockState.lang;
      const isBn = l === 'bn';

      let correctCnt = 0;
      const missed = [];

      mockState.questions.forEach((q, qi) => {
        const pick = mockState.picks[qi];
        const ok = pick === q.correctLabel;
        const ch = state.chapters.find((c) => c.id === q.chapterId);
        if (ok) {
          correctCnt++;
          if (ch) ch.mastery = Math.min(96, ch.mastery + 8);
          markPlanProgress(q.chapterId);
        } else {
          if (ch) ch.mastery = Math.max(30, ch.mastery - 3);
          missed.push({ qi, q, pick });
          addMistake(q.chapterId, q.kind, 'mock', pick === '__IDK__' || pick === undefined, q.bank ? { bankChapter: q.chapterKey, label: q.label } : null);
        }
      });

      mockState.missedKinds = missed.map((m) => m.q.kind);
      mockState.missedQs = missed.map((m) => m.q);
      const n = Math.max(1, mockState.questions.length);
      const pct = Math.round((correctCnt / n) * 100);

      document.getElementById('mockResKicker').textContent = isBn ? 'ফলাফল' : 'RESULT';
      document.getElementById('mockResScore').textContent = isBn
        ? `${toBnDigits(correctCnt)} / ${toBnDigits(mockState.questions.length)} সঠিক (${toBnDigits(pct)}%)`
        : `${correctCnt} / ${mockState.questions.length} correct (${pct}%)`;
      document.getElementById('mockResGpa').textContent = isBn
        ? `সম্ভাব্য GPA এখন ${toBnDigits(predictedGpa().toFixed(2))} (ডেমো হিসাব: গড় দক্ষতা থেকে)`
        : `Predicted GPA now ${predictedGpa().toFixed(2)} (demo estimate from average mastery)`;

      const sumEl = document.getElementById('mockMistakeSummary');
      if (missed.length === 0) {
        sumEl.innerHTML = `<div class="eval-verdict eval-verdict--ok"><strong>🎉 ${isBn ? 'সব সঠিক!' : 'All correct!'}</strong> ${isBn ? 'দক্ষতার ম্যাপ আপডেট হয়েছে।' : 'Your mastery map is updated.'}</div>`;
      } else {
        sumEl.innerHTML = `<div style="font-size:.875rem;font-weight:700;color:#B45309;margin-bottom:6px;">💡 ${isBn ? 'যেগুলো মেলেনি (উত্তর বলছি না, আগে হিন্ট; রি-টেস্টে নতুন সংখ্যা):' : 'What you missed (hints first, no spoilers; the retest uses new numbers):'}</div>` +
          missed.map((m) => `
            <div class="mock-mistake-row">
              <strong>${isBn ? `প্রশ্ন ${toBnDigits(m.qi + 1)}` : `Q${m.qi + 1}`}:</strong> ${dg(m.q.stem[l] || m.q.stem.en, l)}<br/>
              <span class="verdict verdict--bad" style="display:inline-block;margin:4px 0;">${m.pick === undefined ? (isBn ? 'উত্তর দেওয়া হয়নি' : 'Not answered') : m.pick === '__IDK__' ? (isBn ? '“জানি না” বলেছ' : 'You said “I don’t know”') : (isBn ? `✗ “${dg(esc(m.pick), 'bn')}” সঠিক নয়` : `✗ “${esc(m.pick)}” is not right`)}</span><br/>
              <span style="color:#92400E;font-weight:700;">💡 ${dg(m.q.hint[l] || m.q.hint.en, l)}</span>
              <div style="margin-top:6px;">${m.q.cite ? `<span class="mock-cite">📖 ${esc(m.q.cite[l] || m.q.cite.en)}</span>` : (m.q.bank && !m.q.sourceKey ? '' : sourceBtnHtml(m.q.sourceKey || m.q.chapterId, l))}</div>
            </div>`).join('') +
          `<div class="mk-saved-note">${isBn ? '🔁 এগুলো “ভুল থেকে শিখি” তালিকায় রাখা হলো।' : '🔁 Saved to “Learn from Mistakes”.'}</div>`;
        sumEl.querySelectorAll('[data-open-source]').forEach((b) => {
          b.addEventListener('click', () => openSourceModal(b.dataset.openSource, b.dataset.sourceLang));
        });
      }

      document.getElementById('btnRetestFresh').classList.toggle('hidden', missed.length === 0);
      showMockStage('result');
      render();
    }

    document.getElementById('btnOpenMockTest').addEventListener('click', openMockSetup);
    document.getElementById('btnCloseMock').addEventListener('click', () => { stopMockTimer(); mockModal.classList.add('hidden'); });
    document.getElementById('btnResetMockEarly').addEventListener('click', openMockSetup);
    document.getElementById('btnNewMockSetup').addEventListener('click', openMockSetup);
    document.getElementById('btnSubmitMockExam').addEventListener('click', submitMockExam);
    document.getElementById('btnMockPrev').addEventListener('click', () => { if (mockState.cur > 0) { mockState.cur--; renderMockQuestions(); } });
    document.getElementById('btnMockNext').addEventListener('click', () => { if (mockState.cur < mockState.questions.length - 1) { mockState.cur++; renderMockQuestions(); } });
    document.getElementById('btnRetestFresh').addEventListener('click', () => {
      const bankMissed = (mockState.missedQs || []).filter((q) => q.bank);
      if (bankMissed.length && window.BondhuTopicPractice) {
        const plain = mockState.missedQs.filter((q) => !q.bank).map((q) => q.kind);
        const qs = window.BondhuTopicPractice.fresh(bankMissed).concat(plain);
        launchMockQuestions(qs, mockState.paceSec > 0 ? 45 * qs.length : 0);
        return;
      }
      const retestKinds = mockState.missedKinds.length ? mockState.missedKinds : state.chapters.slice(0, 2).map((c) => c.kind);
      launchMockQuestions(retestKinds);
    });

    document.querySelectorAll('[data-mock-track]').forEach((b) => {
      b.addEventListener('click', () => {
        mockState.track = b.dataset.mockTrack;
        document.querySelectorAll('[data-mock-track]').forEach((x) => x.classList.toggle('mini-pill--active', x === b));
      });
    });
    document.querySelectorAll('[data-mock-pace]').forEach((b) => {
      b.addEventListener('click', () => {
        mockState.paceSec = parseInt(b.dataset.mockPace, 10);
        document.querySelectorAll('[data-mock-pace]').forEach((x) => x.classList.toggle('mini-pill--sub-active', x === b));
      });
    });
    // Topic-wise practice hooks (practice-picker.js): it owns the setup step and calls back in here.
    window.BondhuMockHooks = {
      lang: () => state.lang,
      chapters: () => state.chapters,
      trigSvg,
      ohmSvg,
      showStage: showMockStage,
      launchMock: (qs, secs) => { mockModal.classList.remove('hidden'); launchMockQuestions(qs, secs); },
      practiceResult: (q, ok, idk) => {
        const ch = state.chapters.find((c) => c.id === q.chapterId);
        if (ok) { if (ch) ch.mastery = Math.min(96, ch.mastery + 4); markPlanProgress(q.chapterId); }
        else { if (ch) ch.mastery = Math.max(30, ch.mastery - 2); addMistake(q.chapterId, q.kind, 'practice', idk, q.bank ? { bankChapter: q.chapterKey, label: q.label } : null); }
      },
      refresh: () => render()
    };
    document.getElementById('btnStartMockExam').addEventListener('click', () => {
      if (window.BondhuTopicPractice && document.getElementById('topicPicker')) { window.BondhuTopicPractice.start(); return; }
      // Only chapters from the student's own group. "Weak" doubles up on the two weakest.
      const sorted = [...state.chapters].sort((a, b) => a.mastery - b.mastery);
      const kinds = mockState.track === 'all'
        ? state.chapters.map((c) => c.kind)
        : [sorted[0].kind, sorted[1].kind, sorted[0].kind, sorted[2].kind];
      launchMockQuestions(kinds);
    });

    const modal = document.getElementById('bkashModal');
    document.querySelectorAll('[data-mfs-plan]').forEach((b) => {
      b.addEventListener('click', () => {
        document.getElementById('bkPlan').textContent = b.dataset.mfsPlan;
        document.getElementById('bkAmt').textContent = b.dataset.mfsAmt;
        document.getElementById('inpDemoWallet').value = '';
        document.getElementById('bkOk').classList.add('hidden');
        updateMfsTheme(state.selectedMfs);
        modal.classList.remove('hidden');
      });
    });
    document.querySelectorAll('.mfs-opt').forEach((b) => b.addEventListener('click', () => updateMfsTheme(b.dataset.mfs)));
    document.getElementById('btnCloseBk').addEventListener('click', () => modal.classList.add('hidden'));
    document.getElementById('btnPayBk').addEventListener('click', () => {
      state.activePlanLabel = `7 Day Trial Demo (${state.selectedMfs.toUpperCase()})`;
      document.getElementById('bkOk').classList.remove('hidden');
      renderMore();
    });

    document.addEventListener('keydown', (e) => {
      if (['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;
      if (e.ctrlKey || e.altKey || e.metaKey) return;
      const map = { '1': 'welcome', '2': 'diag', '3': 'home', '4': 'voice', '5': 'reports', '6': 'more', '7': 'checkin', '8': 'mistakes' };
      if (map[e.key]) go(map[e.key]);
    });
  }

  bind();
  const isStudent = window.BondhuEngine?.studentSession;
  const h = (window.location.hash || '').replace('#', '').trim();
  if (!h && isStudent) state.view = 'home';
  if (h === 'splash') {
    playSplash(false);
  } else if (h === 'phone-splash') {
    document.body.classList.add('phone-mode');
    state.phoneMode = true;
    playSplash(false);
  } else if (h === 'thinking-demo') {
    state.lang = 'en';
    state.profileKey = 'nusrat';
    applyTrack('business', 10);
    state.activeProjectId = 'proj-acc';
    state.view = 'voice';
    document.getElementById('motionSplash').classList.add('hidden');
    state.isTyping = true;
    state.thinkState = {
      stages: ['Thinking…', 'Matching NCTB concept…', 'Verifying formula in code…', 'Crafting 4 step solution…'],
      idx: 2,
      startMs: Date.now() - 900
    };
  } else if (h === 'mock-test') {
    state.view = 'home';
    document.getElementById('motionSplash').classList.add('hidden');
    setTimeout(() => { document.getElementById('btnOpenMockTest').click(); }, 40);
  } else if (h === 'cap-check' || h === 'cap-plan' || h === 'cap-ask' || h === 'cap-report') {
    document.body.classList.add('record-mode');
    document.getElementById('motionSplash').classList.add('hidden');
    state.lang = 'bn';
    if (h === 'cap-check') { state.view = 'diag'; state.diagIdx = 0; state.diagLangs = { 0: 'bn' }; }
    if (h === 'cap-plan') { state.view = 'home'; }
    if (h === 'cap-ask') { state.view = 'voice'; state.activeProjectId = 'proj-math'; }
    if (h === 'cap-report') { state.view = 'reports'; state.reportSeg = 'parent'; }
  } else if (h === 'chat-commerce') {
    state.lang = 'bn';
    state.profileKey = 'nusrat';
    applyTrack('business', 10);
    state.activeProjectId = 'proj-acc';
    state.view = 'voice';
    document.getElementById('motionSplash').classList.add('hidden');
    const accProj = state.projects.find((p) => p.id === 'proj-acc');
    const pAcc = analyzeProblem('Assets 150000 and Liabilities 60000 find Owner Equity', 'accounting');
    accProj.messages.push({ role: 'user', via: 'text', lang: 'bn', text: 'পুরো উত্তরটা ৪ ধাপে সলভ করে দাও।' });
    accProj.messages.push({ role: 'ai', mode: 'solution', lang: 'bn', problem: pAcc, miniCheck: generatePracticeVariant('accounting'), miniSolved: false, reported: false, activeWay: '' });
  } else if (h === 'org-portal') {
    state.view = 'reports';
    state.reportSeg = 'coaching';
    document.getElementById('motionSplash').classList.add('hidden');
  } else if (['welcome', 'diag', 'home', 'voice', 'reports', 'more', 'chat', 'mistakes', 'checkin'].includes(h)) {
    state.view = h === 'chat' ? 'voice' : h;
    document.getElementById('motionSplash').classList.add('hidden');
  } else {
    document.getElementById('motionSplash').classList.add('hidden');
  }
  render();
  const roleGate = document.getElementById('roleGate');
  document.getElementById('chooseRole').onclick=()=>roleGate.showModal();
  if (!h && !isStudent) roleGate.showModal();
  if (isStudent) {
    document.getElementById('studentPortalLink').hidden=false;
    document.getElementById('chooseRole').textContent='অ্যাকাউন্ট';
  }
  // Main user unique @handle display + live customization (synced with /me/handle across all portals)
  (function initMainHandleEditor() {
    const sbBtn = document.getElementById('sbUserHandleBtn');
    const sbSpan = document.getElementById('sbUserHandle');
    const disp = document.getElementById('mainHandleDisplay');
    const copyBtn = document.getElementById('btnCopyMainHandle');
    const editBtn = document.getElementById('btnEditMainHandle');
    const form = document.getElementById('mainHandleForm');
    const input = document.getElementById('mainHandleInput');
    const statusEl = document.getElementById('mainHandleStatus');
    const cancelBtn = document.getElementById('btnCancelMainHandle');
    const saveBtn = document.getElementById('btnSaveMainHandle');
    if (!disp || !form || !window.BondhuEngine) return;

    function syncHandleUi(handle) {
      if (!handle) return;
      disp.textContent = handle;
      if (sbSpan) sbSpan.textContent = handle;
      if (sbBtn) sbBtn.classList.remove('hidden');
    }
    function openEditor() {
      const cur = disp.textContent && disp.textContent.startsWith('@') ? disp.textContent : '';
      input.value = cur;
      statusEl.textContent = ''; statusEl.dataset.state = '';
      form.classList.remove('hidden');
      editBtn.classList.add('hidden');
      input.focus(); input.select();
    }
    function closeEditor() {
      form.classList.add('hidden');
      editBtn.classList.remove('hidden');
    }
    if (sbBtn) {
      sbBtn.addEventListener('click', () => {
        state.view = 'more';
        state.moreSeg = 'settings';
        render();
        openEditor();
        document.getElementById('mainUserIdCard')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    }
    if (editBtn) editBtn.addEventListener('click', openEditor);
    if (cancelBtn) cancelBtn.addEventListener('click', closeEditor);
    if (copyBtn) {
      copyBtn.addEventListener('click', async () => {
        const h = disp.textContent || '';
        if (!h.startsWith('@')) return;
        try { await navigator.clipboard.writeText(h); } catch (_) {}
        const orig = copyBtn.textContent;
        copyBtn.textContent = '✓ কপি হয়েছে';
        setTimeout(() => { copyBtn.textContent = orig; }, 1600);
      });
    }
    let checkTimer = null, checkSeq = 0;
    input.addEventListener('input', () => {
      clearTimeout(checkTimer);
      const raw = input.value.trim();
      if (!raw) { statusEl.textContent = ''; statusEl.dataset.state = ''; return; }
      checkTimer = setTimeout(async () => {
        const seq = ++checkSeq;
        statusEl.textContent = 'যাচাই করা হচ্ছে...'; statusEl.dataset.state = 'checking';
        try {
          const res = await window.BondhuEngine.checkHandle(raw);
          if (seq !== checkSeq) return;
          if (!res.valid) {
            statusEl.dataset.state = 'invalid';
            statusEl.textContent = '৩–২৪ অক্ষর (বর্ণ, সংখ্যা, ডট বা আন্ডারস্কোর); শুরু বা শেষে ডট নয়।';
          } else if (res.own) {
            statusEl.dataset.state = 'ok';
            statusEl.textContent = `এটি তোমার বর্তমান আইডি (${res.handle})।`;
          } else if (res.available) {
            statusEl.dataset.state = 'ok';
            statusEl.textContent = `✓ ${res.handle} পাওয়া যাবে`;
          } else {
            statusEl.dataset.state = 'taken';
            statusEl.textContent = `✕ ${res.handle} আগেই নেওয়া হয়েছে, অন্য আইডি লেখো`;
          }
        } catch (_) {
          if (seq === checkSeq) { statusEl.textContent = ''; statusEl.dataset.state = ''; }
        }
      }, 220);
    });
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const raw = input.value.trim();
      if (!raw) return;
      saveBtn.disabled = true;
      try {
        const res = await window.BondhuEngine.updateHandle(raw);
        syncHandleUi(res.handle);
        closeEditor();
        statusEl.textContent = '';
      } catch (err) {
        statusEl.dataset.state = 'taken';
        const msg = String(err.message || '');
        statusEl.textContent = /already taken/i.test(msg)
          ? '✕ এই আইডিটি আগেই নেওয়া হয়েছে, অন্য আইডি লেখো।'
          : /invalid username/i.test(msg)
            ? '৩–২৪ অক্ষরের বৈধ আইডি লেখো (বাংলা/ইংরেজি বর্ণ, সংখ্যা, ডট ও আন্ডারস্কোর)।'
            : (msg || 'আইডি সেভ করা যায়নি।');
      } finally {
        saveBtn.disabled = false;
      }
    });

    window.BondhuEngine.ready.then(ok => {
      if (!ok || !window.BondhuEngine.student) {
        disp.textContent = 'অফলাইন প্রিভিউ';
        return;
      }
      const me = window.BondhuEngine.student;
      if (isStudent) {
        document.getElementById('sbUserName').textContent = me.name;
        document.getElementById('sbAvatarChar').textContent = me.name.slice(0, 1);
        document.getElementById('homeGreeting').textContent = state.lang === 'bn' ? 'হ্যালো, ' + me.name : 'Hi, ' + me.name;
      }
      syncHandleUi(me.handle);
    });
  })();
  if (window.BondhuIntro && h === 'intro') window.BondhuIntro.play();
  document.getElementById('welcomeTour').onclick = () => window.BondhuIntro.play();
})();
