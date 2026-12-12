// Bondhu: topic-wise related YouTube videos (NCTB Class 9-10, Bangla version).
//
// Key = "<subject>-<chapter_no>", using the same chapter numbers as the backend
// (backend/app/solvers/__init__.py CHAPTERS, physics.py CHAPTERS_PHY, chemistry.py CHAPTERS_CHEM).
//
// Each video:
//   { id: '<11-char YouTube video id>', title: '<title as on YouTube>',
//     channel: '<channel name>', channel_url: 'https://www.youtube.com/@handle',
//     start: 0  /* optional: start at this second */ }
//
// Rules: only videos whose owner allows embedding; we play them with YouTube's own
// player (no download, no ad blocking) and always show the channel name and link.
// Listing a video here does NOT mean the channel partners with or endorses Bondhu.
//
// A chapter with an empty list shows no video section at all.
window.BONDHU_VIDEOS = {
  updated: '2026-12-12',
  topics: {

    // ---------- math ----------
    'math-1': { bn: "বাস্তব সংখ্যা", en: "Real Numbers", videos: [] },
    'math-2': { bn: "সেট ও ফাংশন", en: "Sets and Functions", videos: [] },
    'math-3': { bn: "বীজগাণিতিক রাশি", en: "Algebraic Expressions", videos: [] },
    'math-4': { bn: "সূচক ও লগারিদম", en: "Exponents and Logarithms", videos: [] },
    'math-5': { bn: "এক চলকবিশিষ্ট সমীকরণ", en: "Equations in One Variable", videos: [] },
    'math-6': { bn: "রেখা, কোণ ও ত্রিভুজ", en: "Lines, Angles and Triangles", videos: [] },
    'math-7': { bn: "ব্যবহারিক জ্যামিতি", en: "Practical Geometry", videos: [] },
    'math-8': { bn: "বৃত্ত", en: "Circle", videos: [] },
    'math-9': { bn: "ত্রিকোণমিতিক অনুপাত", en: "Trigonometric Ratios", videos: [] },
    'math-10': { bn: "দূরত্ব ও উচ্চতা", en: "Distance and Height", videos: [] },
    'math-11': { bn: "বীজগাণিতিক অনুপাত ও সমানুপাত", en: "Algebraic Ratio and Proportion", videos: [] },
    'math-12': { bn: "দুই চলকবিশিষ্ট সরল সহসমীকরণ", en: "Simple Simultaneous Equations in Two Variables", videos: [] },
    'math-13': { bn: "সসীম ধারা", en: "Finite Series", videos: [] },
    'math-14': { bn: "অনুপাত, সদৃশতা ও প্রতিসমতা", en: "Ratio, Similarity and Symmetry", videos: [] },
    'math-15': { bn: "ক্ষেত্রফল সম্পর্কিত উপপাদ্য ও সম্পাদ্য", en: "Area Related Theorems and Constructions", videos: [] },
    'math-16': { bn: "পরিমিতি", en: "Mensuration", videos: [] },
    'math-17': { bn: "পরিসংখ্যান", en: "Statistics", videos: [] },

    // ---------- physics ----------
    'physics-1': { bn: "ভৌত রাশি এবং তাদের পরিমাপ", en: "Physical Quantities and Their Measurements", videos: [] },
    'physics-2': { bn: "গতি", en: "Motion", videos: [] },
    'physics-3': { bn: "বল", en: "Force", videos: [] },
    'physics-4': { bn: "কাজ, ক্ষমতা ও শক্তি", en: "Work, Power and Energy", videos: [] },
    'physics-5': { bn: "পদার্থের অবস্থা ও চাপ", en: "State of Matter and Pressure", videos: [] },
    'physics-6': { bn: "বস্তুর ওপর তাপের প্রভাব", en: "Effect of Heat on Matter", videos: [] },
    'physics-7': { bn: "তরঙ্গ ও শব্দ", en: "Waves and Sound", videos: [] },
    'physics-8': { bn: "আলোর প্রতিফলন", en: "Reflection of Light", videos: [] },
    'physics-9': { bn: "আলোর প্রতিসরণ", en: "Refraction of Light", videos: [] },
    'physics-10': { bn: "স্থির বিদ্যুৎ", en: "Static Electricity", videos: [] },
    'physics-11': { bn: "চল বিদ্যুৎ", en: "Current Electricity", videos: [] },
    'physics-12': { bn: "বিদ্যুতের চৌম্বক ক্রিয়া", en: "Magnetic Effects of Current", videos: [] },
    'physics-13': { bn: "তেজস্ক্রিয়তা ও ইলেকট্রনিকস", en: "Radioactivity and Electronics", videos: [] },

    // ---------- chemistry ----------
    'chemistry-1': { bn: "রসায়নের ধারণা", en: "Concepts of Chemistry", videos: [] },
    'chemistry-2': { bn: "পদার্থের অবস্থা", en: "States of Matter", videos: [] },
    'chemistry-3': { bn: "পদার্থের গঠন", en: "Structure of Matter", videos: [] },
    'chemistry-4': { bn: "পর্যায় সারণি", en: "Periodic Table", videos: [] },
    'chemistry-5': { bn: "রাসায়নিক বন্ধন", en: "Chemical Bond", videos: [] },
    'chemistry-6': { bn: "মোলের ধারণা ও রাসায়নিক গণনা", en: "Concept of Mole and Chemical Counting", videos: [] },
    'chemistry-7': { bn: "রাসায়নিক বিক্রিয়া", en: "Chemical Reactions", videos: [] },
    'chemistry-8': { bn: "রসায়ন ও শক্তি", en: "Chemistry and Energy", videos: [] },
    'chemistry-9': { bn: "এসিড-ক্ষারক সমতা", en: "Acid-Base Balance", videos: [] },
    'chemistry-10': { bn: "খনিজ সম্পদ: ধাতু-অধাতু", en: "Mineral Resources: Metal-Nonmetal", videos: [] },
    'chemistry-11': { bn: "খনিজ সম্পদ: জীবাশ্ম", en: "Mineral Resources: Fossils", videos: [] },
    'chemistry-12': { bn: "আমাদের জীবনে রসায়ন", en: "Chemistry in Our Lives", videos: [] },
  }
};
