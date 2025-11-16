# How to Convert Reports to DOCX

You have two markdown files that need to be converted to Word documents:
- `22I-0743-SalmanAhmed-Report-A02.md` (Main Report)
- `22I-0743-SalmanAhmed-TestReport-A02.md` (Test Report)

## Method 1: Using Microsoft Word (Easiest)

1. Open Microsoft Word
2. Click File → Open
3. Select the `.md` file
4. Word will automatically convert it
5. Add your screenshots where indicated: `[Screenshot X: description]`
6. Format as needed (adjust fonts, spacing, etc.)
7. Save as `.docx`

## Method 2: Using Pandoc (Best Formatting)

1. Install Pandoc: https://pandoc.org/installing.html

2. Convert to DOCX:
   ```bash
   pandoc 22I-0743-SalmanAhmed-Report-A02.md -o 22I-0743-SalmanAhmed-Report-A02.docx
   pandoc 22I-0743-SalmanAhmed-TestReport-A02.md -o 22I-0743-SalmanAhmed-TestReport-A02.docx
   ```

3. Open in Word and add screenshots

## Method 3: Online Converter

1. Go to: https://www.markdowntoword.com/
2. Upload the `.md` file
3. Download the `.docx` file
4. Open in Word and add screenshots

## Adding Screenshots

In both reports, you'll see placeholders like:
```
[Screenshot 1: Server startup]
```

Replace these with your actual screenshots:
1. Delete the placeholder text
2. Insert → Pictures
3. Select your screenshot file
4. Add a caption below: "Figure 1: Server startup"

## Screenshot Locations

**Main Report Screenshots:**
- None required (it's a technical report)
- You can add diagrams if you want

**Test Report Screenshots:**
- Screenshot 1-6: Normal operation
- Screenshot 7-12: Wireshark analysis
- Screenshot 13-14: Invalid certificate
- Screenshot 15-16: Message tampering
- Screenshot 17-18: Replay attack
- Screenshot 19: Database security
- Screenshot 20: Transcript file

## Final Formatting Tips

1. **Title Page:**
   - Add a cover page with your name, roll number, course
   - Add university logo if available

2. **Table of Contents:**
   - Word can auto-generate this
   - References → Table of Contents

3. **Page Numbers:**
   - Insert → Page Number

4. **Headers/Footers:**
   - Add your name and roll number in header
   - Add page numbers in footer

5. **Formatting:**
   - Use consistent fonts (Times New Roman 12pt or Arial 11pt)
   - 1.5 line spacing
   - 1-inch margins
   - Justify text alignment

## File Names

Final files should be named exactly:
- `22I-0743-SalmanAhmed-Report-A02.docx`
- `22I-0743-SalmanAhmed-TestReport-A02.docx`

## Quality Check

Before submitting, verify:
- [ ] All screenshots inserted
- [ ] Table of contents generated
- [ ] Page numbers added
- [ ] Proper formatting throughout
- [ ] No markdown syntax visible (like # or **)
- [ ] File names correct
- [ ] Saved as .docx (not .doc)

Good luck!
