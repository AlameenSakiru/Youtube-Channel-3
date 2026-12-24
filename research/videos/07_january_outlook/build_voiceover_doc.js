// Builds January_Outlook_Voiceover_Script.docx from NARRATION.txt, in the same
// layout as the ice road voiceover script (one shaded box per audio file).
// Run: node build_voiceover_doc.js   (from this folder)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, AlignmentType, LevelFormat, PageBreak,
} = require("docx");

const HERE = __dirname;
const TITLE = "Canada's Winter Belongs to El Niño. January Could Change That";
const FONT = "Arial";
const BLUE = "1F5A7A", GREY = "5B6675", INK = "1F2933", BOX = "EEF3F7";

// Paragraphs of NARRATION.txt (blank-line separated).
const paras = fs.readFileSync(path.join(HERE, "NARRATION.txt"), "utf8")
  .split(/\n\s*\n/).map(s => s.trim()).filter(Boolean);

// Fixes for the AI voice: no three dots in the boxes (the pause goes in the direction).
const fixes = [];
for (let i = 0; i < paras.length; i++) for (const [a, b] of fixes) paras[i] = paras[i].split(a).join(b);
for (const p of paras) if (/[0-9…\/()\[\]]/.test(p)) throw new Error("Unspoken character left in: " + p.slice(0, 80));

// Each section starts at the paragraph that begins with this text (matches SCRIPT.md sections 0-8).
const sections = [
  { title: "Almost all red", start: "This is Environment Canada's outlook",
    how: "Calm and confident, like opening a map on a table. Slow down on \"Only one of them stayed that way.\" Leave a pause before \"January nineteen ninety-eight\". A little suspense, never alarm." },
  { title: "El Niño's winter", start: "First, how tight",
    how: "Clear and brisk. Give each city its own beat. Read Bill Merryfield's words as a quotation. Slow and even on \"It just isn't a guarantee.\"" },
  { title: "January 1998", start: "Take the winter that began",
    how: "A storyteller's pace. Drop your voice on \"Then, in the first days of January\". Leave space around \"One country, one week, one El Niño.\"" },
  { title: "January 2024", start: "Twenty-six years later",
    how: "Steady and serious. Three clear beats for the three nights at Edmonton. A light sense of wonder on \"Here's the strange part.\"" },
  { title: "The January window", start: "So are those two just bad luck?",
    how: "Like a careful detective. Short pause after \"And it might be.\" Slow right down on \"It showed three out of thirty-one.\" and on the last line." },
  { title: "The polar vortex", start: "There's one more player",
    how: "Curious, slightly amused by the headlines. Read David Phillips's words as a quotation, with a small smile. Firm and friendly on the last line." },
  { title: "Your city", start: "So what are the odds where you live?",
    how: "Friendly and even, like reading results. A clear pause between cities. Warmer on the Valentine's weekend story." },
  { title: "What to watch", start: "So, three things to watch.",
    how: "Practical and clear. One pause after each date." },
  { title: "Who owns this winter", start: "So who owns this winter?",
    how: "Slower and reflective. Read Jennifer Smith's words as a quotation. Warm and inviting on the question to viewers." },
];

// Split paragraphs into sections and check every paragraph is used once, in order.
const starts = sections.map(s => {
  const i = paras.findIndex(p => p.startsWith(s.start));
  if (i < 0) throw new Error("Section start not found: " + s.start);
  return i;
});
starts.forEach((v, k) => { if (k && v <= starts[k - 1]) throw new Error("Sections out of order at " + sections[k].title); });
if (starts[0] !== 0) throw new Error("Narration has text before the first section");
sections.forEach((s, k) => { s.paras = paras.slice(starts[k], k + 1 < starts.length ? starts[k + 1] : paras.length); });

const words = t => t.split(/\s+/).filter(Boolean).length;
const fmtLen = w => {
  const secs = Math.round((w / 150) * 60 / 5) * 5;
  const m = Math.floor(secs / 60), s = secs % 60;
  return m ? `about ${m} min${s ? " " + s + " s" : ""}` : `about ${s} s`;
};
const totalWords = sections.reduce((n, s) => n + s.paras.reduce((a, p) => a + words(p), 0), 0);
const n = sections.length;
const pad = k => String(k + 1).padStart(2, "0");

// --- small helpers -------------------------------------------------------
const run = (text, o = {}) => new TextRun({ text, font: FONT, ...o });
const para = (children, o = {}) => new Paragraph({ children, spacing: { after: 80, line: 276 }, ...o });
const h1 = t => new Paragraph({ style: "Heading1", children: [run(t)] });
const h2 = t => new Paragraph({ style: "Heading2", keepNext: true, keepLines: true, children: [run(t)] });
const numbered = t => new Paragraph({ numbering: { reference: "steps", level: 0 }, spacing: { after: 80, line: 276 }, children: [run(t, { size: 22, color: INK })] });
const bullet = t => new Paragraph({ numbering: { reference: "dots", level: 0 }, spacing: { after: 80, line: 276 }, children: [run(t, { size: 22, color: INK })] });
const boxPara = (t, first) => new Paragraph({
  children: [run(t, { size: 25, color: INK })],
  shading: { type: ShadingType.CLEAR, color: "auto", fill: BOX },
  border: { left: { style: BorderStyle.SINGLE, size: 24, color: BLUE, space: 12 } },
  spacing: { before: first ? 120 : 0, after: 180, line: 336 },
  indent: { left: 240, right: 240 },
});

// --- words to listen for --------------------------------------------------
const wordsTable = [
  ["Regina", "reh-JY-nah (rhymes with \"China\")", "Ruh-jie-nuh"],
  ["El Niño", "el NEEN-yo", "El Neen-yo"],
  ["NOAA", "NO-ah, like the name Noah", "Noah"],
  ["Montréal", "mun-tree-ALL, or the French way", "Montreal"],
  ["Saskatoon", "sas-kuh-TOON", "Sask-a-toon"],
  ["Saskatchewan", "sus-KATCH-uh-wun", "Suh-skatch-uh-won"],
  ["Ottawa", "AH-tuh-wuh", "as written"],
  ["Winnipeg", "WIN-ih-peg", "as written"],
  ["Whitehorse", "as written", "White-horse"],
  ["Prairies", "PRAIR-eez", "as written"],
  ["Merryfield", "MERRY-field", "Merry-field"],
  ["vortex", "VOR-teks", "as written"],
  ["CBC", "C B C, as three letters", "C B C"],
];
const W = [2700, 3560, 3100]; // sums to 9360 (US Letter, 1 inch margins)
const cellBorder = { style: BorderStyle.SINGLE, size: 4, color: "C9D3DC" };
const borders = { top: cellBorder, bottom: cellBorder, left: cellBorder, right: cellBorder };
const cell = (t, w, head) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders,
  shading: head ? { type: ShadingType.CLEAR, color: "auto", fill: "DCE6EE" } : undefined,
  margins: { top: 80, bottom: 80, left: 120, right: 120 },
  children: [new Paragraph({ spacing: { after: 0 }, children: [run(t, { size: 20, color: INK, bold: !!head })] })],
});
const table = new Table({
  width: { size: 9360, type: WidthType.DXA }, columnWidths: W,
  rows: [
    new TableRow({ tableHeader: true, children: [cell("Word in the script", W[0], true), cell("How it should sound", W[1], true), cell("If the AI gets it wrong, type", W[2], true)] }),
    ...wordsTable.map(r => new TableRow({ children: r.map((t, i) => cell(t, W[i])) })),
  ],
});

// --- document --------------------------------------------------------------
const lo = Math.round(totalWords / 165), hi = Math.round(totalWords / 135), mid = Math.round(totalWords / 150);
const body = [
  new Paragraph({ style: "Title", children: [run("Voiceover script")] }),
  para([run("January outlook video: ", { bold: true, color: BLUE, size: 26 }), run(TITLE, { color: BLUE, size: 26 })]),
  para([run(`${n} sections · ${totalWords.toLocaleString("en-CA")} words · about ${mid} minutes of voice at 150 words a minute (about ${lo} minutes with a faster voice, ${hi} with a slower one)`, { color: GREY, size: 22 })], { spacing: { after: 240, line: 276 } }),

  h2("How to use this script"),
  numbered(`Make one audio file per section. Each section starts on a new page and gives its file name, 01.mp3 to ${pad(n - 1)}.mp3.`),
  numbered("Paste only the text inside the shaded box. Never paste the heading, the file name or the \"How to read it\" line: the AI will read them aloud."),
  numbered("Use the \"How to read it\" line to set the tone. If your tool has a style or emotion setting, use it there; otherwise just pick the take that sounds closest."),
  numbered(`Use the same voice and the same settings for all ${n} sections, and the same voice as the other videos, so the channel sounds like one narrator.`),
  numbered("Listen to every section before you upload. If one word comes out wrong, fix it with the table below and regenerate only that paragraph."),
  numbered(`Upload the ${n} files to research/videos/07_january_outlook/voice/ in the GitHub repository.`),

  h2("Record this one soon"),
  para([run("This is a forecast video, so it ages. Sections 02, 05 and 06 use numbers from 22 and 23 December 2026. Each one is dated out loud, so nothing becomes false, but fresher is better. Before you record, ask for a refresh: it takes a few minutes and may change two or three sentences. NOAA publishes a new January outlook on 31 December.", { size: 22, color: INK })]),

  h2("Voice settings"),
  bullet("One narrator voice for every True West Canada video (your ElevenLabs voice), with the same settings as the other videos."),
  bullet("Voice: a calm, warm, clear documentary narrator. Curious and steady, never alarmed. This is an explainer, not a storm warning."),
  bullet("Speed: start at the default. If it sounds rushed, slow it slightly (for example 0.95) and keep the same speed for every section."),
  bullet("Consistency: if your tool has a \"stability\" setting, set it fairly high so the voice does not change between sections."),
  bullet("Emotion: keep it restrained. Turn down any \"style\" or \"exaggeration\" setting. The people in the story carry the feeling."),
  bullet("Format: MP3 at the highest quality your tool offers."),

  new Paragraph({ style: "Heading2", pageBreakBefore: true, keepNext: true, children: [run("What is already done for the AI")] }),
  bullet("Every number, year, temperature and date is written out in words (\"minus forty-five point nine\", \"twenty twenty-four\"), so the AI reads them the way a person would."),
  bullet("There are no brackets, three dots or stage directions inside the shaded boxes; the pauses are in the directions for each section."),
  bullet("Two words matter most: Regina (reh-JY-nah) and NOAA (say it like the name Noah). Check both before you upload."),
  bullet("When the script uses someone's own words, the sentence says so (\"told CBC\", \"said\", \"CBC put it this way\"). Leave a short pause before and after the quoted words."),
  bullet(`Section ${pad(n - 1)} ends with a question for the comments and a promise to check the forecast again after New Year. If you do not want to make a follow-up, leave out the last two sentences.`),
  bullet(`Save each section as its own file, named 01.mp3 to ${pad(n - 1)}.mp3, in the order of this script. One long recording also works: say so and it will be cut into sections.`),

  h2("Words to listen for"),
  para([run("These are the words an AI voice is most likely to say wrong. If one comes out wrong, type it the way the last column shows and generate that section again.", { size: 22, color: INK })], { spacing: { after: 160, line: 276 } }),
  table,
];

sections.forEach((s, k) => {
  const w = s.paras.reduce((a, p) => a + words(p), 0);
  body.push(new Paragraph({ children: [new PageBreak()] }));
  body.push(h1(`${pad(k)}  ${s.title}`));
  body.push(para([run("Save as: ", { bold: true, color: GREY, size: 20 }), run(`${pad(k)}.mp3`, { color: GREY, size: 20 }), run(`     Length: ${fmtLen(w)}`, { color: GREY, size: 20 })], { spacing: { after: 160, line: 276 } }));
  body.push(para([run("How to read it (do not paste): ", { bold: true, italics: true, color: GREY, size: 20 }), run(s.how, { italics: true, color: GREY, size: 20 })], { spacing: { after: 240, line: 276 } }));
  s.paras.forEach((p, i) => body.push(boxPara(p, i === 0)));
});

const doc = new Document({
  creator: "True West Canada",
  title: "Voiceover script: January outlook video",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", next: "Normal", run: { font: FONT, size: 44, bold: true, color: INK }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 32, bold: true, color: BLUE }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 26, bold: true, color: BLUE }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: "steps", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
    { reference: "dots", levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    children: body,
  }],
});

Packer.toBuffer(doc).then(buf => {
  const out = path.join(HERE, "January_Outlook_Voiceover_Script.docx");
  fs.writeFileSync(out, buf);
  sections.forEach((s, k) => console.log(pad(k), s.title.padEnd(34), s.paras.length, "paras", s.paras.reduce((a, p) => a + words(p), 0), "words", fmtLen(s.paras.reduce((a, p) => a + words(p), 0))));
  console.log("total", totalWords, "words ->", out);
});
