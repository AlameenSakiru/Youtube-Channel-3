// PASTE_INTO_ELEVENLABS.docx: the same words as PASTE_INTO_ELEVENLABS.txt and nothing else (no title, no headings), so "select all, copy" gives exactly what the voice must read.
// A new page starts at the two places where the text can be cut if ElevenLabs asks for shorter pieces. Run: node build_paste_doc.js   (after build_voiceover_doc.js)
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun } = require("docx");
const paras = fs.readFileSync(path.join(__dirname, "PASTE_INTO_ELEVENLABS.txt"), "utf8").split(/\n\s*\n/).map(s => s.trim()).filter(Boolean);
const CUTS = ["Winnipeg, one in six.", "Now, back to Edmonton"]; for (const c of CUTS) if (!paras.some(p => p.startsWith(c))) throw new Error("cut not found: " + c);
const kids = [];
paras.forEach((p, i) => {
  const cut = CUTS.some(c => p.startsWith(c));
  if (i) kids.push(new Paragraph({ spacing: { before: 0, after: 0 }, children: [] }));      // an empty line, as in the text file
  kids.push(new Paragraph({ pageBreakBefore: cut, spacing: { before: 0, after: 0, line: 300 }, children: [new TextRun({ text: p, font: "Arial", size: 24 })] }));
});
const doc = new Document({ styles: { default: { document: { run: { font: "Arial", size: 24 } } } }, sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } }, children: kids }] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(__dirname, "PASTE_INTO_ELEVENLABS.docx"), b); console.log(paras.length, "paragraphs written"); });
