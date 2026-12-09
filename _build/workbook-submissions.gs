/**
 * Mind Anchor: Weekly Workbook submissions (Google Apps Script).
 * Receives optional Workbook submissions from mindanchors.com/Forms/ and adds one row per submission
 * to the "Workbook submissions" sheet. Kept separate from the Strategic Inquiry sheet: Workbooks are
 * never routed into commercial review (Constitution Part II, Article 14.3; Part IV, Article 30.4).
 *
 * Set up once (about 5 minutes):
 *  1. In Google Drive (Mind Anchor / Commerce), create a Google Sheet named "Workbook submissions".
 *  2. In that sheet: Extensions > Apps Script. Replace the code with this file. Save.
 *  3. Deploy > New deployment > type "Web app". Execute as: Me. Who has access: Anyone. Deploy.
 *  4. Copy the web app URL (it ends in /exec) and give it to Claude: it goes into each Workbook's
 *     content file as "submit_url". Until then, the page offers Save as PDF and Copy only.
 * Records are deleted after 12 months (Part IV, Article 37.6).
 */
const SHEET = 'Workbook submissions';
const HEAD = ['Received', 'Workbook', 'Reply wanted', 'Name', 'Email', 'May read', 'May use anonymised', 'Answers (JSON)', 'Sent at (browser)'];

function doPost(e) {
  const p = e.parameter || {};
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

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
