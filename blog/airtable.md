+++
title = "A repair shop for 24 tin robots, run without Airtable"
day = 2027-01-01
said = "We moved a repair shop's spreadsheet into four open programs. One of them changed 111 of its 640 cells, and another forgot to write to a customer. Here is where to begin, what went wrong, and the open programs for the rest of the work in Airtable."
picture = "/blog/airtable/board.webp"
about = "Teable with four columns: Waiting, On the bench, Ready and Collected. Each card shows a tin robot. A white robot without eyes is dragged from the bench to Ready."

[[steps]]
does = "Bring in a spreadsheet"
full = { grist = "https://support.getgrist.com/imports/", baserow = "https://baserow.io/user-docs/create-a-table-via-import" }
part = { teable = "https://help.teable.ai/en/basic/table/import" }
note = "In Teable, open Import options first, and switch off Auto-select field types."
tried = "Grist and Baserow kept all 640 cells. Teable changed 111 of them, and only one with that switch off."

[[steps]]
does = "Move a whole base over from Airtable"
full = { baserow = "https://baserow.io/user-docs/import-airtable-to-baserow", teable = "https://help.teable.ai/en/basic/table/import" }
note = "Baserow takes the tables, links and files from a link that you share. Formulas, automations, comments and your own screens stay behind. Teable only offers it after somebody has registered your server with Airtable. We haven't tried either, because our test machines have no network."

[[steps]]
does = "Link tables, so that nothing is written twice"
full = { grist = "https://support.getgrist.com/col-refs/", teable = "https://help.teable.ai/en/basic/field/link", baserow = "https://baserow.io/user-docs/link-to-table-field" }
tried = "Every link was right in Grist. Teable left out the two robots of a company with a comma in its name."

[[steps]]
does = "Let it do the sums"
full = { grist = "https://support.getgrist.com/summary-tables/", teable = "https://help.teable.ai/en/basic/field/rollup", baserow = "https://baserow.io/user-docs/rollup-field" }
tried = "Seven owners owe 483 euros, and no gauge is left on the shelf. Grist had every sum right, and so had Teable after we had put the company's robots back."

[[steps]]
does = "Show a picture on every card"
full = { teable = "https://help.teable.ai/en/basic/view/gallery", baserow = "https://baserow.io/user-docs/guide-to-gallery-view" }
part = { grist = "https://support.getgrist.com/widget-card/", apitable = "https://help.apitable.com/docs/guide/manual-gallery-view" }
note = "Grist has cards in a list, and no wall of pictures."
tried = "24 robots in Teable, each with its own picture."

[[steps]]
does = "Drag cards across a board"
full = { teable = "https://help.teable.ai/en/basic/view/kanban" }
part = { apitable = "https://help.apitable.com/docs/guide/manual-kanban-view" }
note = "Baserow has a board too, but [not in its open part](https://baserow.io/user-docs/guide-to-kanban-view)."
tried = "We dragged one robot in Teable. Its row followed, and nothing else changed."

[[steps]]
does = "See it in a calendar"
full = { teable = "https://help.teable.ai/en/basic/view/calendar", grist = "https://support.getgrist.com/widget-calendar/" }
part = { apitable = "https://help.apitable.com/docs/guide/manual-calendar-view" }
note = "Baserow's calendar isn't in [its open part](https://baserow.io/user-docs/guide-to-calendar-view) either."
tried = "Teable showed every robot on its day. We dragged one to the next day, and its row followed."

[[steps]]
does = "Let others fill in a form"
full = { teable = "https://help.teable.ai/en/basic/view/form", baserow = "https://baserow.io/user-docs/guide-to-creating-forms-in-baserow", grist = "https://support.getgrist.com/widget-form/" }
part = { apitable = "https://help.apitable.com/docs/guide/magic-form" }
tried = "A customer without an account sent a form in Teable. Every word and the picture arrived unchanged."

[[steps]]
does = "Send an email when something changes"
full = { baserow = "https://baserow.io/user-docs/workflow-automation" }
part = { apitable = "https://help.apitable.com/docs/guide/manual-automation-robot", grist = "https://support.getgrist.com/webhooks/" }
note = "Grist can tell another program about it, and that one has to send the email. Teable's open part can't do this step."
tried = "Baserow forgot one of two robots that were ready at the same moment, until we added a step. APITable wrote to both, after we had repaired it."

[[steps]]
does = "Build screens of your own for the team"
full = { baserow = "https://baserow.io/user-docs/application-builder-overview", grist = "https://support.getgrist.com/custom-layouts/" }
note = "We haven't tried this one."

[[steps]]
does = "Talk about a row with the others"
full = { teable = "https://help.teable.ai/en/basic/record/comment", grist = "https://github.com/gristlabs/grist-core#readme" }
note = "We haven't tried this one either. In Baserow, comments [cost extra](https://baserow.io/user-docs/row-commenting)."

[[steps]]
does = "See a plan as a timeline"
part = { apitable = "https://help.apitable.com/docs/guide/manual-gantt-view" }
note = "APITable has one, but its newest version doesn't start. Baserow's isn't in [its open part](https://baserow.io/user-docs/guide-to-timeline-view)."

[[steps]]
does = "Have an AI build it for you"
part = { grist = "https://github.com/gristlabs/grist-core#readme" }
note = "The open part of Grist has an AI that writes formulas, if you connect one. The assistants of Baserow and Teable, which build whole tables, aren't in their open parts."

[[steps]]
does = "Take everything out again"
full = { grist = "https://support.getgrist.com/exports/", teable = "https://help.teable.ai/en/basic/table/export", baserow = "https://baserow.io/user-docs/export-a-view" }
tried = "Nothing was lost in Grist and Teable. Baserow put an apostrophe in front of four cells that begin with + or =."
+++

Begin with **Grist Desktop** if one person and one computer are enough. It runs on Windows, Mac and Linux without a server or an account, and it kept every cell of our spreadsheet. It has no board with cards to drag. **Teable** has one, and a wall of pictures and a calendar too. For emails that leave by themselves, take **Baserow**. These two run on a server that somebody has to set up and look after. None of them does all that Airtable does.

An AI did all of this with mouse and keyboard, in the windows a person would use. We wrote down what had to come out before we started, did everything at least twice, and measured the last result with other software. We didn't try Airtable itself. We have no ties to the makers of these programs.

## One book for everything

The shop is made up, and so is everybody in it. It repairs tin robots, and keeps all its work in one spreadsheet: 40 repairs, with 16 columns each. We drew the robots in Blender.

We hid twenty traps in the book. They are things that people really write, and that programs like to take for something else:

- **Names.** One robot is called Null, and another one True.
- **Numbers.** Ticket 0007 begins with zeros, and so do most phone numbers. The serial number 12E5 isn't 1,200,000.
- **Versions and sizes.** Version 1.10 isn't version 1.1. A screw of 10-24 isn't the 24th of October.
- **Days.** 03/12/2026 is in December, unless you are American.
- **Signs.** An owner is called Smith, Jones & Co., with a comma. A note begins with =), which is a smile and no formula.

## 111 cells say something else

We opened the book in each program, pressed the button that its window offers, and took everything out again. Then we compared all 640 cells.

![Six fields of 640 small squares. Grist and Baserow: 0 lost. APITable: 8 lost. Teable: 111 lost, then 1 with one switch off, then 0 with the right type for each column](/blog/airtable/lost.webp "Each small square is a cell, and each upright row is a repair. Orange means that the cell says something else now.")

- **Grist** guessed what each column is, and **Baserow** left everything as text. Both kept every cell.
- **Teable** guessed too. Ticket 0001 became 1.00, and the phone numbers lost their zeros.
- **APITable** took the letters for Chinese ones. Zoë Ångström became Zo毛 脜ngstr枚m. With the invisible mark that Excel puts in front of a UTF-8 file, it read everything right.

One switch in Teable's window helps a lot. Open Import options, and switch off Auto-select field types. Then everything comes in as text, and we lost a single cell: a note with two lines became one line. With Long text as the type of that column, both lines stay.

Be careful with days. When we told Teable that a column holds days, it read them the American way, and there is no choice for that. It said that 19 days were left empty, which was true. It didn't say that the other 21 had moved to another month.

![Teable says: Import finished with data warnings. 19 invalid date cells were left empty. Below it stands a list of the rows](/blog/airtable/warning.webp "The other 21 days look fine, and every one of them is wrong.")

So bring days in as text too, and change that column into days afterwards. There Teable asks for the order. Whatever program you move to, keep the old spreadsheet until you have compared some rows.

## Write it once

In the book, Ada Kettle's phone number is written five times, once for each repair. This is why people leave spreadsheets: every robot, owner and part gets written once, and the repairs point to it. We made four tables of one, with 40 repairs, 24 robots, 12 owners and 10 kinds of parts.

Then the program can answer what the shop asks every Monday. Who owes us money?

![A table in Grist with one line for each owner and whether it is paid. Smith, Jones and Co., not paid: 40 euros](/blog/airtable/owed.webp "Grist. In line 12, Smith, Jones & Co. owe 40 euros.")
![A table in Teable with the twelve owners. Smith, Jones and Co. have no robots, and owe 0.00](/blog/airtable/smith.webp "Teable. In line 5, they have no robots and owe nothing.")

The right answer is 483 euros, from seven owners, and Grist had it. Teable said 443. When it made links of the names, it left out one owner of twelve, the one with a comma in the name, and it didn't say so. We put the two robots back by hand, and then the sum was right.

## Robots on cards

![Teable's gallery: fifteen cards, each with a tin robot, its name and its owner. One lies on its back, one has lost a leg, and the head of another lies in front of it](/blog/airtable/gallery.webp "Teable. Otto can't get up, and Biscuit's head came off at breakfast.")

This is what Teable is good at. Its gallery had the right picture for each of the 24 robots. The film on top of this page is its board. Null sees nothing, so it got a new pair of eyes, and we dragged it from the bench to Ready. In the table, its row said Ready as well, and nothing else had changed.

![January 2027 as a calendar, with the names of the robots on the days when they are collected](/blog/airtable/calendar.webp "Teable's calendar. We dragged Tock from the 26th to the 27th, and its row followed.")

## A customer writes

![A form with the title Send us your robot. Ada Kettle writes: Bolt again. The arm is off. I said sorry to it. Below is a picture of Bolt](/blog/airtable/form.webp "The form, as somebody without an account sees it.")

We made a form in Teable, and opened it in another browser without an account. What Ada wrote arrived as repair number 41, and her picture was the same file, down to the last byte.

Look at a form before you share it. A new one shows every column of the table, also the ones that are only for you.

## Null is ready

Now the shop wants to send a letter by itself, whenever a robot is ready. The open part of Teable can't do that, so we took Baserow.

![A workflow in Baserow: Status is updated in post, then follow 1 of 2 branches, then read a row in post, then send an email](/blog/airtable/workflow.webp "Baserow. When a status changes to Ready, it reads the row and writes to the address in it.")

We put Duke on the bench, and corrected a name. No letter left, and none should. Null became ready, and its owner got one. Then we made two robots ready at the same moment, by pasting into two rows. Moss's owner got a letter. Nib's owner didn't, and nothing told us.

![Three rows with two robots each. Baserow, the short way: Moss got a letter and Nib didn't. Baserow with one more step, Iterate on items: both got one. APITable: both got one](/blog/airtable/letters.webp "All letters went into a box on the same machine, and the addresses belong to nobody.")

The cure is a step called Iterate on items. It goes through all rows that changed, and with it both letters left. So try two at once before you trust it.

APITable wrote to both without that. But its list of things that can start a workflow was empty, which is [a known fault](https://github.com/apitable/apitable/issues/1609), and we had to repair its server with a command.

## What went wrong

- **Tickets that are years.** Grist took 0001 to 0040 for the years 1 to 40. You only notice when you write 42 as a new ticket, and it turns red. Change the type of the column to Text, and all is well.
- **A column that stays.** Teable couldn't delete any column of a new table. It said error 500 each time. We gave the spare ones another name and used them.
- **A sum that stops.** A repair that isn't done has no hours yet. In Grist its price was #TypeError, until we wrote ($Hours or 0) in the formula.
- **Two tours.** Baserow puts a tour of nine steps in front of a new user's work, and another one in front of the first workflow. We found no way to skip them.
- **One program that doesn't start.** In the newest APITable a quotation mark is in the wrong place. [The repair](https://github.com/apitable/apitable/pull/1794) was made once, and then it got lost. We used the last version from before that.

![Grist with the book. In the last row, the new ticket 42 is red. On the right, the type of the column says Date, and its format YYYY](/blog/airtable/year.webp "Grist believes that ticket 0040 is the year 40.")

## A first job for tonight

Take [the book of the shop](/blog/airtable/book.csv) and [Grist Desktop](https://github.com/gristlabs/grist-desktop#readme), and find out who owes the shop money. You need no formula for it.

- **Open it.** Click on Import file, choose book.csv, and give the new document a name.
- **Ask it.** Click on Add new and then on Add page. Click on the Σ next to book, tick Owner and Paid, and press Add page.
- **Read it.** Look at the lines that say no under Paid. Ada Kettle owes 110.50 euros.

Then do the same with a spreadsheet of your own, and look for the zeros at the front.

Every click is [on GitHub](https://github.com/amiriteorg/openclone/tree/main/tried/airtable), with the plan, the twenty traps and the measurements.

## The usual work in Airtable, step by step

[steps]

**Teable** comes in two forms. The one that its makers recommend has closed parts too, and [they say](https://github.com/teableio/teable#readme) that it has automations. We used the one that is built from the open code alone. **NocoDB** calls itself a [free alternative to Airtable](https://github.com/nocodb/nocodb). Its [licence](https://github.com/nocodb/nocodb/blob/develop/LICENSE.md) only lets you use it for yourself or inside your company, so we don't count it as open.

## What is still missing

- **One open program for all of it.** Teable's open part has the board and the calendar, and no emails. Baserow's has the emails, and neither board nor calendar. APITable has all three, and its newest version doesn't start.
- **A move that tells the truth.** A program that reads your spreadsheet knows what it changed. One line would be enough: 111 cells say something else now.
- **A timeline.** Only APITable has one in its open part.
- **An AI that builds it for you.** [Airtable's own page](https://www.airtable.com/) begins with that.
