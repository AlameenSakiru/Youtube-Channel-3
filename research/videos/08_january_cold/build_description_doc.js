// YouTube_Title_Description_Tags.docx: the three boxes of DESCRIPTION.md, one per page, ready to copy. Run: node build_description_doc.js   (after video/build/make_description.py)
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun, HeadingLevel } = require("docx");
const md = fs.readFileSync(path.join(__dirname, "DESCRIPTION.md"), "utf8"), box = [...md.matchAll(/```\n([\s\S]*?)\n```/g)].map(m => m[1]); if (box.length !== 3) throw new Error("expected three boxes, found " + box.length);
const run = (t, o = {}) => new TextRun({ text: t, font: "Arial", size: 22, ...o }), H = (t, brk) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: brk, children: [new TextRun({ text: t, font: "Arial", size: 32, bold: true, color: "1F5A7A" })] }), note = t => new Paragraph({ spacing: { after: 200 }, children: [run(t, { italics: true, color: "5B6675", size: 20 })] });
const lines = t => t.split("\n").map(l => new Paragraph({ spacing: { before: 0, after: 0, line: 264 }, children: l ? [run(l)] : [] }));
const kids = [H("1. Title", false), note("Copy the line below into the title box."), ...lines(box[0]), H("2. Description", true), note("Copy everything below this line, down to the last hashtag."), ...lines(box[1]), H("3. Tags", true), note("Copy everything below into the tags box, with the commas."), ...lines(box[2])];
const st = { run: { font: "Arial", size: 32, bold: true }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } };
const doc = new Document({ styles: { default: { document: { run: { font: "Arial", size: 22 } }, heading1: st } }, sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1200, right: 1200, bottom: 1200, left: 1200 } } }, children: kids }] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(__dirname, "YouTube_Title_Description_Tags.docx"), b); console.log("title", box[0].length, "| description", box[1].length, "| tags", box[2].length); });
