// Builds Missing_Winter_Voiceover_Script.docx from NARRATION.txt, in the same
// layout as the ice road voiceover script (one shaded box per audio file).
// Run: node build_voiceover_doc.js   (from this folder)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, AlignmentType, LevelFormat, PageBreak,
} = require("docx");

const HERE = __dirname;
const TITLE = "Strongest El Niño on Record: Canada's North Just Broke Warm Records Going Back to 1897";
const FONT = "Arial";
const BLUE = "1F5A7A", GREY = "5B6675", INK = "1F2933", BOX = "EEF3F7";

// Paragraphs of NARRATION.txt (blank-line separated).
const paras = fs.readFileSync(path.join(HERE, "NARRATION.txt"), "utf8")
  .split(/\n\s*\n/).map(s => s.trim()).filter(Boolean);

// Fixes for the AI voice: no three dots in the boxes (the pause goes in the direction).
const fixes = [["just… stop.", "just stop."]];
for (let i = 0; i < paras.length; i++) for (const [a, b] of fixes) paras[i] = paras[i].split(a).join(b);
for (const p of paras) if (/[0-9…\/()\[\]]/.test(p)) throw new Error("Unspoken character left in: " + p.slice(0, 80));

// Each section starts at the paragraph that begins with this text (matches SCRIPT.md sections 0-9).
const sections = [
  { title: "A kayak in November", start: "In the middle of November",
    how: "Quiet and close, like the first shot of a film. Let the first sentence land, then pause. Read the fisher's words as a quotation, warm and a little amused, with a short pause before and after \"it looks like spring down here.\" Slow down for \"we found no warmer November.\" Pause after \"El Niño on record.\" and say the last sentence plainly; it is the turn of the whole story." },
  { title: "A warm ocean, very far away", start: "Every few years",
    how: "Clear and curious, like explaining something on a globe. Keep it easy, not technical. Read Celeste Saulo's words as a quotation, a little slower. A small smile for \"Godzilla El Niño\" and \"Mega El Niño\", then firm on \"none of those are official categories.\" Read \"two point zero five degrees\" slowly. A short pause before \"And here's the unusual part for Canada.\"" },
  { title: "The numbers up North", start: "So how warm, exactly?",
    how: "Steady and precise, like reading results. One town at a time, with a clear pause after each one. Lean on \"more than four degrees warmer\" and pause after \"It came early.\" The fair-warning paragraph is honest and calm, not a let-down. Slow down for the last line: \"It uses winter, as part of its infrastructure.\"" },
  { title: "A country built on frozen water", start: "Look at a road map",
    how: "A guide on a map. Leave a clear pause before \"stop.\" in the first paragraph, as if the road runs out under your finger. Practical and a little fascinated for the ice crossing. Read the fuel numbers slowly. After \"Everything arrived on time.\" pause, then say the last line, \"So what happens when the freeze comes late?\", quietly, as a question." },
  { title: "December, crossing by crossing", start: "Start at Fort Simpson",
    how: "Like a news report from the road: steady and serious, one crossing at a time, with a short pause between them. Read Henry Thompson's and Gordon Yakeleya's words as quotations, with the weight of real worry, not drama. In the paragraph that starts \"Then, on Wednesday\", let \"the first stretch opened\" sound like brief good news, then turn plainly at \"But it opened to light vehicles only.\" A pause before \"That's the hidden part of this story.\" Read Richard Mercredi's paragraph with respect, and end it quietly." },
  { title: "We've been here before", start: "None of this is entirely new.",
    how: "A storyteller's pace. Pause after \"And the North remembers it.\" Read the Dawson story plainly; the facts carry it. Keep an even pace through the years and dates. Pause before \"But here's the honest part.\" and say \"It loads the dice.\" with a small weight. The last line, \"Sound familiar?\", is a quiet question to the viewer." },
  { title: "Beyond the North: the West", start: "It isn't only the territories.",
    how: "Brisk and clear, like a weather round-up across a map. A small smile for the irrigation leader's line, \"Nobody's ever lost a crop in December.\" End firm on \"an earlier start to wildfire season.\"" },
  { title: "The slow push underneath", start: "Here's the good news.",
    how: "Lighter at the start: \"Here's the good news.\" Then slower and more thoughtful from \"But there's a slower push underneath it.\" Careful and fair through the paragraph about what scientists don't know. Read \"double whammy\" as Phillips's own words. Pause before \"But it's still years away.\"" },
  { title: "What to watch", start: "So what happens next?",
    how: "Forward-looking and steady, with a little hope. Read the four things to watch as a short list, with a pause after each one." },
  { title: "Winter is late", start: "A man setting nets from a kayak",
    how: "Slow, quiet and reflective, back where the story began. Pause after \"almost beautiful picture.\" Leave a long pause between \"Winter isn't cancelled.\", \"It's late.\" and \"And in the North, late has a cost.\", and say the last of the three almost softly. The last paragraph points viewers to the ice road video; make it warm and friendly." },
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
  ["El Niño", "el NEEN-yo", "El Neen-yo"],
  ["La Niña", "lah NEEN-yah", "Lah Neen-yah"],
  ["Tulita", "TOO-lee-tah", "Too-lee-tah"],
  ["Deline", "DEH-lee-neh", "Deh-lee-neh"],
  ["Sahtu", "SAH-too", "Sah-too"],
  ["Wrigley", "RIG-lee", "Rig-lee"],
  ["Liard", "LEE-ard", "Lee-ard"],
  ["Mackenzie", "muh-KEN-zee", "Muh-ken-zee"],
  ["Dettah", "DET-ah", "Det-ah"],
  ["Nunavut", "NOO-na-voot", "Noo-na-voot"],
  ["Yellowknife", "YELLOW-knife", "Yellow-knife"],
  ["Mayo", "MAY-oh", "May-oh"],
  ["Faro", "FAIR-oh", "Fair-oh"],
  ["Gordon Yakeleya", "yak-uh-LAY-uh (check if you can)", "Yak-uh-lay-uh"],
  ["Richard Mercredi", "mer-kreh-DEE (check if you can)", "Mer-kreh-dee"],
  ["Celeste Saulo", "seh-LEST SOW-lo", "Seh-lest Sow-lo"],
  ["WMO", "W M O, as three letters", "W M O"],
  ["NOAA", "NO-ah, as one word", "Noah"],
  ["CBC", "C B C, as three letters", "C B C"],
  ["B.C.'s south coast", "BEE-SEEZ", "B C's"],
  ["Merryfield", "MERRY-field", "Merry-field"],
  ["pineapple express", "as written, no stress", "pineapple express"],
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
  para([run("Missing winter video: ", { bold: true, color: BLUE, size: 26 }), run(TITLE, { color: BLUE, size: 26 })]),
  para([run(`${n} sections · ${totalWords.toLocaleString("en-CA")} words · about ${mid} minutes of voice at 150 words a minute (about ${lo} minutes with a faster voice, ${hi} with a slower one)`, { color: GREY, size: 22 })], { spacing: { after: 240, line: 276 } }),

  h2("How to use this script"),
  numbered(`Make one audio file per section. Each section starts on a new page and gives its file name, 01.mp3 to ${pad(n - 1)}.mp3.`),
  numbered("Paste only the text inside the shaded box. Never paste the heading, the file name or the \"How to read it\" line: the AI will read them aloud."),
  numbered("Use the \"How to read it\" line to set the tone. If your tool has a style or emotion setting, use it there; otherwise just pick the take that sounds closest."),
  numbered(`Use the same voice and the same settings for all ${n} sections, and the same voice as the ice road video, so the channel sounds like one narrator.`),
  numbered("Listen to every section before you upload. If one word comes out wrong, fix it with the table below and regenerate only that paragraph."),
  numbered(`Upload the ${n} files to research/videos/04_missing_winter/voice/ in the GitHub repository.`),

  h2("Record sections 05 and 09 last"),
  para([run("Sections 05 and 09 describe road status as of 17 December 2026 (re-checked that day: the Tulita to Wrigley stretch opened on 16 December for light vehicles; the crossing south of Wrigley and the Tulita and Deline crossings were still closed). The day before you record, ask for another re-check. If any of those crossings or Dawson's ice bridge have opened, those two sections will be updated first. The other sections are not affected.", { size: 22, color: INK })]),

  h2("Voice settings"),
  bullet("One narrator voice for every True West Canada video (your ElevenLabs voice), with the same settings as the ice road video."),
  bullet("Voice: a calm, warm, clear documentary narrator. Curious, never excited, never doom-laden. This is a weather story, not a disaster film."),
  bullet("Speed: start at the default. If it sounds rushed, slow it slightly (for example 0.95) and keep the same speed for every section."),
  bullet("Consistency: if your tool has a \"stability\" setting, set it fairly high so the voice does not change between sections."),
  bullet("Emotion: keep it restrained. Turn down any \"style\" or \"exaggeration\" setting. The people in the story carry the feeling."),
  bullet("Format: MP3 at the highest quality your tool offers."),

  new Paragraph({ style: "Heading2", pageBreakBefore: true, keepNext: true, children: [run("What is already done for the AI")] }),
  bullet("Every number, year, temperature and date is written out in words (\"eighteen ninety-seven\", \"minus fourteen and a half\"), so the AI reads them the way a person would."),
  bullet("There are no brackets, three dots or stage directions inside the shaded boxes; the pauses are in the directions for each section."),
  bullet("Tulı́t'a and Délı̨nę are written in plain spelling (Tulita, Deline) so the AI does not trip on the accents. Say them the way the table shows."),
  bullet("When the script uses someone's own words, the sentence says so (\"in his words\", \"he told CBC\", \"he said\"). Leave a short pause before and after the quoted words."),
  bullet(`There is no subscribe ask in this video. The only call to action is at the end of section ${pad(n - 1)}, pointing viewers to the ice road video.`),
  bullet(`Save each section as its own file, named 01.mp3 to ${pad(n - 1)}.mp3, in the order of this script. One long recording also works: say so and it will be cut into sections.`),

  h2("Words to listen for"),
  para([run("These are the words an AI voice is most likely to say wrong. If a word comes out wrong, type it the way the last column shows and generate that section again. The sounds here are close guides; if you can, check the Dene place names and family names against a recording from the community.", { size: 22, color: INK })], { spacing: { after: 160, line: 276 } }),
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
  title: "Voiceover script: missing winter video",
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
  const out = path.join(HERE, "Missing_Winter_Voiceover_Script.docx");
  fs.writeFileSync(out, buf);
  sections.forEach((s, k) => console.log(pad(k), s.title.padEnd(34), s.paras.length, "paras", s.paras.reduce((a, p) => a + words(p), 0), "words", fmtLen(s.paras.reduce((a, p) => a + words(p), 0))));
  console.log("total", totalWords, "words ->", out);
});
