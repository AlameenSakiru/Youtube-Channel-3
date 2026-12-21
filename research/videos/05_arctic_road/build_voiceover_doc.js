// Builds Dempster_Voiceover_Script.docx from NARRATION.txt, in the same
// layout as the ice road voiceover script (one shaded box per audio file).
// Run: node build_voiceover_doc.js   (from this folder)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, AlignmentType, LevelFormat, PageBreak,
} = require("docx");

const HERE = __dirname;
const TITLE = "Dempster Highway: Why Canada's Only Road to the Arctic Ocean Is Cut Off Twice a Year";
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
  { title: "Two gaps in the road", start: "Twice a year, Canada's only road",
    how: "Quiet and close, like the first shot of a film. Let the first sentence land, then a full pause. Plain and simple for the two rivers. Slow down for \"you can't do either.\" Read the three short facts about the new highway one at a time, then lean on the contrast: \"That highway is open all year. The road you need to reach it is not.\" Be firm and exact on \"Two river crossings on the Dempster.\" Ask the three questions with real curiosity, and end slower on \"a road with two gaps in it.\"" },
  { title: "The road", start: "The Dempster Highway starts",
    how: "A guide with a finger on a map: easy, unhurried, a little fascinated. Short pause after \"They built up.\" Keep an even pace through the years. Read the sentence about William Dempster plainly. Leave a clear pause before the last three words, \"Most of the year.\", and say them a little lower." },
  { title: "Two rivers", start: "Seventy-four kilometres after",
    how: "Practical and clear. Pause after \"the Mackenzie.\" A small lift on \"And the ferries are free.\" Read the two ferries as a pair, the same pace for each. End with three short beats: \"a ferry in summer.\" pause \"Ice in winter.\" pause \"The trouble is the time in between.\"" },
  { title: "The gap", start: "Every autumn, there comes",
    how: "Steady and precise, like reading results. Read the CBC words as a quotation, a little slower. Pause after \"So we counted.\" Lean on \"thirty days\" and \"twenty-nine\", then pause. Slow down for \"Roughly two months out of every twelve.\" The last paragraph is a quiet warning, not drama." },
  { title: "Cars and trucks", start: "When an ice crossing first opens",
    how: "Like a reporter explaining something practical. Clear contrast between \"five thousand\" and \"forty thousand\". Read the long CBC sentence as a quotation, evenly. Pause after \"Fifteen weeks a year.\" Name the four communities one at a time, with a short pause after each. Read the grocery prices slowly. Ruth Wright's words are dry and a little amused, not angry." },
  { title: "The years they nearly closed the gap", start: "Here's the strange part.",
    how: "A storyteller's pace, with some surprise at the start. Read Gurdev Jagpal's words as a quotation, matter-of-fact. Count out \"four days. Then one day. Then seven. Then seven again.\" with a pause after each. Pause after \"Then it stopped.\" Slow down for \"Now look at the timing.\" The last two sentences are quiet and a little wry." },
  { title: "Why not a bridge?", start: "So why not just build two bridges?",
    how: "Calm and fair, like reading from a report. Say each price on its own, with a pause after it: \"Fifty million dollars.\" \"Eighty million dollars.\" Read the study's words as a quotation, slowly. Pause after \"But there is one clue.\" Leave a clear pause before the last line, \"The Dempster would need two.\"" },
  { title: "The gap is moving", start: "So the gap stays.",
    how: "Thoughtful and steady. Keep the dates clear and unhurried; they are the point. Read Jason MacNeil's words as a quotation. Pause after \"Which brings us to this year.\" Lean on \"the latest ferry closings in the entire record\". Read the three dates in the paragraph that starts \"Then came the wait\" clearly, one at a time. Slow down for \"a loaded freight truck could cross the first river, but not the second.\" Read Allan Hamilton's words gently, almost with a shrug." },
  { title: "The date and the rivers", start: "Canada spent two hundred",
    how: "Slow, quiet and reflective, back where the story began. Pause after \"And it did.\" Read \"By ferry\", \"By ice\" and \"not at all\" as three beats. Leave a long pause before \"The date.\" and another before \"And the rivers.\" Then a warmer, lighter voice for the last line." },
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
  ["Dempster", "DEMP-ster", "Demp-ster"],
  ["Inuvik", "ih-NOO-vik", "Ih-noo-vik"],
  ["Tuktoyaktuk", "tuk-toy-AK-tuk", "Tuk-toy-ak-tuk"],
  ["Tsiigehtchic", "TSEE-getch-ik", "Tsee-getch-ik"],
  ["Fort McPherson", "mik-FUR-sun", "Mick-fur-son"],
  ["Mackenzie", "muh-KEN-zee", "Muh-ken-zee"],
  ["Peel", "PEEL, like an orange peel", "Peel"],
  ["Klondike", "KLON-dyke", "Klon-dyke"],
  ["Dawson City", "DAW-sun", "Daw-son"],
  ["Yukon", "YOO-kon", "Yoo-kon"],
  ["Deh Cho", "DEH-cho", "Deh-cho"],
  ["Fort Providence", "PROV-ih-dence", "as written"],
  ["Abraham Francis", "as written", "as written"],
  ["Louis Cardinal", "LOO-ee KAR-dih-nal (check if you can)", "Loo-ee Car-din-al"],
  ["Gurdev Jagpal", "gur-DEV JAG-pal (check if you can)", "Gur-dev Jag-pal"],
  ["Merle Carpenter", "MURL", "Murl Carpenter"],
  ["Jason MacNeil", "mik-NEEL", "Mick-neel"],
  ["Allan Hamilton", "as written", "as written"],
  ["Ruth Wright", "RITE", "Ruth Right"],
  ["permafrost", "PUR-muh-frost", "as written"],
  ["augers", "AW-gurz", "aw-gers"],
  ["backhoe", "BACK-hoe", "back-hoe"],
  ["CBC", "C B C, as three letters", "C B C"],
  ["My North Now", "three plain words", "as written"],
  ["El Niño", "el NEEN-yo", "El Neen-yo"],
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
  para([run("Dempster Highway video: ", { bold: true, color: BLUE, size: 26 }), run(TITLE, { color: BLUE, size: 26 })]),
  para([run(`${n} sections · ${totalWords.toLocaleString("en-CA")} words · about ${mid} minutes of voice at 150 words a minute (about ${lo} minutes with a faster voice, ${hi} with a slower one)`, { color: GREY, size: 22 })], { spacing: { after: 240, line: 276 } }),

  h2("How to use this script"),
  numbered(`Make one audio file per section. Each section starts on a new page and gives its file name, 01.mp3 to ${pad(n - 1)}.mp3.`),
  numbered("Paste only the text inside the shaded box. Never paste the heading, the file name or the \"How to read it\" line: the AI will read them aloud."),
  numbered("Use the \"How to read it\" line to set the tone. If your tool has a style or emotion setting, use it there; otherwise just pick the take that sounds closest."),
  numbered(`Use the same voice and the same settings for all ${n} sections, and the same voice as the first two videos, so the channel sounds like one narrator.`),
  numbered("Listen to every section before you upload. If one word comes out wrong, fix it with the table below and regenerate only that paragraph."),
  numbered(`Upload the ${n} files to research/videos/05_arctic_road/voice/ in the GitHub repository.`),

  h2("Record sections 01 and 08 last"),
  para([run("Sections 01 and 08 describe the ice crossings as they were on 21 December 2026 (the Peel open to 45,000 kg, the Mackenzie still limited to 10,000 kg). Every sentence about that is dated, so it stays true whatever happens next. Even so, ask for a re-check the day before you record: if the Mackenzie limit has been raised to freight weight by then, one sentence can be added to section 08 to say so.", { size: 22, color: INK })], { spacing: { after: 160, line: 276 } }),

  h2("Voice settings"),
  bullet("One narrator voice for every True West Canada video (your ElevenLabs voice), with the same settings as the first two videos."),
  bullet("Voice: a calm, warm, clear documentary narrator. Curious, never excited, never doom-laden. This is a story about a road, not a disaster film."),
  bullet("Speed: start at the default. If it sounds rushed, slow it slightly (for example 0.95) and keep the same speed for every section."),
  bullet("Consistency: if your tool has a \"stability\" setting, set it fairly high so the voice does not change between sections."),
  bullet("Emotion: keep it restrained. Turn down any \"style\" or \"exaggeration\" setting. The people in the story carry the feeling."),
  bullet("Format: MP3 at the highest quality your tool offers."),

  new Paragraph({ style: "Heading2", pageBreakBefore: true, keepNext: true, children: [run("What is already done for the AI")] }),
  bullet("Every number, year, temperature and date is written out in words (\"twenty seventeen\", \"two hundred and ninety-nine million dollars\"), so the AI reads them the way a person would."),
  bullet("There are no brackets, three dots or stage directions inside the shaded boxes; the pauses are in the directions for each section."),
  bullet("Ferry names are spoken without \"M.V.\": just \"the Abraham Francis\" and \"the Louis Cardinal\"."),
  bullet("When the script uses someone's own words, the sentence says so (\"told CBC\", \"said\", \"CBC put it this way\"). Leave a short pause before and after the quoted words."),
  bullet(`There is no subscribe ask in this video. The only call to action is at the end of section ${pad(n - 1)}, pointing viewers to the El Niño video.`),
  bullet(`Save each section as its own file, named 01.mp3 to ${pad(n - 1)}.mp3, in the order of this script. One long recording also works: say so and it will be cut into sections.`),

  h2("Words to listen for"),
  para([run("These are the words an AI voice is most likely to say wrong. If a word comes out wrong, type it the way the last column shows and generate that section again. The sounds here are close guides; if you can, check the Gwich'in and Inuvialuit place names and the family names against a recording from the community.", { size: 22, color: INK })], { spacing: { after: 160, line: 276 } }),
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
  title: "Voiceover script: Dempster Highway video",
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
  const out = path.join(HERE, "Dempster_Voiceover_Script.docx");
  fs.writeFileSync(out, buf);
  sections.forEach((s, k) => console.log(pad(k), s.title.padEnd(34), s.paras.length, "paras", s.paras.reduce((a, p) => a + words(p), 0), "words", fmtLen(s.paras.reduce((a, p) => a + words(p), 0))));
  console.log("total", totalWords, "words ->", out);
});
