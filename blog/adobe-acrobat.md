+++
title = "One secret word in 19 places, taken out of a PDF without Acrobat Pro"
day = 2027-01-01
said = "We hid one word in 19 places of a PDF file. Black boxes, drawn on top, left it in all of them. Here is how four open programs did, what went wrong, and the open programs for the rest of the work in Acrobat Pro."
picture = "/blog/adobe-acrobat/boxes.webp"
about = "A sheet with black boxes over one word, and a label for a can of oil. The boxes lift off, and the word marmalade is still under them. Then the same sheet again: now the boxes lift off, and there is nothing under them."

[[steps]]
does = "Make a crooked scan straight, and its words searchable"
full = { killerpdf = "https://killerpdf.net/help", naps2 = "https://www.naps2.com/doc/ocr", ocrmypdf = "https://ocrmypdf.readthedocs.io/en/latest/introduction.html" }
part = { stirling-pdf = "https://docs.stirlingpdf.com/Tools/Guides/OCR/" }
note = "NAPS2 also runs on a Mac. OCRmyPDF is for people who like to type commands. Stirling PDF's app usually needs a server for this."
tried = "KillerPDF made both of our sheets straight, and read 145 of 152 words right. Most of the mistakes were amounts."

[[steps]]
does = "Put pages together, turn them and sort them"
full = { killerpdf = "https://github.com/SteveTheKiller/KillerPDF#readme", stirling-pdf = "https://docs.stirlingpdf.com/Tools/Guides/Page-Operations/", pdfarranger = "https://github.com/pdfarranger/pdfarranger#readme" }
note = "PDF Arranger does only this."
tried = "Four sheets from two files, in the right order. The form could still be filled in."

[[steps]]
does = "Correct a word in a finished PDF"
full = { killerpdf = "https://github.com/SteveTheKiller/KillerPDF#readme", inkvolt = "https://github.com/gabandres/inkvolt#readme" }
part = { stirling-pdf = "https://docs.stirlingpdf.com/Tools/Guides/Content-Editing/" }
tried = "In KillerPDF, \"Jiont\" became \"Joint\" in the same letters. Nothing else on the sheet changed."

[[steps]]
does = "Black out a word for good"
full = { killerpdf = "https://killerpdf.net/help", stirling-pdf = "https://docs.stirlingpdf.com/Tools/Guides/Redact/", inkvolt = "https://github.com/gabandres/inkvolt#readme" }
part = { open-pdf-studio = "https://github.com/OpenAEC-Foundation/open-pdf-studio/blob/main/docs/features.md", pdfcraft = "https://github.com/storytold/pdfcraft#readme" }
note = "In Open PDF Studio you mark each place by hand. PdfCraft 0.23.2 takes the whole scan away. A newer test version doesn't."
tried = "All four that we tried took the word off the page. You have to find it in pictures and handwriting yourself."

[[steps]]
does = "Take out what nobody sees"
full = { killerpdf = "https://killerpdf.net/help", inkvolt = "https://github.com/gabandres/inkvolt#readme" }
part = { stirling-pdf = "https://docs.stirlingpdf.com/Tools/Security/", pdfcraft = "https://github.com/storytold/pdfcraft#readme", open-pdf-studio = "https://github.com/OpenAEC-Foundation/open-pdf-studio/blob/main/docs/features.md" }
note = "Bookmarks, comments, attached files, layers, links. In Stirling PDF it takes four tools."
tried = "KillerPDF, Stirling PDF and PdfCraft got to 0 of 19. Open PDF Studio got to 3, and to 0 only by turning the pages into pictures."

[[steps]]
does = "Fill in a form"
full = { killerpdf = "https://github.com/SteveTheKiller/KillerPDF#readme", okular = "https://docs.kde.org/stable_kf6/en/okular/okular/forms.html", stirling-pdf = "https://docs.stirlingpdf.com/Tools/Guides/Fill-Form/" }
tried = "Four fields and three ticks. Another program read all seven right."

[[steps]]
does = "Sign with a certificate"
full = { killerpdf = "https://github.com/SteveTheKiller/KillerPDF#readme", okular = "https://docs.kde.org/stable_kf6/en/okular/okular/signatures.html", stirling-pdf = "https://docs.stirlingpdf.com/Tools/Security/Certificate-Signing/" }
note = "A certificate is a file that proves who you are. A picture of your name proves nothing."
tried = "Another program said that the signature is valid. We changed one letter of the file, and it said that the signature no longer fits."

[[steps]]
does = "Send a file to others, and collect their signatures"
full = { docuseal = "https://www.docuseal.com/", documenso = "https://github.com/documenso/documenso#readme" }
note = "You run them on a server of your own, or use the one of their makers. We haven't tried them."

[[steps]]
does = "See what changed between two versions"
full = { killerpdf = "https://github.com/SteveTheKiller/KillerPDF#readme", stirling-pdf = "https://docs.stirlingpdf.com/Tools/Guides/Compare/", open-pdf-studio = "https://github.com/OpenAEC-Foundation/open-pdf-studio/blob/main/docs/features.md" }
tried = "KillerPDF marked all three changes that one can see. It said nothing about the fourth, the address behind a link."

[[steps]]
does = "Lock a file with a password"
full = { killerpdf = "https://github.com/SteveTheKiller/KillerPDF#readme", stirling-pdf = "https://docs.stirlingpdf.com/Tools/Security/", open-pdf-studio = "https://github.com/OpenAEC-Foundation/open-pdf-studio/blob/main/docs/features.md" }
tried = "Without the password, another program couldn't open it. With it, all four sheets were there."

[[steps]]
does = "Turn a PDF into Word or Excel"
full = { killerpdf = "https://github.com/SteveTheKiller/KillerPDF#readme", inkvolt = "https://github.com/gabandres/inkvolt#readme" }
part = { stirling-pdf = "https://docs.stirlingpdf.com/Desktop/Where-Tools-Run/", open-pdf-studio = "https://github.com/OpenAEC-Foundation/open-pdf-studio/blob/main/docs/features.md" }
note = "We haven't tried this one. Stirling PDF's app asks you to sign in for it, and Open PDF Studio's makers don't mention PowerPoint."
+++

Begin with **KillerPDF** if you have Windows or Linux. It did every step of this story, and its search finds a word even where nobody sees it. It has no Mac version. On a Mac, begin with **Stirling PDF** and take **NAPS2** for your scans. Stirling PDF got every trace of the word out too, but it took five tools instead of one. Neither of them finds a word inside a picture, so if somebody could be hurt by what is under the black, let a second person look.

An AI did all of this with mouse and keyboard, in the windows a person would use. We wrote down what had to come out before we started, did everything three times, and measured the last result with other software. We didn't try Acrobat itself. PdfCraft comes from the makers of Craft Anything, which we build our own programs with. We have no ties to the others.

## Nineteen places

Our file belongs to a repair shop for tin robots. It has four sheets: a letter, a recipe card, an order for the printer and a form. Together they give away what is really in Joint Oil No. 3. It's marmalade. We drew all four ourselves. The first two only look like scans of old paper.

The word stands on the pages seven times. Once it's cut in two at the end of a line, once it's in handwriting, and once in the picture of an old label. And it hides in twelve more places:

- **Under the scans.** When a program reads a scan, it lays the words under the picture, so that you can search them.
- **Around the pages.** In the file's title, a bookmark, a comment, an attached shopping list and the address of a link.
- **On the pages, out of sight.** In a layer that is switched off, behind a label, outside the edge of the paper, in a hidden field of the form, and in the description of a picture for blind readers.
- **In the past.** In an earlier version of a page, which the file still carries.

Few files have all of these. But each of them is something that programs really do.

## The trick with the black boxes

First we did what many people do. We drew black boxes over the word, with the tool for shapes, and saved the file. It looks finished.

![KillerPDF with our file. The search field says marmalade, and a place under a black box is lit up](/blog/adobe-acrobat/first.webp "The boxes are on top, and the search finds the word under them.")

Then we searched for marmalade, and the program lit up the words under the boxes. It was still in all 19 places.

## Out for good

KillerPDF has another tool for this, called Redact. You give it a word, and it marks every place that it finds.

![KillerPDF with the order for the printer. Grey bars lie over the word in the text, over a comment, across the letters of the label, and on an empty piece of the page](/blog/adobe-acrobat/found.webp "KillerPDF 2.0.2. It also found the word in a layer that is switched off, and behind the label.")

It found ten, also the word that was cut in two, and five that nobody sees. It couldn't find the handwriting and the picture of the old label, so we drew bars over those two by hand. Then it took away what was under the bars, and offered to clean the rest of the file. We said Not now, to see what would happen. It told us that it wasn't done.

![A message on top of the recipe card. It says that some redacted words still appear in this document, such as in bookmarks, and names the word marmalade](/blog/adobe-acrobat/warning.webp "Three were left: a bookmark, the shopping list and the address of the link.")

So we did it again, and let it clean. After that the word was in none of the 19 places, and nowhere else in the file. Of the 312 other words, 311 were still there.

## The same file in four programs

![A chart with a row of 19 squares for each step in each program. Black boxes drawn on top: 19 are left. KillerPDF: 3, then 0. Stirling PDF: 6, then 3, then 0. PdfCraft: 7, then 0. Open PDF Studio: 7, then 3, then 0](/blog/adobe-acrobat/places.webp "Each square is a place. Orange means that the word is still there.")

- **Stirling PDF** did well, and never said that something was left. Its Sanitize tool left a bookmark, a comment and a hidden field. Three more tools got them: Remove Annotations, Edit Table of Contents and Flatten.
- **PdfCraft 0.23.2** took out the word, and both scans and the old label with it. Its makers [repaired that](https://github.com/storytold/pdfcraft/pull/2287) in December. In a test version from New Year's Eve the scans stay. But when it had cleaned the file, their words couldn't be searched any more, and a line that was hidden behind the label came into view.
- **Open PDF Studio** finds the word, but you draw every bar yourself. Before it cleans, it says what it will leave behind. Its flattened copy had nothing left. It also had no words left, because every page was a picture.

![PdfCraft with an empty white page that has two black bars on it. Two messages say that the word is still in a bookmark and a comment](/blog/adobe-acrobat/white.webp "The recipe card in PdfCraft 0.23.2. The bars are right, and the rest of the scan is gone.")
![The label for the can, on white instead of cream. Over its left robot stands: Old text, now with, and a black bar](/blog/adobe-acrobat/label.webp "PdfCraft's test version took away the cream ground of the label. The old line behind it shows now, with its bar.")

## Two crooked scans

![The upper half of the letter. It is crooked](/blog/adobe-acrobat/scan-before.webp "Crooked, as if it came from a scanner.")
![The same letter, straight](/blog/adobe-acrobat/scan-after.webp "Made straight by KillerPDF.")

The recipe card lay upside down, so we turned it by hand. Then KillerPDF made both sheets straight, to a twentieth of a degree. Look closely, and long lines have tiny steps in them.

Then it read the words. We had allowed four mistakes in 152 words, and it made seven. Five of those were in the amounts on the recipe card: 1 g became lg, and 323 ml became 323 m1. So you can search a scan like this, but never copy a number from it without looking. Tick Use High Quality Models before you start. Without it there were nine mistakes.

## The finished file

![Four sheets next to each other: the letter, the card, the order and the form, with black bars. The form is filled in and signed by Robot 12](/blog/adobe-acrobat/final.webp "All four sheets, as they left the shop.")

KillerPDF also corrected a typing mistake in the order, filled in the form and signed it with a certificate that we had made ourselves. Another program says that the signature is valid. When we changed one letter of the file, it noticed.

![KillerPDF with two versions of the order next to each other. In both, a number, a few words and a red line are marked](/blog/adobe-acrobat/compare.webp "The old order and the new one. KillerPDF marks what changed.")

Then we gave it a second version of the order with four changes. It marked the number, the day and the missing red line, and nothing that was the same. The fourth was the address behind the link at the bottom. Nothing told us about that one.

## What went wrong

- **It cleaned nothing, and hardly said so.** With every box ticked, as the window opens, KillerPDF refused our file. The only sign was a line of small letters at the bottom. Without the tick at Hidden layers it worked.
- **A bar hits everything.** One bar was meant for the line behind the label. It also took three letters out of the label on top: look at JOINT in the order above. That happened in all four programs.
- **A bar tells how long the word is.** KillerPDF makes each bar just as long as its word, so somebody who suspects marmalade can measure whether it fits. On the letter, a hair of the first m even stuck out. Draw a longer bar by hand if that matters.
- **The file got heavy.** It grew from 2.4 to 15.3 megabytes when the word was cut out of the scans.
- **Our first file was unfair.** We had packed its pictures in a way that no scanner does, and PdfCraft couldn't handle that. We repaired the file, and all four programs did it again.

![The bottom left corner of KillerPDF, with one line of small grey letters](/blog/adobe-acrobat/refused.webp "All it said, at the bottom of the window: Could not remove hidden information.")

## A first job for tonight

Take [the file with the black boxes](/blog/adobe-acrobat/boxes.pdf), and open it in the program you always use for PDFs. Search for marmalade. Now you know what to look for in your own files.

Then get [KillerPDF](https://killerpdf.net/) and [the secret file](/blog/adobe-acrobat/secret.pdf), and do it right:

- **Let it search.** Click on Redact, and then on Find text. Type marmalade, press Search, and then Draw redaction boxes.
- **Look for yourself.** Drag over the handwriting on page 2, and over the word on the old label on page 3.
- **Take it out.** Press the green Redact. In the window that opens, take away the tick at Hidden layers, press Continue, and give the new file a name. The old one stays as it is.

Every click is [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/adobe-acrobat), with the plan, the 19 places and the measurements.

## The usual work in Acrobat Pro, step by step

[steps]

**Inkvolt** is for Windows and Mac, and [its makers say](https://github.com/gabandres/inkvolt#readme) that it does nearly all of this. Our test machines run Linux, so we haven't tried it.

## What is still missing

- **Eyes.** None of the four found the word in the handwriting or in the picture of the label. You have to look at every page.
- **A look at the links.** When you compare two versions, click on every link yourself.
- **One program for every machine.** KillerPDF has an Android version, but none for a Mac or an iPhone.
