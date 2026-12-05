(function () {
  'use strict';

  const BN_DIGITS = { '০': '0', '১': '1', '২': '2', '৩': '3', '৪': '4', '৫': '5', '৬': '6', '৭': '7', '৮': '8', '৯': '9' };
  function normalizeDigits(str) {
    return String(str || '').replace(/[০-৯]/g, (d) => BN_DIGITS[d] || d);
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

  const BANGLISH_RE = /\b(bhai|vai|chhaya|chaya|ucchota|uchchota|kon|unnoti|lombo|bhumi|ghorshon|ghorson|toron|tworon|bhor|bol|bijgonit|dorpon|fokus|sompod|day|malikana|bikroy|munafa|koto|hole|hobe|bujhao|bujhaye|niyom|puro|kore|dao|ajke|porbo|pora|uchit|ami|tumi|amar|tomar|erokom|arekta|notun|aro|ekta|boi|onko|uttor|vul|thik|hint)\b/i;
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
      title: { bn: 'NCTB জীববিজ্ঞান (৯ম ও ১০ম শ্রেণি)', en: 'NCTB Biology (Class 9 and 10)' },
      sub: 'অধ্যায় ৪, জীবনীশক্তি ও সালোকসংশ্লেষণ (Bioenergetics)',
      page: 'Page 68, Sec. 4.2',
      badge: '✓ NCTB Biology Textbook',
      excerpt: {
        bn: '<strong>সালোকসংশ্লেষণ (পৃ. ৬৮):</strong> সবুজ উদ্ভিদ সূর্যালোক ও ক্লোরোফিলের উপস্থিতিতে বায়ুর CO₂ ও মাটির পানি (H₂O) ব্যবহার করে শর্করা (গ্লুকোজ) তৈরি করে এবং O₂ ত্যাগ করে।<br/><br/><span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂</span> (ক্লোরোপ্লাস্টে ঘটে)।',
        en: '<strong>Photosynthesis (p. 68):</strong> Green plants use sunlight and chlorophyll inside chloroplasts to convert CO₂ and water into glucose and oxygen.<br/><br/><span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂</span>.'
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
      privateNote: '১০০% প্রাইভেট স্টুডেন্ট স্পেস। কোনো বাধ্যতামূলক অভিভাবক ফর্ম নেই। ফ্যামিলি পোর্টাল কেবল অপশনাল Family প্ল্যানে।',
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
      voiceBannerSub: 'Ask Bondhu, Practice, সৃজনশীল (CQ), Check Answer',
      planTitle: 'স্টাডি প্ল্যান',
      weakTitle: 'দুর্বলতা ও অগ্রগতি ম্যাপ',
      weakHint: 'অ্যাম্বার = দুর্বল, সবুজ = অগ্রগতি',
      chatModel: 'বন্ধু অ্যাডাপ্টিভ AI, জেনারেল ও সকল বিভাগ',
      newProjBtn: '+ নতুন প্রজেক্ট',
      composerPh: 'যেকোনো প্রশ্ন লেখো, 📷 ছবি দাও, বা তোমার উত্তর লেখো...',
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
      pillarAsk: '💬 Ask Bondhu',
      pillarPractice: '🎯 Practice',
      pillarCq: '📝 সৃজনশীল (CQ)',
      pillarCheck: '✍️ Check Answer',
      segParent: 'ফ্যামিলি পোর্টাল',
      segCoaching: 'কোচিং B2B',
      parentTitle: 'অপশনাল ফ্যামিলি প্রগ্রেস পোর্টাল',
      parentSub: 'অভিভাবক Bondhu Family (৳১৯৯/মাস) নিলেই ছেলে/মেয়ের অ্যাকাউন্ট সরাসরি কানেক্টেড থাকবে, শিক্ষার্থীর আলাদা সাবস্ক্রিপশন লাগবে না।',
      coachingTitle: 'আদর্শ কোচিং সেন্টার, ব্যাচ SSC-26 (৩৮ জন)',
      coachingAlert: 'আগামীকালের ক্লাসে ১৫ মি. ত্রিকোণমিতি (অ. ১০) ও হিসাব সমীকরণ (অ. ২) রিভিশন দিন।',
      coachingPriv: '🔒 শিক্ষার্থীদের ব্যক্তিগত ডাউট চ্যাট কখনোই শিক্ষক বা অভিভাবকের কাছে যায় না',
      btnRevision: '📄 অটো রিভিশন শিট',
      btnSendSms: '💬 ফ্যামিলি সামারি পাঠাও',
      segPlus: 'ট্রায়াল ও প্ল্যান',
      segBkt: 'কীভাবে কাজ করে',
      segSettings: 'সেটিংস'
    },
    en: {
      brandName: 'Bondhu',
      brandTag: 'Bondhu understands you',
      welcomeTitle: 'Welcome to Bondhu!',
      welcomeSub: 'Learn with hints before spoilers across General subjects (Math, English, ICT) plus Science and Business Studies.',
      chooseLang: 'Choose language',
      privateNote: '100% private student space. No mandatory parent form or tracking. Family Portal is optional under Bondhu Family only.',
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
      composerPh: 'Type any question, tap 📷 to snap a photo, or submit your answer...',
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
      segParent: 'Family Portal',
      segCoaching: 'Coaching B2B',
      parentTitle: 'Optional Family Progress Portal',
      parentSub: '1 Bondhu Family pack (৳199/mo) links parent and child automatically, the student needs no separate subscription.',
      coachingTitle: 'Adarsha Coaching Centre, Batch SSC-26 (38 Students)',
      coachingAlert: 'Spend 15 min revising Trigonometry (Ch. 10) and Accounting Equation (Ch. 2) tomorrow.',
      coachingPriv: '🔒 Private student doubts are never exposed to teachers or parents',
      btnRevision: '📄 Auto Revision Sheet',
      btnSendSms: '💬 Send Family Summaries',
      segPlus: 'Trial & Plans',
      segBkt: 'How Bondhu Works',
      segSettings: 'Settings'
    }
  };

  const PROFILES = {
    arad: {
      name: { bn: 'আরাদ', en: 'Arad' },
      fullName: { bn: 'আরাদ আহমেদ', en: 'Arad Ahmed' },
      parent: { bn: 'ফ্যামিলি পোর্টাল (অভিভাবক)', en: 'Family Portal (Parent)' },
      streak: 12,
      weeklyMins: [20, 25, 15, 30, 25, 35, 25],
      chapters: [
        { id: 'trig', name: { bn: 'ত্রিকোণমিতি (অ. ১০)', en: 'Trigonometry (Ch. 10)' }, skill: { bn: 'উন্নতি কোণ ও উচ্চতা', en: 'Angle of Elevation' }, mastery: 38, projectId: 'proj-math' },
        { id: 'accounting', name: { bn: 'হিসাব সমীকরণ (অ. ২)', en: 'Accounting Equation (Ch. 2)' }, skill: { bn: 'সম্পদ = দায় + মালিকানাস্বত্ব', en: 'Assets = Liabilities + Equity' }, mastery: 48, projectId: 'proj-acc' },
        { id: 'force', name: { bn: 'বল ও গতি (অ. ৩)', en: 'Force & Motion (Ch. 3)' }, skill: { bn: 'নিউটনের সূত্র ও ঘর্ষণ', en: 'Newton’s Law & Friction' }, mastery: 62, projectId: 'proj-phys' },
        { id: 'algebra', name: { bn: 'বীজগাণিতিক রাশি (অ. ৩)', en: 'Algebraic Expressions (Ch. 3)' }, skill: { bn: 'মান নির্ণয় (a + 1/a)', en: 'Value Evaluation (a + 1/a)' }, mastery: 82, projectId: 'proj-math' }
      ]
    },
    nusrat: {
      name: { bn: 'নুসরাত', en: 'Nusrat' },
      fullName: { bn: 'নুসরাত জাহান (ব্যবসায় শিক্ষা)', en: 'Nusrat Jahan (Business Studies)' },
      parent: { bn: 'ফ্যামিলি পোর্টাল (অভিভাবক)', en: 'Family Portal (Parent)' },
      streak: 8,
      weeklyMins: [20, 25, 20, 25, 30, 25, 20],
      chapters: [
        { id: 'accounting', name: { bn: 'হিসাব সমীকরণ (অ. ২)', en: 'Accounting Equation (Ch. 2)' }, skill: { bn: 'A = L + E ও লেনদেন', en: 'A = L + E & Transactions' }, mastery: 44, projectId: 'proj-acc' },
        { id: 'trig', name: { bn: 'সাধারণ গণিত (অ. ১০)', en: 'General Math (Ch. 10)' }, skill: { bn: 'ত্রিকোণমিতিক অনুপাত', en: 'Trig Ratios' }, mastery: 56, projectId: 'proj-math' },
        { id: 'algebra', name: { bn: 'বীজগাণিতিক রাশি (অ. ৩)', en: 'Algebra (Ch. 3)' }, skill: { bn: 'বর্গের সূত্র', en: 'Square Formulas' }, mastery: 80, projectId: 'proj-math' },
        { id: 'optics', name: { bn: 'আর্থিক বিবরণী (অ. ১০)', en: 'Financial Statements (Ch. 10)' }, skill: { bn: 'মোট মুনাফা নির্ণয়', en: 'Gross Profit' }, mastery: 78, projectId: 'proj-acc' }
      ]
    }
  };

  const CLASS_OPTIONS = [
    { id: 'ssc_sci', label: { bn: 'SSC বিজ্ঞান', en: 'SSC Science' } },
    { id: 'ssc_com', label: { bn: 'SSC ব্যবসায় শিক্ষা', en: 'SSC Business Studies' } },
    { id: 'hsc_sci', label: { bn: 'HSC বিজ্ঞান', en: 'HSC Science' } },
    { id: 'hsc_com', label: { bn: 'HSC ব্যবসায় শিক্ষা', en: 'HSC Business Studies' } }
  ];

  const SUBJECT_OPTIONS = [
    { id: 'math', label: { bn: 'সাধারণ গণিত', en: 'General Math' } },
    { id: 'ict', label: { bn: 'ICT (তথ্যপ্রযুক্তি)', en: 'ICT' } },
    { id: 'english', label: { bn: 'ইংরেজি', en: 'English' } },
    { id: 'physics', label: { bn: 'পদার্থবিজ্ঞান', en: 'Physics' } },
    { id: 'accounting', label: { bn: 'হিসাববিজ্ঞান', en: 'Accounting' } }
  ];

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

  function trigSvg(base, angle, solvedVal) {
    const hTxt = solvedVal !== null ? `h = ${fmt(solvedVal)} m` : 'h = ?';
    return `
      <svg viewBox="0 0 340 124" width="100%" height="118" aria-label="Dynamic right triangle diagram">
        <rect x="0" y="0" width="340" height="124" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <line x1="28" y1="100" x2="296" y2="100" stroke="#071429" stroke-width="2"/>
        <line x1="244" y1="18" x2="244" y2="100" stroke="#1D4ED8" stroke-width="3.8" stroke-linecap="round"/>
        <line x1="66" y1="100" x2="244" y2="18" stroke="#D97706" stroke-width="2" stroke-dasharray="5 3"/>
        <path d="M108 100 A 42 42 0 0 0 102 82" fill="none" stroke="#38BDF8" stroke-width="2.4"/>
        <text x="114" y="94" font-size="11.5" font-weight="800" fill="#B45309">${angle}°</text>
        <text x="254" y="60" font-size="12" font-weight="800" fill="${solvedVal !== null ? '#15803D' : '#D97706'}">${hTxt}</text>
        <text x="156" y="116" text-anchor="middle" font-size="11" font-weight="700" fill="#1E3354">Base / ছায়া = ${base} m</text>
        <rect x="16" y="12" width="136" height="30" rx="8" fill="#EFF6FF" stroke="#BFDBFE"/>
        <text x="84" y="31" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1D4ED8">tan θ = Opp / Adj</text>
      </svg>`;
  }

  function accountingSvg(A, L, solvedE) {
    const eTxt = solvedE !== null ? `৳${fmt(solvedE)}` : 'E = ?';
    const eCol = solvedE !== null ? '#15803D' : '#D97706';
    return `
      <svg viewBox="0 0 340 104" width="100%" height="98" aria-label="Dynamic Accounting Equation balance diagram">
        <rect x="0" y="0" width="340" height="104" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <text x="170" y="20" text-anchor="middle" font-size="11" font-weight="800" fill="#1D4ED8">Accounting Equation: Assets (A) = Liabilities (L) + Equity (E)</text>
        <rect x="16" y="32" width="128" height="52" rx="9" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.8"/>
        <text x="80" y="52" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1D4ED8">Assets (সম্পদ)</text>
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
    const topLabel = solvedA !== null ? `F_net = ${F} − ${f} = ${fmt(F - f)} N ⇒ a = ${fmt(solvedA)} m/s²` : `F_net = ${F} − ${f} = ?  ⇒  a = ?`;
    return `
      <svg viewBox="0 0 340 104" width="100%" height="98" aria-label="Dynamic force diagram">
        <rect x="0" y="0" width="340" height="104" rx="10" fill="#F7FAFF" stroke="#D8E4F2"/>
        <line x1="20" y1="80" x2="320" y2="80" stroke="#46616A" stroke-width="2"/>
        <rect x="130" y="36" width="80" height="44" rx="7" fill="#D9EFF2" stroke="#1D4ED8" stroke-width="2"/>
        <text x="170" y="62" text-anchor="middle" font-size="12.5" font-weight="800" fill="#071429">${m} kg</text>
        <line x1="210" y1="58" x2="290" y2="58" stroke="#1D4ED8" stroke-width="3"/>
        <polygon points="290,52 302,58 290,64" fill="#1D4ED8"/>
        <text x="252" y="48" text-anchor="middle" font-size="11" font-weight="800" fill="#1D4ED8">F = ${F} N</text>
        <line x1="130" y1="68" x2="54" y2="68" stroke="#D97706" stroke-width="2.5"/>
        <polygon points="54,63 42,68 54,73" fill="#D97706"/>
        <text x="86" y="58" text-anchor="middle" font-size="11" font-weight="800" fill="#B45309">f = ${f} N</text>
        <text x="170" y="21" text-anchor="middle" font-size="11" font-weight="800" fill="${solvedA !== null ? '#15803D' : '#1D4ED8'}">${topLabel}</text>
      </svg>`;
  }

  function analyzeProblem(rawText, forcedKind = null) {
    const s = normalizeDigits(rawText).toLowerCase();
    const nums = extractNumbers(s);

    if (
      forcedKind === 'accounting' || s.includes('account') || s.includes('asset') || s.includes('liabilit') ||
      s.includes('equity') || s.includes('সম্পদ') || s.includes('দায়') || s.includes('মালিকানা') ||
      s.includes('হিসাব') || s.includes('sompod') || s.includes('malikana') || /\bday\b/.test(s) ||
      s.includes('profit') || s.includes('sales') || s.includes('বিক্রয়') || s.includes('মুনাফা') || s.includes('bikroy') || s.includes('munafa')
    ) {
      const isProfit = s.includes('profit') || s.includes('sales') || s.includes('বিক্রয়') || s.includes('মুনাফা') || s.includes('bikroy') || s.includes('munafa');
      const A = nums[0] || (isProfit ? 80000 : 150000);
      const L = nums[1] !== undefined ? nums[1] : (isProfit ? 55000 : 60000);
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
      s.includes('ত্রিকোণমিতি') || s.includes('ছায়া') || s.includes('উচ্চতা') || s.includes('টাওয়ার') || s.includes('মিনার') ||
      s.includes('chhaya') || s.includes('chaya') || s.includes('uchchota') || s.includes('ucchota') ||
      s.includes('unnoti') || s.includes('lombo') || s.includes('bhumi') || s.includes('shadow') || s.includes('tower')
    ) {
      const angMatch = s.match(/(\d+(?:\.\d+)?)\s*(?:°|deg|degree|ডিগ্রি)|(?:kon|কোণ|angle|θ)\s*(?:=|is|হলো)?\s*(\d+(?:\.\d+)?)/i);
      const baseMatch = s.match(/(?:chhaya|chaya|ছায়া|shadow|base|ভূমি|দৈর্ঘ্য)\s*(?:=|is|হলো)?\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:m\b|meter|metre|মিটার)/i);
      let angle = angMatch ? Number(angMatch[1] || angMatch[2]) : (nums.find((n) => [30, 45, 60].includes(n)) || (nums[1] && nums[1] < 90 ? nums[1] : 30));
      let base = baseMatch ? Number(baseMatch[1] || baseMatch[2]) : (nums.find((n) => n !== angle) || 18);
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
      s.includes('বল') || s.includes('ঘর্ষণ') || s.includes('ত্বরণ') || s.includes('নিউটন') ||
      s.includes('ghorshon') || s.includes('ghorson') || s.includes('toron') || s.includes('tworon') ||
      s.includes('bhor') || s.includes('newton') || /\bbol\b/.test(s)
    ) {
      const m = nums[0] || 4;
      const F = nums[1] || 20;
      const f = nums[2] !== undefined ? nums[2] : 4;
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
      const k = nums.find((n) => n !== 1 && n !== 2) || nums[nums.length - 1] || 4;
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
      forcedKind === 'ohm' || s.includes('ohm') || s.includes('resistan') || s.includes('resistor') || s.includes('volt') ||
      s.includes('current') || s.includes('ampere') || s.includes('circuit') ||
      s.includes('ওহম') || s.includes('রোধ') || s.includes('বিভব') || s.includes('তড়িৎ') || s.includes('ভোল্ট')
    ) {
      const vMatch = s.match(/(\d+(?:\.\d+)?)\s*(?:v\b|volt|ভোল্ট)/i);
      const rMatch = s.match(/(\d+(?:\.\d+)?)\s*(?:ω|ohm|ওহম|রোধ)/i);
      const V = vMatch ? Number(vMatch[1]) : (nums[0] || 12);
      const R = rMatch ? Number(rMatch[1]) : (nums[1] || 4);
      const ans = +(V / Math.max(0.1, R)).toFixed(2);
      const isUnseen = !(V === 12 && R === 4);
      return {
        kind: 'ohm',
        sourceKey: 'ohm',
        chapterId: 'force',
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
        conceptDiagram: '',
        solvedDiagram: '',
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
      s.includes('reflection') || s.includes('দর্পণ') || s.includes('ফোকাস') || s.includes('প্রতিফলন') || s.includes('বক্রতা')
    ) {
      const R = nums[0] || 20;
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
      forcedKind === 'motion' || s.includes('velocity') || s.includes('speed') || s.includes('distance') ||
      s.includes('displacement') || s.includes('kinematic') || s.includes('বেগ') || s.includes('সরণ') || s.includes('দূরত্ব') || s.includes('গতি')
    ) {
      const u = nums[0] !== undefined ? nums[0] : 0;
      const a = nums[1] !== undefined ? nums[1] : 4;
      const tm = nums[2] !== undefined ? nums[2] : 5;
      const vAns = +(u + a * tm).toFixed(2);
      const sAns = +(u * tm + 0.5 * a * tm * tm).toFixed(2);
      return {
        kind: 'motion',
        sourceKey: 'motion',
        chapterId: 'force',
        isUnseen: nums.length > 0,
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
        solvedDiagram: '',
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
      forcedKind === 'chemistry' || s.includes('chem') || s.includes('bond') || s.includes('ionic') || s.includes('covalent') ||
      s.includes('atom') || s.includes('mole') || s.includes('acid') || s.includes('alkali') || s.includes('h2o') || s.includes('nacl') ||
      s.includes('electron') || s.includes('substance') || s.includes('reaction') ||
      s.includes('রসায়ন') || s.includes('বন্ধন') || s.includes('আয়নিক') || s.includes('সমযোজী') || s.includes('পরমাণু') || s.includes('অণু') || s.includes('অ্যাসিড') || s.includes('ক্ষার') || s.includes('মোল')
    ) {
      return {
        kind: 'chemistry',
        sourceKey: 'chemistry',
        chapterId: 'force',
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

    if (
      forcedKind === 'biology' || s.includes('bio') || s.includes('photosyn') || s.includes('chlorophyll') || s.includes('mitochondr') ||
      s.includes('cell') || s.includes('osmosis') || s.includes('mitosis') || s.includes('plant') || s.includes('dna') || s.includes('botany') ||
      s.includes('জীববিজ্ঞান') || s.includes('সালোকসংশ্লেষণ') || s.includes('ক্লোরোফিল') || s.includes('কোষ') || s.includes('মাইটোকন্ড্রিয়া') || s.includes('অভিস্রবণ') || s.includes('মাইটোসিস')
    ) {
      return {
        kind: 'biology',
        sourceKey: 'biology',
        chapterId: 'force',
        isUnseen: false,
        params: {},
        answer: null,
        unit: { bn: '', en: '', banglish: '' },
        archetype: {
          bn: 'জীববিজ্ঞান, সালোকসংশ্লেষণ ও জীবনীশক্তি',
          en: 'Biology, Photosynthesis & Cellular Bioenergetics',
          banglish: 'Biology, Photosynthesis & Jibonishokti'
        },
        nctbRef: {
          bn: 'NCTB জীববিজ্ঞান, অধ্যায় ৪, পৃ. ৬৮',
          en: 'NCTB Biology, Ch. 4, p. 68',
          banglish: 'NCTB Biology, Ch. 4, p. 68'
        },
        formulaExpr: '6CO₂ + 12H₂O  →(Light / Chlorophyll)→  C₆H₁₂O₆ + 6H₂O + 6O₂',
        formulaMeta: {
          bn: 'ক্লোরোপ্লাস্টে ঘটে, ২টি পর্যায়: আলোকনির্ভর পর্যায় (ATP, NADPH₂) ও আলোক-নিরপেক্ষ পর্যায় (গ্লুকোজ তৈরি)।',
          en: 'Occurs in chloroplasts, 2 stages: Light-dependent phase (ATP, NADPH₂) & Light-independent Calvin cycle (Glucose).',
          banglish: 'Chloroplast e ghote, 2 stage: Light phase (ATP, NADPH₂) ar Dark/Calvin cycle (Glucose).'
        },
        conceptDiagram: '',
        solvedDiagram: '',
        conceptSteps: {
          bn: [
            `<strong>সহজ ধারণা:</strong> সবুজ উদ্ভিদের পাতার ক্লোরোপ্লাস্ট হলো খাবার তৈরির রান্নাঘর! সূর্যের আলো ও ক্লোরোফিল ব্যবহার করে CO₂ আর পানি থেকে গ্লুকোজ (খাদ্য) ও অক্সিজেন (O₂) তৈরি হয়।`,
            `<strong>মূল পার্থক্য মনে রাখো:</strong> আলোক পর্যায়ে <strong>ATP ও NADPH₂</strong> তৈরি হয় (পানি ভেঙে O₂ বের হয়), আর অন্ধকার পর্যায়ে CO₂ বিজারিত হয়ে <strong>গ্লুকোজ (C₆H₁₂O₆)</strong> তৈরি হয়।`
          ],
          en: [
            `<strong>Simple Concept:</strong> Chloroplasts inside green leaves act like solar kitchens, turning CO₂ and water into glucose food and oxygen using sunlight.`,
            `<strong>Key 2-Stage Split:</strong> Light phase splits water to release <strong>O₂</strong> and make <strong>ATP + NADPH₂</strong>; Light-independent (Calvin) phase fixes CO₂ into <strong>Glucose (C₆H₁₂O₆)</strong>.`
          ],
          banglish: [
            `<strong>Sohoj Concept:</strong> Gacher patar chloroplast holo khabar bananor kitchen. Sunlight + chlorophyll diye CO₂ ar pani theke glucose ar O₂ banay.`,
            `<strong>2 Stage:</strong> Light phase e ATP/NADPH₂ ar O₂ hoy, ar Dark phase e CO₂ theke Glucose (C₆H₁₂O₆) hoy.`
          ]
        },
        hint1: { bn: 'হিন্ট: মনে রেখো সালোকসংশ্লেষণে নির্গত অক্সিজেনের (O₂) উৎস হলো পানি (H₂O), CO₂ নয়!', en: 'Hint: Remember that the O₂ released during photosynthesis comes from splitting water (H₂O), not CO₂!', banglish: 'Hint: O₂ ashe pani (H₂O) bhenge, CO₂ theke na!' },
        hint2: { bn: 'হিন্ট ২: বিক্রিয়াটি ক্লোরোপ্লাস্টে ঘটে এবং মূল উৎপাদ হলো গ্লুকোজ (C₆H₁₂O₆)।', en: 'Hint 2: Takes place in chloroplasts; primary product is Glucose (C₆H₁₂O₆).', banglish: 'Hint 2: Chloroplast e ghote, main product Glucose.' },
        explainWays: {
          simpler: { bn: '<strong>আরও সহজ করে:</strong> উদ্ভিদ নেয় CO₂ + পানি + সূর্যালোক → দেয় খাবার (গ্লুকোজ) + শ্বাস নেওয়ার অক্সিজেন (O₂)।', en: '<strong>Simpler:</strong> Plant inputs = CO₂ + water + sunlight. Outputs = glucose food + breathable O₂.', banglish: '<strong>Aro Sohoj:</strong> Input = CO₂ + pani + rod. Output = Glucose + Oxygen.' },
          example: { bn: '<strong>বাস্তব উদাহরণ:</strong> দিনের বেলায় গাছ সূর্যালোকে অক্সিজেন তৈরি করে, তাই সকালের রোদে গাছের পাতায় সালোকসংশ্লেষণের হার সবচেয়ে বেশি থাকে।', en: '<strong>Real Life Example:</strong> Green leaves release visible oxygen bubbles underwater in sunlight (Hydrilla experiment in SSC Biology!).', banglish: '<strong>Real Life Example:</strong> SSC Biology er Hydrilla experiment e roder niche oxygen bubble dekha jay.' },
          steps: { bn: '<strong>ধাপসমূহ:</strong> (১) ক্লোরোফিল আলো শোষণ, (২) পানি বিশ্লেষণ (O₂ মুক্ত), (৩) ATP/NADPH₂ তৈরি, (৪) CO₂ থেকে গ্লুকোজ।', en: '<strong>Steps:</strong> (1) Chlorophyll absorbs light, (2) Photolysis of water (O₂), (3) ATP/NADPH₂, (4) Glucose synthesis.', banglish: '<strong>Steps:</strong> (1) Light absorb, (2) Water split (O₂), (3) ATP, (4) Glucose.' },
          board: { bn: '<strong>বোর্ড ফরম্যাট:</strong> সমীকরণ <span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂</span> লিখে আলোক ও আলোক-নিরপেক্ষ পর্যায়ের ২টি মূল উৎপাদ উল্লেখ করলে পূর্ণ নম্বর পাবে।', en: '<strong>Board Format:</strong> Write the balanced equation <span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂</span> and state both light and dark phase products for full marks.', banglish: '<strong>Board Format:</strong> Balanced equation likhe Light + Dark phase products dile full marks.' }
        },
        solveSteps: {
          bn: [
            '<strong>১. বিক্রিয়া স্থান:</strong> সবুজ পাতার মেসোফিল টিস্যুর <strong>ক্লোরোপ্লাস্ট</strong>।',
            '<strong>২. সুষম সমীকরণ:</strong> <span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂</span> (সূর্যালোক ও ক্লোরোফিলের উপস্থিতিতে)।',
            '<strong>৩. পরীক্ষায় গুরুত্বপূর্ণ:</strong> নির্গত O₂ এর উৎস হলো <strong>পানি (H₂O)</strong>।'
          ],
          en: [
            '<strong>1. Site:</strong> <strong>Chloroplasts</strong> inside green leaf mesophyll cells.',
            '<strong>2. Balanced Equation:</strong> <span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂</span> (using sunlight & chlorophyll).',
            '<strong>3. Board MCQ Key:</strong> Released O₂ comes from <strong>water (H₂O)</strong> during photolysis.'
          ],
          banglish: [
            '<strong>1. Place:</strong> Green leaf er <strong>Chloroplast</strong>.',
            '<strong>2. Equation:</strong> <span class="mono">6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂</span>.',
            '<strong>3. MCQ Tip:</strong> O₂ ashe <strong>H₂O</strong> theke.'
          ]
        },
        mathCode: `SYLLABUS VERIFIER [BIOLOGY, CH. 4]\n6CO₂ + 12H₂O → C₆H₁₂O₆ + 6H₂O + 6O₂  |  Site: Chloroplast  [NCTB P.68 VERIFIED ✓]`,
        spoken: 'সবুজ উদ্ভিদের ক্লোরোপ্লাস্টে সূর্যালোক ও ক্লোরোফিলের উপস্থিতিতে কার্বন ডাই অক্সাইড ও পানি থেকে গ্লুকোজ ও অক্সিজেন তৈরি হয়।'
      };
    }

    if (
      forcedKind === 'ict' || s.includes('binary') || s.includes('বাইনারি') || /\bict\b/.test(s) ||
      s.includes('decimal') || s.includes('ডেসিমাল') || s.includes('দশমিক')
    ) {
      const nDec = Math.max(1, Math.min(255, Math.floor(nums[0] || 25)));
      const binAns = nDec.toString(2);
      const isUnseen = nDec !== 25;
      return {
        kind: 'ict',
        sourceKey: 'ict',
        chapterId: 'algebra',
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
      forcedKind === 'english' || s.includes('grammar') || s.includes('verb') || s.includes('tense') || s.includes('narration') ||
      s.includes('passive') || s.includes('voice') || s.includes('english') || s.includes('sentence')
    ) {
      return {
        kind: 'english',
        sourceKey: 'english',
        chapterId: 'algebra',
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
        chapterId: 'algebra',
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
        chapterId: 'force',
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
        chapterId: 'force',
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
        chapterId: 'force',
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
        chapterId: 'algebra',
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

  const DIAG_QS = [
    {
      chapterId: 'trig',
      tag: { bn: 'সাধারণ গণিত, ত্রিকোণমিতি', en: 'General Math, Trigonometry' },
      stem: { bn: 'একটি টাওয়ারের ছায়া ১৮ মিটার এবং উন্নতি কোণ ৩০° হলে উচ্চতা (h) কত?', en: 'A tower casts an 18 m shadow at 30° elevation. What is its height (h)?' },
      diagram: trigSvg(18, 30, null),
      options: { bn: ['৯ মিটার', '১০.৩৯ মিটার (18/√3)', '১৮√৩ মিটার', '৩৬ মিটার'], en: ['9 m', '10.39 m (18/√3)', '18√3 m', '36 m'] },
      correct: 1,
      demoPick: -1
    },
    {
      chapterId: 'accounting',
      tag: { bn: 'ব্যবসায় শিক্ষা, হিসাববিজ্ঞান (অ. ২)', en: 'Business Studies, Accounting (Ch. 2)' },
      stem: { bn: 'একটি প্রতিষ্ঠানের মোট সম্পদ ১,৫০,০০০ টাকা এবং দায় ৬০,০০০ টাকা হলে মালিকানাস্বত্ব (E) কত?', en: 'A business has Assets of Tk 150,000 and Liabilities of Tk 60,000. What is Owner’s Equity (E)?' },
      diagram: accountingSvg(150000, 60000, null),
      options: { bn: ['২,১০,০০০ টাকা', '৯০,০০০ টাকা', '৬০,০০০ টাকা', '১,২০,০০০ টাকা'], en: ['Tk 210,000', 'Tk 90,000', 'Tk 60,000', 'Tk 120,000'] },
      correct: 1,
      demoPick: 0
    },
    {
      chapterId: 'force',
      tag: { bn: 'বিজ্ঞান, পদার্থবিজ্ঞান (বল ও ঘর্ষণ)', en: 'Science, Physics (Force & Friction)' },
      stem: { bn: '৪ কেজি বস্তুর ওপর ২০ N বল ও ৪ N ঘর্ষণ থাকলে ত্বরণ (a) কত?', en: 'A 4 kg block is pushed with 20 N against 4 N friction. Find acceleration (a):' },
      diagram: forceSvg(4, 20, 4, null),
      options: { bn: ['৫ m/s²', '৪ m/s²', '৬ m/s²', '১৬ m/s²'], en: ['5 m/s²', '4 m/s²', '6 m/s²', '16 m/s²'] },
      correct: 1,
      demoPick: 1
    }
  ];

  function buildDefaultProjects() {
    const pTrig = analyzeProblem('ছায়া 25 মিটার আর উন্নতি কোণ 45 ডিগ্রি হলে টাওয়ারের উচ্চতা কত?', 'trig');
    const pAcc = analyzeProblem('Assets 150000 and Liabilities 60000 find Owner Equity', 'accounting');
    const pIct = analyzeProblem('Convert decimal 25 to binary in ICT', 'ict');
    const pForce = analyzeProblem('A 6 kg block has 36 N push and 6 N friction. What is the acceleration?', 'force');
    return [
      {
        id: 'proj-math',
        lang: 'bn',
        icon: '📐',
        exam: 'SSC',
        group: 'General',
        style: 'concept_first',
        name: 'SSC গণিত, ত্রিকোণমিতি',
        subject: 'SSC General Math',
        goal: 'আগে কনসেপ্ট ও হিন্ট, পরে প্র্যাকটিস',
        messages: [
          { role: 'user', via: 'voice', lang: 'bn', text: 'ভাই, বইয়ের বাইরের একটা অংক। ছায়া ২৫ মিটার আর উন্নতি কোণ ৪৫° হলে টাওয়ারের উচ্চতা কত?' },
          { role: 'ai', mode: 'ask_choice', lang: 'bn', problem: pTrig }
        ]
      },
      {
        id: 'proj-ict',
        lang: 'bn',
        icon: '💻',
        exam: 'SSC',
        group: 'General',
        style: 'concept_first',
        name: 'SSC ICT, বাইনারি (General)',
        subject: 'SSC ICT (General Subject)',
        goal: 'সকল বিভাগের আবশ্যিক বিষয়, সংখ্যা পদ্ধতি',
        messages: [
          { role: 'user', via: 'text', lang: 'bn', text: 'দশমিক ২৫ কে কীভাবে বাইনারি (Binary) সংখ্যায় রূপান্তর করব?' },
          { role: 'ai', mode: 'ask_choice', lang: 'bn', problem: pIct }
        ]
      },
      {
        id: 'proj-acc',
        lang: 'en',
        icon: '📒',
        exam: 'SSC',
        group: 'Business',
        style: 'concept_first',
        name: 'SSC Accounting, Equation',
        subject: 'SSC Accounting (Commerce)',
        goal: 'Concept & hints first, A = L + E',
        messages: [
          { role: 'user', via: 'text', lang: 'en', text: 'A shop has total Assets of Tk 150,000 and Liabilities of Tk 60,000. How do I find Owner’s Equity?' },
          { role: 'ai', mode: 'ask_choice', lang: 'en', problem: pAcc }
        ]
      },
      {
        id: 'proj-phys',
        lang: 'en',
        icon: '⚡',
        exam: 'SSC',
        group: 'Science',
        style: 'step_by_step',
        name: 'SSC Physics, Force',
        subject: 'SSC Physics',
        goal: 'Step by step, Friction & F = ma',
        messages: [
          { role: 'user', via: 'text', lang: 'en', text: 'A 6 kg block has 36 N push and 6 N friction. What is the acceleration?' },
          { role: 'ai', mode: 'ask_choice', lang: 'en', problem: pForce }
        ]
      },
      {
        id: 'proj-plan',
        lang: 'bn',
        icon: '🎯',
        exam: 'SSC',
        group: 'All Groups',
        style: 'board_exam',
        name: 'বোর্ড এক্সাম প্ল্যান',
        subject: 'Adaptive Study Coach',
        goal: 'জেনারেল ও বিভাগীয় বিষয়ের স্টাডি প্ল্যান',
        messages: [
          { role: 'user', via: 'text', lang: 'bn', text: 'আজ পরীক্ষার জন্য আমার কোন অধ্যায়টা আগে পড়া উচিত?' },
          { role: 'ai', mode: 'plan', lang: 'bn' }
        ]
      }
    ];
  }

  let state = {
    lang: 'bn',
    view: 'welcome',
    profileKey: 'arad',
    selectedClass: 'ssc_sci',
    selectedSubjects: ['math', 'accounting'],
    diagIdx: 0,
    diagPicks: {},
    diagLangs: {},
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
    reportSeg: 'parent',
    parentCh: 'whatsapp',
    moreSeg: 'plus',
    selectedMfs: 'bkash',
    phoneMode: false,
    recordMode: false,
    activePlanLabel: '',
    projDraft: { exam: 'SSC', group: 'Business', subject: 'Accounting', style: 'concept_first' },
    chapters: JSON.parse(JSON.stringify(PROFILES.arad.chapters)),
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
      ? `"${pr.name}" প্রজেক্টটি মুছে ফেলবে?`
      : `Delete project "${pr.name}"?`;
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
  state.projects = buildDefaultProjects();
  state.pendingProblem = state.projects[0].messages[1].problem;

  let activeRec = null;
  let simTimer = null;
  let splashTimer = null;

  function t() { return I18N[state.lang]; }
  function prof() { return PROFILES[state.profileKey]; }
  function readiness() { return Math.round(state.chapters.reduce((a, c) => a + c.mastery, 0) / state.chapters.length); }
  function predictedGpa(scoreVal = readiness()) { return Math.min(5.0, +(2.2 + (scoreVal / 100) * 2.8).toFixed(2)); }
  function targetGpa(gpaVal = predictedGpa()) { return Math.min(5.0, +(gpaVal + 0.55).toFixed(2)); }
  function tone(score) { return score < 55 ? '#D97706' : score < 75 ? '#1D4ED8' : '#16A34A'; }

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
    state.view = view;
    stopVoice();
    render();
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
      en: ['Reading your BKT mastery…', 'Generating fresh numbers…', 'Crafting adaptive practice…'],
      bn: ['তোমার BKT প্রোফাইল দেখছি…', 'নতুন সংখ্যা তৈরি করছি…', 'প্র্যাকটিস প্রশ্ন সাজাচ্ছি…'],
      banglish: ['Tomar BKT profile dekhchi…', 'Notun number banachhi…', 'Practice card sajachhi…']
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
                      <stop offset="1" stop-color="#1D4ED8"/>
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
      if (th) th.scrollTop = th.scrollHeight;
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

  function activatePillar(pillar, forcedLang = null) {
    state.activePillar = pillar;
    const proj = activeProj();
    const weakest = [...state.chapters].sort((a, b) => a.mastery - b.mastery)[0];
    const openLang = forcedLang || proj.lang || state.lang;

    if (pillar === 'practice') {
      const variant = generatePracticeVariant(proj.id === 'proj-acc' ? 'accounting' : weakest.id);
      appendAiMessage({
        role: 'ai',
        mode: 'practice',
        variant,
        solved: false,
        adaptiveBanner: weakest,
        lang: openLang
      }, 'practice');
      return;
    }

    if (pillar === 'cq') {
      const cq = CQ_ITEMS[state.cqIndex % CQ_ITEMS.length];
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
      const targetProb = state.pendingProblem && state.pendingProblem.answer !== null
        ? state.pendingProblem
        : analyzeProblem(proj.id === 'proj-acc' ? 'Assets 150000 Liabilities 60000' : 'ছায়া 25 মিটার কোণ 45 ডিগ্রি উচ্চতা কত?', proj.id === 'proj-acc' ? 'accounting' : weakest.id);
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

    renderChat();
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
      appendAiMessage({ role: 'ai', mode: 'attempt_eval', ok: true, guess, problem: prob, boost, lang: msgLang });
      return;
    }

    state.wrongAttempts += 1;
    state.awaitingAttempt = true;
    appendAiMessage({
      role: 'ai',
      mode: 'attempt_eval',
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

  function sendChatMessage(rawText, via = 'text', forcedKind = null) {
    const text = (rawText || '').trim();
    if (!text) return;
    const lower = normalizeDigits(text).toLowerCase();
    const proj = activeProj();
    const msgLang = detectMessageLang(text, state.lang);

    if (state.pendingProblem && !forcedKind) {
      if (
        lower.includes('concept') || lower.includes('way') || lower.includes('niyom') || lower.includes('bujhao') ||
        lower.includes('কনসেপ্ট') || lower.includes('নিয়ম') || lower.includes('বুঝিয়ে')
      ) {
        triggerSocraticBranch('concept', state.pendingProblem, msgLang);
        return;
      }
      if (lower.includes('hint') || lower.includes('হিন্ট')) {
        triggerSocraticBranch('hint2', state.pendingProblem, msgLang);
        return;
      }
      if (
        lower.includes('solve') || lower.includes('full') || lower.includes('puro') || lower.includes('kore dao') ||
        lower.includes('সলভ') || lower.includes('পুরো উত্তর') || lower.includes('উত্তর দাও')
      ) {
        triggerSocraticBranch('solve', state.pendingProblem, msgLang);
        return;
      }
      if (
        lower.includes('more') || lower.includes('similar') || lower.includes('arekta') || lower.includes('notun') ||
        lower.includes('আরও') || lower.includes('নতুন প্রবলেম')
      ) {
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
      forcedKind === 'plan' || lower.includes('plan') || lower.includes('প্ল্যান') ||
      lower.includes('পড়া উচিত') || lower.includes('pora uchit') || lower.includes('ki porbo')
    ) {
      proj.messages.push({ role: 'user', via, lang: msgLang, text });
      appendAiMessage({ role: 'ai', mode: 'plan', lang: msgLang });
      return;
    }

    proj.messages.push({ role: 'user', via, lang: msgLang, text });
    const analyzed = analyzeProblem(text, forcedKind);
    state.pendingProblem = analyzed;
    state.awaitingAttempt = false;
    state.wrongAttempts = 0;

    if (analyzed.isLowConfidence) {
      appendAiMessage({ role: 'ai', mode: 'ask_choice', problem: analyzed, lang: msgLang }, 'ask_choice');
    } else if (proj.style === 'step_by_step' || proj.style === 'board_exam') {
      const miniCheck = generatePracticeVariant(analyzed.kind);
      appendAiMessage({ role: 'ai', mode: 'solution', problem: analyzed, miniCheck, miniSolved: false, lang: msgLang, reported: false, activeWay: '' });
    } else if (proj.style === 'practice_first') {
      const variant = generatePracticeVariant(analyzed.kind);
      appendAiMessage({ role: 'ai', mode: 'practice', variant, solved: false, lang: msgLang });
    } else {
      appendAiMessage({ role: 'ai', mode: 'ask_choice', problem: analyzed, lang: msgLang }, 'ask_choice');
    }
  }

  function stopVoice() {
    state.voiceListening = false;
    state.dictating = false;
    if (simTimer) { clearTimeout(simTimer); simTimer = null; }
    if (activeRec) { try { activeRec.stop(); } catch (_) {} activeRec = null; }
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

  function runVoiceSample(kind) {
    stopVoice();
    const samples = {
      trig: { bn: 'ছায়া ২৫ মিটার আর উন্নতি কোণ ৪৫° হলে টাওয়ারের উচ্চতা কত?', en: 'Shadow is 25m and angle of elevation is 45°. Find the tower height.' },
      accounting: { bn: 'সম্পদ ১,৫০,০০০ টাকা এবং দায় ৬০,০০০ টাকা হলে মালিকানাস্বত্ব কত?', en: 'Assets are Tk 150,000 and Liabilities are Tk 60,000. Find Owner Equity.' },
      force: { bn: '৬ কেজি বস্তুতে ৩৬ N বল আর ৬ N ঘর্ষণ থাকলে ত্বরণ কত?', en: 'A 6 kg block has 36 N push and 6 N friction. Find acceleration.' }
    };
    const spokenQ = (samples[kind] || samples.trig)[state.lang];
    state.voiceListening = true;
    state.voiceStatusOverride = t().voiceListening;
    renderVoiceOverlay();

    simTimer = setTimeout(() => {
      state.voiceListening = false;
      state.voiceStatusOverride = t().voiceHeard(spokenQ.slice(0, 48) + '…');
      renderVoiceOverlay();
      setTimeout(() => {
        state.liveVoiceOpen = false;
        state.voiceStatusOverride = '';
        renderVoiceOverlay();
        sendChatMessage(spokenQ, 'voice', kind);
      }, 600);
    }, 1050);
  }

  function startMic(mode) {
    if (state.voiceListening || state.dictating) {
      stopVoice(); renderChat(); renderVoiceOverlay(); return;
    }
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      if (mode === 'live') runVoiceSample('trig');
      else {
        const inp = document.getElementById('inpTextDoubt');
        inp.value = state.lang === 'bn' ? 'সম্পদ ২,০০,০০০ টাকা আর দায় ৭৫,০০০ টাকা হলে মালিকানাস্বত্ব কত?' : 'Assets 200000 and Liabilities 75000 find Owner Equity';
        inp.focus();
      }
      return;
    }
    try {
      const rec = new SpeechRec();
      activeRec = rec;
      rec.lang = state.lang === 'bn' ? 'bn-BD' : 'en-US';
      rec.interimResults = true;
      if (mode === 'live') { state.voiceListening = true; state.voiceStatusOverride = t().voiceListening; renderVoiceOverlay(); }
      else { state.dictating = true; renderChat(); }

      let finalTxt = '';
      rec.onresult = (ev) => {
        finalTxt = Array.from(ev.results).map((r) => r[0].transcript).join(' ');
        if (mode === 'live') { state.voiceStatusOverride = t().voiceHeard(finalTxt); renderVoiceOverlay(); }
        else { const inp = document.getElementById('inpTextDoubt'); if (inp) inp.value = finalTxt; }
      };
      rec.onerror = () => {
        stopVoice();
        if (mode === 'live') runVoiceSample('trig');
        else renderChat();
      };
      rec.onend = () => {
        stopVoice();
        if (mode === 'live') {
          if (finalTxt.trim()) { state.liveVoiceOpen = false; state.voiceStatusOverride = ''; renderVoiceOverlay(); sendChatMessage(finalTxt.trim(), 'voice'); }
          else renderVoiceOverlay();
        } else renderChat();
      };
      rec.start();
    } catch (_) {
      if (mode === 'live') runVoiceSample('trig');
    }
  }

  function renderTopAndNav() {
    const tr = t();
    const l = state.lang;
    const p = prof();
    document.body.classList.toggle('lang-en', l === 'en');
    document.documentElement.lang = l;

    const clsObj = CLASS_OPTIONS.find((c) => c.id === state.selectedClass) || CLASS_OPTIONS[0];
    const subLabels = state.selectedSubjects.map((sid) => (SUBJECT_OPTIONS.find((s) => s.id === sid) || SUBJECT_OPTIONS[0]).label[l]);

    document.getElementById('brandTitle').textContent = tr.brandName;
    document.getElementById('brandTag').textContent = tr.brandTag;
    document.getElementById('streakVal').textContent = p.streak;

    document.getElementById('sbBrandTitle').textContent = tr.brandName;
    document.getElementById('sbBrandTag').textContent = tr.brandTag;
    document.getElementById('sbNewProjLabel').textContent = l === 'bn' ? '+ নতুন অধ্যায় / প্রজেক্ট' : '+ New Chapter / Project';
    document.getElementById('sbWorkspaceHeader').textContent = l === 'bn' ? 'ওয়ার্কস্পেস' : 'Workspace';
    document.getElementById('sbNavHome').textContent = l === 'bn' ? 'হোম ও ডেইলি প্ল্যান' : 'Home & Daily Plan';
    document.getElementById('sbNavChat').textContent = l === 'bn' ? 'অ্যাডাপ্টিভ চ্যাট ও ভয়েস' : 'Adaptive Chat & Voice';
    document.getElementById('sbNavReports').textContent = l === 'bn' ? 'ফ্যামিলি, কোচিং ও Org' : 'Family, Coaching & Org';
    document.getElementById('sbNavMore').textContent = l === 'bn' ? 'ট্রায়াল, প্ল্যান ও AI' : 'Trial, Plans & AI';
    document.getElementById('sbProjHeader').textContent = l === 'bn' ? 'আমার স্টাডি প্রজেক্টসমূহ' : 'Study Projects';
    document.getElementById('sbUserName').textContent = p.fullName[l];
    document.getElementById('sbUserSub').textContent = l === 'bn' ? `${clsObj.label.bn}, প্রাইভেট স্পেস` : `${clsObj.label.en}, Private Space`;
    document.getElementById('sbStreakVal').textContent = p.streak;
    document.getElementById('sbAvatarChar').textContent = p.name[l].slice(0, 1);

    const webClassPill = document.getElementById('webClassPill');
    if (webClassPill) webClassPill.textContent = `${clsObj.label[l]}, ${subLabels.join(', ')}`;

    document.querySelectorAll('#sbMainNav .sb-item').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.view === state.view);
    });

    const sbProjList = document.getElementById('sbProjectList');
    const canDel = state.projects.length > 1;
    sbProjList.innerHTML = state.projects.map((pr) => `
      <div class="sb-proj-row">
        <button type="button" class="sb-item sb-item--proj ${state.view === 'voice' && pr.id === state.activeProjectId ? 'active' : ''}" data-sb-proj="${pr.id}">
          <span class="sb-item-left"><span>${pr.icon}</span><span>${esc(pr.name)}</span></span>
          <span class="sb-count">${pr.messages.length}</span>
        </button>
        ${canDel ? `<button type="button" class="sb-del-btn" data-del-proj="${pr.id}" title="${l === 'bn' ? 'প্রজেক্ট মুছো' : 'Delete project'}" aria-label="Delete project">✕</button>` : ''}
      </div>
    `).join('');
    sbProjList.querySelectorAll('[data-sb-proj]').forEach((btn) => {
      btn.addEventListener('click', () => { state.activeProjectId = btn.dataset.sbProj; go('voice'); });
    });
    sbProjList.querySelectorAll('[data-del-proj]').forEach((btn) => {
      btn.addEventListener('click', (e) => { e.stopPropagation(); deleteProject(btn.dataset.delProj); });
    });

    const viewTitles = {
      welcome: l === 'bn' ? 'বন্ধু, স্বাগতম' : 'Bondhu, Welcome',
      diag: l === 'bn' ? '৩ প্রশ্নের কুইক ডায়াগনস্টিক' : '3 Question Quick Check',
      home: l === 'bn' ? 'হোম ও ডেইলি প্ল্যান' : 'Home & Daily Plan',
      voice: `${activeProj().icon} ${activeProj().name}`,
      reports: l === 'bn' ? 'ফ্যামিলি ও কোচিং পোর্টাল' : 'Family & Coaching Portals',
      more: l === 'bn' ? '৭ দিনের ট্রায়াল, প্ল্যান ও AI' : '7 Day Trial, Plans & AI'
    };
    document.getElementById('webViewTitle').textContent = viewTitles[state.view] || tr.brandName;

    document.getElementById('btnLangBn').classList.toggle('active', l === 'bn');
    document.getElementById('btnLangEn').classList.toggle('active', l === 'en');

    const showNav = !['welcome', 'diag'].includes(state.view);
    document.getElementById('bottomNav').classList.toggle('hidden', !showNav);

    document.getElementById('lblTabHome').textContent = tr.tabHome;
    document.getElementById('lblTabVoice').textContent = tr.tabVoice;
    document.getElementById('lblTabReports').textContent = tr.tabReports;
    document.getElementById('lblTabMore').textContent = tr.tabMore;

    document.querySelectorAll('.bnav-btn').forEach((b) => b.classList.toggle('active', b.dataset.view === state.view));
    document.querySelectorAll('.screen').forEach((s) => s.classList.toggle('active', s.id === 'screen-' + state.view));
  }

  function renderWelcome() {
    const tr = t();
    const l = state.lang;
    document.getElementById('wTaglinePill').textContent = l === 'bn' ? '✦ বন্ধু বোঝে তোমাকে' : '✦ Bondhu understands you';
    document.getElementById('wTitle').textContent = tr.welcomeTitle;
    document.getElementById('wSub').textContent = tr.welcomeSub;
    document.getElementById('wChooseLang').textContent = tr.chooseLang;
    document.getElementById('wClassLabel').textContent = l === 'bn' ? 'শ্রেণি ও বিভাগ নির্বাচন করো' : 'Select Your Class & Group';
    document.getElementById('wFocusLabel').textContent = l === 'bn' ? 'ফোকাস বিষয় বেছে নাও (জেনারেল, বিজ্ঞান বা ব্যবসায় শিক্ষা)' : 'Choose Focus Subjects (General, Science or Business Studies)';
    document.getElementById('wPrivateNote').textContent = tr.privateNote;
    document.getElementById('btnStartApp').textContent = tr.startBtn;
    document.getElementById('btnSkipHome').textContent = tr.skipBtn;
    document.getElementById('btnJumpChat').textContent = tr.jumpChat;
    document.getElementById('cardLangBn').classList.toggle('selected', l === 'bn');
    document.getElementById('cardLangEn').classList.toggle('selected', l === 'en');

    const classWrap = document.getElementById('wClassChips');
    classWrap.innerHTML = CLASS_OPTIONS.map((c) => {
      const active = c.id === state.selectedClass;
      return `<button type="button" class="mini-pill mini-pill--btn ${active ? 'mini-pill--active' : ''}" data-pick-class="${c.id}"><span>${active ? '●' : '○'}</span><span>${c.label[l]}</span></button>`;
    }).join('');
    classWrap.querySelectorAll('[data-pick-class]').forEach((b) => {
      b.addEventListener('click', () => {
        state.selectedClass = b.dataset.pickClass;
        if (state.selectedClass.includes('com')) state.selectedSubjects = ['accounting', 'finance', 'math'];
        else if (state.selectedClass.includes('hum')) state.selectedSubjects = ['english', 'math'];
        else state.selectedSubjects = ['math', 'physics'];
        render();
      });
    });

    const subWrap = document.getElementById('wFocusChips');
    subWrap.innerHTML = SUBJECT_OPTIONS.map((s) => {
      const picked = state.selectedSubjects.includes(s.id);
      return `<button type="button" class="mini-pill mini-pill--btn ${picked ? 'mini-pill--sub-active' : ''}" data-toggle-sub="${s.id}"><span>${picked ? '✓' : '+'}</span><span>${s.label[l]}</span></button>`;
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
    const q = DIAG_QS[state.diagIdx];
    if (state.view === 'diag' && !state.diagLangs[state.diagIdx]) state.diagLangs[state.diagIdx] = state.lang;
    const l = state.diagLangs[state.diagIdx] || state.lang;
    document.getElementById('diagBarFill').style.width = `${((state.diagIdx + 1) / DIAG_QS.length) * 100}%`;
    document.getElementById('diagCounter').textContent = `${state.diagIdx + 1} / ${DIAG_QS.length}`;
    document.getElementById('btnDiagDemo').textContent = tr.diagDemoFill;

    const picked = state.diagPicks[state.diagIdx];
    const opts = q.options[l].map((label, idx) => `
      <button type="button" class="choice-btn ${picked === idx ? 'selected' : ''}" data-pick="${idx}">
        <span>${label}</span><span style="opacity:0.55;">${picked === idx ? '●' : '○'}</span>
      </button>`).join('');

    const idkLbl = l === 'bn' ? '🤷 জানি না (অনুমান না করে দুর্বল টপিক হিসেবে মার্ক করো)' : '🤷 I don’t know yet (mark honestly as weak topic for BKT)';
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
    document.getElementById('btnDiagNext').textContent = state.diagIdx === DIAG_QS.length - 1 ? tr.diagFinish : tr.diagNext;
  }

  function finishDiagnostic() {
    DIAG_QS.forEach((q, idx) => {
      const ch = state.chapters.find((c) => c.id === q.chapterId);
      if (!ch) return;
      const pick = state.diagPicks[idx] !== undefined ? state.diagPicks[idx] : q.demoPick;
      ch.mastery = pick === q.correct ? Math.max(ch.mastery, 78) : (pick === -1 ? 36 : (q.chapterId === 'trig' ? 38 : 48));
    });
    go('home');
  }

  function renderHome() {
    const tr = t();
    const p = prof();
    const score = readiness();
    const clsObj = CLASS_OPTIONS.find((c) => c.id === state.selectedClass) || CLASS_OPTIONS[0];

    document.getElementById('homeHeroBadge').textContent = `${clsObj.label.en.toUpperCase()}, ADAPTIVE MASTERY`;
    document.getElementById('homeGreeting').textContent = tr.homeHello(p.name[state.lang]);
    document.getElementById('homeSub').textContent = tr.homeSub;
    document.getElementById('homeRingVal').textContent = `${score}%`;
    document.getElementById('homeRingLbl').textContent = tr.readinessLabel;
    const circ = 2 * Math.PI * 36;
    const ring = document.getElementById('homeRingCircle');
    ring.style.strokeDasharray = `${circ}`;
    ring.style.strokeDashoffset = `${circ * (1 - score / 100)}`;

    const gpaNow = predictedGpa(score);
    const gpaGoal = targetGpa(gpaNow);
    const isBnHome = state.lang === 'bn';
    document.getElementById('lblExamCount').textContent = isBnHome ? '📅 পরীক্ষার কাউন্টডাউন' : '📅 Exam Countdown';
    document.getElementById('valExamCount').textContent = isBnHome ? '১৮ দিন বাকি (প্রি-টেস্ট)' : '18 Days to Pre-Test';
    document.getElementById('lblPredGpa').textContent = isBnHome ? '📈 সম্ভাব্য বোর্ড GPA' : '📈 Predicted Board GPA';
    document.getElementById('valPredGpa').textContent = `${gpaNow.toFixed(2)} → ${gpaGoal.toFixed(2)}`;
    document.getElementById('subPredGpa').textContent = isBnHome ? 'প্রতিটি অধ্যায় আয়ত্ত করলে লাইভ আপডেট হয়' : 'Updates live as you master weak topics';
    document.getElementById('lblMockCta').textContent = isBnHome ? '৩ মিনিটের স্মার্ট মক টেস্ট দাও →' : 'Take 3 Min Weak-Spot Sprint →';
    document.getElementById('subMockCta').textContent = isBnHome ? 'ভুল ট্যাপ বদলানো যায়, ভুলে নতুন সংখ্যায় রি-টেস্ট' : 'Change taps freely, Re-test mistakes with fresh numbers';

    document.getElementById('vbTitle').textContent = tr.voiceBannerTitle;
    document.getElementById('vbSub').textContent = tr.voiceBannerSub;
    document.getElementById('planHeading').textContent = tr.planTitle;
    document.getElementById('weakHeading').textContent = tr.weakTitle;
    document.getElementById('weakHint').textContent = tr.weakHint;

    const sorted = [...state.chapters].sort((a, b) => a.mastery - b.mastery);

    document.getElementById('homePlanList').innerHTML = sorted.slice(0, 3).map((ch, i) => `
      <div class="plan-row ${i === 0 ? 'plan-row--hot' : ''}" data-open-proj="${ch.projectId}">
        <div>
          <strong style="font-size:13.5px;display:block;color:#071429;">${i + 1}. ${ch.name[state.lang]}</strong>
          <span style="font-size:12px;color:#334E6F;">${ch.skill[state.lang]}, <strong class="en" style="color:${tone(ch.mastery)};">${ch.mastery}%</strong></span>
        </div>
      </div>`).join('');

    document.getElementById('homeHeatList').innerHTML = sorted.map((ch) => `
      <div class="heat-row" data-open-proj="${ch.projectId}">
        <div class="heat-label-line"><span>${ch.name[state.lang]}</span><span class="en" style="color:${tone(ch.mastery)};">${ch.mastery}%</span></div>
        <div class="meter"><div class="meter-fill" style="width:${ch.mastery}%;background:${tone(ch.mastery)};"></div></div>
      </div>`).join('');

    document.querySelectorAll('[data-open-proj]').forEach((el) => {
      el.addEventListener('click', () => { state.activeProjectId = el.dataset.openProj || 'proj-math'; go('voice'); });
    });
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
        <div style="font-size:11px;font-weight:700;color:#46616A;margin-bottom:5px;">${isBn ? 'আমার মতো করে বোঝাও:' : 'Explain it my way:'}</div>
        <div class="explain-way-bar">
          ${ways.map((w) => `<button type="button" class="explain-way-btn ${msg.activeWay === w.k ? 'active' : ''}" data-way-idx="${msgIdx}" data-way-key="${w.k}">${w.lbl}</button>`).join('')}
        </div>
      </div>
      ${activeBox}`;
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
          <span class="en" style="font-size:10.5px;opacity:0.75;">▾</span>
        </summary>
        <div class="reasoning-steps">
          <div>1. <strong>Question Classifier:</strong> ${prob.archetype[msgLang] || prob.archetype.en}</div>
          <div>2. <strong>Verification:</strong> ${prob.isUnseen ? 'Dynamic first principles math verified in code' : 'NCTB syllabus grounded & verified'}</div>
          <div>3. <strong>Pedagogy:</strong> Hint first Socratic mentor, Clickable book and test paper sources</div>
        </div>
      </details>`;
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
        ? `<p style="margin:0;font-size:13.5px;">Tomar live BKT profile dekhe ajke ei 2 ta weak topic age pora best hobe:</p>
           <p style="margin:0;font-size:13px;"><strong>1. ${top.name.en} (${top.mastery}%)</strong>, 10 min (${top.skill.en})<br/><strong>2. ${second.name.en} (${second.mastery}%)</strong>, 10 min (${second.skill.en})</p>`
        : (uiLang === 'bn'
          ? `<p style="margin:0;font-size:13.5px;">তোমার লাইভ BKT প্রোফাইল অনুযায়ী আজ এই ২টি দুর্বল অধ্যায় আগে পড়া উচিত:</p>
             <p style="margin:0;font-size:13px;"><strong>১. ${top.name.bn} (${top.mastery}%)</strong>, ১০ মি. (${top.skill.bn})<br/><strong>২. ${second.name.bn} (${second.mastery}%)</strong>, ১০ মি. (${second.skill.bn})</p>`
          : `<p style="margin:0;font-size:13.5px;">Based on your live BKT mastery map, prioritize these 2 weak topics today:</p>
             <p style="margin:0;font-size:13px;"><strong>1. ${top.name.en} (${top.mastery}%)</strong>, 10 min (${top.skill.en})<br/><strong>2. ${second.name.en} (${second.mastery}%)</strong>, 10 min (${second.skill.en})</p>`);
      return `${body}<div class="verified-code">BKT PRIORITY QUEUE → #1 ${top.name.en} (${top.mastery}%), #2 ${second.name.en} (${second.mastery}%)</div><div>${sourceBtnHtml(top.id, l)}</div>`;
    }

    if (msg.mode === 'ask_choice') {
      const p = msg.problem;
      if (p.isLowConfidence) {
        const guardTitle = isBanglish
          ? 'Ami ei question tar exact boi er page sure na (Confidence Guardrail)'
          : (uiLang === 'bn' ? 'আমি এই প্রশ্নটির বইয়ের নির্ভুল পৃষ্ঠা নিশ্চিত নই (Confidence Guardrail)' : 'I am not 100% sure of the exact textbook source yet (Confidence Guardrail)');
        const guardDesc = isBanglish
          ? 'Bhul answer ba fake book citation na diye Bondhu eta Teacher Review Queue te pathanor option rakhse. Tumi chhaile niche tap kore teacher er kache pathao, ba Physics (Ohm’s Law V=IR, Force F=ma), Chemistry (Bonding), Biology (Photosynthesis), Math, English ba Accounting er question jiggesh koro!'
          : (uiLang === 'bn' ? 'ভুল বা অনুমাননির্ভর উত্তর না দিয়ে বন্ধু এটি শিক্ষক রিভিউ কিউতে পাঠানোর অপশন রাখছে। তুমি চাইলে নিচের বাটনে চাপ দিয়ে শিক্ষকের কাছে পাঠাও, অথবা পদার্থবিজ্ঞান (ওহমের সূত্র, বল, গতি, আলো), রসায়ন, জীববিজ্ঞান, গণিত, ইংরেজি বা হিসাববিজ্ঞানের যেকোনো প্রশ্ন করো!' : 'Rather than guessing or showing a fake citation, Bondhu refuses to invent an answer and queues it for a Teacher Reviewer within 24h. Try verified Science (Ohm’s Law, Force, Optics, Chemistry Bonding, Biology Photosynthesis), Math, English Grammar, or Commerce Accounting!');
        return `
          <div class="eval-verdict eval-verdict--fix">
            <strong>🛡️ ${guardTitle}</strong><br/>
            ${guardDesc}
          </div>
          <div class="socratic-choice-row">
            <button type="button" class="socratic-btn socratic-btn--solid" data-report-idx="${msgIdx}">🚩 ${uiLang === 'bn' ? 'শিক্ষক রিভিউ কিউতে পাঠাও (২৪ ঘণ্টা)' : 'Send to Teacher Review Queue (<24h)'}</button>
          </div>
          ${msg.reported ? `<div class="report-escalation-box">🛡️ ${uiLang === 'bn' ? 'ধন্যবাদ! প্রশ্নটি টিচার ভেরিফিকেশন কিউতে পাঠানো হয়েছে (২৪ ঘণ্টার মধ্যে যাচাই হবে)।' : 'Queued for Teacher Verification (reviewed within 24h).'}</div>` : ''}`;
      }
      const askTxt = isBanglish
        ? `Pattern ta dhore felsi. Eta <strong>${p.archetype.banglish}</strong> er problem. ${p.isUnseen ? '(Boi e exact eta na thakleo amar AI concept theke niyom ta chine nise.)' : ''}<br/><br/>Age bolo ${prof().name.en}, tumi ki <strong>prothome concept ar korar niyom</strong> bujhe nije try korba, naki ami <strong>4 step e puro answer</strong> solve kore dibo?`
        : (uiLang === 'bn'
          ? `আমি প্যাটার্নটা ধরে ফেলেছি। এটি <strong>${p.archetype.bn}</strong> কনসেপ্টের প্রশ্ন। ${p.isUnseen ? '(বইয়ে হুবহু না থাকলেও আমার AI নিয়মটা চিনতে পেরেছে।)' : ''}<br/><br/>আগে বলো, তুমি কি <strong>প্রথমে কনসেপ্ট ও করার নিয়ম</strong> বুঝে নিজে চেষ্টা করতে চাও, নাকি আমি <strong>৪ ধাপে পুরো উত্তরটা সলভ</strong> করে দেব?`
          : `I matched the concept pattern. This is a <strong>${p.archetype.en}</strong> problem. ${p.isUnseen ? '(Not verbatim in the book, so I adapted from first principles.)' : ''}<br/><br/>Before I give away the answer, do you want the <strong>Concept and Way first</strong> so you can try, or the <strong>Full 4 Step Solution</strong>?`);
      return `
        ${reasoningTraceHtml(p, l)}
        <p style="margin:0;font-size:13.5px;color:#071429;line-height:1.55;">${askTxt}</p>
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
        <div>${(p.conceptSteps[l] || p.conceptSteps.en).map((s) => `<p style="margin:0 0 6px;font-size:13.4px;color:#0B252E;">${s}</p>`).join('')}</div>
        ${explainWayHtml(p, msg, msgIdx, l)}
        <div class="proactive-box">
          <div style="font-size:12.5px;font-weight:700;color:#122c56;">✍️ ${tryPrompt}</div>
          <div class="socratic-choice-row">
            <button type="button" class="socratic-btn socratic-btn--solid" data-soc-act="solve" data-msg-idx="${msgIdx}">${sBtnTxt}</button>
          </div>
        </div>
        <div>${sourceBtnHtml(p.sourceKey, l, p.nctbRef[l] || p.nctbRef.en)}</div>`;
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
      } else {
        wrongDemo = `h = ${p.params.base}/2 = ${fmt(p.params.base / 2)}`;
        rightDemo = `tan ${p.params.angle}° = h/${p.params.base}, h = ${fmt(p.answer)}`;
        stemTxt = uiLang === 'bn' ? `ছায়া ${p.params.base} মিটার ও উন্নতি কোণ ${p.params.angle}° হলে উচ্চতা (h) কত?` : `Shadow = ${p.params.base} m and angle of elevation = ${p.params.angle}°. Find height (h):`;
      }
      const titleTxt = uiLang === 'bn'
        ? `✍️ <strong>Check My Answer (উত্তর যাচাই):</strong> নিচে তোমার হিসাব বা উত্তর লেখো। ভুল হলে উত্তর না বলে বন্ধু আগে তোমাকে হিন্ট দেবে:`
        : `✍️ <strong>Check My Answer:</strong> Submit your steps or answer below. If something is wrong, Bondhu gives a targeted hint first:`;
      return `
        <p style="margin:0;font-size:13.3px;color:#071429;">${titleTxt}</p>
        <div class="step-card"><strong>${stemTxt}</strong></div>
        <div style="font-size:11.5px;font-weight:700;color:#334E6F;">${uiLang === 'bn' ? 'দ্রুত ডেমো চেষ্টা করো (বা নিচে নিজের উত্তর লেখো):' : 'Try a quick sample submission (or type your own answer below):'}</div>
        <div class="socratic-choice-row">
          <button type="button" class="socratic-btn" data-eval-demo="${esc(wrongDemo)}" data-msg-idx="${msgIdx}">💡 ${uiLang === 'bn' ? 'ভুল চেষ্টা (হিন্ট দেখো)' : 'Wrong Try (See Guided Hints)'}: ${esc(wrongDemo)}</button>
          <button type="button" class="socratic-btn socratic-btn--solid" data-eval-demo="${esc(rightDemo)}" data-msg-idx="${msgIdx}">✓ ${uiLang === 'bn' ? 'সঠিক চেষ্টা টেস্ট' : 'Test Correct Try'}: ${esc(rightDemo)}</button>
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
          ${msg.boost ? `<div class="boost-pill">📈 BKT Progress: ${msg.boost.name[uiLang]} ${msg.boost.oldV}% → ${msg.boost.newV}% (+${msg.boost.newV - msg.boost.oldV}%)</div>` : ''}
          <div class="proactive-box">
            <div style="font-size:12.5px;font-weight:700;color:#122c56;">${nextPrompt}</div>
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
        <div style="font-size:12px;font-weight:700;color:#334E6F;">✍️ ${uiLang === 'bn' ? 'নতুন করে হিসাব করে নিচে চ্যাটে উত্তর লেখো, অথবা চাইলে পরের হিন্ট বা পুরো সমাধান নাও:' : 'Type your new try below, or request a stronger hint or full solution:'}</div>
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
      const h2 = isBanglish ? '2. Sutra o Ekok (Formula)' : (uiLang === 'bn' ? '২. সূত্র ও একক (Formula)' : '2. Formula & Units');
      const h3 = isBanglish ? '3. Step by Step Somadhan' : (uiLang === 'bn' ? '৩. উদাহরণ ও ধাপে ধাপে সমাধান' : '3. Worked Step by Step Example');
      const h4 = isBanglish ? '4. Ebar Tumi Cheshta Koro! (Check)' : (uiLang === 'bn' ? '৪. এবার তুমি চেষ্টা করো! (Check)' : '4. Now You Try! (Quick Check)');

      const miniOptsHtml = mc ? mc.opts.map((opt) => {
        const cls = msg.miniSolved && opt === mc.correctLabel ? 'correct' : (msg.miniWrong === opt ? 'wrong' : '');
        return `<button type="button" class="choice-btn ${cls}" style="padding:7px 10px;font-size:12px;" data-mini-idx="${msgIdx}" data-mini-opt="${esc(opt)}"><span>${esc(opt)}</span><span>${msg.miniSolved && opt === mc.correctLabel ? '✓' : ''}</span></button>`;
      }).join('') : '';

      return `
        ${reasoningTraceHtml(p, l)}
        <div class="four-step-stack">
          <div class="step-card">
            <div class="step-card-head">💡 ${h1}</div>
            <div>${(p.conceptSteps[l] || p.conceptSteps.en)[0]}</div>
          </div>

          <div class="step-card step-card--formula">
            <div class="step-card-head">📐 ${h2}</div>
            <div class="formula-highlight">${p.formulaExpr}</div>
            <div style="font-size:12px;color:#1E3354;">${p.formulaMeta[l] || p.formulaMeta.en}</div>
          </div>

          <div class="step-card">
            <div class="step-card-head">🪜 ${h3}</div>
            ${p.solvedDiagram ? `<div class="deco-visual" style="margin:6px 0;">${p.solvedDiagram}</div>` : ''}
            <div>${(p.solveSteps[l] || p.solveSteps.en).map((s) => `<div style="margin-bottom:4px;">${s}</div>`).join('')}</div>
            <div class="verified-code" style="margin-top:7px;">${p.mathCode}</div>
          </div>

          ${explainWayHtml(p, msg, msgIdx, l)}

          ${mc ? `
          <div class="check-box">
            <div class="step-card-head" style="margin-bottom:5px;">✍️ ${h4}</div>
            <div style="font-size:13px;font-weight:700;color:#071429;margin-bottom:8px;">${mc.stem[l] || mc.stem.en}</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">${miniOptsHtml}</div>
            ${msg.miniWrong && !msg.miniSolved ? `<div style="margin-top:7px;font-size:12px;font-weight:700;color:#B45309;">💡 ${mc.hint[l] || mc.hint.en}</div>` : ''}
            ${msg.boost ? `<div class="boost-pill">📈 ${uiLang === 'bn' ? 'সঠিক!' : 'Correct!'} ${msg.boost.name[uiLang]}: ${msg.boost.oldV}% → ${msg.boost.newV}% (+${msg.boost.newV - msg.boost.oldV}%)</div>` : ''}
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
        ${msg.reported ? `<div class="report-escalation-box">🛡️ ${uiLang === 'bn' ? 'ধন্যবাদ! প্রশ্নটি টিচার ভেরিফিকেশন কিউতে পাঠানো হয়েছে (২৪ ঘণ্টার মধ্যে রিভিউ)।' : 'Flagged for Teacher Verification Queue (reviewed within 24h).'}</div>` : ''}`;
    }

    if (msg.mode === 'practice') {
      const v = msg.variant;
      const optsHtml = v.opts.map((opt) => {
        const cls = msg.solved && opt === v.correctLabel ? 'correct' : (msg.wrongPick === opt ? 'wrong' : '');
        return `<button type="button" class="choice-btn ${cls}" style="padding:8px 11px;font-size:12.5px;" data-prac-idx="${msgIdx}" data-prac-opt="${esc(opt)}"><span>${esc(opt)}</span><span>${msg.solved && opt === v.correctLabel ? '✓' : ''}</span></button>`;
      }).join('');
      const adaptiveNote = msg.adaptiveBanner
        ? `<div style="font-size:11.5px;color:#B45309;font-weight:700;margin-bottom:5px;">🎯 ${uiLang === 'bn' ? `BKT দুর্বল টপিক টার্গেট: ${msg.adaptiveBanner.name.bn} (${msg.adaptiveBanner.mastery}%)` : `BKT Weak Topic Targeted: ${msg.adaptiveBanner.name.en} (${msg.adaptiveBanner.mastery}%)`}</div>`
        : `<div style="font-size:11.5px;font-weight:700;color:#1D4ED8;margin-bottom:4px;">✦ ${isBanglish ? 'Adaptive Generated Practice' : (uiLang === 'bn' ? 'অ্যাডাপ্টিভ প্র্যাকটিস (নতুন সংখ্যা)' : 'Adaptive Practice Variant (Fresh Numbers)')}</div>`;
      return `
        <div class="check-box">
          ${adaptiveNote}
          <div style="font-size:13.5px;font-weight:700;color:#071429;margin-bottom:9px;">${v.stem[l] || v.stem.en}</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">${optsHtml}</div>
          ${msg.wrongPick && !msg.solved ? `<div style="margin-top:8px;padding:7px 10px;background:#FFFBEB;border:1px solid #FCD34D;border-radius:9px;font-size:12px;font-weight:700;color:#78350F;">💡 ${v.hint[l] || v.hint.en}</div>` : ''}
          ${msg.boost ? `<div class="boost-pill">📈 ${isBanglish ? 'Ekdom Thik!' : (uiLang === 'bn' ? 'সঠিক!' : 'Correct!')} ${msg.boost.name[uiLang]}: ${msg.boost.oldV}% → ${msg.boost.newV}% (+${msg.boost.newV - msg.boost.oldV}%)</div>` : ''}
          ${msg.solved ? `<div class="socratic-choice-row" style="margin-top:8px;"><button type="button" class="socratic-btn" data-soc-act="practice" data-msg-idx="${msgIdx}">${moreBtnTxt}</button></div>` : ''}
        </div>
        <div>${sourceBtnHtml(v.sourceKey || v.chapterId, l)}</div>`;
    }

    if (msg.mode === 'cq') {
      const cq = msg.cq;
      const partsHtml = (cq.parts[uiLang] || cq.parts.en).map((pt) => `
        <div class="cq-part-card">
          <strong>${pt.key}.</strong> <span class="cq-marks-tag">${pt.marks} ${uiLang === 'bn' ? 'নম্বর' : 'mk'}</span>
          <div style="margin-top:3px;">${pt.q}</div>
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
          ${msg.boost ? `<div class="boost-pill">📈 BKT Progress: ${msg.boost.name[uiLang]} ${msg.boost.oldV}% → ${msg.boost.newV}% (+${msg.boost.newV - msg.boost.oldV}%)</div>` : ''}`;
      }

      return `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
          <span class="mini-pill mini-pill--sub-active" style="font-size:11px;">📝 ${uiLang === 'bn' ? 'বোর্ড সৃজনশীল (CQ) প্র্যাকটিস, ১০ নম্বর' : 'Board Creative Question (CQ), 10 Marks'}</span>
          <button type="button" class="ai-act-btn" data-cq-next="${msgIdx}">↻ ${uiLang === 'bn' ? 'পরের সৃজনশীল (Science/Commerce)' : 'Next CQ (Commerce/Science)'}</button>
        </div>
        <div class="cq-stem-box">${cq.stem[uiLang]}</div>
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

    document.getElementById('chatModelLabel').textContent = tr.chatModel;
    document.getElementById('btnNewProjectTop').textContent = tr.newProjBtn;
    document.getElementById('inpTextDoubt').placeholder = tr.composerPh;
    document.getElementById('lblLiveBtn').textContent = tr.liveBtn;
    document.getElementById('btnMicDictate').classList.toggle('recording', state.dictating);

    document.getElementById('pillarAsk').textContent = tr.pillarAsk;
    document.getElementById('pillarPractice').textContent = tr.pillarPractice;
    document.getElementById('pillarCq').textContent = tr.pillarCq;
    document.getElementById('pillarCheck').textContent = tr.pillarCheck;
    document.querySelectorAll('.pillar-tab').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.pillar === state.activePillar);
    });

    const strip = document.getElementById('projectStrip');
    const canDelProj = state.projects.length > 1;
    strip.innerHTML = state.projects.map((p) => `
      <button type="button" class="proj-pill ${p.id === proj.id ? 'active' : ''}" data-select-proj="${p.id}">
        <span>${p.icon}</span><span>${esc(p.name)}</span>${p.id === proj.id && canDelProj ? `<span class="proj-del-x" role="button" tabindex="0" data-del-proj="${p.id}" title="${l === 'bn' ? 'প্রজেক্ট মুছো' : 'Delete project'}" aria-label="Delete project">✕</span>` : ''}
      </button>
    `).join('') + `<button type="button" class="proj-pill proj-pill--add" id="btnAddProjInline">${tr.newProjBtn}</button>`;

    strip.querySelectorAll('[data-select-proj]').forEach((b) => {
      b.addEventListener('click', () => { state.activeProjectId = b.dataset.selectProj; renderChat(); });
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
      <span><strong>${proj.icon} ${esc(proj.subject)}</strong>, ${esc(proj.goal)}${proj.examDate ? `, 📅 ${esc(proj.examDate)}` : ''}</span>
      <span style="display:inline-flex;align-items:center;gap:8px;flex-shrink:0;">
        <span class="en" style="font-weight:700;color:#46616A;">${proj.messages.length} msgs</span>
        ${canDelProj ? `<button type="button" class="proj-ctx-del" data-del-proj="${proj.id}">${l === 'bn' ? 'মুছো' : 'Delete'}</button>` : ''}
      </span>`;
    ctxBar.querySelectorAll('[data-del-proj]').forEach((btn) => {
      btn.addEventListener('click', () => deleteProject(btn.dataset.delProj));
    });

    const thread = document.getElementById('chatThread');
    if (proj.messages.length === 0 && !state.isTyping) {
      thread.innerHTML = `
        <div class="chat-empty-hero">
          <div style="font-size:28px;">${proj.icon}</div>
          <h3>${tr.emptyTitle}</h3>
          <p>${tr.emptySub}</p>
          <div class="starter-grid">
            <button type="button" class="starter-card" data-starter="accounting"><strong>📒 ${l === 'bn' ? 'ব্যবসায় শিক্ষা: হিসাব সমীকরণ' : 'Commerce: Accounting Equation'}</strong><span>${l === 'bn' ? 'সম্পদ 1,50,000 ও দায় 60,000 হলে E কত?' : 'Assets Tk 150,000 & Liabilities Tk 60,000'}</span></button>
            <button type="button" class="starter-card" data-starter="trig"><strong>📐 ${l === 'bn' ? 'গণিত: ত্রিকোণমিতি (25m, 45°)' : 'Math: Trigonometry (25m, 45°)'}</strong><span>${l === 'bn' ? 'আগে কনসেপ্ট ও হিন্ট, উত্তর স্পয়েল নয়' : 'Concept and hints first'}</span></button>
            <button type="button" class="starter-card" data-starter="cq"><strong>📝 ${l === 'bn' ? 'সৃজনশীল (CQ) প্র্যাকটিস' : 'Board Creative Question (CQ)'}</strong><span>${l === 'bn' ? 'হিসাববিজ্ঞান ও গণিত (১০ নম্বর)' : 'Commerce & Science (10 marks)'}</span></button>
            <button type="button" class="starter-card" data-starter="snap"><strong>📷 ${l === 'bn' ? 'বইয়ের ছবি তুলে প্রশ্ন করো' : 'Snap a Photo Question'}</strong><span>${l === 'bn' ? 'টেস্ট পেপার OCR ডেমো' : 'Textbook & board paper OCR demo'}</span></button>
          </div>
        </div>`;
      thread.querySelectorAll('[data-starter]').forEach((b) => {
        b.addEventListener('click', () => triggerQuickChip(b.dataset.starter));
      });
    } else {
      let html = proj.messages.map((m, idx) => {
        if (m.role === 'user') {
          const mLang = m.lang || 'bn';
          const voiceTag = m.via === 'voice' ? `<div class="voice-badge-inline">🎙️ ${mLang === 'bn' ? 'ভয়েস মেসেজ' : 'Voice'}</div>` : '';
          const photoTag = m.via === 'photo'
            ? `<div class="snap-thumb-box">${m.photoUrl ? `<img src="${m.photoUrl}" alt="Snapped question" />` : '<span>📷</span>'}<div><strong>OCR Snapped Question</strong><br/><span>${esc(m.photoSource || 'Textbook Photo')}</span></div></div>`
            : '';
          return `<div class="msg-row msg-row--user"><div class="bubble-user">${voiceTag}${photoTag}<div>${esc(m.text)}</div></div></div>`;
        }
        return `
          <div class="msg-row msg-row--ai ${m._fresh ? 'msg-row--fresh' : ''}">
            <div class="ai-msg-wrap">
              <div class="ai-avatar" aria-hidden="true"><img src="bondhu-logo.png" alt="Bondhu" /></div>
              <div class="ai-bubble">${buildAiBubbleHtml(m, idx)}</div>
            </div>
          </div>`;
      }).join('');

      if (state.isTyping) {
        html += thinkBubbleHtml();
      }
      thread.innerHTML = html;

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
            renderChat();
          }
        });
      });

      thread.querySelectorAll('[data-prac-idx]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.dataset.pracIdx, 10);
          const opt = btn.dataset.pracOpt;
          const m = proj.messages[idx];
          if (!m || !m.variant || m.solved) return;
          if (opt === m.variant.correctLabel) {
            m.solved = true;
            m.wrongPick = '';
            const ch = state.chapters.find((c) => c.id === m.variant.chapterId);
            if (ch) {
              const oldV = ch.mastery;
              ch.mastery = Math.min(96, ch.mastery + m.variant.boost);
              m.boost = { name: ch.name, oldV, newV: ch.mastery };
              state.lastBkt = { skill: `${ch.name.en} (Adaptive Practice)`, prior: +(oldV / 100).toFixed(2), next: +(ch.mastery / 100).toFixed(2) };
            }
            render();
          } else {
            m.wrongPick = opt;
            renderChat();
          }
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
          if (m) { m.reported = true; renderChat(); }
        });
      });
    }

    const chips = [
      { k: 'accounting', label: l === 'bn' ? '📒 হিসাববিজ্ঞান: সম্পদ 150000, দায় 60000' : '📒 Accounting: Assets 150000, Liab 60000' },
      { k: 'profit', label: l === 'bn' ? '💰 মোট মুনাফা: বিক্রয় 80000, ব্যয় 55000' : '💰 Gross Profit: Sales 80000, COGS 55000' },
      { k: 'trig', label: l === 'bn' ? '📐 ত্রিকোণমিতি: ছায়া 30m, কোণ 60°' : '📐 Trig: shadow 30m, angle 60°' },
      { k: 'cq', label: l === 'bn' ? '📝 সৃজনশীল (CQ)' : '📝 Creative CQ' },
      { k: 'snap', label: l === 'bn' ? '📷 ছবি তুলে প্রশ্ন' : '📷 Snap Photo' }
    ];
    const quickBar = document.getElementById('quickChatChips');
    quickBar.innerHTML = chips.map((c) => `<button type="button" class="q-pill-chat" data-quick-q="${c.k}">${c.label}</button>`).join('');
    quickBar.querySelectorAll('[data-quick-q]').forEach((b) => {
      b.addEventListener('click', () => triggerQuickChip(b.dataset.quickQ));
    });
  }

  function triggerQuickChip(k) {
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
      plan: { bn: 'আজ পরীক্ষার জন্য আমার কোন অধ্যায়টা আগে পড়া উচিত?', en: 'Which weak chapter should I study first today?' }
    };
    sendChatMessage((prompts[k] || prompts.accounting)[l], 'text', k === 'profit' ? 'accounting' : k);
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
    document.getElementById('voiceWaves').classList.toggle('active', state.voiceListening);

    const chips = document.getElementById('voiceSampleChips');
    chips.innerHTML = [
      { k: 'accounting', lbl: l === 'bn' ? '🎙️ “সম্পদ ১,৫০,০০০, দায় ৬০,০০০”' : '🎙️ “Assets 150000, Liabilities 60000”' },
      { k: 'trig', lbl: l === 'bn' ? '🎙️ “ছায়া ২৫ মি. কোণ ৪৫°”' : '🎙️ “Shadow 25m, angle 45°”' },
      { k: 'force', lbl: l === 'bn' ? '🎙️ “৬ কেজি, ৩৬ N, ঘর্ষণ ৬ N”' : '🎙️ “6 kg, 36 N, friction 6 N”' }
    ].map((c) => `<button type="button" class="v-chip" data-live-sample="${c.k}">${c.lbl}</button>`).join('');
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

  function openProjectModal() {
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
    document.getElementById('weeklyChartTitle').textContent = state.lang === 'bn' ? 'সাপ্তাহিক পড়াশোনার অগ্রগতি' : 'Weekly Study Progress';
    document.getElementById('btnChWa').classList.toggle('active', state.parentCh === 'whatsapp');
    document.getElementById('btnChSms').classList.toggle('active', state.parentCh === 'sms');
    document.getElementById('waPreview').classList.toggle('hidden', state.parentCh !== 'whatsapp');
    document.getElementById('smsPreview').classList.toggle('hidden', state.parentCh !== 'sms');

    const totalM = p.weeklyMins.reduce((a, b) => a + b, 0);
    const liveGpa = predictedGpa(score).toFixed(2);
    document.getElementById('waText').innerHTML = state.lang === 'bn'
      ? `<strong>${p.parent.bn}</strong>,<br/><strong>${p.fullName.bn}</strong> এই সপ্তাহে <strong>${totalM} মিনিট</strong> পড়েছে (প্রস্তুতি: <strong style="color:#15803D;">${score}%</strong>, সম্ভাব্য GPA: <strong style="color:#1D4ED8;">${liveGpa}</strong>)।<br/>• মনোযোগ প্রয়োজন: <strong style="color:#B45309;">${weak.name.bn} (${weak.mastery}%)</strong><br/>• ভালো দখল: <strong style="color:#15803D;">${strong.name.bn} (${strong.mastery}%)</strong><br/><span style="font-size:11.5px;color:#46616A;">(শিক্ষার্থীর ব্যক্তিগত ডাউট চ্যাট গোপন রাখা হয়েছে)</span>`
      : `<strong>${p.parent.en}</strong>,<br/><strong>${p.fullName.en}</strong> studied <strong>${totalM} mins</strong> this week (Readiness: <strong style="color:#15803D;">${score}%</strong>, Predicted GPA: <strong style="color:#1D4ED8;">${liveGpa}</strong>).<br/>• Needs Focus: <strong style="color:#B45309;">${weak.name.en} (${weak.mastery}%)</strong><br/>• Mastered: <strong style="color:#15803D;">${strong.name.en} (${strong.mastery}%)</strong><br/><span style="font-size:11.5px;color:#46616A;">(Private doubts and wrong attempts remain hidden)</span>`;

    document.getElementById('smsText').innerHTML =
      `<strong>[Bondhu Family SMS, No Internet]</strong><br/>${p.name.en} studied ${totalM}m this week. Readiness: ${score}% | Predicted GPA: ${liveGpa}. Focus: ${weak.name.en} (${weak.mastery}%). Strong: ${strong.name.en} (${strong.mastery}%).`;

    const days = state.lang === 'bn' ? ['শনি', 'রবি', 'সোম', 'মঙ্গল', 'বুধ', 'বৃহঃ', 'শুক্র'] : ['Sat', 'Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
    document.getElementById('parentBarsSvg').innerHTML =
      `<line x1="8" y1="88" x2="350" y2="88" stroke="#CBD5E1"/>` +
      p.weeklyMins.map((m, i) => {
        const x = 16 + i * 48;
        const h = Math.round((m / 40) * 70);
        return `<rect x="${x}" y="${88 - h}" width="26" height="${h}" rx="6" fill="${i === 5 ? '#1D4ED8' : '#16A34A'}"/>` +
          `<text x="${x + 13}" y="${83 - h}" text-anchor="middle" font-size="10" font-weight="700" fill="#1E3354">${m}m</text>` +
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
    renderChat();
    renderVoiceOverlay();
    renderReports();
    renderMore();
  }

  function bind() {
    const setLang = (l) => { state.lang = l; render(); };
    document.getElementById('btnLangBn').addEventListener('click', () => setLang('bn'));
    document.getElementById('btnLangEn').addEventListener('click', () => setLang('en'));
    document.getElementById('cardLangBn').addEventListener('click', () => setLang('bn'));
    document.getElementById('cardLangEn').addEventListener('click', () => setLang('en'));

    document.getElementById('brandHomeBtn').addEventListener('click', () => go('welcome'));
    document.getElementById('sbBrandBtn').addEventListener('click', () => go('welcome'));
    document.getElementById('sbNewProjectBtn').addEventListener('click', openProjectModal);
    document.querySelectorAll('#sbMainNav .sb-item').forEach((btn) => btn.addEventListener('click', () => go(btn.dataset.view)));

    document.getElementById('motionSplash').addEventListener('click', hideSplash);
    document.getElementById('btnReplaySplash').addEventListener('click', () => playSplash(true));

    document.getElementById('btnStartApp').addEventListener('click', () => { state.diagIdx = 0; state.diagLangs = { 0: state.lang }; go('diag'); });
    document.getElementById('btnSkipHome').addEventListener('click', () => go('home'));
    document.getElementById('btnJumpChat').addEventListener('click', () => go('voice'));

    document.getElementById('btnDiagDemo').addEventListener('click', () => {
      DIAG_QS.forEach((q, i) => { state.diagPicks[i] = q.demoPick; });
      finishDiagnostic();
    });
    document.getElementById('btnDiagNext').addEventListener('click', () => {
      if (state.diagIdx < DIAG_QS.length - 1) { state.diagIdx++; renderDiag(); }
      else finishDiagnostic();
    });

    document.getElementById('homeVoiceBanner').addEventListener('click', () => go('voice'));
    document.querySelectorAll('.bnav-btn').forEach((btn) => btn.addEventListener('click', () => go(btn.dataset.view)));

    document.querySelectorAll('.pillar-tab').forEach((btn) => {
      btn.addEventListener('click', () => activatePillar(btn.dataset.pillar));
    });

    document.getElementById('btnSnapCamera').addEventListener('click', () => {
      document.getElementById('snapModal').classList.remove('hidden');
    });
    document.getElementById('btnCloseSnap').addEventListener('click', () => {
      document.getElementById('snapModal').classList.add('hidden');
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
      const reader = new FileReader();
      reader.onload = () => {
        submitSnappedQuestion('সম্পদ ২,০০,০০০ টাকা এবং দায় ৭৫,০০০ টাকা হলে মালিকানাস্বত্ব কত? (OCR extracted)', file.name, reader.result, 'accounting');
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
      sendChatMessage(val, 'text');
    };
    document.getElementById('btnSendDoubt').addEventListener('click', submitChat);
    document.getElementById('inpTextDoubt').addEventListener('keydown', (e) => { if (e.key === 'Enter') submitChat(); });
    document.getElementById('btnMicDictate').addEventListener('click', () => startMic('dictate'));
    document.getElementById('btnOpenLiveVoice').addEventListener('click', () => { state.liveVoiceOpen = true; state.voiceStatusOverride = ''; renderVoiceOverlay(); });
    document.getElementById('btnCloseLiveVoice').addEventListener('click', () => { stopVoice(); state.liveVoiceOpen = false; renderVoiceOverlay(); });
    document.getElementById('btnMicOrb').addEventListener('click', () => startMic('live'));
    document.getElementById('btnNewChat').addEventListener('click', () => { activeProj().messages = []; state.pendingProblem = null; state.awaitingAttempt = false; state.wrongAttempts = 0; renderChat(); });

    document.getElementById('btnNewProjectTop').addEventListener('click', openProjectModal);
    document.getElementById('btnCloseProjModal').addEventListener('click', () => document.getElementById('projectModal').classList.add('hidden'));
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
      coachOut.textContent = state.lang === 'bn' ? '✓ ফ্যামিলি সামারি কিউ হয়েছে (ব্যক্তিগত ডাউট গোপন রাখা হয়েছে)।' : '✓ Queued Family Summaries (private student doubts hidden).';
    });

    document.getElementById('segPlus').addEventListener('click', () => { state.moreSeg = 'plus'; renderMore(); });
    document.getElementById('segBkt').addEventListener('click', () => { state.moreSeg = 'bkt'; renderMore(); });
    document.getElementById('segSettings').addEventListener('click', () => { state.moreSeg = 'settings'; renderMore(); });

    document.getElementById('selSharedProfile').addEventListener('change', (e) => {
      state.profileKey = e.target.value;
      state.chapters = JSON.parse(JSON.stringify(PROFILES[state.profileKey].chapters));
      render();
    });

    const setPhoneMode = (isPhone, showIntro = false) => {
      state.phoneMode = isPhone;
      document.body.classList.toggle('phone-mode', isPhone);
      document.getElementById('btnWebMode').classList.toggle('active', !isPhone);
      document.getElementById('btnPhoneMode').classList.toggle('active', isPhone);
      if (isPhone && showIntro) playSplash(true);
    };
    document.getElementById('btnWebMode').addEventListener('click', () => setPhoneMode(false, false));
    document.getElementById('btnPhoneMode').addEventListener('click', () => setPhoneMode(true, true));

    const mockModal = document.getElementById('mockTestModal');
    let mockState = {
      track: 'weak',
      paceSec: 180,
      lang: 'en',
      questions: [],
      picks: {},
      missedKinds: [],
      timerInt: null,
      remSec: 180
    };

    function stopMockTimer() {
      if (mockState.timerInt) { clearInterval(mockState.timerInt); mockState.timerInt = null; }
    }

    function showMockStage(stage) {
      document.getElementById('mockStageSetup').classList.toggle('hidden', stage !== 'setup');
      document.getElementById('mockStageRun').classList.toggle('hidden', stage !== 'run');
      document.getElementById('mockStageResult').classList.toggle('hidden', stage !== 'result');
    }

    function openMockSetup() {
      stopMockTimer();
      mockState.lang = state.lang;
      showMockStage('setup');
      mockModal.classList.remove('hidden');
    }

    function renderMockQuestions() {
      const l = mockState.lang;
      const list = document.getElementById('mockQuestionsList');
      const idkLabel = l === 'bn' ? '🤷 জানি না (দুর্বল হিসেবে চিহ্নিত করো)' : '🤷 I don’t know yet (mark weak)';
      list.innerHTML = mockState.questions.map((q, qi) => {
        const picked = mockState.picks[qi];
        const optsHtml = q.opts.map((opt) => `
          <button type="button" class="choice-btn ${picked === opt ? 'selected' : ''}" style="padding:8px 10px;font-size:12.2px;" data-mock-qi="${qi}" data-mock-opt="${esc(opt)}">
            <span>${esc(opt)}</span><span>${picked === opt ? '●' : '○'}</span>
          </button>`).join('');
        return `
          <div class="mock-q-card">
            <div style="font-size:11px;font-weight:800;color:#1D4ED8;margin-bottom:4px;">Q${qi + 1}, ${q.kind.toUpperCase()}</div>
            <div style="font-size:13px;font-weight:700;color:#071429;">${q.stem[l] || q.stem.en}</div>
            <div class="mock-opt-grid">${optsHtml}</div>
            <button type="button" class="choice-btn choice-btn--idk ${picked === '__IDK__' ? 'selected' : ''}" style="margin-top:6px;padding:7px 10px;font-size:11.8px;width:100%;" data-mock-qi="${qi}" data-mock-opt="__IDK__">
              <span>${idkLabel}</span><span>${picked === '__IDK__' ? '●' : '○'}</span>
            </button>
          </div>`;
      }).join('');

      const answered = Object.keys(mockState.picks).length;
      document.getElementById('mockRunBadge').textContent = `${answered} / ${mockState.questions.length} Answered, Tap any option to change freely`;

      list.querySelectorAll('[data-mock-qi]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const qi = parseInt(btn.dataset.mockQi, 10);
          mockState.picks[qi] = btn.dataset.mockOpt;
          renderMockQuestions();
        });
      });
    }

    function launchMockQuestions(kindsList) {
      stopMockTimer();
      mockState.questions = kindsList.map((k) => generatePracticeVariant(k));
      mockState.picks = {};
      mockState.missedKinds = [];
      showMockStage('run');
      renderMockQuestions();

      const tb = document.getElementById('mockTimerBadge');
      if (mockState.paceSec > 0) {
        mockState.remSec = mockState.paceSec;
        tb.textContent = fmtRecClock(mockState.remSec);
        mockState.timerInt = setInterval(() => {
          mockState.remSec = Math.max(0, mockState.remSec - 1);
          tb.textContent = fmtRecClock(mockState.remSec);
          if (mockState.remSec <= 0) submitMockExam();
        }, 1000);
      } else {
        tb.textContent = '🌿 Calm Mode';
      }
    }

    function submitMockExam() {
      stopMockTimer();
      const l = mockState.lang;
      const oldScore = readiness();
      const oldGpa = predictedGpa(oldScore);
      let correctCnt = 0;
      const missed = [];

      mockState.questions.forEach((q, qi) => {
        const pick = mockState.picks[qi];
        const ok = pick === q.correctLabel;
        const ch = state.chapters.find((c) => c.id === q.chapterId);
        if (ok) {
          correctCnt++;
          if (ch) ch.mastery = Math.min(96, ch.mastery + 8);
        } else {
          if (ch) ch.mastery = Math.max(32, ch.mastery - 3);
          missed.push({ qi, q, pick });
        }
      });

      mockState.missedKinds = missed.map((m) => m.q.kind);
      const newScore = readiness();
      const newGpa = predictedGpa(newScore);
      const deltaGpa = (newGpa - oldGpa).toFixed(2);
      const pct = Math.round((correctCnt / Math.max(1, mockState.questions.length)) * 100);

      document.getElementById('mockResScore').textContent = `${correctCnt} / ${mockState.questions.length} Correct (${pct}%)`;
      document.getElementById('mockResGpa').textContent = `Predicted Board GPA: ${oldGpa.toFixed(2)} → ${newGpa.toFixed(2)} (${Number(deltaGpa) >= 0 ? '+' : ''}${deltaGpa})`;

      const sumEl = document.getElementById('mockMistakeSummary');
      if (missed.length === 0) {
        sumEl.innerHTML = `<div class="eval-verdict eval-verdict--ok"><strong>🎉 Perfect Score!</strong> Every sub-skill verified in code and your live BKT Mastery Map climbed!</div>`;
      } else {
        sumEl.innerHTML = `<div style="font-size:12px;font-weight:800;color:#B45309;margin-bottom:6px;">💡 Guided Hints Mistake Breakdown (No Spoilers Until You Re-Test!):</div>` +
          missed.map((m) => `
            <div class="mock-mistake-row">
              <strong>Q${m.qi + 1}:</strong> ${m.q.stem[l] || m.q.stem.en}<br/>
              <span style="color:#92400E;font-weight:700;">💡 ${m.q.hint[l] || m.q.hint.en}</span>
              <div style="margin-top:6px;">${sourceBtnHtml(m.q.sourceKey || m.q.chapterId, l)}</div>
            </div>`).join('');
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
    document.getElementById('btnRetestFresh').addEventListener('click', () => {
      const retestKinds = mockState.missedKinds.length ? mockState.missedKinds : ['trig', 'accounting'];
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
    document.getElementById('btnStartMockExam').addEventListener('click', () => {
      if (mockState.track === 'commerce') launchMockQuestions(['accounting', 'accounting', 'algebra', 'accounting']);
      else if (mockState.track === 'science') launchMockQuestions(['trig', 'force', 'algebra', 'trig']);
      else launchMockQuestions(['trig', 'accounting', 'force', 'algebra']);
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
      const map = { '1': 'welcome', '2': 'diag', '3': 'home', '4': 'voice', '5': 'reports', '6': 'more' };
      if (map[e.key]) go(map[e.key]);
    });
  }

  bind();
  const h = (window.location.hash || '').replace('#', '').trim();
  if (h === 'splash') {
    playSplash(false);
  } else if (h === 'phone-splash') {
    document.body.classList.add('phone-mode');
    state.phoneMode = true;
    playSplash(false);
  } else if (h === 'thinking-demo') {
    state.lang = 'en';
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
    state.activeProjectId = 'proj-acc';
    state.view = 'voice';
    document.getElementById('motionSplash').classList.add('hidden');
    const pAcc = state.projects[1].messages[1].problem;
    state.projects[1].messages.push({ role: 'user', via: 'text', lang: 'en', text: 'Walk through the full 4 step solution.' });
    state.projects[1].messages.push({ role: 'ai', mode: 'solution', lang: 'en', problem: pAcc, miniCheck: generatePracticeVariant('accounting'), miniSolved: false, reported: false, activeWay: '' });
  } else if (h === 'org-portal') {
    state.view = 'reports';
    state.reportSeg = 'coaching';
    document.getElementById('motionSplash').classList.add('hidden');
  } else if (['welcome', 'diag', 'home', 'voice', 'reports', 'more', 'chat'].includes(h)) {
    state.view = h === 'chat' ? 'voice' : h;
    document.getElementById('motionSplash').classList.add('hidden');
  } else {
    playSplash(true);
  }
  render();
})();
