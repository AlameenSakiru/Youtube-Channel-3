// Builds January_Cold_Voiceover_Script.docx and PASTE_INTO_ELEVENLABS.txt from NARRATION.txt, in the same
// layout as the ice road voiceover script (one shaded box per audio file).
// Run: node build_voiceover_doc.js   (from this folder)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, AlignmentType, LevelFormat,
} = require("docx");

const HERE = __dirname;
const TITLE = "Canada's January Just Lost Its Cold Start. One Place Is a Coin Flip";
const FONT = "Arial";
const BLUE = "1F5A7A", GREY = "5B6675", INK = "1F2933", BOX = "EEF3F7";

// Paragraphs of NARRATION.txt (blank-line separated).
const paras = fs.readFileSync(path.join(HERE, "NARRATION.txt"), "utf8")
  .split(/\n\s*\n/).map(s => s.trim()).filter(Boolean);

// Fixes for the AI voice: no three dots in the boxes (the pause goes in the direction).
const fixes = [["Regina", "Rej-eye-na"], ["Grande Prairie", "Grand Prairie"]];      // spelled the way the voice must say them; NARRATION.txt keeps the real names
for (let i = 0; i < paras.length; i++) for (const [a, b] of fixes) paras[i] = paras[i].split(a).join(b);
for (const p of paras) if (/[0-9…\/()\[\]]/.test(p)) throw new Error("Unspoken character left in: " + p.slice(0, 80));

// Each section starts at the paragraph that begins with this text (matches SCRIPT.md).
const sections = [
  { title: "The answer", start: "Canada's January just lost its cold start.", how: "Quick and confident, like big news told to a friend. A small pause before \"it was gone\" and before \"that has happened twice.\" Then an invitation on \"let's climb this map\", and a lower, darker voice on Alberta's lights." },
  { title: "The climb", start: "What counts is one cold week", how: "Like reading results that keep getting more exciting. Start low and light at \"Zero\". Give every city and its number its own beat. A smile on \"That's not rink weather.\" A little suspense on the canal." },
  { title: "The steep part", start: "Winnipeg, one in six.", how: "More energy with every step. Surprised on \"every single one\". Land hard on \"A coin flip.\" Then lean in, as if sharing a secret, on \"here's the twist.\"" },
  { title: "Your town", start: "Not on the ladder?", how: "Friendly and quick. Real surprise on \"It isn't even on the Prairies.\"" },
  { title: "What flips the coin", start: "So what decides it?", how: "Curious, like showing someone a trick. Plain and slow on the sentence about the wind." },
  { title: "If the coin lands on cold", start: "So what if it lands on cold?", how: "Matter-of-fact on the cold nights. Warm and proud on \"That's January.\" A smile on the block heater." },
  { title: "Back to Edmonton", start: "Now, back to Edmonton", how: "Slow down and drop your voice. Tell it like a story. Leave a real pause before \"People switched things off.\" Relief on \"the lights stayed on.\"" },
  { title: "Could it happen again?", start: "Could it happen again this January?", how: "Honest and calm. Strong on \"That was a loud warning\", almost whispered on \"This is a whisper.\" Steady on the polar vortex." },
  { title: "Can you trust it?", start: "So, can you trust any of this?", how: "Like opening an envelope with a result inside. Slow down before \"zero times\" and let \"Not once\" stand alone." },
  { title: "Our call", start: "Nobody can tell you the exact weather", how: "Friendly and honest, then upbeat like a sign-off. Read Bill Merryfield's words as a quotation. Smile on the last question." },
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
  children: [run(t, { size: 24, color: INK })],
  shading: { type: ShadingType.CLEAR, color: "auto", fill: BOX },
  border: { left: { style: BorderStyle.SINGLE, size: 24, color: BLUE, space: 12 } },
  spacing: { before: first ? 120 : 0, after: 160, line: 320 },
  indent: { left: 240, right: 240 },
});

// --- words to listen for --------------------------------------------------
const wordsTable = [
  ["Rej-eye-na", "Regina: it rhymes with \"China\"", "Ruh-jigh-nuh"],
  ["NOAA", "NO-ah, like the name Noah", "Noah"],
  ["Merryfield", "MERRY-field", "Merry field"],
  ["Nanaimo", "nuh-NYE-moh", "Nuh-nye-mo"],
  ["Rideau", "ree-DOH", "Ree-doe"],
  ["Moncton", "MUNK-tun", "Munkton"],
  ["Montréal", "mun-tree-ALL, or the French way", "Montreal"],
  ["Saskatchewan", "sus-KATCH-uh-wun", "Suh-skatch-uh-won"],
  ["Prairies", "PRAIR-eez", "as written"],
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
  para([run("January cold video: ", { bold: true, color: BLUE, size: 26 }), run(TITLE, { color: BLUE, size: 26 })]),
  para([run(`${n} sections · ${totalWords.toLocaleString("en-CA")} words · about ${mid} minutes of voice at 150 words a minute (about ${lo} minutes with a faster voice, ${hi} with a slower one)`, { color: GREY, size: 22 })], { spacing: { after: 240, line: 276 } }),

  h2("How to use this script"),
  numbered(`Make one audio file per section. Each section starts on a new page and gives its file name, 01.mp3 to ${pad(n - 1)}.mp3.`),
  numbered("Paste only the text inside the shaded box. Never paste the heading, the file name or the \"How to read it\" line: the AI will read them aloud."),
  numbered("Use the \"How to read it\" line to set the tone. If your tool has a style or emotion setting, use it there; otherwise just pick the take that sounds closest."),
  numbered(`Use the same voice and the same settings for all ${n} sections, and the same voice as the other videos, so the channel sounds like one narrator.`),
  numbered("Listen to every section before you upload. If one word comes out wrong, fix it with the table below and regenerate only that paragraph."),
  numbered(`Upload the ${n} files to research/videos/08_january_cold/voice/ in the GitHub repository.`),

  h2("Record this one today"),
  para([run("Being first matters for this one. Record it as it is: the forecast date, December 27, is on screen. Before we publish, the newest forecast gets checked. If a number has moved, you will be told exactly which section to record again.", { size: 22, color: INK })], { spacing: { after: 160, line: 276 } }),
  para([run("Easiest way: ", { bold: true, size: 22, color: INK }), run("open PASTE_INTO_ELEVENLABS.txt, paste all of it at once, and send one long recording. It will be cut into sections for you.", { size: 22, color: INK })], { spacing: { after: 160, line: 276 } }),

  h2("Voice settings"),
  bullet("One narrator voice for every True West Canada video (your ElevenLabs voice), with the same settings as the other videos."),
  bullet("Tone: warmer and livelier than the last videos. Like a neighbour who has just looked at the forecast, not a documentary narrator. Never alarmed."),
  bullet("Speed: try 1.05. If any word gets swallowed, go back to 1.0."),
  bullet("Stability: try about 45 to 50 per cent, a little lower than before, so the voice has more life. Keep the same settings from start to finish."),
  bullet("Style or exaggeration: low, about 15 per cent at most."),
  bullet("Format: MP3 at the highest quality your tool offers."),

  new Paragraph({ style: "Heading2", pageBreakBefore: true, keepNext: true, children: [run("What is already done for the AI")] }),
  bullet("Every number, year, temperature and date is written out in words (\"minus forty-five point nine\", \"twenty twenty-four\"), so the AI reads them the way a person would."),
  bullet("There are no brackets, three dots or stage directions inside the shaded boxes; the pauses are in the directions for each section."),
  bullet("One word matters most: Regina. Last time the voice said \"ree-JEE-na\" and it had to be cut. This time it is typed Rej-eye-na in the boxes, so it rhymes with China. Make that one line first and listen: \"And at the top, Saskatchewan. Rej-eye-na and Saskatoon, one in two.\""),
  bullet(`Save each section as its own file, named 01.mp3 to ${pad(n - 1)}.mp3, in the order of this script. One long recording also works: say so and it will be cut into sections.`),

  h2("Words to listen for"),
  para([run("These are the words an AI voice is most likely to say wrong. If one comes out wrong, type it the way the last column shows and generate that section again.", { size: 22, color: INK })], { spacing: { after: 160, line: 276 } }),
  table,
];

sections.forEach((s, k) => {
  const w = s.paras.reduce((a, p) => a + words(p), 0);
  body.push(new Paragraph({ style: "Heading1", pageBreakBefore: true, children: [run(`${pad(k)}  ${s.title}`)] }));      // no blank page after a full one
  body.push(para([run("Save as: ", { bold: true, color: GREY, size: 20 }), run(`${pad(k)}.mp3`, { color: GREY, size: 20 }), run(`     Length: ${fmtLen(w)}`, { color: GREY, size: 20 })], { spacing: { after: 160, line: 276 } }));
  body.push(para([run("How to read it (do not paste): ", { bold: true, italics: true, color: GREY, size: 20 }), run(s.how, { italics: true, color: GREY, size: 20 })], { spacing: { after: 240, line: 276 } }));
  s.paras.forEach((p, i) => body.push(boxPara(p, i === 0)));
});

const doc = new Document({
  creator: "True West Canada",
  title: "Voiceover script: January cold video",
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
  const out = path.join(HERE, "January_Cold_Voiceover_Script.docx");
  fs.writeFileSync(out, buf);
  fs.writeFileSync(path.join(HERE, "PASTE_INTO_ELEVENLABS.txt"), paras.join("\n\n") + "\n");
  sections.forEach((s, k) => console.log(pad(k), s.title.padEnd(34), s.paras.length, "paras", s.paras.reduce((a, p) => a + words(p), 0), "words", fmtLen(s.paras.reduce((a, p) => a + words(p), 0))));
  console.log("total", totalWords, "words ->", out);
});
