/**
 * Mind Anchor: Workbook submissions and Self-check totals (Google Apps Script).
 * Receives optional Workbook submissions and optional anonymous Self-check answers (the Self-check lives on the mindanchors.com homepage),
 * one row each, in two tabs: "Workbook submissions" and "Self-check totals". One web-app URL serves both. Kept separate from the Strategic Inquiry sheet: Workbooks are
 * never routed into commercial review (Constitution Part II, Article 14.3; Part IV, Article 30.4).
 *
 * Set up once (about 5 minutes):
 *  1. In Google Drive (Mind Anchor / Commerce), create a Google Sheet named "Forms submissions".
 *  2. In that sheet: Extensions > Apps Script. Replace the code with this file. Save.
 *  3. Deploy > New deployment > type "Web app". Execute as: Me. Who has access: Anyone. Deploy.
 *  4. Copy the web app URL (it ends in /exec) and give it to Claude: it goes into each Workbook's
 *     content file and each Self-check content file (/assets/T[xx]/E[yy]/selfcheck.json in the homepage repository) as "submit_url". Until then, Workbooks offer Save as PDF and Copy only,
 *     and Self-checks do not offer the anonymous totals.
 * Workbook rows are deleted after 12 months (Part IV, Article 37.6). Self-check rows hold no personal data.
 */
const SHEET = 'Workbook submissions';
const HEAD = ['Received', 'Workbook', 'Reply wanted', 'Name', 'Email', 'May read', 'May use anonymised', 'Answers (JSON)', 'Sent at (browser)'];

const SC_SHEET = 'Self-check totals';
const SC_HEAD = ['Received (date only)', 'Self-check', 'Answers (0-3 each)', 'Score', 'Band'];

function doPost(e) {
  const p = e.parameter || {};
  if (p.kind === 'selfcheck') return selfcheck(p);
  if (p.consent_read !== 'yes') return out({ ok: false, reason: 'no consent' });
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(SHEET) || ss.insertSheet(SHEET);
  if (sh.getLastRow() === 0) sh.appendRow(HEAD);
  const clip = (s, n) => String(s || '').slice(0, n);
  sh.appendRow([
    new Date(),
    clip(p.workbook, 20),
    p.reply === 'yes' ? 'Yes' : 'No',
    p.reply === 'yes' ? clip(p.name, 120) : '',
    p.reply === 'yes' ? clip(p.email, 200) : '',
    'Yes',
    p.consent_anonymised === 'yes' ? 'Yes' : 'No',
    clip(p.answers, 45000),
    clip(p.sent_at, 40)
  ]);
  return out({ ok: true });
}

function selfcheck(p) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(SC_SHEET) || ss.insertSheet(SC_SHEET);
  if (sh.getLastRow() === 0) sh.appendRow(SC_HEAD);
  const answers = String(p.answers || '').split(',').map(Number);
  if (answers.length !== 5 || answers.some(a => !(a >= 0 && a <= 3))) return out({ ok: false });
  const d = new Date(); d.setHours(0, 0, 0, 0);   // date only: no time that could single someone out
  sh.appendRow([d, String(p.selfcheck || '').slice(0, 20), answers.join(','), Number(p.score) || 0, String(p.band || '').slice(0, 40)]);
  return out({ ok: true });
}

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
